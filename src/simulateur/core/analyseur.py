"""
Analyseur : calcul des vitesses moyennes, des zones de congestion
et des temps de parcours pour un réseau routier simulé.

Unités :
- vitesses en m/s (sauf mention contraire)
- temps en secondes
- distances en mètres
"""

from simulateur.exceptions import StatisticsError


class Analyseur:
    """Calcule les indicateurs de trafic à partir d'un réseau routier."""

    def __init__(self, reseau):
        """
        :param reseau: instance de :class:`ReseauRoutier` à analyser
        """
        self.reseau = reseau

    def _vehicules_actifs(self):
        """Itère sur tous les véhicules encore présents sur une route."""
        for route in self.reseau.routes:
            yield from route.present_vehicles

    def _vehicules_termines(self):
        """Itère sur les véhicules ayant terminé leur trajet."""
        return getattr(self.reseau, "vehicules_arrives", [])

    def calculer_vitesse_moyenne(self):
        """
        Vitesse moyenne de tous les véhicules actifs du réseau.

        :return: vitesse moyenne en m/s (0 si aucun véhicule actif)
        """
        total_speed = 0.0
        total_vehicles = 0
        for vehicule in self._vehicules_actifs():
            total_speed += vehicule.vitesse
            total_vehicles += 1
        return total_speed / total_vehicles if total_vehicles > 0 else 0.0

    def identifier_zones_congestionnees(self):
        """
        Routes actuellement congestionnées.

        :return: liste d'objets :class:`Route`
        """
        return [
            route for route in self.reseau.routes if route.est_congestionnee
        ]

    def calculer_temps_moyen_trajet(self, inclure_termines=True):
        """
        Temps moyen de trajet des véhicules.

        Par défaut, inclut les véhicules arrivés (temps de trajet complet)
        et les véhicules encore en circulation (temps partiel). Pour ne
        considérer que les trajets terminés, passer ``inclure_termines=False``
        — attention : dans ce cas les véhicules actifs sont exclus.

        :param inclure_termines: si True, inclut les véhicules arrivés
        :return: temps moyen en secondes (0 si aucun véhicule)
        """
        total_time = 0.0
        total_vehicles = 0

        if inclure_termines:
            for vehicule in self._vehicules_termines():
                total_time += vehicule.temps_trajet
                total_vehicles += 1

        for vehicule in self._vehicules_actifs():
            total_time += vehicule.temps_trajet
            total_vehicles += 1

        return total_time / total_vehicles if total_vehicles > 0 else 0.0

    def calculer_statistiques(self):
        """
        Indicateurs principaux sous forme exportable (JSON-sérialisable).

        :return: dict contenant vitesse moyenne, zones congestionnées,
                 temps moyen de trajet, indicateurs par route et charge
                 des intersections.
        """
        try:
            if self.reseau is None or not hasattr(self.reseau, "routes"):
                raise StatisticsError(
                    "Un réseau avec des routes est nécessaire pour calculer "
                    "les statistiques"
                )
            indicateurs_routes = {
                route.route_name: route.indicateurs_congestion()
                for route in self.reseau.routes
            }
            return {
                "vitesse_moyenne": self.calculer_vitesse_moyenne(),
                "zones_congestionnees": [
                    route_name
                    for route_name, indicateurs in indicateurs_routes.items()
                    if indicateurs["congestionnee"]
                ],
                "temps_moyen_trajet": self.calculer_temps_moyen_trajet(),
                "indicateurs_routes": indicateurs_routes,
                "charge_intersections": self.reseau.charge_intersections(),
            }
        except StatisticsError:
            raise
        except ZeroDivisionError as error:
            raise StatisticsError(
                "Division impossible lors du calcul des statistiques"
            ) from error
