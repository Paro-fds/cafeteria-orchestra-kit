import threading
import time

import structlog
from sqlalchemy import text

from app.core.exceptions import DatabaseUnavailableError
from app.dal import database

logger = structlog.get_logger(__name__)

# Durée maximale d'un appel à ping(), en secondes : sous les 3 s du HEALTHCHECK
# Docker. C'est UNE échéance commune à l'attente d'une place et au contrôle.
# Le contrôle utilise une connexion NEUVE, hors du pool de l'application
# (database.health_engine, sans pool) : une connexion devenue muette dans le
# pool ne peut donc ni fausser le résultat ni le bloquer. Il ne prend rien au
# pool. connect_timeout ne couvre que l'ouverture ; si PostgreSQL se fige en
# plein contrôle, aucun délai de pilote ne marche sous Windows comme sous
# Linux : le contrôle tourne donc dans un thread et on n'attend sa réponse que
# jusqu'à l'échéance.
HEALTH_TIMEOUT_SECONDS = 2.5

# Nombre maximal de contrôles en cours en même temps. Un contrôle bloqué garde
# son thread et sa connexion jusqu'à son délai de connexion (ou au dégel) : ce
# plafond borne les deux. Un appel qui arrive quand toutes les
# places sont prises ATTEND qu'une se libère (base saine : quelques ms), mais
# pas au-delà de l'échéance commune (base figée : 503).
MAX_CONCURRENT_CHECKS = 2

_slots = threading.BoundedSemaphore(MAX_CONCURRENT_CHECKS)


def _probe(outcome: dict, done: threading.Event) -> None:
    try:
        with database.health_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        outcome["ok"] = True
    except Exception as exc:  # noqa: BLE001 - tout échec = base indisponible
        # Seul le type est journalisé : le texte peut contenir l'adresse.
        outcome["error_type"] = type(exc).__name__
    finally:
        _slots.release()
        done.set()


def ping() -> None:
    """Fait une vraie requête sur PostgreSQL, en temps borné. Lève
    DatabaseUnavailableError si elle échoue, ou si l'échéance commune
    (attente d'une place + contrôle) tombe avant la réponse."""
    deadline = time.monotonic() + HEALTH_TIMEOUT_SECONDS

    if not _slots.acquire(timeout=HEALTH_TIMEOUT_SECONDS):
        logger.warning("database_check_timeout", stage="waiting_for_slot")
        raise DatabaseUnavailableError("Base de données injoignable")

    remaining = deadline - time.monotonic()
    if remaining <= 0:
        # L'échéance est tombée pendant l'attente : aucun contrôle n'a démarré,
        # c'est donc à nous de rendre la place.
        _slots.release()
        logger.warning("database_check_timeout", stage="waiting_for_slot")
        raise DatabaseUnavailableError("Base de données injoignable")

    outcome: dict = {}
    done = threading.Event()
    # Le thread rend la place dès qu'il a fini, même si on ne l'attend plus.
    # Thread démon : un contrôle bloqué n'empêche pas l'arrêt du serveur.
    try:
        threading.Thread(target=_probe, args=(outcome, done), daemon=True, name="health-check").start()
    except RuntimeError as exc:  # « can't start new thread » : le contrôle n'a pas démarré
        _slots.release()
        logger.warning("database_check_thread_failed", error_type=type(exc).__name__)
        raise DatabaseUnavailableError("Base de données injoignable") from None

    if not done.wait(remaining):
        logger.warning("database_check_timeout", stage="check")
        raise DatabaseUnavailableError("Base de données injoignable")
    if not outcome.get("ok"):
        logger.warning("database_unreachable", error_type=outcome.get("error_type"))
        raise DatabaseUnavailableError("Base de données injoignable")
