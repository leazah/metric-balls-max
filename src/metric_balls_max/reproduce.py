"""Every check of the package against the paper, collected in one report."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from itertools import combinations, product
from math import comb

from . import reference
from .balls import ball_profile, balls, count_balls, distance_order
from .bruteforce import brute_force
from .constructions import (
    THREE_POINT_SPACE,
    adjoined_distances,
    antipodal_gap,
    even_semimetric,
    extremal_metric,
    extremal_semimetric,
    lemma_space,
    step3_key,
    step3_linear,
    step3_sorted,
)
from .formulas import A263511_PREFIX, PAPER_SEQUENCE, max_balls, profile_bounds
from .spaces import Matrix, is_metric, metrize

PAPER = "arXiv:2612.38716v1"
EVEN = range(4, 41, 2)
ODD = range(5, 42, 2)


@dataclass(frozen=True)
class Check:
    """Outcome of one comparison with the paper."""

    source: str
    claim: str
    passed: bool
    detail: str


def _join(values: Iterable[object]) -> str:
    return ", ".join(map(str, values))


def _for_all(source: str, claim: str, ns: range, holds: Callable[[int], bool]) -> Check:
    failures = [n for n in ns if not holds(n)]
    scope = f"n = {ns[0]}, {ns[1]}, ..., {ns[-1]}"
    detail = f"fails for n = {_join(failures)}" if failures else f"holds for {scope}"
    return Check(source, claim, not failures, detail)


def _sequence() -> Check:
    computed = tuple(max_balls(n) for n in range(1, len(PAPER_SEQUENCE) + 1))
    return Check("Section 4", "first 16 values of b_n", computed == PAPER_SEQUENCE, _join(computed))


def _conjecture() -> Check:
    # Uses counted balls, so the counterexample does not rest on the formula for b_n.
    counts = [count_balls(extremal_metric(n)) for n in range(1, len(A263511_PREFIX) + 1)]
    differing = [n for n, c in enumerate(counts, start=1) if c != A263511_PREFIX[n - 1]]
    first = differing[0] if differing else None
    passed = first == 6 and counts[5] == 30 and A263511_PREFIX[5] == 29
    detail = (
        f"first difference at n = {first}: {counts[first - 1]} balls against "
        f"{A263511_PREFIX[first - 1]}"
        if first
        else "no difference found"
    )
    return Check("Conjecture 1.4", "a 6-point metric space exceeds A263511(6) = 29", passed, detail)


def _small_metrization() -> Check:
    spaces = 0
    non_metric = 0
    failures = 0
    for a, b, c, d, e, f in product((1, 2, 5), repeat=6):
        space = ((0, a, b, c), (a, 0, d, e), (b, d, 0, f), (c, e, f, 0))
        metric = metrize(space)
        spaces += 1
        non_metric += not is_metric(space)
        failures += not is_metric(metric) or balls(metric) != balls(space)
    return Check(
        "Proposition 1.5",
        "M + d is a metric with the same balls (4 points, distances in {1, 2, 5})",
        failures == 0 and non_metric > 0,
        f"{spaces} semimetrics, {non_metric} of them not metric, {failures} failures",
    )


def _extremal_metrization(n: int) -> bool:
    space, metric = extremal_semimetric(n), extremal_metric(n)
    return is_metric(metric) and balls(metric) == balls(space)


def _uses_each_distance_once(n: int) -> bool:
    d = even_semimetric(n)
    values = sorted(d[i][j] for i, j in combinations(range(n), 2))
    return values == list(range(1, comb(n, 2) + 1))


def _step3_agrees(n: int) -> bool:
    return step3_sorted(n) == list(step3_linear(n)) and (
        even_semimetric(n, step3="sorted") == even_semimetric(n, step3="linear")
    )


def _only_coincidence(n: int) -> bool:
    d = even_semimetric(n)
    centres: dict[frozenset[int], list[int]] = {}
    for r in range(n):
        order = distance_order(d, r)
        for k in range(1, n):
            centres.setdefault(frozenset(order[:k]), []).append(r)
    shared = {ball: rs for ball, rs in centres.items() if len(rs) > 1}
    return shared == {frozenset({0, 1}): [0, 1]}


def _table_1() -> Check:
    computed = even_semimetric(reference.REFERENCE_N)
    wrong = sum(
        computed[i][j] != reference.TABLE_1[i][j]
        for i in range(reference.REFERENCE_N)
        for j in range(reference.REFERENCE_N)
    )
    return Check(
        "Table 1", "distance matrix for n = 16", wrong == 0, f"256 entries, {wrong} mismatches"
    )


def _table_2() -> Check:
    d = even_semimetric(reference.REFERENCE_N)
    computed = [tuple(x + 1 for x in distance_order(d, r)) for r in range(reference.REFERENCE_N)]
    wrong = sum(row != printed for row, printed in zip(computed, reference.TABLE_2, strict=True))
    return Check(
        "Table 2", "points ordered by distance, n = 16", wrong == 0, f"16 rows, {wrong} mismatches"
    )


def _step3_keys() -> Check:
    n = reference.REFERENCE_N
    computed = [(i, j, step3_key(n, i, j), distance) for i, j, distance in step3_linear(n)]
    printed = [tuple(row) for row in reference.STEP3_KEYS]
    return Check(
        "Appendix A",
        "Step 3 keys and distances for n = 16",
        computed == printed,
        f"{len(printed)} printed lines, {len(computed)} computed, "
        + ("identical in order" if computed == printed else "different"),
    )


def _attains_maximum(n: int) -> bool:
    return count_balls(extremal_metric(n)) == max_balls(n)


def _attains_profile(n: int) -> bool:
    return ball_profile(extremal_metric(n)) == profile_bounds(n)


def _adjoined_distances_valid(n: int) -> bool:
    base = even_semimetric(n - 1)
    chosen = adjoined_distances(base)
    gaps = [antipodal_gap(base, i) for i in range(n - 1)]
    between = all(low < c < high for c, (low, high) in zip(chosen, gaps, strict=True))
    return between and len(set(chosen)) == n - 1 and not set(chosen) & {v for r in base for v in r}


def _lemma_sharp(n: int) -> bool:
    return ball_profile(lemma_space(n))[n - 2] == n - 1


def _small_cases() -> Check:
    counts = [count_balls(extremal_metric(n)) for n in (1, 2)] + [count_balls(THREE_POINT_SPACE)]
    on_the_line = THREE_POINT_SPACE == ((0, 1, 3), (1, 0, 2), (3, 2, 0))
    passed = counts == [1, 3, 6] and is_metric(THREE_POINT_SPACE) and on_the_line
    return Check("Section 4", "b_1, b_2, and {0, 1, 3} in R", passed, f"{_join(counts)} balls")


def _three_points() -> Check:
    # Values 1, 2, 3 realise all 13 weak orders of the three distances.
    types: set[tuple[int, ...]] = set()
    six = 0
    failures = 0
    for a, b, c in product((1, 2, 3), repeat=3):
        distances = (a, b, c)
        types.add(tuple(sorted(set(distances)).index(v) for v in distances))
        space: Matrix = ((0, a, b), (a, 0, c), (b, c, 0))
        has_six = count_balls(space) == 6
        six += has_six
        failures += has_six != (distances.count(max(distances)) == 1)
    return Check(
        "Section 4",
        "3 points: 6 balls iff the diameter is attained by one pair",
        failures == 0 and len(types) == 13,
        f"{len(types)} ordinal types, 27 matrices, {six} with 6 balls, {failures} failures",
    )


def _brute_force(n: int) -> Check:
    result = brute_force(n)
    passed = result.maximum == max_balls(n) and result.max_profile == profile_bounds(n)
    kind = "weak orders" if result.ties else "strict orders up to symmetry"
    if result.ties:
        strict = brute_force(n, ties=False)
        passed = passed and (strict.maximum, strict.max_profile) == (
            result.maximum,
            result.max_profile,
        )
    return Check(
        "Exhaustive search",
        f"b_{n} = {max_balls(n)} and the bounds on a_k",
        passed,
        f"{result.orders} {kind}: maximum {result.maximum}, max a_k = {_join(result.max_profile)}",
    )


def run_checks() -> list[Check]:
    """Run all checks, in the order of the report."""
    both = range(4, 42)
    return [
        _sequence(),
        _conjecture(),
        _small_metrization(),
        _for_all(
            "Proposition 1.5",
            "same for the extremal semimetrics",
            both,
            _extremal_metrization,
        ),
        _for_all(
            "Theorem 2.1",
            "distances 1, ..., binom(n, 2) are used once each",
            EVEN,
            _uses_each_distance_once,
        ),
        _for_all(
            "Proposition 2.3",
            "sorted and linear Step 3 agree",
            EVEN,
            _step3_agrees,
        ),
        _table_1(),
        _table_2(),
        _step3_keys(),
        _for_all("Theorem 2.1", "n^2 - n distinct balls, n even", EVEN, _attains_maximum),
        _for_all(
            "Theorem 2.1",
            "a_1 = n, a_2 = n - 1, a_k = n for 3 <= k <= n - 1, a_n = 1",
            EVEN,
            _attains_profile,
        ),
        _for_all(
            "Theorem 2.1",
            "{x_1, x_2} is the only proper ball with two centres",
            EVEN,
            _only_coincidence,
        ),
        _for_all(
            "Lemma 3.1",
            "example with n - 1 balls of size n - 1, n odd",
            range(3, 42, 2),
            _lemma_sharp,
        ),
        _for_all(
            "Theorem 3.2",
            "A_i < c_i < F_i, distinct and unused",
            ODD,
            _adjoined_distances_valid,
        ),
        _for_all("Theorem 3.2", "n^2 - n - 1 distinct balls, n odd", ODD, _attains_maximum),
        _for_all(
            "Theorem 3.2",
            "a_2 = a_{n-1} = n - 1, a_k = n for 3 <= k <= n - 2",
            ODD,
            _attains_profile,
        ),
        _small_cases(),
        _three_points(),
        *(_brute_force(n) for n in (3, 4, 5)),
    ]


def render_report(checks: list[Check]) -> str:
    """Format the checks as plain text."""
    lines = [f"Reproduction of {PAPER}", ""]
    for check in checks:
        lines.append(f"[{'PASS' if check.passed else 'FAIL'}] {check.source}: {check.claim}")
        lines.append(f"       {check.detail}")
    passed = sum(check.passed for check in checks)
    lines += ["", f"{passed} of {len(checks)} checks passed"]
    return "\n".join(lines)
