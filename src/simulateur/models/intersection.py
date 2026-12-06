"""Modèle d'une intersection entre plusieurs routes."""


class Intersection:
    """Nœud reliant une ou plusieurs routes du réseau."""

    # '**config' allows for future expansion without changing the constructor signature.
    def __init__(self, intersection_id, connected_routes=None, **config):
        """Initialise une intersection.

        :param intersection_id: Identifiant de l'intersection (int ou str).
        :param connected_routes: Noms des routes reliées (list[str]).
        """
        self.intersection_id = intersection_id
        # Correction : une liste vide explicite ne doit pas être remplacée
        # par la valeur de config. On ne se rabat sur config que si
        # connected_routes vaut None.
        if connected_routes is None:
            connected_routes = config.get("routes_connectees", [])
        self.connected_routes = list(connected_routes)

    @classmethod
    def depuis_configuration(cls, config):
        """Construit une intersection à partir d'une entrée du fichier JSON."""
        return cls(
            intersection_id=config["intersection_id"],
            connected_routes=config.get(
                "connected_routes", config.get("routes_connectees", [])
            ),
        )

    def relie(self, route_name):
        """Indique si cette intersection est reliée à une route."""
        return route_name in self.connected_routes

    def __str__(self):
        """Retourne une représentation lisible de l'intersection.

        :return: Représentation textuelle (str).
        """
        return (
            f"Intersection(ID: {self.intersection_id}, "
            f"Routes: {self.connected_routes})"
        )
