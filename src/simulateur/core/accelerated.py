"""Exemples de noyaux numériques accélérés avec Numba et Cython."""

import numpy as np
from numba import njit

try:
    from ._cython_kernels import average_speed as _cython_average_speed
except ImportError:
    _cython_average_speed = None


@njit(cache=True)
def _average_speed_numba(values):
    total = 0.0
    for index in range(values.size):
        total += values[index]
    if values.size == 0:
        return 0.0
    return total / values.size


def average_speed_numba(values):
    """Calcule une vitesse moyenne à partir d'une séquence numérique."""
    array = np.asarray(values, dtype=np.float64)
    if array.ndim != 1:
        raise ValueError("values doit être une séquence à une dimension")
    return _average_speed_numba(np.ascontiguousarray(array))


def average_speed_cython(values):
    """Calcule une vitesse moyenne avec le module Cython s'il est compilé."""
    array = np.asarray(values, dtype=np.float64)
    if array.ndim != 1:
        raise ValueError("values doit être une séquence à une dimension")
    array = np.ascontiguousarray(array)
    if _cython_average_speed is not None:
        return _cython_average_speed(array)
    if array.size == 0:
        return 0.0
    return float(array.sum() / array.size)
