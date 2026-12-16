"""Résolution de la base de TEST, sans effet de bord (testable)."""

from collections.abc import Mapping
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values

from app.core.database_url import check_database_url

TEST_URL_VARIABLE = "TEST_DATABASE_URL"


class TestDatabaseConfigError(Exception):
    """TEST_DATABASE_URL est absente ou inutilisable. Sans valeur dans le message."""

    __test__ = False


def resolve_test_database_url(environ: Mapping[str, str], dotenv_path: Path) -> str:
    """TEST_DATABASE_URL vient du shell, sinon du .env (le shell est prioritaire,
    comme pour l'application). Jamais de repli sur DATABASE_URL."""
    value = (environ.get(TEST_URL_VARIABLE) or "").strip()
    if not value and dotenv_path.is_file():
        value = (dotenv_values(dotenv_path).get(TEST_URL_VARIABLE) or "").strip()
    if not value:
        raise TestDatabaseConfigError(
            f"{TEST_URL_VARIABLE} est absente (ni dans l'environnement, ni dans .env) : les tests "
            "ont besoin d'une base de TEST PostgreSQL distincte de la base de développement "
            "(voir backend/README.md)."
        )
    try:
        check_database_url(value)
        database = urlsplit(value).path.strip("/")
    except ValueError as exc:
        raise TestDatabaseConfigError(f"{TEST_URL_VARIABLE} est incorrecte : {exc}.") from None
    if "test" not in database.lower():
        raise TestDatabaseConfigError(
            f"{TEST_URL_VARIABLE} doit désigner une base dont le nom contient « test »."
        )
    return value
