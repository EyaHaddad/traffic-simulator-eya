"""Export des résultats de simulation en CSV ou JSON."""

import csv
import json


def exporter_json(resultats, chemin):
    """
    Exporte les résultats complets dans un fichier JSON.

    :param resultats: dict retourné par ``Simulateur.lancer_simulation``
    :param chemin: chemin du fichier de sortie
    """
    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(resultats, fichier, indent=2, ensure_ascii=False)


def exporter_csv(statistiques, chemin):
    """
    Exporte l'historique des statistiques dans un fichier CSV.

    Les colonnes ``temps`` et ``temps_ecoule`` sont toutes deux écrites
    pour rester compatible avec les différentes nomenclatures utilisées
    dans le projet.

    :param statistiques: liste de dicts (un par tour)
    :param chemin: chemin du fichier CSV
    """
    champs = [
        "tour",
        "temps",
        "temps_ecoule",
        "vitesse_moyenne",
        "temps_moyen_trajet",
        "nombre_vehicules",
        "nombre_vehicules_actifs",
        "nombre_vehicules_arrives",
        "zones_congestionnees",
    ]
    with open(chemin, "w", newline="", encoding="utf-8") as fichier:
        writer = csv.DictWriter(fichier, fieldnames=champs)
        writer.writeheader()
        for ligne in statistiques:
            row = {}
            for champ in champs:
                valeur = ligne.get(champ, "")
                if champ == "zones_congestionnees" and isinstance(
                    valeur, (list, tuple)
                ):
                    valeur = ";".join(valeur)
                row[champ] = valeur
            writer.writerow(row)


def exporter(resultats, chemin, format="json"):
    """
    Exporte les résultats au format ``json`` ou ``csv``.

    :param resultats: dict retourné par ``Simulateur.lancer_simulation``
    :param chemin: chemin du fichier de sortie
    :param format: "json" ou "csv"
    :raises ValueError: si le format n'est pas reconnu
    """
    fmt = format.lower()
    if fmt == "json":
        exporter_json(resultats, chemin)
    elif fmt == "csv":
        exporter_csv(resultats.get("statistiques", []), chemin)
    else:
        raise ValueError("Le format doit être 'json' ou 'csv'")
