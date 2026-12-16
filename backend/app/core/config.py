from pydantic import SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.database_url import DATABASE_URL_PREFIX, check_database_url
from app.core.exceptions import ConfigurationError

LOG_LEVELS = ("TRACE", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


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
        check_database_url(value.get_secret_value())
        return value

    @field_validator("log_level")
    @classmethod
    def _check_log_level(cls, value: str) -> str:
        level = value.strip().upper()
        if level not in LOG_LEVELS:
            raise ValueError(f"valeurs admises : {', '.join(LOG_LEVELS)}")
        return level


def load_settings() -> Settings:
    """Charge la configuration. En cas d'erreur, le message nomme les
    variables en cause mais ne reprend JAMAIS les valeurs reçues (une
    ValidationError brute de pydantic les afficherait, mot de passe compris)."""
    try:
        return Settings()
    except ValidationError as exc:
        names = sorted({str(error["loc"][0]).upper() for error in exc.errors() if error["loc"]})
        message = (
            "Configuration invalide : variable(s) d'environnement absente(s) ou incorrecte(s) : "
            f"{', '.join(names)}."
        )
        if "DATABASE_URL" in names:
            message += (
                f" DATABASE_URL doit avoir la forme {DATABASE_URL_PREFIX}"
                "utilisateur:motdepasse@hote:port/base (« @ » du mot de passe encodé en %40)."
            )
        if "LOG_LEVEL" in names:
            message += f" LOG_LEVEL : valeurs admises {', '.join(LOG_LEVELS)}."
        raise ConfigurationError(message + " Voir backend/README.md.") from None


settings = load_settings()
