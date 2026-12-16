import socket

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.dal import database
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def _closed_local_port() -> int:
    """Un port local sur lequel plus rien n'écoute : la connexion est refusée."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def test_health_returns_200_when_database_is_reachable(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_is_at_the_root_not_under_api_v1(client):
    assert client.get("/api/v1/health").status_code == 404


def test_docs_are_served(client):
    assert client.get("/docs").status_code == 200


def test_health_returns_503_when_database_is_unreachable(client, monkeypatch, caplog):
    secret = "motdepasse-secret-xyz"
    port = _closed_local_port()
    unreachable = database.build_engine(
        f"postgresql+psycopg://cafeteria:{secret}@127.0.0.1:{port}/cafeteria"
    )
    monkeypatch.setattr(database, "engine", unreachable)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable", "detail": "Base de données injoignable"}
    assert secret not in response.text
    assert "127.0.0.1" not in response.text
    assert str(port) not in response.text
    assert secret not in caplog.text
    assert "127.0.0.1" not in caplog.text


def test_health_survives_a_dead_pooled_connection(client):
    """Une connexion du pool tuée côté serveur (redémarrage de PostgreSQL) ne
    doit pas produire un faux 503 : le pool la détecte et la remplace."""
    assert client.get("/health").status_code == 200  # une connexion est dans le pool

    with database.engine.connect() as admin:
        admin.execute(
            text(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE datname = current_database() AND pid <> pg_backend_pid()"
            )
        )

    assert client.get("/health").status_code == 200


def test_concurrent_calls_on_a_healthy_database_all_return_200(client, monkeypatch):
    """Base saine : des appels simultanés attendent une place, ils ne sont pas
    refusés. Le contrôle est ralenti (100 ms) pour que la file d'attente se
    forme à coup sûr : 25 appels sur 2 places, soit environ 1,3 s au total."""
    from concurrent.futures import ThreadPoolExecutor
    import time

    from app.dal import dal_health

    original_probe = dal_health._probe

    def slow_probe(outcome, done):
        time.sleep(0.1)
        original_probe(outcome, done)

    monkeypatch.setattr(dal_health, "_probe", slow_probe)

    with ThreadPoolExecutor(max_workers=25) as pool:
        codes = list(pool.map(lambda _: client.get("/health").status_code, range(25)))

    assert codes == [200] * 25
