import os
import subprocess
import sys

import pytest

from app.core.config import load_settings
from app.core.exceptions import ConfigurationError


@pytest.fixture(autouse=True)
def _isolated_env(monkeypatch, tmp_path):
    # Aucun fichier .env du répertoire courant ne doit influencer ces tests.
    monkeypatch.chdir(tmp_path)


def test_missing_database_url_names_the_variable(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ConfigurationError) as error:
        load_settings()

    assert "DATABASE_URL" in str(error.value)


def test_invalid_database_url_does_not_leak_its_value(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "mysql://user:mot-de-passe-secret@hote/base")

    with pytest.raises(ConfigurationError) as error:
        load_settings()

    assert "DATABASE_URL" in str(error.value)
    assert "mot-de-passe-secret" not in str(error.value)
    assert error.value.__cause__ is None and error.value.__suppress_context__


def test_settings_repr_hides_the_password(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:mot-de-passe-secret@h/b")

    assert "mot-de-passe-secret" not in repr(load_settings())


def test_application_refuses_to_start_without_database_url(tmp_path, monkeypatch):
    env = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"}
    result = subprocess.run(
        [sys.executable, "-c", "import app.main"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode != 0
    assert "DATABASE_URL" in result.stderr
