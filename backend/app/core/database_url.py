from urllib.parse import urlsplit

DATABASE_URL_PREFIX = "postgresql+psycopg://"


def check_database_url(url: str) -> None:
    """Vérifie qu'une URL de connexion est complète et analysable.

    Lève ValueError avec un message GÉNÉRIQUE : jamais un morceau de l'URL
    (elle contient le mot de passe), et jamais le message d'une bibliothèque
    d'analyse, qui cite parfois la valeur fautive."""
    if not url.startswith(DATABASE_URL_PREFIX):
        raise ValueError(f"doit commencer par {DATABASE_URL_PREFIX}")
    try:
        parts = urlsplit(url)
        host = parts.hostname
        parts.port  # noqa: B018 - lève ValueError si le port n'est pas numérique
    except ValueError:
        raise ValueError("URL inanalysable") from None
    # Exactement un « @ » : un « @ » dans le mot de passe doit être encodé (%40).
    if parts.netloc.count("@") != 1:
        raise ValueError("forme attendue utilisateur:motdepasse@hote:port/base (« @ » du mot de passe encodé en %40)")
    if not host:
        raise ValueError("hôte absent")
    if not parts.path.strip("/") or "/" in parts.path.strip("/"):
        raise ValueError("nom de base absent ou incorrect")
