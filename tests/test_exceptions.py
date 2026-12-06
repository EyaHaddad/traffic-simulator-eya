import pytest
from simulateur.core.analyseur import Analyseur
from simulateur.core.simulateur import Simulateur
from simulateur.exceptions import (
    ConfigurationFileNotFoundError,
    RouteFullError,
    StatisticsError,
    VehicleAlreadyPresentError,
)
from simulateur.models.route import Route
from simulateur.models.vehicle import Vehicle


def test_avancer_refuse_une_vitesse_devenue_negative(vehicle):
    vehicle.vitesse = -1

    with pytest.raises(ValueError):
        vehicle.avancer(1)


def test_route_refuse_un_vehicule_deja_present(vehicle, route):
    route.ajouter_vehicule(vehicle)

    with pytest.raises(VehicleAlreadyPresentError):
        route.ajouter_vehicule(vehicle)


def test_route_refuse_un_vehicule_si_elle_est_pleine():
    route = Route("R1", length=100, capacity=1)
    route.ajouter_vehicule(Vehicle(1))

    with pytest.raises(RouteFullError):
        route.ajouter_vehicule(Vehicle(2))


def test_simulateur_signale_un_fichier_de_configuration_absent(tmp_path):
    with pytest.raises(ConfigurationFileNotFoundError):
        Simulateur(tmp_path / "configuration_absente.json")


def test_analyseur_signale_un_reseau_manquant():
    with pytest.raises(StatisticsError):
        Analyseur(None).calculer_statistiques()
