"""
Simulateur pour lancer la simulation du trafic routier.

Coordonne le réseau, l'analyseur et la collecte des statistiques sur
plusieurs tours de simulation. Conforme au TP : ``lancer_simulation``
accepte ``n_tours`` et ``delta_t``.
"""

import json
import logging

from simulateur.core.analyseur import Analyseur
from simulateur.exceptions import (
    ConfigurationError,
    ConfigurationFileNotFoundError,
    InvalidSimulationParameterError,
)
from simulateur.models.reseau import ReseauRoutier
from simulateur.models.vehicle import Vehicle

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Simulateur:
    """
    Classe responsable de l'exécution de la simulation du trafic routier.
    """

    UNITES = {
        "temps": "secondes",
        "distance": "mètres",
        "vitesse": "m/s",
        "limite_vitesse": "km/h",
    }

    def __init__(self, fichier_config):
        """
        :param fichier_config: chemin vers le fichier JSON de configuration
        :raises FileNotFoundError: si le fichier n'existe pas
        :raises ValueError: si la config est invalide
        """
        self.fichier_config = fichier_config
        self.reseau = None
        self.analyseur = None
        self.resultats = []
        self.config = None

        self._charger_config()

    # ------------------------------------------------------------------
    # Chargement / validation
    # ------------------------------------------------------------------
    def _charger_config(self):
        """Charge et valide la configuration JSON.

        :raises FileNotFoundError: si le fichier de configuration est absent.
        :raises ValueError: si le JSON ou les données sont invalides.
        """
        try:
            with open(self.fichier_config, encoding="utf-8") as f:
                self.config = json.load(f)
            self._valider_config(self.config)
            logger.info(
                f"Configuration chargée avec succès : {self.fichier_config}"
            )
        except FileNotFoundError:
            logger.error(
                f"Fichier de config introuvable : {self.fichier_config}"
            )
            raise ConfigurationFileNotFoundError(
                f"Fichier de config introuvable : {self.fichier_config}"
            ) from None
        except json.JSONDecodeError as e:
            logger.error(f"Erreur JSON dans la config : {e}")
            raise ConfigurationError(
                f"Format JSON invalide dans {self.fichier_config}"
            ) from e
        except (KeyError, TypeError) as e:
            logger.error("Structure de configuration invalide : %s", e)
            raise ConfigurationError(
                f"Structure de configuration invalide dans "
                f"{self.fichier_config}"
            ) from e

    def _valider_config(self, config):
        """Vérifie la structure et les contraintes de la configuration.

        :param config: Configuration à vérifier (dict).
        :raises ValueError: si une contrainte métier n'est pas respectée.
        """
        clefs_requises = ["routes", "vehicles", "intersections"]

        for clef in clefs_requises:
            if clef not in config:
                raise ValueError(
                    f"Clef manquante dans la config: '{clef}'"
                )
            if clef in ("routes", "vehicles") and not config[clef]:
                raise ValueError(f"Liste '{clef}' vide dans la config")

        routes = config.get("routes", [])
        routes_par_nom = {}
        for route_config in routes:
            if "route_name" not in route_config:
                raise ValueError("Une route n'a pas de 'route_name'")
            nom = route_config["route_name"]
            if nom in routes_par_nom:
                raise ValueError(f"Route dupliquée: '{nom}'")
            longueur = route_config.get("length", 0)
            limite = route_config.get(
                "limit_speed", route_config.get("max_speed", 0)
            )
            if longueur < 0:
                raise ValueError(f"Longueur négative pour la route '{nom}'")
            if limite < 0:
                raise ValueError(
                    f"Limite de vitesse négative pour la route '{nom}'"
                )
            routes_par_nom[nom] = (longueur, limite)

        for vehicle_config in config.get("vehicles", []):
            route_name = vehicle_config.get("route_name")
            if route_name not in routes_par_nom:
                raise ValueError(
                    f"Route inconnue pour le véhicule "
                    f"{vehicle_config.get('vehicle_id')}: {route_name}"
                )
            longueur, limite = routes_par_nom[route_name]
            position = vehicle_config.get("position", 0)
            vitesse = vehicle_config.get(
                "vitesse", vehicle_config.get("speed", 0)
            )
            if position < 0 or position >= longueur:
                raise ValueError(
                    f"Position invalide pour le véhicule "
                    f"{vehicle_config.get('vehicle_id')}"
                )
            if vitesse < 0 or vitesse > limite / 3.6:
                raise ValueError(
                    f"Vitesse invalide pour le véhicule "
                    f"{vehicle_config.get('vehicle_id')}"
                )

        logger.info("Configuration validée avec succès")

    # ------------------------------------------------------------------
    # Initialisation
    # ------------------------------------------------------------------
    def _initialiser_reseau(self):
        """Construit le réseau et l'analyseur associés à la configuration.

        :raises ValueError: si une référence du réseau est invalide.
        """
        try:
            self.reseau = ReseauRoutier(self.config)
            self.analyseur = Analyseur(self.reseau)
            self.resultats = []
            logger.info(
                f"Réseau initialisé : {len(self.reseau.routes)} routes, "
                f"{len(self.reseau.vehicles)} véhicules, "
                f"{len(self.reseau.intersections)} intersections"
            )
        except (ConfigurationError, KeyError, TypeError) as e:
            logger.error(f"Erreur lors de l'initialisation du réseau : {e}")
            raise

    def _valider_parametres_simulation(self, n_tours, delta_t):
        """Valide les paramètres de la boucle de simulation.

        :param n_tours: Nombre de tours (int, positif ou nul).
        :param delta_t: Durée d'un tour (float, secondes).
        :raises ValueError: si un paramètre est invalide.
        """
        if not isinstance(n_tours, int) or n_tours < 0:
            raise InvalidSimulationParameterError(
                "n_tours doit être un entier positif ou nul"
            )
        if not isinstance(delta_t, (int, float)) or delta_t <= 0:
            raise InvalidSimulationParameterError(
                "delta_t doit être strictement positif"
            )
        if n_tours == 0:
            logger.warning("n_tours = 0 : la simulation ne s'exécutera pas")

    # ------------------------------------------------------------------
    # Opérations élémentaires sur les véhicules
    # ------------------------------------------------------------------
    def _ajouter_vehicule(
        self, vehicle_id, route_index=0, vitesse=15, position=0
    ):
        """
        Ajoute un véhicule à une route.

        Le véhicule est ajouté à la route **et** à ``reseau.vehicles``
        afin que les statistiques globales restent cohérentes.

        :param vehicle_id: identifiant unique
        :param route_index: index de la route cible (défaut 0)
        :param vitesse: vitesse initiale en m/s
        :param position: position initiale en mètres
        """
        if not isinstance(route_index, int) or route_index < 0:
            logger.warning(f"Route {route_index} invalide.")
            return None
        if route_index >= len(self.reseau.routes):
            logger.warning(
                f"Route {route_index} n'existe pas. "
                f"Seules {len(self.reseau.routes)} routes disponibles."
            )
            return None

        route = self.reseau.routes[route_index]
        new_vehicle = Vehicle(
            vehicle_id=vehicle_id,
            position=position,
            vitesse=vitesse,
            actual_route=route.route_name,
            vehicle_type="standard",
        )
        route.add_vehicle(new_vehicle)
        self.reseau.vehicles.append(new_vehicle)
        logger.debug(
            f"Véhicule {vehicle_id} ajouté à la route {route.route_name}"
        )
        return new_vehicle

    def _retirer_vehicule(self, route_index, position_dans_liste=0):
        """
        Retire un véhicule d'une route et le marque comme arrivé.

        :return: le véhicule retiré, ou None
        """
        if not isinstance(route_index, int) or route_index < 0:
            logger.warning(f"Route {route_index} invalide.")
            return None
        if route_index >= len(self.reseau.routes):
            logger.warning(f"Route {route_index} n'existe pas.")
            return None

        route = self.reseau.routes[route_index]
        if not route.present_vehicles:
            logger.debug(
                f"Aucun véhicule à retirer de la route {route.route_name}"
            )
            return None

        position_dans_liste = min(
            position_dans_liste, len(route.present_vehicles) - 1
        )
        vehicle = route.present_vehicles.pop(position_dans_liste)
        vehicle.arrive = True
        if vehicle not in self.reseau.vehicules_arrives:
            self.reseau.vehicules_arrives.append(vehicle)
        logger.debug(
            f"Véhicule {vehicle.vehicle_id} retiré de la route "
            f"{route.route_name}"
        )
        return vehicle

    def _changer_route_vehicule(
        self, route_source_index, route_dest_index, position_dans_liste=0
    ):
        """
        Déplace un véhicule entre deux routes connectées par une intersection.

        :return: le véhicule déplacé, ou None
        """
        if (
            not isinstance(route_source_index, int)
            or route_source_index < 0
        ):
            logger.warning(f"Route source {route_source_index} invalide.")
            return None
        if not isinstance(route_dest_index, int) or route_dest_index < 0:
            logger.warning(f"Route destination {route_dest_index} invalide.")
            return None
        if route_source_index >= len(self.reseau.routes):
            logger.warning(
                f"Route source {route_source_index} n'existe pas."
            )
            return None
        if route_dest_index >= len(self.reseau.routes):
            logger.warning(
                f"Route destination {route_dest_index} n'existe pas."
            )
            return None

        route_source = self.reseau.routes[route_source_index]
        route_dest = self.reseau.routes[route_dest_index]

        if not route_source.present_vehicles:
            logger.debug(
                f"Aucun véhicule dans la route source "
                f"{route_source.route_name}"
            )
            return None

        position_dans_liste = min(
            position_dans_liste, len(route_source.present_vehicles) - 1
        )

        connectees = any(
            route_source.route_name in intersection.connected_routes
            and route_dest.route_name in intersection.connected_routes
            for intersection in self.reseau.intersections
        )
        if not connectees:
            logger.warning(
                f"Les routes {route_source.route_name} et "
                f"{route_dest.route_name} ne sont pas connectées."
            )
            return None

        vehicle = route_source.present_vehicles.pop(position_dans_liste)
        route_dest.add_vehicle(vehicle)
        logger.debug(
            f"Véhicule {vehicle.vehicle_id} déplacé de "
            f"{route_source.route_name} à {route_dest.route_name}"
        )
        return vehicle

    # ------------------------------------------------------------------
    # Événements
    # ------------------------------------------------------------------
    def _traiter_evenements(self, tour, events_config):
        """
        Traite les événements de simulation pour le tour ``tour``
        (numérotation à partir de 1 côté appelant, mais ``tour`` reçu
        ici est l'index 0-based).

        :param tour: index 0-based du tour courant
        :param events_config: dict d'événements ou None
        """
        if not events_config:
            return

        for event in events_config.get("ajouter_vehicules", []):
            if (tour + 1) % event.get("tous_les_n_tours", 1) == 0:
                vehicle_id = f"{event.get('prefix', 'vehicule')}_{tour + 1}"
                self._ajouter_vehicule(
                    vehicle_id=vehicle_id,
                    route_index=event.get("route_index", 0),
                    vitesse=event.get("vitesse", 15),
                    position=event.get("position", 0),
                )

        for event in events_config.get("retirer_vehicules", []):
            if (tour + 1) % event.get("tous_les_n_tours", 1) == 0:
                self._retirer_vehicule(
                    route_index=event.get("route_index", 0),
                    position_dans_liste=event.get("position", 0),
                )

        for event in events_config.get("changer_routes", []):
            if (tour + 1) % event.get("tous_les_n_tours", 1) == 0:
                self._changer_route_vehicule(
                    route_source_index=event.get("route_source", 0),
                    route_dest_index=event.get("route_dest", 1),
                    position_dans_liste=event.get("position", 0),
                )

    # ------------------------------------------------------------------
    # Boucle principale
    # ------------------------------------------------------------------
    def lancer_simulation(self, n_tours, delta_t, afficher=False):
        """
        Lance la simulation du trafic.

        :param n_tours: nombre de tours à simuler
        :param delta_t: pas de temps en secondes (strictement positif)
        :param afficher: si True, affiche les statistiques par tour
        :return: dict avec ``etat_final``, ``statistiques`` et ``resume``
        """
        self._valider_parametres_simulation(n_tours, delta_t)
        self._initialiser_reseau()

        logger.info(
            f"Démarrage de la simulation : {n_tours} tours, "
            f"delta_t={delta_t}s"
        )
        events_config = self.config.get("simulation_events")

        # Enregistrer l'état initial (tour 0)
        self.resultats.append(self._snapshot_statistiques(tour=0))

        try:
            for tour in range(n_tours):
                self._traiter_evenements(tour, events_config)
                self.reseau.mettre_a_jour(delta_t)
                statistiques = self._snapshot_statistiques(tour=tour + 1)
                self.resultats.append(statistiques)

                if afficher:
                    self._afficher_tour(tour + 1, n_tours, statistiques)

            logger.info(
                f"Simulation terminée avec succès après {n_tours} tours"
            )
            return {
                "etat_final": self.reseau.etat(),
                "statistiques": self.resultats,
                "resume": self._construire_resume(),
            }
        except (ValueError, ZeroDivisionError, KeyError, TypeError) as e:
            logger.error(f"Erreur durant la simulation : {e}")
            raise

    def _snapshot_statistiques(self, tour):
        """Construit un dict de statistiques pour le tour donné."""
        stats = self.analyseur.calculer_statistiques()
        stats.update({
            "tour": tour,
            "temps": self.reseau.temps_ecoule,          # clé attendue par export
            "temps_ecoule": self.reseau.temps_ecoule,
            "nombre_vehicules": len(self.reseau.vehicles),
            "nombre_vehicules_actifs": sum(
                len(route.present_vehicles) for route in self.reseau.routes
            ),
            "nombre_vehicules_arrives": len(self.reseau.vehicules_arrives),
        })
        return stats

    def _construire_resume(self):
        """Résumé global de la simulation (dernier état + agrégats)."""
        if not self.resultats:
            return {}
        dernier = self.resultats[-1]
        return {
            "duree_totale": self.reseau.temps_ecoule,
            "vitesse_moyenne_finale": dernier["vitesse_moyenne"],
            "temps_moyen_trajet_final": dernier["temps_moyen_trajet"],
            "vehicules_arrives": len(self.reseau.vehicules_arrives),
            "vehicules_actifs": dernier["nombre_vehicules_actifs"],
            "zones_congestionnees_finales": dernier["zones_congestionnees"],
            "unites": self.UNITES,
        }

    # ------------------------------------------------------------------
    # Affichage
    # ------------------------------------------------------------------
    def _afficher_tour(self, tour_actuel, n_tours_total, statistiques):
        """Affiche les indicateurs d'un tour dans la console.

        :param tour_actuel: Numéro du tour (int).
        :param n_tours_total: Nombre total de tours (int).
        :param statistiques: Indicateurs du tour (dict).
        """
        barre = self._barre_progression(tour_actuel, n_tours_total)
        print(f"\n{barre} Tour {tour_actuel}/{n_tours_total}")
        print(f"  Temps écoulé: {statistiques['temps_ecoule']:.1f}s")
        print(
            f"  Vitesse moyenne: "
            f"{statistiques['vitesse_moyenne']:.2f} m/s"
        )
        print(
            f"  Véhicules actifs: "
            f"{statistiques['nombre_vehicules_actifs']}"
        )
        print(
            f"  Zones congestionnées: "
            f"{len(statistiques['zones_congestionnees'])}"
        )
        if statistiques["zones_congestionnees"]:
            print(
                "    -> Routes congestionnees: "
                + ", ".join(statistiques["zones_congestionnees"])
            )

    @staticmethod
    def _barre_progression(current, total, longueur=20):
        """Retourne une barre de progression textuelle de longueur fixe."""
        if total <= 0:
            return "[" + "-" * longueur + "] 0%"
        remplis = int(longueur * current / total)
        return (
            "[" + "#" * remplis + "-" * (longueur - remplis) + "] "
            f"{int(100 * current / total)}%"
        )
