from __future__ import annotations

from itertools import permutations

import pytest

from metric_balls_max import (
    InvalidInputError,
    ball_profile,
    brute_force,
    count_balls,
    profile_bounds,
)


# Weak orders of 0, 1, 3 and 6 pairs: ordered Bell numbers.
@pytest.mark.parametrize(
    ("n", "orders", "maximum"), [(1, 1, 1), (2, 1, 3), (3, 13, 6), (4, 4683, 12)]
)
def test_with_ties(n, orders, maximum):
    result = brute_force(n)
    assert result.ties
    assert (result.orders, result.maximum) == (orders, maximum)
    assert result.max_profile == profile_bounds(n)
    assert count_balls(result.witness) == maximum


def test_five_points():
    result = brute_force(5)
    assert not result.ties
    assert result.orders == 2 * 40320
    assert result.maximum == count_balls(result.witness) == 19
    assert result.max_profile == profile_bounds(5)


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_strict_orders_give_the_same_maxima(n):
    weak, strict = brute_force(n, ties=True), brute_force(n, ties=False)
    assert (weak.maximum, weak.max_profile) == (strict.maximum, strict.max_profile)


def test_symmetry_reduction_against_all_strict_orders():
    """All 720 strict orders on 4 points, counted with the main ball enumeration."""
    best = 0
    profiles = [0] * 4
    for a, b, c, d, e, f in permutations(range(1, 7)):
        space = ((0, a, b, c), (a, 0, d, e), (b, d, 0, f), (c, e, f, 0))
        best = max(best, count_balls(space))
        profiles = [max(p) for p in zip(profiles, ball_profile(space), strict=True)]
    result = brute_force(4, ties=False)
    assert (best, tuple(profiles)) == (result.maximum, result.max_profile)


@pytest.mark.parametrize(("n", "ties"), [(0, None), (6, None), (5, True), (6, False), (True, None)])
def test_unsupported_sizes(n, ties):
    with pytest.raises(InvalidInputError):
        brute_force(n, ties=ties)
