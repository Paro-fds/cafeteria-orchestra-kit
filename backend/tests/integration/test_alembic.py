import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy.engine import make_url

BACKEND_DIR = Path(__file__).resolve().parents[2]


def _percent_encode_everything(text: str) -> str:
    return "".join(f"%{byte:02X}" for byte in text.encode())


def test_alembic_current_reaches_postgresql(test_database_url):
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "current"],
        cwd=BACKEND_DIR,
        env={**os.environ, "DATABASE_URL": test_database_url.get_secret_value()},
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode == 0, result.stderr[-500:]


def test_alembic_accepts_a_percent_encoded_password(test_database_url):
    """Alembic interprète « % » dans ses options : un mot de passe encodé ne
    doit pas le casser."""
    url = make_url(test_database_url.get_secret_value())
    port = f":{url.port}" if url.port else ""
    encoded = (
        f"{url.drivername}://{_percent_encode_everything(url.username)}:"
        f"{_percent_encode_everything(url.password)}@{url.host}{port}/{url.database}"
    )

    result = subprocess.run(
        [sys.executable, "-m", "alembic", "current"],
        cwd=BACKEND_DIR,
        env={**os.environ, "DATABASE_URL": encoded},
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode == 0, result.stderr[-500:]
