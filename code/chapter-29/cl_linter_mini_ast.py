"""Linter tí hon bằng `ast`: hiểu ruff/flake8 làm gì bên dưới.

Năm luật, đặt mã giống phong cách ruff (nhưng là luật của riêng ví dụ này):
  SN001 bare `except:`            SN002 tham số mặc định là list/dict/set
  SN003 so sánh `== None`         SN004 import không dùng tới
  SN005 dùng float cho tiền (tên biến chứa 'tien'/'gia'/'vnd')
"""
from __future__ import annotations

import ast
from dataclasses import dataclass

SOURCE = '''\
import os
import json
from decimal import Decimal


def nhap_don(dong, cache={}):
    try:
        gia_vnd = float(dong["gia"])
    except:
        return None
    if cache.get(dong["id"]) == None:
        cache[dong["id"]] = Decimal(dong["gia"])
    return json.dumps({"gia": gia_vnd})
'''


@dataclass(frozen=True, order=True)
class Diagnostic:
    line: int
    col: int
    code: str
    message: str


class MiniLinter(ast.NodeVisitor):
    MONEY_HINTS = ("tien", "gia", "vnd")

    def __init__(self) -> None:
        self.diags: list[Diagnostic] = []
        self.imported: dict[str, ast.AST] = {}
        self.used: set[str] = set()

    def report(self, node: ast.AST, code: str, msg: str) -> None:
        self.diags.append(Diagnostic(node.lineno, node.col_offset + 1, code, msg))

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None:
            self.report(node, "SN001", "bare `except:` nuốt cả KeyboardInterrupt")
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        for default in node.args.defaults + node.args.kw_defaults:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                self.report(default, "SN002", "giá trị mặc định khả biến dùng chung giữa các lần gọi")
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        for op, right in zip(node.ops, node.comparators):
            if isinstance(op, (ast.Eq, ast.NotEq)) and isinstance(right, ast.Constant) \
                    and right.value is None:
                self.report(node, "SN003", "dùng `is None` thay cho `== None`")
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        call = node.value
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "float":
            for target in node.targets:
                if isinstance(target, ast.Name) and any(h in target.id for h in self.MONEY_HINTS):
                    self.report(node, "SN005", f"`{target.id}` là tiền: dùng Decimal, không dùng float")
        self.generic_visit(node)

    def visit_Import(self, node: ast.Import) -> None:
        for a in node.names:
            self.imported[(a.asname or a.name).split(".")[0]] = node

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        for a in node.names:
            self.imported[a.asname or a.name] = node

    def visit_Name(self, node: ast.Name) -> None:
        self.used.add(node.id)

    def finish(self) -> list[Diagnostic]:
        for name, node in self.imported.items():
            if name not in self.used:
                self.report(node, "SN004", f"`{name}` được import nhưng không dùng")
        return sorted(self.diags)


def lint(source: str) -> list[Diagnostic]:
    linter = MiniLinter()
    linter.visit(ast.parse(source))
    return linter.finish()


if __name__ == "__main__":
    for d in lint(SOURCE):
        print(f"nhap.py:{d.line}:{d.col}: {d.code} {d.message}")
    print(f"Tìm thấy {len(lint(SOURCE))} lỗi.")
