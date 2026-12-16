#!/usr/bin/env python3
"""Collecteur d'indicateurs DevOps & DORA pour le projet Cafeteria Federee.

Utilise exclusivement la bibliotheque standard Python (>= 3.10) afin de pouvoir
etre execute dans GitHub Actions, sur un poste etudiant ou par l'enseignant lors
de la correction sans dependances externes.

Sources interrogees :
  1. API GitHub REST (via `GITHUB_TOKEN` ou `gh api`) : workflow runs, PR, revues, deployments.
  2. Journaux d'orchestration locaux (`project-docs/orchestration-log/*.md`).
  3. Sondes HTTP optionnelles sur `/health` (staging et production).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def parse_iso_dt(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    try:
        return dt.datetime.fromisoformat(normalized)
    except ValueError:
        return None


def fmt_duration(seconds: float | None) -> str:
    if seconds is None:
        return "N/A"
    if seconds < 60:
        return f"{seconds:.1f} s"
    minutes, rem = divmod(int(round(seconds)), 60)
    if minutes < 60:
        return f"{minutes} min {rem:02d} s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes:02d} min"


def github_api_get(path: str, token: str | None) -> Any:
    url = f"https://api.github.com{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "cafeteria-devops-metrics/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API HTTP {exc.code} sur {path}: {body[:200]}") from exc


def fetch_github_paginated(base_path: str, token: str | None, list_key: str | None = None, max_pages: int = 5) -> list[dict[str, Any]]:
    """Recupere jusqu'a `max_pages` x 100 elements via API REST ou CLI `gh`."""
    results: list[dict[str, Any]] = []
    use_gh = not token
    for page in range(1, max_pages + 1):
        sep = "&" if "?" in base_path else "?"
        page_path = f"{base_path}{sep}per_page=100&page={page}"
        if use_gh:
            proc = subprocess.run(
                ["gh", "api", page_path],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"`gh api {page_path}` a echoue: {proc.stderr.strip()}")
            payload = json.loads(proc.stdout)
        else:
            payload = github_api_get(page_path, token)

        items = payload.get(list_key, []) if list_key else payload
        if not isinstance(items, list) or not items:
            break
        results.extend(items)
        if len(items) < 100:
            break
    return results


def probe_health(url: str) -> dict[str, Any]:
    start = time.monotonic()
    req = urllib.request.Request(url, headers={"User-Agent": "cafeteria-devops-metrics/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            elapsed_ms = (time.monotonic() - start) * 1000.0
            raw = resp.read().decode("utf-8", errors="replace")
            body: Any
            try:
                body = json.loads(raw)
            except json.JSONDecodeError:
                body = raw[:120]
            return {
                "url": url,
                "status_code": resp.status,
                "ok": 200 <= resp.status < 300,
                "latency_ms": round(elapsed_ms, 1),
                "payload": body,
            }
    except Exception as exc:  # noqa: BLE001
        elapsed_ms = (time.monotonic() - start) * 1000.0
        return {
            "url": url,
            "status_code": None,
            "ok": False,
            "latency_ms": round(elapsed_ms, 1),
            "error": str(exc),
        }


def analyze_orchestration_logs(log_dir: Path) -> dict[str, Any]:
    if not log_dir.exists():
        return {"sessions": 0, "delegations": 0, "rejected": 0, "rejection_rate_pct": 0.0, "pilots": {}}

    sessions = 0
    delegations = 0
    rejected = 0
    accepted = 0
    pipeline_caught = 0
    pilots: Counter[str] = Counter()

    for md_file in sorted(log_dir.glob("*.md")):
        if md_file.name.lower() == "readme.md":
            continue
        text = md_file.read_text(encoding="utf-8", errors="replace")
        sessions += 1

        pilot_match = re.search(r"\*\*Humain aux commandes\s*:\*\*\s*([^\n*]+)", text)
        if pilot_match:
            pilot = pilot_match.group(1).strip()
            if pilot and not pilot.startswith("<"):
                pilots[pilot] += 1

        for line in text.splitlines():
            stripped = line.strip()
            if not stripped.startswith("|"):
                continue
            if re.match(r"^\|\s*\d+\s*\|", stripped):
                delegations += 1
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                verdict_cell = cells[4] if len(cells) >= 5 else stripped
                if "❌" in verdict_cell or "refus" in verdict_cell.lower():
                    rejected += 1
                elif "✅" in verdict_cell or "oui" in verdict_cell.lower():
                    accepted += 1

        if re.search(r"##\s*Ce que le pipeline a attrapé.*?\n-\s*(?!<|rien\b).+", text, re.IGNORECASE | re.DOTALL):
            pipeline_caught += 1

    rate = (rejected / delegations * 100.0) if delegations else 0.0
    return {
        "sessions": sessions,
        "delegations": delegations,
        "accepted": accepted,
        "rejected": rejected,
        "rejection_rate_pct": round(rate, 1),
        "pipeline_caught_sessions": pipeline_caught,
        "pilots": dict(pilots),
    }


def compute_metrics(
    runs: list[dict[str, Any]],
    pulls: list[dict[str, Any]],
    deployments: list[dict[str, Any]],
    reviews_by_pr: dict[int, list[dict[str, Any]]],
    orch_stats: dict[str, Any],
    health_probes: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    completed_runs = [r for r in runs if r.get("status") == "completed"]
    conclusions = Counter(r.get("conclusion") or "unknown" for r in completed_runs)
    total_completed = len(completed_runs)
    success_count = conclusions.get("success", 0)
    failure_count = conclusions.get("failure", 0)
    success_rate = (success_count / total_completed * 100.0) if total_completed else 0.0

    # Split PR runs vs protected branches
    pr_runs = [r for r in completed_runs if r.get("event") == "pull_request"]
    pr_failures = sum(1 for r in pr_runs if r.get("conclusion") == "failure")
    pr_failure_rate = (pr_failures / len(pr_runs) * 100.0) if pr_runs else 0.0

    main_runs = [
        r for r in completed_runs
        if r.get("head_branch") in {"main", "master"} and r.get("event") in {"push", "workflow_dispatch"}
    ]
    main_success = sum(1 for r in main_runs if r.get("conclusion") == "success")
    main_success_rate = (main_success / len(main_runs) * 100.0) if main_runs else 0.0

    # Workflow breakdown & median duration
    by_workflow: dict[str, dict[str, Any]] = {}
    wf_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    durations: list[float] = []
    for r in completed_runs:
        wf_name = r.get("name") or "Workflow"
        wf_groups[wf_name].append(r)
        t0 = parse_iso_dt(r.get("run_started_at") or r.get("created_at"))
        t1 = parse_iso_dt(r.get("updated_at"))
        if t0 and t1 and t1 >= t0:
            durations.append((t1 - t0).total_seconds())

    for wf_name, items in sorted(wf_groups.items()):
        wf_concl = Counter(i.get("conclusion") or "unknown" for i in items)
        wf_durs = []
        for i in items:
            t0 = parse_iso_dt(i.get("run_started_at") or i.get("created_at"))
            t1 = parse_iso_dt(i.get("updated_at"))
            if t0 and t1 and t1 >= t0:
                wf_durs.append((t1 - t0).total_seconds())
        by_workflow[wf_name] = {
            "total": len(items),
            "success": wf_concl.get("success", 0),
            "failure": wf_concl.get("failure", 0),
            "cancelled": wf_concl.get("cancelled", 0),
            "median_duration_sec": round(statistics.median(wf_durs), 1) if wf_durs else None,
        }

    # PR analysis & pre-merge interception
    pr_authors: Counter[str] = Counter()
    pr_reviewers: Counter[str] = Counter()
    merged_prs = [p for p in pulls if p.get("merged_at")]
    self_merged = 0
    pr_with_ci_failure = 0
    lead_times_sec: list[float] = []

    runs_by_head_sha: dict[str, list[dict[str, Any]]] = defaultdict(list)
    runs_by_pr_branch: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in completed_runs:
        if r.get("head_sha"):
            runs_by_head_sha[r["head_sha"]].append(r)
        if r.get("event") == "pull_request" and r.get("head_branch"):
            runs_by_pr_branch[r["head_branch"]].append(r)

    for p in merged_prs:
        author = (p.get("user") or {}).get("login") or "unknown"
        pr_authors[author] += 1
        pr_num = p.get("number")
        revs = reviews_by_pr.get(pr_num, [])
        approvers = {
            (rev.get("user") or {}).get("login")
            for rev in revs
            if rev.get("state") == "APPROVED"
        }
        other_approvers = {a for a in approvers if a and a != author}
        for a in other_approvers:
            pr_reviewers[a] += 1
        if not other_approvers:
            self_merged += 1

        head_branch = (p.get("head") or {}).get("ref")
        related_runs = runs_by_pr_branch.get(head_branch, []) if head_branch else []
        if any(rr.get("conclusion") == "failure" for rr in related_runs):
            pr_with_ci_failure += 1

        c_at = parse_iso_dt(p.get("created_at"))
        m_at = parse_iso_dt(p.get("merged_at"))
        if c_at and m_at and m_at >= c_at:
            lead_times_sec.append((m_at - c_at).total_seconds())

    pre_merge_interception_pct = (pr_with_ci_failure / len(merged_prs) * 100.0) if merged_prs else 0.0

    # Deployments & DORA
    env_counts: Counter[str] = Counter()
    env_failures: Counter[str] = Counter()
    deploy_dates: list[dt.datetime] = []
    for d in deployments:
        env = d.get("environment") or "unknown"
        env_counts[env] += 1
        st = (d.get("latest_status") or {}).get("state") or d.get("status")
        if st in {"failure", "error"}:
            env_failures[env] += 1
        ts = parse_iso_dt(d.get("created_at"))
        if ts:
            deploy_dates.append(ts)

    # Fallback deployment estimation from deploy workflows if /deployments empty
    deploy_runs = [
        r for r in completed_runs
        if "deploy" in (r.get("name") or "").lower() or "deploy" in (r.get("path") or "").lower()
    ]
    total_deploys = sum(env_counts.values()) if env_counts else len(deploy_runs)
    failed_deploys = sum(env_failures.values()) if env_counts else sum(
        1 for r in deploy_runs if r.get("conclusion") == "failure"
    )
    cfr_pct = (failed_deploys / total_deploys * 100.0) if total_deploys else 0.0

    weeks_span = 1.0
    if len(deploy_dates) >= 2:
        span_days = (max(deploy_dates) - min(deploy_dates)).total_seconds() / 86400.0
        weeks_span = max(span_days / 7.0, 1.0)
    elif len(completed_runs) >= 2:
        run_dates = [parse_iso_dt(r.get("created_at")) for r in completed_runs]
        run_dates = [d for d in run_dates if d is not None]
        if len(run_dates) >= 2:
            weeks_span = max((max(run_dates) - min(run_dates)).total_seconds() / 86400.0 / 7.0, 1.0)

    deploy_freq_per_week = total_deploys / weeks_span

    return {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ci": {
            "total_completed_runs": total_completed,
            "success": success_count,
            "failure": failure_count,
            "cancelled": conclusions.get("cancelled", 0),
            "success_rate_pct": round(success_rate, 1),
            "pr_runs": len(pr_runs),
            "pr_failure_rate_pct": round(pr_failure_rate, 1),
            "main_runs": len(main_runs),
            "main_success_rate_pct": round(main_success_rate, 1),
            "median_feedback_time_sec": round(statistics.median(durations), 1) if durations else None,
            "by_workflow": by_workflow,
            "merged_prs": len(merged_prs),
            "prs_blocked_then_fixed": pr_with_ci_failure,
            "pre_merge_interception_pct": round(pre_merge_interception_pct, 1),
        },
        "dora": {
            "total_deployments": total_deploys,
            "deployments_by_env": dict(env_counts),
            "deployment_frequency_per_week": round(deploy_freq_per_week, 2),
            "median_pr_lead_time_sec": round(statistics.median(lead_times_sec), 1) if lead_times_sec else None,
            "failed_deployments": failed_deploys,
            "change_failure_rate_pct": round(cfr_pct, 1),
        },
        "governance": {
            "pr_authors": dict(pr_authors),
            "pr_reviewers": dict(pr_reviewers),
            "prs_without_peer_approval": self_merged,
            "orchestration": orch_stats,
        },
        "health_probes": health_probes,
    }


def render_markdown(repo: str, data: dict[str, Any]) -> str:
    ci = data["ci"]
    dora = data["dora"]
    gov = data["governance"]
    orch = gov["orchestration"]

    lines = [
        f"# Snapshot des Indicateurs DevOps — `{repo}`",
        "",
        f"*Généré le `{data['generated_at_utc']}` par `scripts/devops_metrics.py`*",
        "",
        "## 1. Activité & Qualité CI",
        "",
        "| Indicateur | Valeur mesurée |",
        "|---|---|",
        f"| Exécutions CI/CD terminées | **{ci['total_completed_runs']}** (✅ {ci['success']} · ❌ {ci['failure']} · ⏹ {ci['cancelled']}) |",
        f"| Taux de succès global | **{ci['success_rate_pct']} %** |",
        f"| Taux d'échec sur PR (`feature/*`) | **{ci['pr_failure_rate_pct']} %** ({ci['pr_runs']} runs PR) |",
        f"| Taux de succès sur `main` | **{ci['main_success_rate_pct']} %** ({ci['main_runs']} runs) |",
        f"| PR interceptées rouges avant fusion | **{ci['prs_blocked_then_fixed']} / {ci['merged_prs']}** (**{ci['pre_merge_interception_pct']} %**) |",
        f"| Feedback Time médian CI | **{fmt_duration(ci['median_feedback_time_sec'])}** |",
        "",
        "### Détail par workflow",
        "",
        "| Workflow | Total | Succès | Échecs | Durée médiane |",
        "|---|---|---|---|---|",
    ]
    for wf, stats in ci["by_workflow"].items():
        lines.append(
            f"| `{wf}` | {stats['total']} | {stats['success']} | {stats['failure']} | {fmt_duration(stats['median_duration_sec'])} |"
        )

    lines.extend([
        "",
        "## 2. Métriques DORA (Livraison)",
        "",
        "| Métrique DORA | Valeur mesurée |",
        "|---|---|",
        f"| Deployment Frequency (DF) | **{dora['deployment_frequency_per_week']} / semaine** (total : {dora['total_deployments']}) |",
        f"| Répartition par environnement | `{json.dumps(dora['deployments_by_env'], ensure_ascii=False)}` |",
        f"| Lead Time for Changes médian (PR → Merge) | **{fmt_duration(dora['median_pr_lead_time_sec'])}** |",
        f"| Change Failure Rate (CFR) | **{dora['change_failure_rate_pct']} %** ({dora['failed_deployments']} échecs) |",
        "",
        "## 3. Gouvernance d'équipe & Orchestration",
        "",
        "| Indicateur | Valeur mesurée |",
        "|---|---|",
        f"| PR fusionnées sans approbation d'un pair | **{gov['prs_without_peer_approval']}** *(cible : 0)* |",
        f"| PR ouvertes par membre | `{json.dumps(gov['pr_authors'], ensure_ascii=False)}` |",
        f"| Revues approuvées par membre | `{json.dumps(gov['pr_reviewers'], ensure_ascii=False)}` |",
        f"| Sessions `/orchestrer` consignées | **{orch['sessions']}** |",
        f"| Délégations agents & retours refusés | **{orch['delegations']}** délégations · **{orch['rejected']}** refus (**{orch['rejection_rate_pct']} %**) |",
        f"| Pilotes humains (`orchestration-log/`) | `{json.dumps(orch['pilots'], ensure_ascii=False)}` |",
    ])

    if data["health_probes"]:
        lines.extend([
            "",
            "## 4. Sondes `/health` (Exploitation)",
            "",
            "| Environnement | URL | HTTP | Latence | Payload |",
            "|---|---|---|---|---|",
        ])
        for env, probe in data["health_probes"].items():
            status = probe.get("status_code") or "ERR"
            payload = json.dumps(probe.get("payload") or probe.get("error"), ensure_ascii=False)
            lines.append(f"| `{env}` | {probe['url']} | {status} | {probe['latency_ms']} ms | `{payload[:80]}` |")

    lines.append("")
    return "\n".join(lines)


def run_self_test() -> int:
    """Valide le calcul et le formatage sur un jeu de donnees simule."""
    sample_runs = [
        {"name": "ci.yml", "status": "completed", "conclusion": "failure", "event": "pull_request", "head_branch": "feature/US-001", "head_sha": "aaa1111", "created_at": "2026-12-08T10:00:00Z", "updated_at": "2026-12-08T10:03:00Z"},
        {"name": "ci.yml", "status": "completed", "conclusion": "success", "event": "pull_request", "head_branch": "feature/US-001", "head_sha": "bbb2222", "created_at": "2026-12-08T10:20:00Z", "updated_at": "2026-12-08T10:24:00Z"},
        {"name": "deploy.yml", "status": "completed", "conclusion": "success", "event": "push", "head_branch": "main", "head_sha": "bbb2222", "created_at": "2026-12-08T11:00:00Z", "updated_at": "2026-12-08T11:02:00Z"},
    ]
    sample_pulls = [
        {"number": 1, "user": {"login": "alice"}, "head": {"ref": "feature/US-001"}, "created_at": "2026-12-08T10:00:00Z", "merged_at": "2026-12-08T10:45:00Z"},
    ]
    sample_reviews = {
        1: [{"user": {"login": "bob"}, "state": "APPROVED"}],
    }
    sample_deployments = [
        {"environment": "staging", "created_at": "2026-12-08T10:50:00Z", "latest_status": {"state": "success"}},
        {"environment": "production", "created_at": "2026-12-15T14:00:00Z", "latest_status": {"state": "success"}},
    ]
    sample_orch = {"sessions": 2, "delegations": 5, "accepted": 4, "rejected": 1, "rejection_rate_pct": 20.0, "pipeline_caught_sessions": 1, "pilots": {"Alice": 1, "Bob": 1}}

    metrics = compute_metrics(sample_runs, sample_pulls, sample_deployments, sample_reviews, sample_orch, {})
    assert metrics["ci"]["total_completed_runs"] == 3
    assert metrics["ci"]["prs_blocked_then_fixed"] == 1
    assert metrics["governance"]["prs_without_peer_approval"] == 0
    assert metrics["dora"]["total_deployments"] == 2
    md = render_markdown("fds-ueh/cafeteria-demo", metrics)
    assert "Snapshot des Indicateurs DevOps" in md
    assert "33.3 %" in md or "1 / 1" in md
    print("SELF-TEST OK\n" + md)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Collecteur d'indicateurs DevOps & DORA (Cafeteria Federee).")
    parser.add_argument("--repo", help="Depot GitHub au format owner/name (ex: squad/cafeteria-federee)")
    parser.add_argument("--health-url", help="URL /health de production a sonder")
    parser.add_argument("--staging-health-url", help="URL /health de staging a sonder")
    parser.add_argument("--orch-log-dir", default="project-docs/orchestration-log", help="Dossier des journaux d'orchestration")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Format de sortie")
    parser.add_argument("--output", help="Chemin du fichier de sortie a ecrire")
    parser.add_argument("--self-test", action="store_true", help="Execute un auto-test sur donnees simulees")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    if not args.repo:
        parser.error("--repo owner/name est requis (ou utiliser --self-test)")

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    runs = fetch_github_paginated(f"/repos/{args.repo}/actions/runs", token, list_key="workflow_runs", max_pages=5)
    pulls = fetch_github_paginated(f"/repos/{args.repo}/pulls?state=all", token, list_key=None, max_pages=3)
    deployments = fetch_github_paginated(f"/repos/{args.repo}/deployments", token, list_key=None, max_pages=3)

    # Enrich deployments with latest status (first 30 deployments to avoid rate limit)
    for dep in deployments[:30]:
        dep_id = dep.get("id")
        if dep_id:
            try:
                statuses = fetch_github_paginated(f"/repos/{args.repo}/deployments/{dep_id}/statuses", token, max_pages=1)
                if statuses:
                    dep["latest_status"] = statuses[0]
            except RuntimeError:
                pass

    reviews_by_pr: dict[int, list[dict[str, Any]]] = {}
    for p in pulls[:50]:
        if p.get("merged_at") and p.get("number"):
            pr_num = int(p["number"])
            try:
                reviews_by_pr[pr_num] = fetch_github_paginated(
                    f"/repos/{args.repo}/pulls/{pr_num}/reviews", token, max_pages=1
                )
            except RuntimeError:
                reviews_by_pr[pr_num] = []

    orch_stats = analyze_orchestration_logs(Path(args.orch_log_dir))
    probes: dict[str, dict[str, Any]] = {}
    if args.staging_health_url:
        probes["staging"] = probe_health(args.staging_health_url)
    if args.health_url:
        probes["production"] = probe_health(args.health_url)

    metrics = compute_metrics(runs, pulls, deployments, reviews_by_pr, orch_stats, probes)
    rendered = (
        json.dumps(metrics, indent=2, ensure_ascii=False)
        if args.format == "json"
        else render_markdown(args.repo, metrics)
    )

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"Rapport ecrit dans {out_path}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    sys.exit(main())
