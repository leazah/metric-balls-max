from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from math import comb

import pytest

from metric_balls_max import (
    THREE_POINT_SPACE,
    InvalidInputError,
    adjoined_distances,
    ball_profile,
    balls,
    count_balls,
    distance_order,
    even_semimetric,
    extremal_metric,
    extremal_semimetric,
    is_metric,
    lemma_space,
    max_balls,
    odd_semimetric,
    profile_bounds,
    reference,
    step3_key,
    step3_linear,
    step3_sorted,
)

EVEN = range(4, 31, 2)
ODD = range(5, 32, 2)


def test_reference_data_is_complete():
    n = reference.REFERENCE_N
    assert [len(row) for row in reference.TABLE_1] == [n] * n
    assert [len(row) for row in reference.TABLE_2] == [n] * n
    assert [row.distance for row in reference.STEP3_KEYS] == list(range(16, 113))
    # Spot checks against lines quoted from the appendix.
    assert reference.STEP3_KEYS[0] == (1, 10, (1, 2, 9), 16)
    assert reference.STEP3_KEYS[1] == (1, 3, (1, 4, 2), 17)
    assert reference.STEP3_KEYS[-1] == (14, 16, (14, 4, 2), 112)


def test_reference_tables_are_consistent_with_each_other():
    for r, row in enumerate(reference.TABLE_2):
        assert [x - 1 for x in row] == sorted(range(16), key=reference.TABLE_1[r].__getitem__)
    for i, j, _, distance in reference.STEP3_KEYS:
        assert reference.TABLE_1[i - 1][j - 1] == distance


def test_table_1():
    assert even_semimetric(16) == reference.TABLE_1


def test_table_2():
    d = even_semimetric(16)
    computed = tuple(tuple(x + 1 for x in distance_order(d, r)) for r in range(16))
    assert computed == reference.TABLE_2


@pytest.mark.parametrize("step3", [step3_sorted, step3_linear])
def test_appendix_keys(step3):
    computed = [(i, j, step3_key(16, i, j), distance) for i, j, distance in step3(16)]
    assert computed == [tuple(row) for row in reference.STEP3_KEYS]


@pytest.mark.parametrize("n", EVEN)
def test_step3_implementations_agree(n):
    assert step3_sorted(n) == list(step3_linear(n))
    assert even_semimetric(n, step3="sorted") == even_semimetric(n, step3="linear")


@pytest.mark.parametrize("n", EVEN)
def test_even_steps(n):
    d = even_semimetric(n)
    m, largest = n // 2, comb(n, 2)
    assert [d[i][i + 1] for i in range(n - 1)] == list(range(1, n))
    assert [d[i][i + m] for i in range(m)] == list(range(largest - m + 1, largest + 1))
    assert sorted(d[i][j] for i, j in combinations(range(n), 2)) == list(range(1, largest + 1))


def test_metric_of_algorithm_2_2_adds_120():
    semimetric, metric = even_semimetric(16), extremal_metric(16)
    assert all(
        metric[i][j] == (0 if i == j else 120 + semimetric[i][j])
        for i in range(16)
        for j in range(16)
    )


@pytest.mark.parametrize("n", range(1, 32))
def test_extremal_spaces(n):
    semimetric, metric = extremal_semimetric(n), extremal_metric(n)
    assert len(metric) == n
    assert is_metric(metric)
    assert balls(metric) == balls(semimetric)
    assert count_balls(metric) == max_balls(n)
    assert ball_profile(metric) == profile_bounds(n)


def test_explicit_profiles():
    assert ball_profile(extremal_metric(8)) == (8, 7, 8, 8, 8, 8, 8, 1)
    assert ball_profile(extremal_metric(9)) == (9, 8, 9, 9, 9, 9, 9, 8, 1)


@pytest.mark.parametrize("n", ODD)
def test_adjoined_distances(n):
    q = n - 1
    base = even_semimetric(q)
    chosen = adjoined_distances(base)
    assert len(set(chosen)) == q
    for i, c in enumerate(chosen):
        *_, second, farthest = sorted(base[i])
        assert farthest == base[i][(i + q // 2) % q]
        assert second < c < farthest
        assert Fraction(c).denominator > 1
    space = odd_semimetric(n)
    assert space[-1] == (*chosen, 0)
    assert tuple(row[:-1] for row in space[:-1]) == base


def test_first_odd_space():
    # q = 4: A = (4, 2, 3, 4), so the repeated value 4 needs k = 2 the second time.
    fifths = [Fraction(k, 5) for k in (21, 11, 16, 22)]
    assert list(adjoined_distances(even_semimetric(4))) == fifths


@pytest.mark.parametrize("n", range(3, 32, 2))
def test_lemma_space(n):
    space = lemma_space(n)
    whole = frozenset(range(n))
    large = {ball for ball in balls(space) if len(ball) == n - 1}
    assert large == {whole - {x} for x in range(n - 1)}
    assert ball_profile(space)[n - 2] == profile_bounds(n)[n - 2] == n - 1


def test_lemma_space_entries():
    h = Fraction(3, 2)
    assert lemma_space(5) == (
        (0, 2, 1, 1, h),
        (2, 0, 1, 1, 1),
        (1, 1, 0, 2, 1),
        (1, 1, 2, 0, 1),
        (h, 1, 1, 1, 0),
    )


def test_three_point_space():
    line = (0, 1, 3)
    assert tuple(tuple(abs(x - y) for y in line) for x in line) == THREE_POINT_SPACE
    assert count_balls(THREE_POINT_SPACE) == 6


@pytest.mark.parametrize(
    ("function", "bad"),
    [
        (even_semimetric, (2, 5, 0, -4, True)),
        (step3_sorted, (2, 7)),
        (odd_semimetric, (3, 6, -5)),
        (lemma_space, (1, 4, -3)),
        (extremal_metric, (0, -1, True)),
    ],
)
def test_invalid_sizes(function, bad):
    for n in bad:
        with pytest.raises(InvalidInputError):
            function(n)


def test_step3_linear_rejects_odd_sizes():
    with pytest.raises(InvalidInputError):
        next(step3_linear(5))
