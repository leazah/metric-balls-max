from __future__ import annotations

import io
import json
import subprocess
import sys

import pytest

from metric_balls_max import count_balls, lemma_space, reference
from metric_balls_max.cli import main, parse_matrix


@pytest.fixture
def run(capsys, monkeypatch):
    def invoke(*argv, stdin=""):
        monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
        status = main(argv)
        captured = capsys.readouterr()
        return status, captured.out, captured.err

    return invoke


def test_sequence(run):
    expected = "1, 3, 6, 12, 19, 30, 41, 56, 71, 90, 109, 132, 155, 182, 209, 240\n"
    assert run("sequence") == (0, expected, "")


def test_sequence_compare(run):
    status, out, _ = run("sequence", "-n", "7", "--compare", "--json")
    data = json.loads(out)
    assert status == 0
    assert data["first_difference"] == 6
    assert data["a263511_prefix"] == [1, 3, 6, 12, 19, 29, 40]
    assert "none in this range" in run("sequence", "-n", "5", "--compare")[1]


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 10, 11])
@pytest.mark.parametrize("options", [(), ("--semimetric",)])
def test_construct_output_can_be_counted(run, n, options):
    status, out, _ = run("construct", "-n", str(n), "--json", *options)
    built = json.loads(out)
    assert status == 0
    assert built["balls"] == built["maximum"]
    status, out, _ = run("count", "--json", stdin=out)
    counted = json.loads(out)
    assert status == 0
    assert counted["balls"] == built["balls"]
    assert sum(counted["profile"]) == counted["balls"]


def test_construct_table_1(run):
    data = json.loads(run("construct", "-n", "16", "--semimetric", "--json")[1])
    assert data["matrix"] == [list(row) for row in reference.TABLE_1]


def test_count_from_file(run, tmp_path):
    path = tmp_path / "space.json"
    path.write_text('[[0, 1, 5], [1, 0, "1/2"], [5, "2/4", 0]]', encoding="utf-8")
    status, out, _ = run("count", str(path))
    assert status == 0
    assert "metric: no" in out.splitlines()
    assert "distinct balls: 6 (b_3 = 6)" in out


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("", "cannot parse JSON"),
        ("[[0, 1", "cannot parse JSON"),
        ("[" * 100_000, "cannot parse JSON"),
        ("3", "list of lists"),
        ("[0, 1]", "list of lists"),
        ('{"rows": []}', "list of lists"),
        ("[]", "at least one point"),
        ("[[0, 1.5], [1.5, 0]]", "floating-point"),
        ("[[0, NaN], [NaN, 0]]", "floating-point"),
        ("[[0, true], [true, 0]]", "true is not a distance"),
        ("[[0, null], [null, 0]]", "null is not a distance"),
        ("[[0, [1]], [[1], 0]]", "is not a distance"),
        ('[[0, "1.5"], ["1.5", 0]]', "is not an integer or a fraction"),
        ('[[0, "1e999999999"], [1, 0]]', "is not an integer or a fraction"),
        ('[[0, "1/0"], ["1/0", 0]]', "zero denominator"),
        ('[[0, "' + "9" * 5000 + '"], [1, 0]]', "digits"),
        ("[[0, 1], [2, 0]]", "not symmetric"),
        ("[[0, 1]]", "not square"),
        ("[[0, -1], [-1, 0]]", "not > 0"),
    ],
)
def test_count_rejects_invalid_input(run, text, message):
    status, out, err = run("count", stdin=text)
    assert (status, out) == (2, "")
    assert err.startswith("error: ")
    assert message in err


def test_count_missing_or_binary_file(run, tmp_path):
    assert run("count", str(tmp_path / "absent.json"))[0] == 2
    binary = tmp_path / "binary.json"
    binary.write_bytes(b"\xff\xfe")
    assert run("count", str(binary))[0] == 2


def test_lemma(run):
    status, out, _ = run("lemma", "-n", "7", "--json")
    data = json.loads(out)
    assert status == 0
    assert data["balls_of_size_n_minus_1"] == data["bound"] == 6
    assert data["omitted_points"] == ["a1", "b1", "a2", "b2", "a3", "b3"]
    assert parse_matrix(out) == lemma_space(7)


@pytest.mark.parametrize("options", [(), ("--strict",)])
def test_brute(run, options):
    status, out, _ = run("brute", "-n", "4", "--json", *options)
    data = json.loads(out)
    assert status == 0
    assert data["maximum"] == data["expected"] == count_balls(data["witness"]) == 12
    assert data["ties"] is (not options)


@pytest.mark.parametrize(
    "argv",
    [
        ("sequence", "-n", "0"),
        ("construct", "-n", "0"),
        ("construct", "-n", "-2"),
        ("lemma", "-n", "4"),
        ("lemma", "-n", "1"),
        ("brute", "-n", "6"),
        ("brute", "-n", "0"),
    ],
)
def test_invalid_sizes(run, argv):
    status, out, err = run(*argv)
    assert (status, out) == (2, "")
    assert err.startswith("error: n must be") or "limited to n <= 5" in err


@pytest.mark.parametrize("argv", [(), ("unknown",), ("construct",), ("construct", "-n", "x")])
def test_usage_errors(argv, capsys):
    with pytest.raises(SystemExit) as caught:
        main(argv)
    assert caught.value.code == 2
    assert "usage:" in capsys.readouterr().err


@pytest.mark.parametrize("command", ["reproduce", "verify"])
def test_reproduce_json(run, command):
    status, out, _ = run(command, "--json")
    data = json.loads(out)
    assert status == 0
    assert data["passed"] is True
    assert len(data["checks"]) == 21
    assert all(check["passed"] for check in data["checks"])


def test_reproduce_fails_when_a_table_differs(run, monkeypatch):
    first, *rest = reference.TABLE_1
    monkeypatch.setattr(reference, "TABLE_1", ((*first[:-1], 29), *rest))
    status, out, _ = run("reproduce")
    assert status == 1
    assert "[FAIL] Table 1: distance matrix for n = 16\n       256 entries, 1 mismatches" in out
    assert out.endswith("20 of 21 checks passed\n")


def test_reproduce_fails_when_a_count_differs(run, monkeypatch):
    monkeypatch.setattr("metric_balls_max.reproduce.count_balls", lambda matrix: 1)
    status, out, _ = run("reproduce")
    assert status == 1
    assert "fails for n = 4, 6," in out


def test_construct_reports_a_failed_count(run, monkeypatch):
    monkeypatch.setattr("metric_balls_max.cli.count_balls", lambda matrix: 1)
    assert run("construct", "-n", "4")[0] == 1


def test_module_entry_point():
    result = subprocess.run(
        [sys.executable, "-m", "metric_balls_max", "sequence", "-n", "3"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode, result.stdout, result.stderr) == (0, "1, 3, 6\n", "")
