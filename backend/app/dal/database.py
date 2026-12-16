from sqlalchemy import Engine, create_engine, pool
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

# Délai maximal d'une tentative de connexion, en secondes.
CONNECT_TIMEOUT_SECONDS = 3


def build_engine(url: str, **kwargs) -> Engine:
    """Construit un moteur PostgreSQL. La construction ne se connecte pas.

    pool_pre_ping : une connexion du pool devenue morte (PostgreSQL redémarré)
    est testée à l'emprunt puis remplacée, au lieu de produire une erreur."""
    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
        **kwargs,
    )


engine = build_engine(settings.database_url.get_secret_value())

# Moteur réservé à /health : chaque contrôle ouvre une connexion neuve, qui se
# ferme aussitôt. Il ne prend donc rien au pool de l'application.
health_engine = build_engine(settings.database_url.get_secret_value(), poolclass=pool.NullPool)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
