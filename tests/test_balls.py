from __future__ import annotations

import random
from fractions import Fraction

import pytest

from metric_balls_max import (
    A263511_PREFIX,
    PAPER_SEQUENCE,
    ball_profile,
    balls,
    count_balls,
    distance_order,
    max_balls,
    profile_bounds,
)


def balls_by_definition(matrix):
    """All closed balls B_r[c] and open balls B_r(c), with r over a sufficient set."""
    n = len(matrix)
    radii = {value for row in matrix for value in row}
    closed = {frozenset(x for x in range(n) if row[x] <= r) for row in matrix for r in radii}
    larger = {r for r in radii if r > 0} | {max(radii) + 1}
    opened = {frozenset(x for x in range(n) if row[x] < r) for row in matrix for r in larger}
    return closed, opened


def random_semimetric(rng, n, values):
    d = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i):
            d[i][j] = d[j][i] = rng.choice(values)
    return d


@pytest.mark.parametrize("values", [(1,), (1, 2), (1, Fraction(3, 2), 2), tuple(range(1, 50))])
def test_matches_the_definition(values):
    rng = random.Random(1)
    for n in range(1, 9):
        for _ in range(20):
            d = random_semimetric(rng, n, values)
            closed, opened = balls_by_definition(d)
            assert balls(d) == closed == opened
            assert count_balls(d) == len(closed)
            assert sum(ball_profile(d)) == len(closed)


@pytest.mark.parametrize("n", [2, 3, 6])
def test_all_distances_equal(n):
    """Only the singletons and the whole space are balls: no cut inside a tie."""
    d = [[int(i != j) for j in range(n)] for i in range(n)]
    assert count_balls(d) == n + 1
    assert ball_profile(d) == (n, *[0] * (n - 2), 1)


def test_tie_is_not_cut():
    # The middle point is equidistant from both others.
    d = [[0, 1, 2], [1, 0, 1], [2, 1, 0]]
    assert balls(d) == {frozenset(s) for s in [{0}, {1}, {2}, {0, 1}, {1, 2}, {0, 1, 2}]}


def test_equal_int_and_fraction_are_tied():
    d = [[0, 1, Fraction(2, 2)], [1, 0, 1], [Fraction(1), 1, 0]]
    assert count_balls(d) == 4


def test_distance_order_breaks_ties_by_index():
    d = [[0, 2, 1, 2], [2, 0, 1, 1], [1, 1, 0, 1], [2, 1, 1, 0]]
    assert distance_order(d, 0) == (0, 2, 1, 3)
    assert distance_order(d, 3) == (3, 1, 2, 0)


def test_formula():
    assert tuple(max_balls(n) for n in range(1, 17)) == PAPER_SEQUENCE
    assert [max_balls(n) - a for n, a in enumerate(A263511_PREFIX, start=1)] == [
        0, 0, 0, 0, 0, 1, 1,
    ]  # fmt: skip


@pytest.mark.parametrize("n", range(1, 60))
def test_profile_bounds_add_up_to_the_maximum(n):
    assert sum(profile_bounds(n)) == max_balls(n)


def test_random_spaces_respect_the_bounds():
    rng = random.Random(2)
    for n in range(1, 10):
        for _ in range(50):
            d = random_semimetric(rng, n, range(1, 100))
            assert all(a <= b for a, b in zip(ball_profile(d), profile_bounds(n), strict=True))
