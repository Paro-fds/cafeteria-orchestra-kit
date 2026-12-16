from pydantic import SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.exceptions import ConfigurationError

DATABASE_URL_PREFIX = "postgresql+psycopg://"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Obligatoire, sans valeur par défaut. SecretStr : l'URL contient le mot de
    # passe et n'apparaît donc ni dans repr() ni dans les journaux.
    database_url: SecretStr
    environment: str = "development"
    log_level: str = "INFO"

    @field_validator("database_url")
    @classmethod
    def _check_database_url(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().startswith(DATABASE_URL_PREFIX):
            raise ValueError(f"doit commencer par {DATABASE_URL_PREFIX}")
        return value


def load_settings() -> Settings:
    """Charge la configuration. En cas d'erreur, le message nomme les
    variables en cause mais ne reprend JAMAIS les valeurs reçues (une
    ValidationError brute de pydantic les afficherait, mot de passe compris)."""
    try:
        return Settings()
    except ValidationError as exc:
        names = sorted({str(error["loc"][0]).upper() for error in exc.errors() if error["loc"]})
        raise ConfigurationError(
            f"Configuration invalide : variable(s) d'environnement absente(s) ou incorrecte(s) : "
            f"{', '.join(names)}. DATABASE_URL doit avoir la forme {DATABASE_URL_PREFIX}"
            f"utilisateur:motdepasse@hote:port/base (voir backend/README.md)."
        ) from None


settings = load_settings()
