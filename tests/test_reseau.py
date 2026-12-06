import pytest
from simulateur.models.reseau import ReseauRoutier


def _config():
    return {
        "routes": [{"route_name": "R1", "length": 100, "max_speed": 36}],
        "vehicles": [
            {
                "vehicle_id": 1,
                "route_name": "R1",
                "position": 0,
                "speed": 5,
            }
        ],
        "intersections": [],
    }


def test_reseau_initialise_et_fait_evoluer_un_vehicule():
    reseau = ReseauRoutier(_config())

    reseau.mettre_a_jour(2)

    assert reseau.temps_ecoule == 2
    assert reseau.routes[0].present_vehicles[0].position == 10
    assert len(reseau.historique) == 1


def test_reseau_refuse_un_pas_de_temps_nul():
    reseau = ReseauRoutier(_config())

    with pytest.raises(ValueError):
        reseau.mettre_a_jour(0)


def test_reseau_refuse_un_vehicule_sur_route_inconnue():
    config = _config()
    config["vehicles"][0]["route_name"] = "inconnue"

    with pytest.raises(ValueError):
        ReseauRoutier(config)
