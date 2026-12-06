import pytest
from simulateur.models.route import Route


def test_route_accepte_la_configuration_max_speed():
    route = Route({"route_name": "R1", "length": 100, "max_speed": 36})

    assert route.nom == "R1"
    assert route.limit_speed_ms == 10


def test_route_vide_ne_declenche_pas_de_congestion(route):
    assert route.densite == 0
    assert route.vitesse_moyenne == 0
    assert not route.est_congestionnee


def test_route_met_a_jour_la_position_et_borne_la_vitesse(route, vehicle):
    route.add_vehicle(vehicle)

    route.mettre_a_jour(1)

    assert vehicle.vitesse == 5
    assert vehicle.position == 15


@pytest.mark.parametrize(
    "length,limit_speed,expected_error",
    [
        (100, 36, None),
        (1, 1, None),
        (0, 0, None),
        (-1, 36, ValueError),
        (100, -1, ValueError),
    ],
)
def test_creation_route_selon_les_valeurs(length, limit_speed, expected_error):
    if expected_error is not None:
        with pytest.raises(expected_error):
            Route("R1", length=length, limit_speed=limit_speed)
        return

    route = Route("R1", length=length, limit_speed=limit_speed)

    assert route.longueur == length
    assert route.limit_speed == limit_speed


@pytest.mark.parametrize(
    "factory",
    [
        lambda: Route("R1", length=-1),
        lambda: Route("R1", limit_speed=-1),
        lambda: Route({"route_name": "R1", "length": -1}),
        lambda: Route({"route_name": "R1", "max_speed": -1}),
    ],
)
def test_route_refuse_les_valeurs_negatives(factory):
    with pytest.raises(ValueError):
        factory()


def test_route_refuse_un_pas_de_temps_invalide():
    route = Route("R1", length=100, limit_speed=50)

    with pytest.raises(ValueError):
        route.mettre_a_jour(0)
