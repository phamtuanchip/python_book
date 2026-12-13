"""Module phụ trợ Chương 28: kiểm tra AST và chạy code trong tiến trình con có giới hạn.

ĐÂY KHÔNG PHẢI SANDBOX THẬT. Nó là hai lớp phòng thủ "rẻ" đặt TRƯỚC sandbox thật
(container, gVisor, Firecracker, WebAssembly). Xem Góc chuyên sâu của chương.
"""
from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

# Chỉ cho phép một danh sách module nhỏ, đủ để tính toán số liệu.
ALLOWED_IMPORTS = frozenset({"csv", "decimal", "statistics", "math", "json", "datetime",
                             "collections", "itertools", "unicodedata"})
# Tên hàm built-in mở cửa ra ngoài hoặc cho phép tự sinh code.
BLOCKED_NAMES = frozenset({"eval", "exec", "compile", "__import__", "open", "input",
                           "getattr", "setattr", "delattr", "globals", "locals", "vars",
                           "breakpoint", "help", "memoryview"})


@dataclass(frozen=True)
class Violation:
    line: int
    message: str


class _Checker(ast.NodeVisitor):
    def __init__(self) -> None:
        self.violations: list[Violation] = []

    def _add(self, node: ast.AST, msg: str) -> None:
        self.violations.append(Violation(getattr(node, "lineno", 0), msg))

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            root = alias.name.split(".")[0]
            if root not in ALLOWED_IMPORTS:
                self._add(node, f"import '{alias.name}' không nằm trong danh sách cho phép")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        root = (node.module or "").split(".")[0]
        if node.level or root not in ALLOWED_IMPORTS:
            name = "." * node.level + (node.module or "")
            self._add(node, f"from '{name}' import ... không được phép")
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        # Chặn mọi thuộc tính dạng __x__ (đường thoát kinh điển: ().__class__.__base__...).
        if node.attr.startswith("_"):
            self._add(node, f"truy cập thuộc tính '{node.attr}' bị chặn")
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        if node.id in BLOCKED_NAMES or node.id.startswith("__"):
            self._add(node, f"dùng tên '{node.id}' bị chặn")
        self.generic_visit(node)


def check_source(source: str) -> list[Violation]:
    """Trả về danh sách vi phạm; rỗng nghĩa là qua được lớp kiểm tra tĩnh."""
    try:
        tree = ast.parse(source, mode="exec")
    except SyntaxError as e:
        return [Violation(e.lineno or 0, f"lỗi cú pháp: {e.msg}")]
    checker = _Checker()
    checker.visit(tree)
    return checker.violations


@dataclass(frozen=True)
class RunResult:
    status: str          # "ok" | "error" | "timeout"
    stdout: str
    stderr_tail: str


def _limit_resources() -> None:  # pragma: no cover - chỉ chạy trên Unix, trong tiến trình con
    import resource
    limits = [
        (resource.RLIMIT_CPU, 5),               # 5 giây CPU (timeout đồng hồ đến trước)
        (resource.RLIMIT_AS, 512 * 2**20),      # 512 MiB bộ nhớ ảo (macOS có thể từ chối)
        (resource.RLIMIT_FSIZE, 2**20),         # ghi file tối đa 1 MiB
        (resource.RLIMIT_NPROC, 0),             # không fork thêm tiến trình
    ]
    for kind, value in limits:
        try:
            resource.setrlimit(kind, (value, value))
        except (ValueError, OSError):
            pass  # hệ điều hành không hỗ trợ giới hạn này: bỏ qua, các lớp khác vẫn còn


def resource_limits_supported() -> bool:
    """Module `resource` chỉ có trên Unix (Linux, macOS)."""
    try:
        import resource  # noqa: F401
    except ImportError:
        return False
    return True


def run_isolated(source: str, *, timeout: float = 2.0, max_output: int = 2_000,
                 files: dict[str, str] | None = None) -> RunResult:
    """Chạy `source` trong tiến trình con `python -I`, thư mục tạm riêng, env tối thiểu."""
    with tempfile.TemporaryDirectory(prefix="tro_ly_") as tmp:
        workdir = Path(tmp)
        for name, content in (files or {}).items():
            (workdir / name).write_text(content, encoding="utf-8")
        script = workdir / "ai_code.py"
        script.write_text(source, encoding="utf-8")
        env = {"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "PYTHONHASHSEED": "0"}
        if os.name == "nt":  # Windows cần SYSTEMROOT để khởi động tiến trình
            env["SYSTEMROOT"] = os.environ.get("SYSTEMROOT", r"C:\Windows")
        kwargs: dict = {}
        if resource_limits_supported():
            kwargs["preexec_fn"] = _limit_resources
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-X", "utf8", script.name],
                cwd=workdir, env=env, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=timeout,
                stdin=subprocess.DEVNULL, **kwargs,
            )
        except subprocess.TimeoutExpired:
            return RunResult("timeout", "", f"quá {timeout:g} giây, tiến trình bị dừng")
        out = proc.stdout
        if len(out) > max_output:
            out = out[:max_output] + f"\n...[cắt bớt, tổng {len(proc.stdout):,} ký tự]"
        tail = proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else ""
        return RunResult("ok" if proc.returncode == 0 else "error", out, tail)
