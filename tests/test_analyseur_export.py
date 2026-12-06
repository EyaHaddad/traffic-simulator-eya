import json

from simulateur.core.analyseur import Analyseur
from simulateur.core.simulateur import Simulateur
from simulateur.out.export import exporter


def test_analyseur_produit_des_statistiques_exportables(tmp_path):
    simulateur = Simulateur("data/config_reseau.json")
    simulateur._initialiser_reseau()
    statistiques = Analyseur(simulateur.reseau).calculer_statistiques()

    assert statistiques["vitesse_moyenne"] >= 0
    assert len(statistiques["indicateurs_routes"]) == 8
    assert len(statistiques["charge_intersections"]) == 8

    chemin = tmp_path / "resultats.json"
    exporter({"statistiques": [statistiques]}, chemin, format="json")
    with chemin.open(encoding="utf-8") as fichier:
        assert json.load(fichier)["statistiques"]


def test_exporter_refuse_un_format_inconnu(tmp_path):
    try:
        exporter({}, tmp_path / "resultats.txt", format="xml")
    except ValueError as exc:
        assert "json" in str(exc)
    else:
        raise AssertionError("Un format inconnu doit lever ValueError")
