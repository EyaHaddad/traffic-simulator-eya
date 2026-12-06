# Simulateur de trafic routier

Package Python orienté objet simulant un réseau routier composé de routes,
d'intersections et de véhicules. La simulation avance par pas de temps,
calcule des indicateurs de trafic et exporte les résultats en JSON ou CSV.

## Fonctionnalités

- Modélisation des véhicules, routes, intersections et du réseau routier.
- Simulation paramétrable avec `n_tours` et `delta_t`.
- Ralentissement déterministe en fonction de la congestion.
- Détection des routes congestionnées et calcul d'indicateurs.
- Ajout, retrait et changement de route pendant la simulation.
- Rapports console, graphiques matplotlib et exports JSON/CSV.

## Organisation

```text
simulateur_trafic/
├── main.py
├── src/simulateur/
│   ├── models/       # entités métier
│   ├── core/         # simulation et analyse
│   └── out/          # affichage et exports
├── data/             # configuration d'exemple
├── tests/            # tests pytest
└── pyproject.toml
```

## Prérequis

- Python 3.12 ou supérieur ;
- `matplotlib` pour les graphiques ;
- `pytest` et `pytest-cov` pour les tests.

## Installation

Depuis la racine du projet, sous Windows :

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

L'installation à partir de `requirements.txt` est également possible :

```powershell
python -m pip install -r requirements.txt
```

## Utilisation

Le point d'entrée lance une simulation d'une heure à raison d'un pas d'une
minute :

```powershell
python main.py
```

Les résultats sont écrits dans `out/resultats_simulation.json` et
`out/resultats_simulation.csv`. Pour utiliser le moteur directement :

```python
from simulateur.core.simulateur import Simulateur

simulateur = Simulateur("data/config_reseau.json")
resultats = simulateur.lancer_simulation(
    n_tours=10,
    delta_t=60,
    afficher=False,
)
print(resultats["resume"])
```

Les unités sont les suivantes : positions et distances en mètres, vitesses
des véhicules en m/s, limites de vitesse en km/h et temps en secondes.

## Tests

Exécuter toute la suite :

```powershell
python -m pytest -q
```

Exécuter les tests d'un module :

```powershell
python -m pytest tests/test_vehicule.py -v
python -m pytest tests/test_route.py -v
```

Avec la couverture :

```powershell
python -m pytest --cov=src/simulateur --cov-report=term-missing
```

Les erreurs métier sont exposées par `simulateur.exceptions`, notamment
pour les configurations invalides, les routes pleines ou les statistiques
impossibles à calculer. Les exceptions spécialisées héritent des exceptions
Python correspondantes (`ValueError`, `FileNotFoundError` ou
`ZeroDivisionError`).

Le contrôle statique est lancé avec :

```powershell
ruff check .
```

## Profilage

Le cœur de la simulation peut être profilé avec `cProfile` :

```powershell
python -c "import cProfile, pstats; from simulateur.core.simulateur import Simulateur; p=cProfile.Profile(); p.enable(); s=Simulateur('data/config_reseau.json'); s.lancer_simulation(60, 60); p.disable(); pstats.Stats(p).strip_dirs().sort_stats('cumulative').print_stats(20)"
```

Le profilage a identifié les recalculs répétés des indicateurs de route comme
principal coût. `Route.indicateurs_congestion()` calcule désormais chaque
indicateur une seule fois, et l'analyseur réutilise ces valeurs pour détecter
les zones congestionnées.

## Exemples Cython et Numba

`average_speed_numba` compile une boucle numérique avec Numba. Après la
compilation initiale, elle peut traiter de grandes séquences numériques sans
exécuter la boucle Python :

```python
import numpy as np
from simulateur.core.accelerated import average_speed_numba

average_speed_numba(np.array([2.0, 4.0, 6.0]))
```

Le même calcul est fourni en Cython dans `_cython_kernels.pyx`. Pour compiler
l'extension sous Windows (avec un compilateur C installé) :

```powershell
python -m pip install -e ".[dev]"
python setup_cython.py build_ext --inplace
```

`average_speed_cython` utilise alors l'extension compilée ; sans celle-ci, la
fonction garde un résultat équivalent en Python. Les deux exemples reçoivent
un tableau NumPy 1D de vitesses et renvoient `0.0` pour une séquence vide.
Sur le jeu local d'un million de valeurs, après échauffement, une mesure
indicative a donné environ 69 ms en Python, 1,1 ms en Cython et 1,1 ms avec
Numba. Le temps de compilation initial de Numba n'est pas inclus ; les gains
réels dépendent de la taille des données et de la machine.
