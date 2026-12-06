import pytest
from simulateur.models.route import Route
from simulateur.models.vehicle import Vehicle


@pytest.fixture
def route():
    return Route("R1", length=100, limit_speed=36)


@pytest.fixture
def vehicle():
    return Vehicle(1, position=10, vitesse=5)
