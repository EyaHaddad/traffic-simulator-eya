import pytest
from simulateur.models.vehicle import Vehicle


def test_vehicle_avance_et_cumule_le_temps(vehicle):
    vehicle.mettre_a_jour(delta_t=2)

    assert vehicle.position == 20
    assert vehicle.temps_trajet == 2
    assert not vehicle.arrive


def test_vehicle_atteint_la_fin_de_la_route():
    vehicle = Vehicle(1, position=95, vitesse=10)

    vehicle.mettre_a_jour(delta_t=1, distance_max=100)

    assert vehicle.position == 100
    assert vehicle.arrive


@pytest.mark.parametrize(
    "factory",
    [
        lambda: Vehicle(1, position=-1),
        lambda: Vehicle(1, vitesse=-1),
        lambda: Vehicle({"vehicle_id": 1, "position": -1}),
        lambda: Vehicle({"vehicle_id": 1, "speed": -1}),
    ],
)
def test_vehicle_refuse_les_valeurs_negatives(factory):
    with pytest.raises(ValueError):
        factory()


def test_vehicle_refuse_un_pas_de_temps_invalide():
    vehicle = Vehicle(1)

    with pytest.raises(ValueError):
        vehicle.mettre_a_jour(0)


def test_vehicle_refuse_une_distance_negative():
    vehicle = Vehicle(1)

    with pytest.raises(ValueError):
        vehicle.avancer(-1)
