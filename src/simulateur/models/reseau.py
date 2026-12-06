"""Réseau de routes et d'intersections de la simulation."""
from simulateur.models.intersection import Intersection
from simulateur.models.route import Route
from simulateur.models.vehicle import Vehicle


class ReseauRoutier:
    """
    Agrégat représentant le réseau routier simulé.

    :ivar routes: liste des objets :class:`Route`
    :ivar routes_par_nom: index ``nom -> Route``
    :ivar vehicles: liste de tous les véhicules (actifs et arrivés)
    :ivar intersections: liste des objets :class:`Intersection`
    :ivar temps_ecoule: temps simulé cumulé (s)
    :ivar historique: liste des snapshots produits par :meth:`etat`
    :ivar vehicules_arrives: véhicules ayant terminé leur trajet
    """
    def __init__(self, config: dict):
        """Initialise le réseau routier à partir d'une configuration

            :param config: dictionnaire issu de ``config_reseau.json``
            :raises ValueError: si un véhicule référence une route inconnue
            :raises KeyError: si une route n'a pas de ``route_name``
        """
        self.routes = [
            Route.depuis_configuration(route_config)
            for route_config in config.get("routes", [])
        ]
        self.routes_par_nom = {route.route_name: route for route in self.routes}

        self.vehicles = [
            Vehicle.depuis_configuration(vehicle_config)
            for vehicle_config in config.get("vehicles", [])
        ]
        for vehicle in self.vehicles:
            route_name = vehicle.actual_route
            if route_name not in self.routes_par_nom:
                raise ValueError(
                    f"Route inconnue pour le véhicule {vehicle.vehicle_id}: "
                    f"{route_name}"
                )
            route = self.routes_par_nom[route_name]
            # add_vehicle appelle déjà changer_de_route
            route.add_vehicle(vehicle)

        self.intersections = [
            Intersection.depuis_configuration(intersection_config)
            for intersection_config in config.get("intersections", [])
        ]

        self.temps_ecoule = 0
        self.historique = []
        # Véhicules ayant terminé leur trajet (conservés pour traçabilité)
        self.vehicules_arrives = []

    def mettre_a_jour(self, delta_t: float) -> None:
        """
        Avance la simulation de ``delta_t`` secondes.

        :param delta_t: pas de temps strictement positif (s)
        :raises ValueError: si ``delta_t`` est négatif ou nul
        """
        if delta_t <= 0:
            raise ValueError("delta_t doit être strictement positif")
        for route in self.routes:
            route.mettre_a_jour(delta_t)

            # Séparer les véhicules encore sur la route de ceux arrivés
            encore_presents = []
            for vehicle in route.present_vehicles:
                if vehicle.position < route.length:
                    encore_presents.append(vehicle)
                else:
                    vehicle.arrive = True
                    self.vehicules_arrives.append(vehicle)
                    # Détacher le véhicule de la route
                    vehicle.changer_de_route(None)
            route.present_vehicles = encore_presents

        self.temps_ecoule += delta_t
        self.historique.append(self.etat())

    def etat(self) -> dict:
        """Retourne un état sérialisable du réseau

        :return: snapshot sérialisable JSON du réseau
        """
        return {
            "temps": self.temps_ecoule,
            "routes": [
                {
                    "nom": route.route_name,
                    "longueur": route.length,
                    "limite_vitesse": route.limit_speed,
                    "vehicules": [
                        {
                            "identifiant": vehicle.vehicle_id,
                            "type": vehicle.vehicle_type,
                            "longueur": vehicle.longueur,
                            "position": vehicle.position,
                            "vitesse": vehicle.vitesse,
                            "temps_trajet": vehicle.temps_trajet,
                        }
                        for vehicle in route.present_vehicles
                    ],
                }
                for route in self.routes
            ],
            "vehicules_arrives": [
                {
                    "identifiant": vehicle.vehicle_id,
                    "temps_trajet": vehicle.temps_trajet,
                }
                for vehicle in self.vehicules_arrives
            ],
        }

    def etat_reseau(self):
        """Alias français explicite de :meth:`etat`."""
        return self.etat()

    def charge_intersections(self):
        """
        Calcule la charge agrégée de chaque intersection, c'est-à-dire
        le nombre total de véhicules présents sur les routes qui y sont
        reliées. Ce n'est pas un comptage des véhicules *à* l'intersection
        (le modèle ne simule pas de position ponctuelle d'intersection)

        :return: ``{intersection_id: nombre de véhicules sur les routes connectées}``
        """
        return {
            intersection.intersection_id: sum(
                len(self.routes_par_nom[route_name].present_vehicles)
                for route_name in intersection.connected_routes
                if route_name in self.routes_par_nom
            )
            for intersection in self.intersections
        }

    def afficher_etat(self):
        """Affiche l'état actuel du réseau de trafic."""
        for route in self.routes:
            print(
                f"\n{route.nom} (longueur: {route.longueur}m, "
                f"limite: {route.limite_vitesse} km/h)"
            )
            print(f"  Véhicules: {len(route.present_vehicles)}")
            print(f"  Densité: {route.densite:.4f}")
            print(
                f"  Congestion: "
                f"{'OUI' if route.est_congestionnee else 'NON'}"
            )
            for vehicle in route.present_vehicles:
                print(
                    f"    - {vehicle.identifiant}: pos={vehicle.position}m, "
                    f"vitesse={vehicle.vitesse:.2f} m/s"
                )
