"""The README must show what the program actually prints."""

from __future__ import annotations

import doctest
import io
import re
import shlex
from pathlib import Path

import pytest

from metric_balls_max.cli import main

README = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
EXAMPLES = re.findall(
    r"```console\n\$ (?:echo '([^\n]*)' \| )?metric-balls-max ([^\n]*)\n(.*?)```",
    README,
    re.DOTALL,
)


def test_reproduction_block(capsys):
    block = re.search(
        r"<!-- reproduce:start -->\n```text\n(.*?)```\n<!-- reproduce:end -->", README, re.DOTALL
    )
    assert block is not None
    assert main(["reproduce"]) == 0
    assert capsys.readouterr().out == block[1]


def test_all_examples_are_collected():
    assert len(EXAMPLES) == README.count("```console") == 7


@pytest.mark.parametrize(("stdin", "command", "expected"), EXAMPLES)
def test_command_examples(stdin, command, expected, capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
    assert main(shlex.split(command)) == 0
    assert capsys.readouterr().out == expected


def test_python_example():
    block = re.search(r"```python\n(.*?)```", README, re.DOTALL)
    assert block is not None
    example = doctest.DocTestParser().get_doctest(block[1], {}, "README", "README.md", 0)
    assert len(example.examples) == 9
    assert doctest.DocTestRunner().run(example).failed == 0
