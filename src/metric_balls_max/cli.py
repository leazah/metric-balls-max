"""Command line interface.

Exit status: 0 on success, 1 when a check fails, 2 on invalid input.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Sequence
from dataclasses import asdict
from fractions import Fraction

from .balls import ball_profile, balls, count_balls
from .bruteforce import brute_force
from .constructions import extremal_metric, extremal_semimetric, lemma_space
from .formulas import A263511_PREFIX, max_balls
from .reproduce import PAPER, render_report, run_checks
from .spaces import (
    Distance,
    InvalidInputError,
    Matrix,
    is_metric,
    require_points,
    validate_semimetric,
)

_NUMBER = re.compile(r"[+-]?[0-9]+(/[0-9]+)?")


def _json_distance(value: Distance) -> int | str:
    return value if isinstance(value, int) else str(value)


def _json_matrix(matrix: Matrix) -> list[list[int | str]]:
    return [[_json_distance(value) for value in row] for row in matrix]


def _format_matrix(matrix: Matrix) -> str:
    width = max(len(str(value)) for row in matrix for value in row)
    return "\n".join(" ".join(f"{value!s:>{width}}" for value in row) for row in matrix)


def _join(values: Sequence[int]) -> str:
    return ", ".join(map(str, values))


def _emit(args: argparse.Namespace, data: dict[str, object], text: str) -> None:
    print(json.dumps(data) if args.json else text)


def _parse_entry(value: object) -> Distance:
    if isinstance(value, str):
        if not _NUMBER.fullmatch(value):
            raise InvalidInputError(f'{value!r} is not an integer or a fraction such as "3/2"')
        try:
            return Fraction(value)
        except ZeroDivisionError:
            raise InvalidInputError(f"{value!r} has a zero denominator") from None
    if isinstance(value, float):
        raise InvalidInputError(
            f'{value!r} is a floating-point number; write it as a fraction string such as "3/2"'
        )
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidInputError(f"{json.dumps(value)} is not a distance")
    return value


def parse_matrix(text: str) -> Matrix:
    """Parse a JSON distance matrix, or the JSON object printed by ``construct --json``."""
    try:
        data = json.loads(text)
    except (ValueError, RecursionError) as error:
        raise InvalidInputError(f"cannot parse JSON: {error}") from None
    if isinstance(data, dict):
        data = data.get("matrix")
    if not isinstance(data, list) or not all(isinstance(row, list) for row in data):
        raise InvalidInputError("expected a JSON list of lists")
    try:
        return validate_semimetric([[_parse_entry(value) for value in row] for row in data])
    except InvalidInputError:
        raise
    except ValueError as error:  # an integer string beyond the interpreter's digit limit
        raise InvalidInputError(str(error)) from None


def _sequence(args: argparse.Namespace) -> int:
    require_points(args.n, 1)
    values = [max_balls(n) for n in range(1, args.n + 1)]
    data: dict[str, object] = {"n": args.n, "sequence": values}
    if not args.compare:
        _emit(args, data, _join(values))
        return 0
    prefix = A263511_PREFIX[: args.n]
    first = next((n for n, c in enumerate(prefix, start=1) if values[n - 1] != c), None)
    data |= {"a263511_prefix": list(prefix), "first_difference": first}
    lines = [" n   b_n  A263511"]
    for n, value in enumerate(values, start=1):
        conjectured = str(prefix[n - 1]) if n <= len(prefix) else "-"
        lines.append(f"{n:>2} {value:>5} {conjectured:>8}")
    lines.append(f"first difference: {f'n = {first}' if first else 'none in this range'}")
    _emit(args, data, "\n".join(lines))
    return 0


def _construct(args: argparse.Namespace) -> int:
    n: int = args.n
    matrix = extremal_semimetric(n) if args.semimetric else extremal_metric(n)
    count = count_balls(matrix)
    kind = "semimetric" if args.semimetric else "metric"
    data: dict[str, object] = {
        "n": n,
        "kind": kind,
        "matrix": _json_matrix(matrix),
        "balls": count,
        "maximum": max_balls(n),
    }
    text = f"{_format_matrix(matrix)}\n\n{kind}, {n} points, {count} distinct balls"
    _emit(args, data, f"{text} (b_{n} = {max_balls(n)})")
    return 0 if count == max_balls(n) else 1


def _count(args: argparse.Namespace) -> int:
    try:
        if args.file == "-":
            text = sys.stdin.read()
        else:
            with open(args.file, encoding="utf-8") as stream:
                text = stream.read()
    except (OSError, UnicodeDecodeError) as error:
        raise InvalidInputError(f"cannot read {args.file}: {error}") from None
    matrix = parse_matrix(text)
    n = len(matrix)
    count, profile, metric = count_balls(matrix), ball_profile(matrix), is_metric(matrix)
    data: dict[str, object] = {
        "n": n,
        "semimetric": True,
        "metric": metric,
        "balls": count,
        "maximum": max_balls(n),
        "profile": list(profile),
    }
    lines = [
        f"points: {n}",
        "semimetric: yes",
        f"metric: {'yes' if metric else 'no'}",
        f"distinct balls: {count} (b_{n} = {max_balls(n)})",
        f"balls by size 1..{n}: {_join(profile)}",
    ]
    _emit(args, data, "\n".join(lines))
    return 0


def _lemma(args: argparse.Namespace) -> int:
    n: int = args.n
    matrix = lemma_space(n)
    large = [ball for ball in balls(matrix) if len(ball) == n - 1]
    omitted = sorted(x for ball in large for x in set(range(n)) - ball)
    names = [f"{letter}{i}" for i in range(1, n // 2 + 1) for letter in "ab"] + ["c"]
    data: dict[str, object] = {
        "n": n,
        "points": names,
        "matrix": _json_matrix(matrix),
        "balls_of_size_n_minus_1": len(large),
        "bound": n - 1,
        "omitted_points": [names[x] for x in omitted],
    }
    text = (
        f"points: {', '.join(names)}\n{_format_matrix(matrix)}\n\n"
        f"balls of size {n - 1}: {len(large)} (bound {n - 1})\n"
        f"omitted points: {', '.join(names[x] for x in omitted)}"
    )
    _emit(args, data, text)
    return 0 if len(large) == n - 1 else 1


def _brute(args: argparse.Namespace) -> int:
    result = brute_force(args.n, ties=False if args.strict else None)
    expected = max_balls(result.n)
    data: dict[str, object] = {
        "n": result.n,
        "ties": result.ties,
        "orders": result.orders,
        "maximum": result.maximum,
        "expected": expected,
        "max_profile": list(result.max_profile),
        "witness": _json_matrix(result.witness),
    }
    kind = "with ties" if result.ties else "without ties, up to symmetry"
    text = (
        f"orders examined: {result.orders} ({kind})\n"
        f"maximum number of balls: {result.maximum} (b_{result.n} = {expected})\n"
        f"maximum for each size 1..{result.n}: {_join(result.max_profile)}\n"
        f"a space attaining it:\n{_format_matrix(result.witness)}"
    )
    _emit(args, data, text)
    return 0 if result.maximum == expected else 1


def _reproduce(args: argparse.Namespace) -> int:
    checks = run_checks()
    passed = all(check.passed for check in checks)
    data: dict[str, object] = {
        "paper": PAPER,
        "passed": passed,
        "checks": [asdict(check) for check in checks],
    }
    _emit(args, data, render_report(checks))
    return 0 if passed else 1


def build_parser() -> argparse.ArgumentParser:
    """Return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="metric-balls-max",
        description=f"Maximum number of distinct balls in finite metric spaces ({PAPER}).",
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="print JSON instead of text")
    commands = parser.add_subparsers(dest="command", required=True)

    sequence = commands.add_parser("sequence", parents=[common], help="print b_1, ..., b_N")
    sequence.add_argument("-n", type=int, default=16, metavar="N", help="last index (default 16)")
    sequence.add_argument("--compare", action="store_true", help="compare with OEIS A263511")
    sequence.set_defaults(run=_sequence)

    construct = commands.add_parser("construct", parents=[common], help="print an extremal space")
    construct.add_argument("-n", type=int, required=True, metavar="N", help="number of points")
    construct.add_argument(
        "--semimetric", action="store_true", help="print the semimetric before Proposition 1.5"
    )
    construct.set_defaults(run=_construct)

    count = commands.add_parser("count", parents=[common], help="count balls of a distance matrix")
    count.add_argument("file", nargs="?", default="-", help="JSON file, or - for standard input")
    count.set_defaults(run=_count)

    lemma = commands.add_parser("lemma", parents=[common], help="sharpness example of Lemma 3.1")
    lemma.add_argument("-n", type=int, default=5, metavar="N", help="odd number (default 5)")
    lemma.set_defaults(run=_lemma)

    brute = commands.add_parser("brute", parents=[common], help="exhaustive maximum for n <= 5")
    brute.add_argument("-n", type=int, required=True, metavar="N", help="number of points")
    brute.add_argument("--strict", action="store_true", help="skip orders with ties")
    brute.set_defaults(run=_brute)

    reproduce = commands.add_parser(
        "reproduce", aliases=["verify"], parents=[common], help="run every check against the paper"
    )
    reproduce.set_defaults(run=_reproduce)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line interface and return the exit status."""
    args = build_parser().parse_args(argv)
    try:
        status: int = args.run(args)
    except InvalidInputError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return status
