"""Một dự án Python tối giản trông như thế nào, và pyproject.toml chứa gì?

Dựng cấu trúc thư mục kiểu "src layout" trong thư mục tạm, in cây thư mục,
rồi đọc pyproject.toml bằng tomllib (thư viện chuẩn, từ Python 3.11).
"""
import tempfile
import tomllib
from pathlib import Path

PYPROJECT = """\
[project]
name = "so-nho"
version = "0.1.0"
description = "Cộng doanh thu cho chuỗi văn phòng phẩm"
requires-python = ">=3.15"
dependencies = []

[dependency-groups]
dev = ["pytest>=9"]

[project.scripts]
so-nho = "so_nho.cli:main"
"""

FILES = {
    "pyproject.toml": PYPROJECT,
    ".python-version": "3.15\n",
    "README.md": "# Sổ nhỏ\n",
    "src/so_nho/__init__.py": "",
    "src/so_nho/cli.py": "def main() -> None:\n    print('Sổ nhỏ chào bạn')\n",
    "tests/test_cli.py": "def test_placeholder() -> None:\n    assert True\n",
}

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "so-nho"
    for rel, content in FILES.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    print("so-nho/")
    for path in sorted(root.rglob("*")):
        depth = len(path.relative_to(root).parts)
        print("    " * depth + path.name + ("/" if path.is_dir() else ""))

    with (root / "pyproject.toml").open("rb") as f:  # tomllib bắt buộc mở dạng nhị phân
        meta = tomllib.load(f)

project = meta["project"]
print("\nTên gói      :", project["name"], project["version"])
print("Cần Python   :", project["requires-python"])
print("Lệnh CLI     :", ", ".join(f"{k} -> {v}" for k, v in project["scripts"].items()))
print("Nhóm dev     :", meta["dependency-groups"]["dev"])
