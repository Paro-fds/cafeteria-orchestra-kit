"""PostgreSQL figé (équivalent de `docker pause`) : /health doit répondre 503
dans un temps borné, sans épuiser le pool, puis revenir à 200 au dégel.

Le gel est simulé par un relais TCP local devant la base de test : figé, il
garde les connexions ouvertes mais ne transmet plus rien."""

import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

from app.dal import dal_health, database
from app.main import app
from tests.support import resolve_host_to_ipv4


class FreezableRelay:
    def __init__(self, target_host: str, target_port: int):
        self._target = (target_host, target_port)
        self._frozen = threading.Event()  # gel de toutes les connexions, présentes et futures
        self._old_connections_frozen: list[threading.Event] = []  # gel par connexion
        self._closing = threading.Event()
        self._sockets: list[socket.socket] = []
        self._server = socket.socket()
        self._server.bind(("127.0.0.1", 0))
        self._server.listen()
        self.port = self._server.getsockname()[1]
        threading.Thread(target=self._accept_loop, daemon=True).start()

    def freeze(self):
        self._frozen.set()

    def freeze_existing_connections(self):
        """Fige les connexions déjà ouvertes ; les nouvelles passent normalement."""
        for event in self._old_connections_frozen:
            event.set()

    def thaw(self):
        self._frozen.clear()
        for event in self._old_connections_frozen:
            event.clear()

    def close(self):
        self._closing.set()
        self._frozen.clear()
        for sock in [self._server, *self._sockets]:
            try:
                sock.close()
            except OSError:
                pass

    def _accept_loop(self):
        while not self._closing.is_set():
            try:
                client, _ = self._server.accept()
                upstream = socket.create_connection(self._target, timeout=5)
                upstream.settimeout(None)
            except OSError:
                return
            self._sockets += [client, upstream]
            own_freeze = threading.Event()
            self._old_connections_frozen.append(own_freeze)
            for src, dst in ((client, upstream), (upstream, client)):
                threading.Thread(target=self._pump, args=(src, dst, own_freeze), daemon=True).start()

    def _pump(self, src: socket.socket, dst: socket.socket, own_freeze: threading.Event):
        try:
            while not self._closing.is_set():
                data = src.recv(65536)
                if not data:
                    return
                while (self._frozen.is_set() or own_freeze.is_set()) and not self._closing.is_set():
                    time.sleep(0.02)
                dst.sendall(data)
        except OSError:
            return


@pytest.fixture
def relay(test_database_url):
    url = make_url(test_database_url.get_secret_value())
    relay = FreezableRelay(resolve_host_to_ipv4(url.host), url.port or 5432)
    yield relay
    relay.close()


@pytest.fixture
def client_through_relay(relay, test_database_url, monkeypatch):
    url = make_url(test_database_url.get_secret_value())
    through_relay = url.set(host="127.0.0.1", port=relay.port).render_as_string(hide_password=False)
    app_engine = database.build_engine(through_relay)  # pool de l'application
    health_engine = database.build_engine(through_relay, poolclass=NullPool)
    monkeypatch.setattr(database, "engine", app_engine)
    monkeypatch.setattr(database, "health_engine", health_engine)
    with TestClient(app) as client:
        yield client
    app_engine.dispose()
    health_engine.dispose()


def _timed_get(client):
    start = time.perf_counter()
    response = client.get("/health")
    return response.status_code, response.text, time.perf_counter() - start


def test_frozen_database_gives_a_bounded_503_then_recovers(relay, client_through_relay):
    client = client_through_relay
    assert client.get("/health").status_code == 200  # une connexion est maintenant dans le pool

    relay.freeze()
    status, body, duration = _timed_get(client)

    assert status == 503
    assert duration < 3.0
    assert "127.0.0.1" not in body

    # Appels simultanés pendant le gel : tous finissent, aucun ne reste suspendu.
    with ThreadPoolExecutor(max_workers=20) as pool:
        results = list(pool.map(lambda _: _timed_get(client), range(20)))
    assert {status for status, _, _ in results} == {503}
    assert max(duration for _, _, duration in results) < 3.5

    # Les contrôles bloqués sont plafonnés : pas de fuite de threads ni de connexions.
    stuck = [t for t in threading.enumerate() if t.name == "health-check"]
    assert len(stuck) <= dal_health.MAX_CONCURRENT_CHECKS
    assert database.engine.pool.checkedout() == 0  # /health ne prend rien au pool de l'application

    relay.thaw()
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if client.get("/health").status_code == 200:
            break
        time.sleep(0.2)
    else:
        pytest.fail("/health n'est pas revenu à 200 après le dégel")

    # Les contrôles qui étaient bloqués se terminent d'eux-mêmes après le dégel.
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline and any(t.name == "health-check" for t in threading.enumerate()):
        time.sleep(0.05)
    assert not [t for t in threading.enumerate() if t.name == "health-check"]


def test_stale_pooled_connections_do_not_affect_health(relay, client_through_relay):
    """Des connexions anciennes du pool de l'application deviennent muettes sans
    être fermées : /health, qui ouvre une connexion neuve, répond quand même 200."""
    with database.engine.connect() as connection:  # une connexion reste dans le pool
        connection.execute(text("SELECT 1"))
    relay.freeze_existing_connections()

    codes = [client_through_relay.get("/health").status_code for _ in range(6)]

    assert codes == [200] * 6
    assert database.engine.pool.checkedout() == 0
