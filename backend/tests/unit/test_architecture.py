"""Fait échouer le build si une couche importe une couche interdite.

Sens autorisé : entities <- dal <- bll <- api, core disponible pour tous.
Le test lit chaque fichier de app/ avec `ast` : imports absolus, relatifs
(`from . import x`, `from ..dal import y`) et `from app import dal`.
"""

import ast
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parents[2] / "app"
LAYERS = {"entities", "dal", "bll", "api", "core"}

# couche -> modules interdits : couches internes et paquets externes.
FORBIDDEN = {
    "entities": {"dal", "bll", "api", "sqlalchemy", "fastapi"},
    "dal": {"bll", "api", "fastapi"},
    "bll": {"api", "sqlalchemy", "fastapi"},
    "api": {"sqlalchemy"},
    "core": {"entities", "dal", "bll", "api"},
}


def _imported_modules(module: str, is_package: bool, tree: ast.AST) -> set[str]:
    """Noms pointés complets des modules importés (relatifs résolus)."""
    package = module.split(".") if is_package else module.split(".")[:-1]
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package[: len(package) - (node.level - 1)]
                if node.module:
                    base = base + node.module.split(".")
                base_name = ".".join(base)
            else:
                base_name = node.module or ""
            found.add(base_name)
            # `from app import dal` importe en réalité le module app.dal.
            found.update(f"{base_name}.{alias.name}" for alias in node.names)
    return found


def find_violations(module: str, source: str, is_package: bool = False) -> list[str]:
    parts = module.split(".")
    layer = parts[1] if len(parts) > 1 and parts[0] == "app" else None
    if layer not in FORBIDDEN:
        return []

    violations = []
    for imported in sorted(_imported_modules(module, is_package, ast.parse(source))):
        internal = imported.split(".")[1:] if imported.split(".")[0] == "app" else None
        candidates = [".".join(internal)] if internal else [imported]
        for candidate in candidates:
            for forbidden in FORBIDDEN[layer]:
                if candidate == forbidden or candidate.startswith(forbidden + "."):
                    violations.append(f"{module} ({layer}) importe {imported} : interdit")
    return violations


def _app_modules():
    for path in sorted(APP_DIR.rglob("*.py")):
        relative = path.relative_to(APP_DIR.parent).with_suffix("")
        parts = list(relative.parts)
        is_package = parts[-1] == "__init__"
        if is_package:
            parts = parts[:-1]
        yield ".".join(parts), is_package, path


def test_every_app_file_belongs_to_a_known_layer():
    unknown = [
        module
        for module, _, _ in _app_modules()
        if len(module.split(".")) > 2 and module.split(".")[1] not in LAYERS
    ]

    assert unknown == []


def test_app_respects_layer_direction():
    violations = []
    for module, is_package, path in _app_modules():
        violations += find_violations(module, path.read_text(encoding="utf-8"), is_package)

    assert violations == []


@pytest.mark.parametrize(
    ("module", "source"),
    [
        ("app.bll.bll_x", "from app.api import health"),
        ("app.bll.bll_x", "from app import api"),
        ("app.bll.bll_x", "from .. import api"),
        ("app.bll.bll_x", "from ..api.health import router"),
        ("app.bll.bll_x", "import app.api.health"),
        ("app.bll.bll_x", "from sqlalchemy import text"),
        ("app.entities.ent_x", "from app import dal"),
        ("app.entities.ent_x", "from ..dal import database"),
        ("app.entities.ent_x", "import fastapi"),
        ("app.dal.dal_x", "from app import bll"),
        ("app.dal.dal_x", "from ..bll import bll_health"),
        ("app.api.health", "from sqlalchemy.orm import Session"),
        ("app.core.config", "from app import dal"),
    ],
)
def test_checker_detects_forbidden_imports(module, source):
    assert find_violations(module, source), f"{source!r} aurait dû être refusé"


@pytest.mark.parametrize(
    ("module", "source"),
    [
        ("app.bll.bll_x", "from app.dal import dal_health"),
        ("app.bll.bll_x", "from app import dal"),
        ("app.bll.bll_x", "from ..dal import dal_health"),
        ("app.dal.dal_x", "from sqlalchemy import text"),
        ("app.dal.dal_x", "from . import database"),
        ("app.api.health", "from app.bll import bll_health"),
        ("app.entities.ent_x", "from dataclasses import dataclass"),
    ],
)
def test_checker_accepts_allowed_imports(module, source):
    assert find_violations(module, source) == []
