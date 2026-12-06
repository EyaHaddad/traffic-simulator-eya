"""Affichage console et graphique des résultats de simulation."""

import matplotlib.pyplot as plt


def afficher_console(resultats):
    """
    Affiche l'état final et les statistiques de la simulation.

    :param resultats: dict retourné par ``Simulateur.lancer_simulation``
    """
    print("Simulation terminée.")
    for ligne in resultats.get("statistiques", []):
        zones = ", ".join(ligne.get("zones_congestionnees", [])) or "aucune"
        print(
            f"Tour {ligne.get('tour', '?')} - vitesse moyenne: "
            f"{ligne.get('vitesse_moyenne', 0):.2f} m/s, "
            f"temps moyen: {ligne.get('temps_moyen_trajet', 0):.2f} s, "
            f"zones congestionnées: {zones}"
        )


def afficher_graphique(resultats):
    """
    Trace l'évolution des vitesses et des indicateurs de congestion.

    :param resultats: dict retourné par ``Simulateur.lancer_simulation``
    :return: la figure matplotlib créée
    """
    statistiques = resultats.get("statistiques", [])
    if not statistiques:
        print("Aucune statistique à afficher.")
        return None

    tours = [ligne["tour"] for ligne in statistiques]
    figure, axes = plt.subplots(3, 1, sharex=True, figsize=(11, 10))

    # 1) Vitesse moyenne du réseau
    axes[0].plot(
        tours,
        [ligne["vitesse_moyenne"] for ligne in statistiques],
        color="tab:blue",
        label="Vitesse moyenne réseau (m/s)",
    )
    axes[0].set_ylabel("Vitesse (m/s)")
    axes[0].set_title("Effet de la congestion sur le trafic")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    # Routes présentes dans les indicateurs
    routes = sorted({
        route
        for ligne in statistiques
        for route in ligne.get("indicateurs_routes", {})
    })

    # 2) Ratio de congestion par route
    for route in routes:
        ratios = [
            ligne.get("indicateurs_routes", {})
                 .get(route, {})
                 .get("ratio_congestion", 0)
            for ligne in statistiques
        ]
        axes[1].plot(tours, ratios, label=route)
    axes[1].axhline(
        0.5, color="red", linestyle="--",
        label="Seuil de congestion (0,5)",
    )
    axes[1].set_ylabel("Ratio vitesse / limite")
    axes[1].set_ylim(0, 1.05)
    axes[1].legend(ncol=4, fontsize="small")
    axes[1].grid(alpha=0.3)

    # 3) Taux d'occupation par route + comptage global des zones congestionnées
    for route in routes:
        occupations = [
            ligne.get("indicateurs_routes", {})
                 .get(route, {})
                 .get("taux_occupation", 0)
            for ligne in statistiques
        ]
        axes[2].plot(tours, occupations, label=f"{route} occupation")
    axes[2].set_xlabel("Tour")
    axes[2].set_ylabel("Occupation")
    axes[2].grid(alpha=0.3)

    ax2 = axes[2].twinx()
    ax2.plot(
        tours,
        [
            len(ligne.get("zones_congestionnees", []))
            for ligne in statistiques
        ],
        color="black", linestyle=":", linewidth=2,
        label="Routes congestionnées",
    )
    ax2.set_ylabel("Nombre de routes congestionnées")

    # Légendes combinées pour le dernier subplot
    lignes1, labels1 = axes[2].get_legend_handles_labels()
    lignes2, labels2 = ax2.get_legend_handles_labels()
    axes[2].legend(
        lignes1 + lignes2, labels1 + labels2,
        fontsize="small", loc="upper left",
    )

    figure.tight_layout()
    plt.show()
    return figure
