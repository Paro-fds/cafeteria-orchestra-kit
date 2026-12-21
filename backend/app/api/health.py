from fastapi import APIRouter

from app.bll import bll_health

# Racine du service, hors /api/v1 : sondée par l'infrastructure, pas par les
# clients de l'API (SOLUTION_DESIGN §4).
router = APIRouter(tags=["health"])


@router.get(
    "/health",
    summary="État du service",
    responses={503: {"description": "PostgreSQL est injoignable"}},
)
def health() -> dict[str, str]:
    # Route synchrone : FastAPI l'exécute dans un thread, la requête SQL
    # bloquante ne gèle donc pas la boucle d'événements.
    bll_health.check_health()
    return {"status": "ok"}
