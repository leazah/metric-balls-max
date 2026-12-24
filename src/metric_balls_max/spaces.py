"""Finite semimetric spaces as exact distance matrices.

A space on ``n`` points is an ``n x n`` matrix of ``int`` or ``fractions.Fraction``
entries.  Floats are rejected: balls depend on which distances are equal, and
rounding could silently create or destroy ties.
"""

from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from typing import TypeAlias

Distance: TypeAlias = int | Fraction
Matrix: TypeAlias = tuple[tuple[Distance, ...], ...]


class InvalidInputError(ValueError):
    """The input is not a valid number of points or not a finite semimetric."""


def require_points(n: int, minimum: int, parity: str | None = None) -> None:
    """Check that ``n`` is an integer ``>= minimum`` of the given parity ("even"/"odd")."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise InvalidInputError(f"n must be an integer, got {n!r}")
    wrong_parity = parity is not None and n % 2 != (parity == "odd")
    if n < minimum or wrong_parity:
        kind = f"an {parity} integer" if parity else "an integer"
        raise InvalidInputError(f"n must be {kind} >= {minimum}, got {n}")


def _exact(value: object, row: int, column: int) -> Distance:
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else value
    if isinstance(value, int) and not isinstance(value, bool):
        return int(value)
    raise InvalidInputError(
        f"entry ({row}, {column}) is {value!r} of type {type(value).__name__}; "
        "distances must be int or fractions.Fraction"
    )


def validate_semimetric(matrix: Sequence[Sequence[Distance]]) -> Matrix:
    """Return ``matrix`` as nested tuples, or raise :class:`InvalidInputError`.

    The matrix must be non-empty, square and symmetric, with a zero diagonal and
    positive entries elsewhere.  The triangle inequality is not required.
    Indices in error messages start at 0.
    """
    n = len(matrix)
    if n == 0:
        raise InvalidInputError("a space must have at least one point")
    for i, row in enumerate(matrix):
        if len(row) != n:
            raise InvalidInputError(
                f"matrix is not square: row {i} has {len(row)} entries, not {n}"
            )
    exact = tuple(tuple(_exact(v, i, j) for j, v in enumerate(row)) for i, row in enumerate(matrix))
    for i in range(n):
        if exact[i][i] != 0:
            raise InvalidInputError(f"diagonal entry ({i}, {i}) is {exact[i][i]}, not 0")
        for j in range(i + 1, n):
            if exact[i][j] != exact[j][i]:
                raise InvalidInputError(
                    f"matrix is not symmetric: entry ({i}, {j}) is {exact[i][j]} "
                    f"but entry ({j}, {i}) is {exact[j][i]}"
                )
            if exact[i][j] <= 0:
                raise InvalidInputError(f"off-diagonal entry ({i}, {j}) is {exact[i][j]}, not > 0")
    return exact


def is_metric(matrix: Sequence[Sequence[Distance]]) -> bool:
    """Return whether a semimetric also satisfies the triangle inequality."""
    d = validate_semimetric(matrix)
    points = range(len(d))
    return all(d[x][y] <= d[x][z] + d[z][y] for x in points for y in points for z in points)


def metrize(matrix: Sequence[Sequence[Distance]]) -> Matrix:
    """Return the metric of Proposition 1.5, which has the same balls as ``matrix``.

    The maximum distance is added to every off-diagonal entry.
    """
    d = validate_semimetric(matrix)
    largest = max(max(row) for row in d)
    return tuple(
        tuple(value if i == j else largest + value for j, value in enumerate(row))
        for i, row in enumerate(d)
    )
