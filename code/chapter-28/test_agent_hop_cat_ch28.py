"""Test cho lớp kiểm tra AST và bộ chạy tiến trình con của Chương 28."""
import pytest

from _hop_cat_ch28 import check_source, run_isolated


@pytest.mark.parametrize("code", [
    "import os",
    "import subprocess as sp",
    "from os import path",
    "from . import x",
    "eval('1')",
    "__import__('os')",
    "x = ().__class__",
    "open('a.txt')",
    "getattr(1, 'real')",
])
def test_dangerous_code_is_blocked(code: str) -> None:
    assert check_source(code)


@pytest.mark.parametrize("code", [
    "import math\nprint(math.sqrt(2))",
    "from decimal import Decimal\nprint(Decimal('0.1') + Decimal('0.2'))",
    "xs = [1, 2, 3]\nprint(sum(x * x for x in xs))",
])
def test_safe_code_passes(code: str) -> None:
    assert check_source(code) == []


def test_syntax_error_is_reported() -> None:
    (v,) = check_source("def f(:\n  pass")
    assert "cú pháp" in v.message


def test_run_ok_and_error() -> None:
    assert run_isolated("print(6 * 7)").stdout.strip() == "42"
    r = run_isolated("raise ValueError('x')")
    assert r.status == "error" and r.stderr_tail.startswith("ValueError")


def test_timeout_kills_infinite_loop() -> None:
    assert run_isolated("while True: pass", timeout=1.0).status == "timeout"


def test_parent_environment_is_not_leaked(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SO_NHO_API_KEY", "bi-mat")
    r = run_isolated("import os\nprint(os.environ.get('SO_NHO_API_KEY'))")
    assert r.stdout.strip() == "None"


def test_files_are_written_to_private_tempdir() -> None:
    r = run_isolated("print(open('a.txt', encoding='utf-8').read())", files={"a.txt": "xin chào"})
    assert r.stdout.strip() == "xin chào"
