"""Test cho linter tí hon của Chương 29: mỗi luật một ca dương, một ca âm."""
import pytest

from cl_linter_mini_ast import lint


def codes(src: str) -> list[str]:
    return [d.code for d in lint(src)]


@pytest.mark.parametrize(("src", "code"), [
    ("try:\n    pass\nexcept:\n    pass\n", "SN001"),
    ("def f(x=[]):\n    return x\n", "SN002"),
    ("def f(*, x={}):\n    return x\n", "SN002"),
    ("x = 1\nprint(x == None)\n", "SN003"),
    ("import os\n", "SN004"),
    ("tien_hang = float('1.5')\nprint(tien_hang)\n", "SN005"),
])
def test_rule_fires(src: str, code: str) -> None:
    assert code in codes(src)


@pytest.mark.parametrize("src", [
    "try:\n    pass\nexcept ValueError:\n    pass\n",
    "def f(x=None):\n    return x\n",
    "x = 1\nprint(x is None)\n",
    "import os\nprint(os.sep)\n",
    "from decimal import Decimal\ntien = Decimal('1.5')\nprint(tien)\n",
    "ti_le = float('0.5')\nprint(ti_le)\n",
])
def test_clean_code_has_no_diagnostics(src: str) -> None:
    assert codes(src) == []


def test_diagnostics_are_sorted_by_position() -> None:
    diags = lint("import os\ndef f(a=[]):\n    pass\n")
    assert [d.line for d in diags] == sorted(d.line for d in diags)
