"""Modèle d'une route et des véhicules qui y circulent."""

from simulateur.exceptions import (
    ConfigurationError,
    RouteFullError,
    VehicleAlreadyPresentError,
)

# Facteur de conversion km/h -> m/s
KMH_VERS_MS = 1000 / 3600


class Route:
    """Route et véhicules présents, avec ses indicateurs de trafic."""

    def __init__(
        self,
        route_name,
        length=0,
        limit_speed=0,
        present_vehicles=None,
        capacity=None,
        **config,
    ):
        """
        Initialize a Route object.

        :param route_name: Unique identifier for the route
        :param length: Length of the route (meters)
        :param limit_speed: Speed limit on the route (km/h)
        :param present_vehicles: List of vehicles currently on the route

        :raises ValueError: si ``length < 0`` ou ``limit_speed < 0``
        """

        if isinstance(route_name, dict):
            route_config = route_name
            route_name = route_config["route_name"]
            length = route_config.get("length", 0)
            limit_speed = route_config.get(
                "limit_speed", route_config.get("max_speed", 0)
            )
            capacity = route_config.get(
                "capacity", route_config.get("max_vehicles")
            )
            config = route_config
        if length < 0:
            raise ConfigurationError(f"longueur négative: {length}")
        if limit_speed < 0:
            raise ConfigurationError(
                f"limite de vitesse négative: {limit_speed}"
            )
        if capacity is not None and (
            not isinstance(capacity, int) or capacity < 0
        ):
            raise ConfigurationError(
                f"capacité invalide pour la route: {capacity}"
            )

        self.route_name = route_name
        self.length = length
        # limit_speed est stockée en km/h (unité d'affichage)
        self.limit_speed = config.get(
            "limit_speed", config.get("max_speed", limit_speed)
        )
        self.present_vehicles = list(present_vehicles or [])
        self.capacity = capacity
        self.longueur_vehicule_moyenne = config.get("vehicle_length", 5)

    @classmethod
    def depuis_configuration(cls, config):
        """Construit une route à partir d'une entrée du fichier JSON."""
        return cls(
            route_name=config["route_name"],
            length=config["length"],
            limit_speed=config.get("limit_speed", config.get("max_speed", 0)),
            capacity=config.get("capacity", config.get("max_vehicles")),
        )

    @property
    def limit_speed_ms(self):
        """Limite de vitesse convertie en m/s (unité de déplacement)."""
        return self.limit_speed * KMH_VERS_MS

    @property
    def vehicules(self):
        """Véhicules actuellement présents (list[Vehicle])."""
        return self.present_vehicles

    @property
    def nom(self):
        """Nom de la route (str)."""
        return self.route_name

    @property
    def longueur(self):
        """Longueur de la route en mètres (float)."""
        return self.length

    @property
    def limite_vitesse(self):
        """Limite de vitesse en km/h (float)."""
        return self.limit_speed

    @property
    def densite(self):
        """Densité de véhicules par mètre (float)."""
        return len(self.present_vehicles) / self.length if self.length else 0

    @property
    def seuil_congestion(self):
        """Seuil de densité utilisé par la règle de congestion (float)."""
        return 0.01

    @property
    def taux_occupation(self):
        """Part de la route occupée par les véhicules présents."""
        if not self.length:
            return 0
        longueur_totale = sum(
            getattr(vehicle, "longueur", self.longueur_vehicule_moyenne)
            for vehicle in self.present_vehicles
        )
        return longueur_totale / self.length

    @property
    def vitesse_moyenne(self):
        """Vitesse moyenne des véhicules présents, en m/s."""
        if not self.present_vehicles:
            return 0
        return sum(
            vehicle.vitesse for vehicle in self.present_vehicles
        ) / len(self.present_vehicles)

    @property
    def ratio_congestion(self):
        """Ratio vitesse moyenne / vitesse maximale autorisée (m/s / m/s)."""
        if not self.limit_speed_ms:
            return 0
        return self.vitesse_moyenne / self.limit_speed_ms

    @property
    def vehicules_bloques(self):
        """Nombre de véhicules immobiles (int)."""
        return sum(vehicle.vitesse == 0 for vehicle in self.present_vehicles)

    @property
    def est_congestionnee(self):
        """Détermine si la route est congestionnée."""
        if not self.present_vehicles:
            return False
        return (
            self.densite > self.seuil_congestion
            or self.taux_occupation >= 0.8
            or self.ratio_congestion < 0.5
        )

    def indicateurs_congestion(self):
        """Retourne les indicateurs de congestion propres à cette route."""
        densite = len(self.present_vehicles) / self.length if self.length else 0
        if self.length:
            longueur_totale = sum(
                getattr(vehicle, "longueur", self.longueur_vehicule_moyenne)
                for vehicle in self.present_vehicles
            )
            taux_occupation = longueur_totale / self.length
        else:
            taux_occupation = 0
        vitesse_moyenne = (
            sum(vehicle.vitesse for vehicle in self.present_vehicles)
            / len(self.present_vehicles)
            if self.present_vehicles
            else 0
        )
        ratio_congestion = (
            vitesse_moyenne / self.limit_speed_ms
            if self.limit_speed_ms
            else 0
        )
        vehicules_bloques = sum(
            vehicle.vitesse == 0 for vehicle in self.present_vehicles
        )
        return {
            "densite": densite,
            "taux_occupation": taux_occupation,
            "vitesse_moyenne": vitesse_moyenne,
            "ratio_congestion": ratio_congestion,
            "vehicules_bloques": vehicules_bloques,
            "congestionnee": (
                densite > self.seuil_congestion
                or taux_occupation >= 0.8
                or ratio_congestion < 0.5
            ),
        }

    def add_vehicle(self, vehicle):
        """
        Add a vehicle to the route.

        :param vehicle: Vehicle object to be added to the route
        """
        self.ajouter_vehicule(vehicle)

    def ajouter_vehicule(self, vehicle):
        """Ajoute un véhicule à la route (API française)."""
        try:
            if vehicle in self.present_vehicles:
                raise VehicleAlreadyPresentError(
                    f"Le véhicule {vehicle.vehicle_id} est déjà sur "
                    f"la route {self.route_name}"
                )
            if (
                self.capacity is not None
                and len(self.present_vehicles) >= self.capacity
            ):
                raise RouteFullError(
                    f"La route {self.route_name} a atteint sa capacité"
                )
            self.present_vehicles.append(vehicle)
            vehicle.changer_de_route(self)
        except (RouteFullError, VehicleAlreadyPresentError):
            raise
        except (AttributeError, TypeError) as error:
            raise ConfigurationError(
                "Un véhicule valide est nécessaire pour l'ajouter à une route"
            ) from error

    def set_vehicles(self, vehicles):
        """
        Remplace la liste des véhicules présents sur la route.

        :param vehicles: Nouvelle liste de véhicules sur la route
        """
        self.present_vehicles = list(vehicles)

    # Alias anglais conservé pour compatibilité, mais renommé sémantiquement
    update_vehicles = set_vehicles

    def mettre_a_jour_vehicules(self, delta_t):
        """Met à jour les véhicules présents sur la route.

        :param delta_t: Durée du pas de temps (float, secondes).
        :raises ValueError: si ``delta_t`` est négatif ou nul.
        """
        self.mettre_a_jour(delta_t)

    def mettre_a_jour(self, delta_t):
        """Met à jour la position de chaque véhicule sur cette route.

        :param delta_t: Durée du pas de temps (float, secondes).
        :raises ValueError: si ``delta_t`` est négatif ou nul.
        """
        if delta_t <= 0:
            raise ValueError("delta_t doit être strictement positif")
        nombre_vehicules = len(self.present_vehicles)
        if nombre_vehicules == 0:
            return

        proportion_bloquee = self.vehicules_bloques / nombre_vehicules
        surcharge = max(0, self.taux_occupation - 0.8) / 0.2
        facteur_ralentissement = max(
            0.1, 1 - min(1, proportion_bloquee + surcharge) * 0.8
        )

        for vehicle in self.present_vehicles:
            # La vitesse de référence est en m/s : on borne la vitesse
            # initiale du véhicule par la limite de la route (convertie).
            vitesse_reference = min(
                vehicle.vitesse_initiale, self.limit_speed_ms
            )
            # La vitesse courante est recalculée à partir de la vitesse
            # initiale et du facteur de ralentissement (déterministe).
            vehicle.vitesse = vitesse_reference * facteur_ralentissement
            vehicle.mettre_a_jour(delta_t, self.length)

    def __str__(self):
        """Retourne une représentation lisible de la route.

        :return: Représentation textuelle (str).
        """
        return (
            f"Route(ID: {self.route_name}, Length: {self.length}, "
            f"Limit Speed: {self.limit_speed}, "
            f"Present Vehicles: {self.present_vehicles})"
        )
