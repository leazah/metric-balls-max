from __future__ import annotations

from fractions import Fraction
from itertools import product

import pytest

from metric_balls_max import (
    InvalidInputError,
    balls,
    is_metric,
    max_balls,
    metrize,
    validate_semimetric,
)


@pytest.mark.parametrize(
    ("matrix", "message"),
    [
        ([], "at least one point"),
        ([[0, 1]], "not square"),
        ([[0, 1], [1]], "not square"),
        ([[0, 1], [2, 0]], "not symmetric"),
        ([[1, 1], [1, 0]], "diagonal"),
        ([[0, 0], [0, 0]], "not > 0"),
        ([[0, -1], [-1, 0]], "not > 0"),
        ([[0, 1.0], [1.0, 0]], "type float"),
        ([[0.0]], "type float"),
        ([[0, True], [True, 0]], "type bool"),
        ([[False]], "type bool"),
        ([[0, "1"], ["1", 0]], "type str"),
        ([[0, None], [None, 0]], "type NoneType"),
    ],
)
def test_invalid_matrices(matrix, message):
    with pytest.raises(InvalidInputError, match=message):
        validate_semimetric(matrix)


def test_integral_fractions_become_integers():
    validated = validate_semimetric([[0, Fraction(4, 2)], [2, Fraction(0)]])
    assert validated == ((0, 2), (2, 0))
    assert all(type(value) is int for row in validated for value in row)


def test_is_metric():
    assert is_metric([[0]])
    assert is_metric([[0, 1, 2], [1, 0, 1], [2, 1, 0]])
    assert not is_metric([[0, 1, 3], [1, 0, 1], [3, 1, 0]])
    third = Fraction(1, 3)
    assert is_metric([[0, third, 1], [third, 0, 2 * third], [1, 2 * third, 0]])


def test_metrize_values():
    assert metrize([[0]]) == ((0,),)
    assert metrize([[0, 1, 9], [1, 0, 1], [9, 1, 0]]) == ((0, 10, 18), (10, 0, 10), (18, 10, 0))


def test_metrize_keeps_balls_with_ties():
    values = (1, Fraction(3, 2), 7)
    for a, b, c, d, e, f in product(values, repeat=6):
        space = [[0, a, b, c], [a, 0, d, e], [b, d, 0, f], [c, e, f, 0]]
        metric = metrize(space)
        assert is_metric(metric)
        assert balls(metric) == balls(space)


@pytest.mark.parametrize("n", [0, -3, True, 4.0, "4"])
def test_invalid_number_of_points(n):
    with pytest.raises(InvalidInputError, match="n must be an integer"):
        max_balls(n)
