"""Point d'entrée du simulateur de trafic (cf. TP Python)."""

import os

from simulateur.core.simulateur import Simulateur
from simulateur.out.affichage import afficher_console, afficher_graphique
from simulateur.out.export import exporter


def main():
    """Lance une simulation d'une heure avec un pas d'une minute."""
    # S'assurer que les dossiers de sortie existent
    os.makedirs("out", exist_ok=True)

    simu = Simulateur(fichier_config="data/config_reseau.json")
    resultats = simu.lancer_simulation(
        n_tours=60,
        delta_t=60,
        afficher=True,
    )

    # Rapport console
    afficher_console(resultats)

    # Exports (JSON + CSV) dans out/
    exporter(resultats, "out/resultats_simulation.json", format="json")
    exporter(resultats, "out/resultats_simulation.csv", format="csv")

    # Graphiques
    afficher_graphique(resultats)

    return resultats


if __name__ == "__main__":
    main()
