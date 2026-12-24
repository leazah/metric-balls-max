"""Extremal spaces of the paper.

Pairs ``(i, j)`` of points are numbered from 1 in the Step 3 functions, to match the
paper.  Returned matrices are ordinary Python tuples indexed from 0.
"""

from __future__ import annotations

from collections.abc import Iterator
from fractions import Fraction
from math import comb
from typing import Literal, TypeAlias

from .spaces import Distance, Matrix, metrize, require_points

Assignment: TypeAlias = tuple[int, int, int]

#: The three-point space {0, 1, 3} on the real line (Section 4).
THREE_POINT_SPACE: Matrix = ((0, 1, 3), (1, 0, 2), (3, 2, 0))


def step3_key(n: int, i: int, j: int) -> tuple[int, int, int]:
    """Return the key ``K(i, j) = (i, 2(j - i) mod n, j - i)``."""
    return (i, 2 * (j - i) % n, j - i)


def step3_sorted(n: int) -> list[Assignment]:
    """Return the Step 3 assignments ``(i, j, distance)`` by sorting the keys."""
    require_points(n, 4, "even")
    pairs = [
        (i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1) if j - i not in (1, n // 2)
    ]
    pairs.sort(key=lambda pair: step3_key(n, *pair))
    return [(i, j, distance) for distance, (i, j) in enumerate(pairs, start=n)]


def step3_linear(n: int) -> Iterator[Assignment]:
    """Yield the same assignments by the traversal of Proposition 2.3.

    Nothing is stored or sorted, so only constant additional space is used.
    """
    require_points(n, 4, "even")
    m = n // 2
    counter = n
    for i in range(1, n):
        for q in range(1, m):
            for difference in (q, m + q):
                if difference != 1 and i + difference <= n:
                    yield i, i + difference, counter
                    counter += 1


def even_semimetric(n: int, step3: Literal["linear", "sorted"] = "linear") -> Matrix:
    """Return the semimetric of Theorem 2.1 for even ``n >= 4``.

    Its distances are ``1, ..., N`` with ``N = binom(n, 2)``, each used for one pair.
    """
    require_points(n, 4, "even")
    m = n // 2
    largest = comb(n, 2)
    d = [[0] * n for _ in range(n)]

    def assign(i: int, j: int, distance: int) -> None:
        d[i - 1][j - 1] = d[j - 1][i - 1] = distance

    for i in range(1, n):
        assign(i, i + 1, i)
    for i in range(1, m + 1):
        assign(i, i + m, largest - m + i)
    for i, j, distance in step3_linear(n) if step3 == "linear" else step3_sorted(n):
        assign(i, j, distance)
    return tuple(tuple(row) for row in d)


def antipodal_gap(base: Matrix, i: int) -> tuple[Distance, Distance]:
    """Return ``(A_i, F_i)`` of Theorem 3.2 for the point with 0-based index ``i``.

    ``F_i`` is the distance to the antipode and ``A_i`` the largest other distance.
    """
    q = len(base)
    antipode = (i + q // 2) % q
    others = max(base[i][j] for j in range(q) if j != antipode)
    return others, base[i][antipode]


def adjoined_distances(base: Matrix) -> tuple[Distance, ...]:
    """Choose the distances ``c_1, ..., c_q`` from the new point in Theorem 3.2.

    The paper only asks for distinct values with ``A_i < c_i < F_i`` that avoid the
    distances of ``base``.  Here ``c_i = A_i + k/(q + 1)`` with the least ``k >= 1``
    giving an unused value.  For the integer matrices of :func:`even_semimetric` some
    ``k <= q`` always works: these values lie strictly between consecutive integers
    and at most ``q - 1`` of them are already taken.
    """
    q = len(base)
    used: set[Distance] = {value for row in base for value in row}
    chosen: list[Distance] = []
    for i in range(q):
        lower, upper = antipodal_gap(base, i)
        candidates = (lower + Fraction(k, q + 1) for k in range(1, q + 1))
        value = next(c for c in candidates if c < upper and c not in used)
        used.add(value)
        chosen.append(value)
    return tuple(chosen)


def odd_semimetric(n: int) -> Matrix:
    """Return the semimetric of Theorem 3.2 for odd ``n >= 5``; the last point is ``z``."""
    require_points(n, 5, "odd")
    base = even_semimetric(n - 1)
    extra = adjoined_distances(base)
    return (*((*row, c) for row, c in zip(base, extra, strict=True)), (*extra, 0))


def extremal_semimetric(n: int) -> Matrix:
    """Return an ``n``-point semimetric with b_n distinct balls, for any ``n >= 1``."""
    require_points(n, 1)
    if n == 1:
        return ((0,),)
    if n == 2:
        return ((0, 1), (1, 0))
    if n == 3:
        return THREE_POINT_SPACE
    return odd_semimetric(n) if n % 2 else even_semimetric(n)


def extremal_metric(n: int) -> Matrix:
    """Return an ``n``-point metric with b_n distinct balls, for any ``n >= 1``.

    For ``n <= 3`` the small spaces are metric already.  For ``n >= 4`` this is
    Proposition 1.5 applied to :func:`extremal_semimetric`.
    """
    space = extremal_semimetric(n)
    return space if n <= 3 else metrize(space)


def lemma_space(n: int) -> Matrix:
    """Return the sharpness example of Lemma 3.1 for odd ``n >= 3``.

    The points are ordered ``a_1, b_1, ..., a_m, b_m, c``.
    """
    require_points(n, 3, "odd")
    d: list[list[Distance]] = [[int(i != j) for j in range(n)] for i in range(n)]
    for a in range(0, n - 1, 2):
        d[a][a + 1] = d[a + 1][a] = 2
    d[0][n - 1] = d[n - 1][0] = Fraction(3, 2)
    return tuple(tuple(row) for row in d)
