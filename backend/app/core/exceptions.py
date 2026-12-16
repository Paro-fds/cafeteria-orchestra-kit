class AppError(Exception):
    """Base de chaque exception de domaine que ce service lève."""


class ConfigurationError(AppError):
    """La configuration d'environnement est absente ou invalide."""


# --- Niveau persistance : levées par la DAL, génériques pour toute entity ---


class NotFoundError(AppError):
    pass


class DuplicateKeyError(AppError):
    pass


class DatabaseUnavailableError(AppError):
    """La base de données ne répond pas. Le message ne contient jamais
    d'adresse ni de mot de passe."""


# --- Niveau métier : levées par la BLL, spécifiques et porteuses de sens ---
#
# Ajoutez des exceptions ici à mesure que de vraies règles métier en ont
# besoin. Gardez des noms sémantiques, jamais préfixés par une couche.
