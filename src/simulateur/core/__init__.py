"""
Package des services applicatifs du simulateur.

Il contient :

- :class:`simulateur.Simulateur` — orchestre une simulation complète ;
- :class:`analyseur.Analyseur` — calcule les statistiques du réseau.

Ce package dépend de :mod:`models` et ne contient aucune logique
d'affichage ni d'export (voir :mod:`out`).
"""

from simulateur.core.analyseur import Analyseur
from simulateur.core.simulateur import Simulateur

__all__ = ["Simulateur", "Analyseur"]
