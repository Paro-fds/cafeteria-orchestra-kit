import structlog
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import DatabaseUnavailableError
from app.dal import database

logger = structlog.get_logger(__name__)


def ping() -> None:
    """Fait une vraie requête sur PostgreSQL. Lève DatabaseUnavailableError si
    elle échoue. Seul le type de l'erreur est journalisé : son texte peut
    contenir l'adresse de la base."""
    try:
        with database.engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        logger.warning("database_unreachable", error_type=type(exc).__name__)
        raise DatabaseUnavailableError("Base de données injoignable") from None
