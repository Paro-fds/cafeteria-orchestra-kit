from fastapi import FastAPI

from app.api import health
from app.api import v1
from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import HTTPRequestContextMiddleware

configure_logging(settings.log_level, settings.environment)

app = FastAPI(title="Cafétéria Fédérée — API")
app.add_middleware(HTTPRequestContextMiddleware)
register_exception_handlers(app)

app.include_router(health.router)
app.include_router(v1.router, prefix="/api/v1")

# Si un frontend de navigateur servi depuis une autre origine doit appeler ce
# service, ajoutez CORSMiddleware ici, avec les origines autorisées en champ
# Settings — et non codées en dur.
