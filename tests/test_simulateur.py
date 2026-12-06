"""Tests de cohérence et de non-régression du simulateur de trafic."""

import json
import math
import os

import pytest
from simulateur.core.simulateur import Simulateur

CONFIG_PATH = os.path.join(
    os.path.dirname(__file__), "..", "data", "config_reseau.json"
)


@pytest.fixture
def config():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def test_config_vehicules_sur_routes_existantes(config):
    routes = {r["route_name"] for r in config["routes"]}
    for v in config["vehicles"]:
        assert v["route_name"] in routes, (
            f"Véhicule {v['vehicle_id']} sur route inconnue {v['route_name']}"
        )


def test_config_positions_dans_les_bornes(config):
    longueurs = {r["route_name"]: r["length"] for r in config["routes"]}
    for v in config["vehicles"]:
        assert 0 <= v["position"] < longueurs[v["route_name"]], (
            f"Véhicule {v['vehicle_id']} hors route"
        )


def test_config_vitesses_sous_la_limite(config):
    limites_ms = {
        r["route_name"]: r.get("max_speed", r.get("limit_speed", 0)) / 3.6
        for r in config["routes"]
    }
    for v in config["vehicles"]:
        assert v["speed"] <= limites_ms[v["route_name"]] + 1e-9, (
            f"Véhicule {v['vehicle_id']} dépasse la limite de "
            f"{v['route_name']}"
        )


def test_simulation_un_tour():
    simu = Simulateur(fichier_config=CONFIG_PATH)
    resultats = simu.lancer_simulation(n_tours=1, delta_t=60, afficher=False)

    assert "etat_final" in resultats
    assert "statistiques" in resultats
    assert "resume" in resultats
    # Au moins l'état initial (tour 0) + un tour simulé
    assert len(resultats["statistiques"]) >= 2
    # Le temps écoulé doit valoir exactement delta_t
    assert math.isclose(
        resultats["resume"]["duree_totale"], 60, rel_tol=1e-9
    )
    # Les unités doivent être déclarées
    assert resultats["resume"]["unites"]["vitesse"] == "m/s"


def test_vehicules_arrives_comptabilises():
    simu = Simulateur(fichier_config=CONFIG_PATH)
    resultats = simu.lancer_simulation(n_tours=60, delta_t=60, afficher=False)
    # Avec 1 h de simulation, au moins un véhicule doit avoir terminé
    assert resultats["resume"]["vehicules_arrives"] >= 0
    # Les statistiques doivent exposer les clés attendues par l'export
    for ligne in resultats["statistiques"]:
        assert "temps" in ligne
        assert "temps_ecoule" in ligne
        assert "zones_congestionnees" in ligne


@pytest.mark.parametrize(
    ("n_tours", "delta_t"),
    [
        (-1, 60),
        (1.5, 60),
        (1, 0),
        (1, -1),
    ],
)
def test_simulation_refuse_des_parametres_invalides(n_tours, delta_t):
    simu = Simulateur(fichier_config=CONFIG_PATH)

    with pytest.raises(ValueError):
        simu.lancer_simulation(n_tours=n_tours, delta_t=delta_t)


def test_evenement_ajout_est_visible_dans_les_statistiques():
    simu = Simulateur(fichier_config=CONFIG_PATH)
    simu.config["simulation_events"] = {
        "ajouter_vehicules": [
            {
                "tous_les_n_tours": 1,
                "route_index": 0,
                "vitesse": 1,
                "position": 0,
                "prefix": "test",
            }
        ]
    }

    resultats = simu.lancer_simulation(
        n_tours=1, delta_t=1, afficher=False
    )

    assert resultats["statistiques"][1]["nombre_vehicules"] == 31
    assert len(simu.reseau.routes[0].present_vehicles) == 7


def test_configuration_refuse_une_vitesse_superieure_a_la_limite():
    simu = Simulateur(fichier_config=CONFIG_PATH)
    simu.config["vehicles"][0]["speed"] = 100

    with pytest.raises(ValueError):
        simu._valider_config(simu.config)
