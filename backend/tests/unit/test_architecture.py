"""Fait échouer le build si une couche importe une couche interdite.

Sens autorisé : entities <- dal <- bll <- api, core disponible pour tous.
Le test lit chaque fichier de app/ avec `ast` : imports absolus, relatifs
(`from . import x`, `from ..dal import y`) et `from app import dal`.
"""

import ast
import sys
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parents[2] / "app"
LAYERS = {"entities", "dal", "bll", "api", "core"}
ROOT_MODULES = {"main"}  # seul main.py est admis à la racine de app/ (avec __init__.py)

# Réservés à la DAL : l'ORM et le pilote de base de données.
STORAGE = {"sqlalchemy", "psycopg"}
# Cadres web : refusés partout où le métier ne doit pas les connaître.
WEB = {"fastapi", "starlette"}

# couche -> modules interdits : couches internes et paquets externes.
# « main » = app.main, que personne n'importe (c'est le point d'entrée).
FORBIDDEN = {
    "entities": {"dal", "bll", "api", "main"} | STORAGE | WEB,
    "dal": {"bll", "api", "main"} | WEB,
    "bll": {"api", "main"} | STORAGE | WEB,
    "api": {"main", "dal"} | STORAGE,  # la seule exception : ALLOWED_IMPORTS
    "core": {"entities", "dal", "bll", "api", "main"} | STORAGE,
    "root": STORAGE,  # app/main.py assemble l'application, sans toucher à la base
}

# Exceptions à FORBIDDEN, par couche (ADR 13) : une route importe de la dal
# `get_db`, qui ouvre la session, et rien d'autre. `engine`, `SessionLocal`,
# le module `database` lui-même et les modules `dal_*` restent refusés.
ALLOWED_IMPORTS = {"api": {"dal.database.get_db"}}


def _imported_modules(
    module: str, is_package: bool, tree: ast.AST, allowed_names: frozenset[str] = frozenset()
) -> set[str]:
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
            # `from app.dal.database import get_db` n'importe que get_db : le module
            # parent n'est compté que si un autre nom est importé avec lui.
            if not all(f"{base_name}.{alias.name}" in allowed_names for alias in node.names):
                found.add(base_name)
            # `from app import dal` importe en réalité le module app.dal.
            found.update(f"{base_name}.{alias.name}" for alias in node.names)
    return found


def find_violations(module: str, source: str, is_package: bool = False) -> list[str]:
    parts = module.split(".")
    if parts[0] != "app":
        return []
    layer = "root" if len(parts) <= 2 and (len(parts) == 1 or parts[1] in ROOT_MODULES) else parts[1]
    if layer not in FORBIDDEN:
        return []

    allowed = ALLOWED_IMPORTS.get(layer, set())
    allowed_names = frozenset(f"app.{name}" for name in allowed)
    violations = []
    for imported in sorted(_imported_modules(module, is_package, ast.parse(source), allowed_names)):
        internal = imported.split(".")[1:] if imported.split(".")[0] == "app" else None
        candidates = [".".join(internal)] if internal else [imported]
        if candidates[0] in allowed:
            continue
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
    unknown = []
    for module, _, _ in _app_modules():
        parts = module.split(".")
        if len(parts) == 1 or (len(parts) == 2 and parts[1] in ROOT_MODULES):
            continue
        if len(parts) == 2 and parts[1] in LAYERS:  # __init__.py d'une couche
            continue
        if len(parts) > 2 and parts[1] in LAYERS:
            continue
        unknown.append(module)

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
        ("app.core.config", "from sqlalchemy.engine import make_url"),
        ("app.api.health", "import psycopg"),
        ("app.bll.bll_x", "import psycopg"),
        ("app.bll.bll_x", "from starlette.requests import Request"),
        ("app.entities.ent_x", "from starlette import status"),
        ("app.dal.dal_x", "from starlette.responses import Response"),
        ("app.dal.dal_x", "from app import main"),
        ("app.dal.dal_x", "from app.main import app"),
        ("app.api.health", "from .. import main"),
        ("app.bll.bll_x", "import app.main"),
        ("app.core.logging", "from app.main import app"),
        ("app.main", "from sqlalchemy import text"),
        ("app.main", "import psycopg"),
        ("app.api.health", "from app.dal import dal_health"),
        ("app.api.health", "from app.dal.dal_health import check"),
        ("app.api.health", "import app.dal.dal_health"),
        ("app.api.health", "from ..dal import dal_health"),
        ("app.api.health", "from ..dal.database import engine"),
        ("app.api.health", "from app.dal.database import engine"),
        ("app.api.health", "from app.dal.database import SessionLocal"),
        ("app.api.health", "from app.dal.database import get_db, engine"),
        ("app.api.health", "from app.dal.database import *"),
        ("app.api.health", "import app.dal.database"),
        ("app.api.health", "from app.dal import database"),
        ("app.api.health", "from .. import dal"),
        ("app.api.v1.menus", "from ...dal import dal_menu"),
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
        ("app.dal.dal_x", "import psycopg"),
        ("app.api.health", "from starlette.responses import Response"),
        ("app.core.exception_handlers", "from fastapi import FastAPI"),
        ("app.main", "from app.api import health"),
        ("app.main", "from app.dal import database"),
        ("app.api.health", "from app.dal.database import get_db"),
        ("app.api.health", "from ..dal.database import get_db"),
        ("app.api.v1.menus", "from ...dal.database import get_db"),
        ("app.api.v1.menus", "from app.dal.database import get_db as session_dependency"),
    ],
)
def test_checker_accepts_allowed_imports(module, source):
    assert find_violations(module, source) == []


def test_a_stray_module_at_the_app_root_is_detected(tmp_path, monkeypatch):
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "__init__.py").write_text("")
    (tmp_path / "app" / "main.py").write_text("")
    (tmp_path / "app" / "utils.py").write_text("")
    monkeypatch.setattr(sys.modules[__name__], "APP_DIR", tmp_path / "app")

    with pytest.raises(AssertionError):
        test_every_app_file_belongs_to_a_known_layer()
