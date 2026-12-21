from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.core.exceptions import DatabaseUnavailableError


def register_exception_handlers(app: FastAPI) -> None:
    """Enregistre un @app.exception_handler(...) par exception de niveau
    métier de core/exceptions.py qui doit correspondre à un statut HTTP
    précis. C'est le SEUL endroit qui traduit une exception de domaine en
    réponse HTTP — les routeurs de api/ ne font jamais de try/except pour
    cela."""

    @app.exception_handler(DatabaseUnavailableError)
    async def handle_database_unavailable(request, exc: DatabaseUnavailableError):
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "detail": "Base de données injoignable"},
        )
