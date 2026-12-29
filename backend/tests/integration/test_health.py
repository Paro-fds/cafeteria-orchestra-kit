import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

from app.dal import dal_health, database
from app.main import app
from tests.support import resolve_host_to_ipv4


@pytest.fixture
def client(test_database_url, monkeypatch):
    # Le contrôle de /health se connecte à l'adresse IPv4, pas au nom de la base :
    # les tests sensibles au délai ne dépendent pas de la résolution (E1-16).
    url = make_url(test_database_url.get_secret_value())
    pinned = url.set(host=resolve_host_to_ipv4(url.host)).render_as_string(hide_password=False)
    health_engine = database.build_engine(pinned, poolclass=NullPool)
    monkeypatch.setattr(database, "health_engine", health_engine)
    with TestClient(app) as test_client:
        yield test_client
    health_engine.dispose()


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
        f"postgresql+psycopg://cafeteria:{secret}@127.0.0.1:{port}/cafeteria", poolclass=NullPool
    )
    monkeypatch.setattr(database, "health_engine", unreachable)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable", "detail": "Base de données injoignable"}
    assert secret not in response.text
    assert "127.0.0.1" not in response.text
    assert str(port) not in response.text
    assert secret not in caplog.text
    assert "127.0.0.1" not in caplog.text


def test_application_pool_replaces_a_connection_killed_by_the_server():
    """pool_pre_ping : une connexion du pool de l'application tuée côté serveur
    (redémarrage de PostgreSQL) est détectée à l'emprunt et remplacée, sans
    erreur. /health n'utilise pas ce pool : on exerce donc database.engine."""
    with database.engine.connect() as pooled:
        pooled_pid = pooled.execute(text("SELECT pg_backend_pid()")).scalar_one()
    # La connexion est revenue dans le pool. On la tue depuis une AUTRE connexion
    # (moteur de /health, hors pool).
    with database.health_engine.connect() as admin:
        admin.execute(text("SELECT pg_terminate_backend(:pid)"), {"pid": pooled_pid})

    with database.engine.connect() as reused:
        assert reused.execute(text("SELECT 1")).scalar_one() == 1
        assert reused.execute(text("SELECT pg_backend_pid()")).scalar_one() != pooled_pid


def test_concurrent_calls_on_a_healthy_database_all_return_200(client, monkeypatch):
    """Base saine : des appels simultanés attendent une place, ils ne sont pas
    refusés. Le contrôle est ralenti (50 ms) pour que la file d'attente se
    forme à coup sûr : 10 appels sur 2 places, soit environ 0,25 s au total."""
    original_probe = dal_health._probe

    def slow_probe(outcome, done):
        time.sleep(0.05)
        original_probe(outcome, done)

    monkeypatch.setattr(dal_health, "_probe", slow_probe)

    with ThreadPoolExecutor(max_workers=10) as pool:
        codes = list(pool.map(lambda _: client.get("/health").status_code, range(10)))

    assert codes == [200] * 10


def test_thread_start_failures_give_503_without_leaking_slots(client, monkeypatch):
    """Si le thread de contrôle ne peut pas démarrer, la place est rendue :
    autant d'échecs que de places, puis un appel normal donne 200."""
    remaining_failures = [dal_health.MAX_CONCURRENT_CHECKS]

    class FlakyThread(threading.Thread):
        def start(self):
            if remaining_failures[0] > 0:
                remaining_failures[0] -= 1
                raise RuntimeError("can't start new thread")
            super().start()

    monkeypatch.setattr(
        dal_health, "threading", SimpleNamespace(Thread=FlakyThread, Event=threading.Event)
    )

    for _ in range(dal_health.MAX_CONCURRENT_CHECKS):
        assert client.get("/health").status_code == 503

    assert client.get("/health").status_code == 200
