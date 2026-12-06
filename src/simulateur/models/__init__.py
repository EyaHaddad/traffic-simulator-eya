"""
Package des modèles métier du simulateur de trafic.

Ce package regroupe les entités physiques du réseau routier :

- :class:`vehicle.Vehicle` — un véhicule en circulation ;
- :class:`route.Route` — une route avec ses véhicules et indicateurs ;
- :class:`intersection.Intersection` — un nœud reliant plusieurs routes ;
- :class:`reseau.ReseauRoutier` — l'agrégat routes + véhicules + intersections.

Les unités utilisées dans tout le package sont :

- distances et positions : mètres (m) ;
- vitesses de véhicules : mètres par seconde (m/s) ;
- limites de vitesse des routes : kilomètres par heure (km/h) ;
- temps : secondes (s).
"""

from simulateur.models.intersection import Intersection
from simulateur.models.reseau import ReseauRoutier
from simulateur.models.route import Route
from simulateur.models.vehicle import Vehicle, Vehicule

__all__ = [
    "Vehicle",
    "Vehicule",
    "Route",
    "Intersection",
    "ReseauRoutier",
]
