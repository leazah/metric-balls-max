"""Enumeration of the balls of a finite semimetric space, counted as subsets.

A ball is an initial segment of the points ordered by distance from its centre, cut
only between two *distinct* distances.  Points at equal distance from the centre
therefore enter together.  Open and closed balls give the same family.
Points are numbered from 0.
"""

from __future__ import annotations

from collections.abc import Sequence
from itertools import groupby

from .spaces import Distance, Matrix, validate_semimetric


def distance_order(matrix: Sequence[Sequence[Distance]], centre: int) -> tuple[int, ...]:
    """Return all points by increasing distance from ``centre`` (ties by index)."""
    row = validate_semimetric(matrix)[centre]
    return tuple(sorted(range(len(row)), key=row.__getitem__))


def _ball_masks(matrix: Matrix) -> set[int]:
    """Return the distinct balls as bit masks (bit ``x`` is set when ``x`` is in the ball)."""
    masks: set[int] = set()
    for row in matrix:
        ball = 0
        for _, tied in groupby(sorted(range(len(row)), key=row.__getitem__), key=row.__getitem__):
            for point in tied:
                ball |= 1 << point
            masks.add(ball)
    return masks


def balls(matrix: Sequence[Sequence[Distance]]) -> frozenset[frozenset[int]]:
    """Return the set of distinct balls."""
    space = validate_semimetric(matrix)
    return frozenset(
        frozenset(x for x in range(len(space)) if mask >> x & 1) for mask in _ball_masks(space)
    )


def count_balls(matrix: Sequence[Sequence[Distance]]) -> int:
    """Return the number of distinct balls."""
    return len(_ball_masks(validate_semimetric(matrix)))


def ball_profile(matrix: Sequence[Sequence[Distance]]) -> tuple[int, ...]:
    """Return ``(a_1, ..., a_n)``, where ``a_k`` counts the distinct ``k``-point balls."""
    space = validate_semimetric(matrix)
    profile = [0] * len(space)
    for mask in _ball_masks(space):
        profile[mask.bit_count() - 1] += 1
    return tuple(profile)
