"""Les tests tournent sur la base de TEST, désignée par TEST_DATABASE_URL.

Cette variable est obligatoire : sans elle, la session échoue avec un message
clair. On ne retombe jamais sur DATABASE_URL (base de développement) et on ne
saute aucun test en silence.
"""

import os

import pytest
from sqlalchemy.engine import make_url

TEST_URL_VARIABLE = "TEST_DATABASE_URL"

_test_url = os.environ.get(TEST_URL_VARIABLE, "").strip()
if not _test_url:
    raise pytest.UsageError(
        f"{TEST_URL_VARIABLE} est absente : les tests ont besoin d'une base de TEST "
        "PostgreSQL distincte de la base de développement (voir backend/README.md)."
    )
if "test" not in (make_url(_test_url).database or "").lower():
    raise pytest.UsageError(
        f"{TEST_URL_VARIABLE} doit désigner une base dont le nom contient « test »."
    )

# L'application lit DATABASE_URL : on la fait pointer sur la base de test,
# quelle que soit sa valeur dans l'environnement, AVANT d'importer app.
os.environ["DATABASE_URL"] = _test_url


@pytest.fixture(scope="session")
def test_database_url() -> str:
    return _test_url
