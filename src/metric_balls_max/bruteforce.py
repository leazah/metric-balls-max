"""Exhaustive maximum over all ordinal types on a few points.

Balls depend only on comparisons between distances, so every space on ``n`` points is
represented by an ordered partition of its ``binom(n, 2)`` pairs into levels of equal
distance.  Adding the levels one at a time, the balls centred at ``v`` are the
successive closed neighbourhoods of ``v`` in the growing graph.  This does not use the
ball enumeration of :mod:`metric_balls_max.balls`.

Without ties the search is much smaller and gives the same maxima.  Splitting a level
into several levels only adds cuts, so every ball of the original space remains a ball;
hence some strict order attains the maximum, for the total and for each cardinality.
A strict search also fixes the first two pairs up to relabelling of the points.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from itertools import combinations

from .spaces import InvalidInputError, Matrix, require_points

MAX_POINTS_WITH_TIES = 4
MAX_POINTS = 5


@dataclass(frozen=True)
class BruteForceResult:
    """Outcome of an exhaustive search.

    ``max_profile[k - 1]`` is the maximum of ``a_k`` taken separately for each ``k``;
    ``witness`` is a semimetric attaining ``maximum``.
    """

    n: int
    ties: bool
    orders: int
    maximum: int
    max_profile: tuple[int, ...]
    witness: Matrix


def _submasks(mask: int) -> Iterator[int]:
    sub = mask
    while sub:
        yield sub
        sub = (sub - 1) & mask


def _single_bits(mask: int) -> Iterator[int]:
    while mask:
        yield mask & -mask
        mask &= mask - 1


def _first_pairs(n: int) -> list[tuple[tuple[int, int], ...]]:
    """Representatives of the first two pairs of a strict order, up to relabelling."""
    if n <= 2:
        return [()]
    adjacent = ((0, 1), (0, 2))
    return [adjacent] if n == 3 else [adjacent, ((0, 1), (2, 3))]


def brute_force(n: int, ties: bool | None = None) -> BruteForceResult:
    """Maximise the number of balls over all ``n``-point spaces, ``n <= 5``.

    ``ties`` selects all weak orders (``n <= 4`` only) or strict orders up to symmetry.
    By default ties are included whenever that is supported.
    """
    require_points(n, 1)
    if ties is None:
        ties = n <= MAX_POINTS_WITH_TIES
    limit = MAX_POINTS_WITH_TIES if ties else MAX_POINTS
    if n > limit:
        kind = "with ties" if ties else "without ties"
        raise InvalidInputError(f"exhaustive search {kind} is limited to n <= {limit}, got {n}")

    pairs = list(combinations(range(n), 2))
    # A family of balls is an integer whose bit S is set when the subset S is a ball.
    size_masks = [sum(1 << s for s in range(1 << n) if s.bit_count() == k + 1) for k in range(n)]
    levels_of = _submasks if ties else _single_bits
    orders = 0
    maximum = 0
    max_profile = [0] * n
    best: tuple[int, ...] = ()
    path: list[int] = []

    def extend(remaining: int, neighbourhoods: tuple[int, ...], family: int) -> None:
        nonlocal orders, maximum, best
        if not remaining:
            orders += 1
            for k, size_mask in enumerate(size_masks):
                max_profile[k] = max(max_profile[k], (family & size_mask).bit_count())
            if family.bit_count() > maximum:
                maximum = family.bit_count()
                best = tuple(path)
            return
        for level in levels_of(remaining):
            add_level(level, remaining, neighbourhoods, family)

    def add_level(level: int, remaining: int, neighbourhoods: tuple[int, ...], family: int) -> None:
        grown = list(neighbourhoods)
        for bit in _single_bits(level):
            u, v = pairs[bit.bit_length() - 1]
            grown[u] |= 1 << v
            grown[v] |= 1 << u
        for ball in grown:
            family |= 1 << ball
        path.append(level)
        extend(remaining & ~level, tuple(grown), family)
        path.pop()

    everything = (1 << len(pairs)) - 1
    singletons = tuple(1 << v for v in range(n))
    start = sum(1 << ball for ball in singletons)
    if ties:
        extend(everything, singletons, start)
    else:
        for prefix in _first_pairs(n):
            neighbourhoods, family, remaining = list(singletons), start, everything
            for u, v in prefix:
                neighbourhoods[u] |= 1 << v
                neighbourhoods[v] |= 1 << u
                family |= 1 << neighbourhoods[u] | 1 << neighbourhoods[v]
                bit = 1 << pairs.index((u, v))
                remaining &= ~bit
                path.append(bit)
            extend(remaining, tuple(neighbourhoods), family)
            path.clear()

    witness = [[0] * n for _ in range(n)]
    for rank, level in enumerate(best, start=1):
        for bit in _single_bits(level):
            u, v = pairs[bit.bit_length() - 1]
            witness[u][v] = witness[v][u] = rank
    return BruteForceResult(
        n, ties, orders, maximum, tuple(max_profile), tuple(tuple(row) for row in witness)
    )
