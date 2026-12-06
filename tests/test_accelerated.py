import numpy as np
import pytest
import simulateur.core.accelerated as accelerated
from simulateur.core.accelerated import (
    average_speed_cython,
    average_speed_numba,
)


@pytest.mark.parametrize(
    "average_speed",
    [average_speed_cython, average_speed_numba],
)
def test_accelerated_average_speed_matches_expected(average_speed):
    assert average_speed(np.array([2.0, 4.0, 6.0])) == 4.0


@pytest.mark.parametrize(
    "average_speed",
    [average_speed_cython, average_speed_numba],
)
def test_accelerated_average_speed_handles_empty_input(average_speed):
    assert average_speed(np.array([], dtype=np.float64)) == 0.0


@pytest.mark.parametrize(
    "average_speed",
    [average_speed_cython, average_speed_numba],
)
def test_accelerated_average_speed_rejects_multidimensional_input(
    average_speed,
):
    with pytest.raises(ValueError, match="une dimension"):
        average_speed(np.array([[1.0, 2.0]]))


def test_cython_average_speed_has_python_fallback(monkeypatch):
    monkeypatch.setattr(accelerated, "_cython_average_speed", None)

    assert accelerated.average_speed_cython([2.0, 4.0, 6.0]) == 4.0
