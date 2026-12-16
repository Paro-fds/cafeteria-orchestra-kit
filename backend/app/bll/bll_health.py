from app.dal import dal_health


def check_health() -> None:
    """Vérifie que le service peut travailler, c'est-à-dire que la base
    répond. Lève DatabaseUnavailableError sinon."""
    dal_health.ping()
