"""Exceptions métier du simulateur de trafic."""


class SimulateurError(Exception):
    """Erreur générique du simulateur."""


class ConfigurationFileNotFoundError(SimulateurError, FileNotFoundError):
    """Fichier de configuration absent."""


class ConfigurationError(SimulateurError, ValueError):
    """Configuration invalide."""


class InvalidVehicleError(ConfigurationError):
    """Données invalides pour un véhicule."""


class RouteError(ConfigurationError):
    """Erreur liée à l'ajout d'un véhicule sur une route."""


class RouteFullError(RouteError):
    """La capacité maximale d'une route est atteinte."""


class VehicleAlreadyPresentError(RouteError):
    """Le véhicule est déjà présent sur la route."""


class InvalidSimulationParameterError(ConfigurationError):
    """Paramètre invalide pour le lancement d'une simulation."""


class StatisticsError(SimulateurError, ZeroDivisionError):
    """Statistiques impossibles à calculer avec les données disponibles."""
