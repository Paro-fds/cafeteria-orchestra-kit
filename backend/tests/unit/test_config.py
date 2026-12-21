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


@pytest.mark.parametrize(
    "bad_url",
    [
        "postgresql+psycopg://cafeteria:LEAKMARKfactice",
        "postgresql+psycopg://cafeteria:fact@LEAKMARKfin@127.0.0.1/base",
        "postgresql+psycopg://cafeteria:LEAKMARKfactice@/base",
        "postgresql+psycopg://cafeteria:LEAKMARKfactice@127.0.0.1:port/base",
        "postgresql+psycopg://cafeteria:LEAKMARKfactice@127.0.0.1:5432",
        "postgresql+psycopg://cafeteria:LEAKMARKfactice@127.0.0.1:5432/",
        "postgresql+psycopg://cafeteria:LEAKMARKfactice@127.0.0.1:/base",
        "postgresql+psycopg://cafeteria@127.0.0.1:5432/base?password=LEAKMARKfactice",
        "postgresql+psycopg://cafeteria@127.0.0.1:5432/base?sslmode=require&Password=LEAKMARKfactice",
    ],
)
def test_malformed_database_url_is_rejected_without_any_value(monkeypatch, bad_url):
    monkeypatch.setenv("DATABASE_URL", bad_url)

    with pytest.raises(ConfigurationError) as error:
        load_settings()

    assert "DATABASE_URL" in str(error.value)
    assert "%40" in str(error.value) and "%23" in str(error.value) and "%2F" in str(error.value)
    assert "LEAKMARK" not in str(error.value)
    assert error.value.__suppress_context__ and error.value.__cause__ is None


@pytest.mark.parametrize("bad_url", ["postgresql+psycopg://cafeteria:LEAKMARKfactice", "postgresql+psycopg://c:fact@LEAKMARKfin@127.0.0.1/b"])
def test_malformed_url_makes_the_application_and_alembic_fail_without_leak(tmp_path, bad_url):
    from pathlib import Path

    backend = Path(__file__).resolve().parents[2]
    env = {**os.environ, "DATABASE_URL": bad_url}
    for command, cwd in (
        ([sys.executable, "-c", "import app.main"], tmp_path),
        ([sys.executable, "-m", "alembic", "current"], backend),
    ):
        result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, timeout=60)

        assert result.returncode != 0
        assert "DATABASE_URL" in result.stderr
        assert "LEAKMARK" not in result.stdout + result.stderr


def test_valid_url_with_encoded_password_is_accepted(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p%40ss@127.0.0.1:5432/base")

    assert load_settings().database_url.get_secret_value().endswith("/base")


@pytest.mark.parametrize("value", ["debug", "Debug", "DEBUG", " warning "])
def test_log_level_is_case_insensitive(monkeypatch, value):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@127.0.0.1:5432/base")
    monkeypatch.setenv("LOG_LEVEL", value)

    assert load_settings().log_level == value.strip().upper()


def test_unknown_log_level_is_refused_and_named(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@127.0.0.1:5432/base")
    monkeypatch.setenv("LOG_LEVEL", "verbeux")

    with pytest.raises(ConfigurationError, match="LOG_LEVEL"):
        load_settings()


def test_application_starts_with_lowercase_log_level(tmp_path, test_database_url):
    env = {**os.environ, "DATABASE_URL": test_database_url.get_secret_value(), "LOG_LEVEL": "debug"}
    result = subprocess.run(
        [sys.executable, "-c", "import app.main"], cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60
    )

    assert result.returncode == 0, result.stderr[-500:]
