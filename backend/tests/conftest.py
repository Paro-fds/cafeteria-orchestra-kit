"""Les tests tournent sur la base de TEST, désignée par TEST_DATABASE_URL.

Cette variable est lue dans l'environnement, sinon dans backend/.env. Elle est
obligatoire : sans elle, la session échoue avec un message clair. On ne retombe
jamais sur DATABASE_URL (base de développement) et on ne saute aucun test.
"""

import os
from pathlib import Path

import pytest
from pydantic import SecretStr

from tests.support import TestDatabaseConfigError, resolve_test_database_url

BACKEND_DIR = Path(__file__).resolve().parents[1]

try:
    _test_url = resolve_test_database_url(os.environ, BACKEND_DIR / ".env")
except TestDatabaseConfigError as error:
    raise pytest.UsageError(str(error)) from None

# L'application lit DATABASE_URL : on la fait pointer sur la base de test,
# quelle que soit sa valeur dans l'environnement ou dans .env, AVANT d'importer app.
os.environ["DATABASE_URL"] = _test_url


@pytest.fixture(scope="session")
def test_database_url() -> SecretStr:
    # SecretStr : pytest affiche les arguments d'un test qui échoue ; l'URL
    # (mot de passe compris) ne doit jamais y figurer.
    return SecretStr(_test_url)
