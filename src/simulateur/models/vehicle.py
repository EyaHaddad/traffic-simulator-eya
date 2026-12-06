"""Modèle d'un véhicule circulant dans le réseau routier."""

from simulateur.exceptions import InvalidVehicleError


class Vehicle:
    """Véhicule circulant sur une route du réseau routier."""

    def __init__(
        self,
        vehicle_id,
        position=0,
        vitesse=0,
        actual_route=None,
        vehicle_type=None,
        **config,
    ):
        """
        Initialize a Vehicle object.

        :param vehicle_id: Unique identifier for the vehicle
        :param position: Current position of the vehicle (in meters)
        :param vitesse: Current speed of the vehicle (in m/s)
        :param actual_route: Current route of the vehicle
        :param vehicle_type: Type of the vehicle
        :param config: Additional configuration options

        :raises ValueError: si ``position`` ou ``vitesse`` est négatif
        """
        # Si vehicle_id est déjà un dictionnaire, extraire les informations
        if isinstance(vehicle_id, dict):
            vehicle_config = vehicle_id
            vehicle_id = vehicle_config["vehicle_id"]
            position = vehicle_config.get("position", 0)
            vitesse = vehicle_config.get(
                "vitesse", vehicle_config.get("speed", 0)
            )
            actual_route = vehicle_config.get("route_name")
            vehicle_type = vehicle_config.get("vehicle_type")
            config = vehicle_config
        if position < 0:
            raise InvalidVehicleError(f"position négative: {position}")
        if vitesse < 0:
            raise InvalidVehicleError(f"vitesse négative: {vitesse}")

        self.vehicle_id = vehicle_id
        self.vehicle_type = vehicle_type or config.get("type", "unknown")
        self.position = position
        # La vitesse est stockée en m/s (unité de déplacement)
        self.vitesse = config.get("speed", vitesse)
        self.vitesse_initiale = self.vitesse
        self.longueur = config.get("length", 5)
        self.actual_route = actual_route
        self.temps_trajet = 0
        self.arrive = False

    @property
    def identifiant(self):
        """Identifiant français de compatibilité avec le sujet."""
        return self.vehicle_id

    @property
    def route_actuelle(self):
        """Route actuelle du véhicule (Route ou None)."""
        return self.actual_route

    @route_actuelle.setter
    def route_actuelle(self, route):
        """Modifie la route actuelle du véhicule.

        :param route: Nouvelle route (Route ou None).
        """
        self.actual_route = route

    @classmethod
    def depuis_configuration(cls, config):
        """Construit un véhicule à partir d'une entrée du fichier JSON."""
        return cls(
            vehicle_id=config["vehicle_id"],
            position=config.get("position", 0),
            vitesse=config.get("vitesse", config.get("speed", 0)),
            actual_route=config.get("route_name"),
            vehicle_type=config.get("vehicle_type"),
        )

    def avancer(self, distance):
        """
        Move the vehicle forward by a specified distance.

        :param distance: Distance to move the vehicle forward (float, meters).
        :raises ValueError: si la distance est négative.
        """
        try:
            if self.position < 0:
                raise InvalidVehicleError(
                    f"position négative: {self.position}"
                )
            if self.vitesse < 0:
                raise InvalidVehicleError(f"vitesse négative: {self.vitesse}")
            if distance < 0:
                raise InvalidVehicleError(f"distance négative: {distance}")
            self.position += distance
        except (TypeError, ValueError) as error:
            if isinstance(error, InvalidVehicleError):
                raise
            raise InvalidVehicleError(
                "La position, la vitesse et la distance doivent être "
                "numériques et positives"
            ) from error

    def mettre_a_jour(self, delta_t, distance_max=None):
        """Fait avancer le véhicule pendant ``delta_t`` secondes.

        :param delta_t: Durée du pas de temps (float, secondes).
        :param distance_max: Borne optionnelle de la route (float, mètres).
        :raises ValueError: si ``delta_t`` est négatif ou nul.
        """
        if delta_t <= 0:
            raise ValueError("delta_t doit être strictement positif")
        self.avancer(self.vitesse * delta_t)
        self.temps_trajet += delta_t
        if distance_max is not None:
            if self.position >= distance_max:
                self.position = distance_max
                self.arrive = True
            else:
                self.position = min(self.position, distance_max)

    def changer_de_route(self, new_route):
        """
        Change the vehicle's route.

        :param new_route: New route for the vehicle
        """
        self.actual_route = new_route
        self.arrive = False

    def __str__(self):
        """Retourne une représentation lisible du véhicule.

        :return: Représentation textuelle (str).
        """
        return (
            f"Vehicle(ID: {self.vehicle_id}, Position: {self.position}, "
            f"Vitesse: {self.vitesse}, Route: {self.actual_route})"
        )


Vehicule = Vehicle
