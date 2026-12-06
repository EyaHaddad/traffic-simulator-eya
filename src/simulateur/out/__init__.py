"""
Package des sorties du simulateur (rapports et exports).

- :func:`affichage.afficher_console` — rapport textuel ;
- :func:`affichage.afficher_graphique` — graphiques matplotlib ;
- :func:`export.exporter` — export JSON ou CSV ;

Les fichiers générés doivent être écrits dans le dossier ``out/``.
"""

from simulateur.out.affichage import afficher_console, afficher_graphique
from simulateur.out.export import exporter, exporter_csv, exporter_json

__all__ = [
    "afficher_console",
    "afficher_graphique",
    "exporter",
    "exporter_csv",
    "exporter_json",
]
