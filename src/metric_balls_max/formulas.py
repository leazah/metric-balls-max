"""The extremal values b_n and the bounds they are built from."""

from __future__ import annotations

from .spaces import require_points

#: First 16 values b_1, ..., b_16 as printed in Section 4 of the paper.
PAPER_SEQUENCE = (1, 3, 6, 12, 19, 30, 41, 56, 71, 90, 109, 132, 155, 182, 209, 240)

#: Terms of OEIS A263511 as quoted in Conjecture 1.4 of the paper.
A263511_PREFIX = (1, 3, 6, 12, 19, 29, 40)


def max_balls(n: int) -> int:
    """Return b_n, the maximum number of distinct balls in an n-point metric space."""
    require_points(n, 1)
    if n <= 3:
        return (1, 3, 6)[n - 1]
    return n * n - n - n % 2


def profile_bounds(n: int) -> tuple[int, ...]:
    """Return the upper bounds for ``(a_1, ..., a_n)`` used in the paper.

    ``a_n = 1``, ``a_1 = n``, ``a_2 <= n - 1`` for ``n >= 3``, ``a_{n-1} <= n - 1``
    for odd ``n >= 3`` (Lemma 3.1), and ``a_k <= n`` otherwise.
    """
    require_points(n, 1)
    bounds = [n] * n
    if n >= 3:
        bounds[1] = n - 1
        if n % 2:
            bounds[n - 2] = n - 1
    bounds[n - 1] = 1
    return tuple(bounds)
