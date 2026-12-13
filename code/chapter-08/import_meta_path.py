"""Góc chuyên sâu: đường đi của một câu lệnh import trong CPython.

1. Bytecode: import -> IMPORT_NAME (+ cờ lazy), from ... import -> IMPORT_FROM.
2. sys.meta_path: chuỗi finder được hỏi lần lượt.
3. Tự viết một finder "nghe lén" mọi lần import, và một finder/loader nạp module từ chuỗi.
"""
import dis
import importlib.abc
import importlib.util
import sys

print("1) Bytecode của ba dạng import:")
ma = "import json\nlazy import csv\nfrom decimal import Decimal as D\n"
for ins in dis.get_instructions(compile(ma, "<mo_dun>", "exec")):
    if ins.opname in {"IMPORT_NAME", "IMPORT_FROM", "STORE_NAME"}:
        print(f"   dòng {ins.positions.lineno}: {ins.opname:<12} {ins.argrepr}")

print("\n2) sys.meta_path:", [type(f).__name__ if not isinstance(f, type) else f.__name__
                              for f in sys.meta_path])


class NgheLen(importlib.abc.MetaPathFinder):
    """Không tự tìm gì (trả None) — chỉ ghi lại tên module được hỏi."""

    def __init__(self) -> None:
        self.da_hoi: list[str] = []

    def find_spec(self, fullname, path, target=None):
        self.da_hoi.append(fullname)
        return None


class NapTuChuoi(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Phục vụ các module 'cau_hinh_*' từ dict nguồn, không cần tệp trên đĩa."""

    NGUON = {"cau_hinh_hoa_mai": "SO_CUA_HANG = 38\nTHANH_PHO = 'Hà Nội'\n"}

    def find_spec(self, fullname, path, target=None):
        if fullname in self.NGUON:
            return importlib.util.spec_from_loader(fullname, self, origin="<bộ nhớ>")
        return None

    def exec_module(self, module) -> None:
        exec(self.NGUON[module.__name__], vars(module))


nghe = NgheLen()
sys.meta_path.insert(0, nghe)
sys.meta_path.insert(1, NapTuChuoi())

import cau_hinh_hoa_mai  # noqa: E402  — được NapTuChuoi phục vụ
import email.message     # noqa: E402  — kéo theo nhiều module con
import dis as dis_lan_hai  # noqa: E402  — đã có trong sys.modules nên finder không bị hỏi

print("\n3) cau_hinh_hoa_mai.SO_CUA_HANG =", cau_hinh_hoa_mai.SO_CUA_HANG,
      "| origin:", cau_hinh_hoa_mai.__spec__.origin)
print("   NgheLen bị hỏi", len(nghe.da_hoi), "lần; năm tên đầu:", nghe.da_hoi[:5])
print("   'dis' (đã nạp từ trước) có bị hỏi lại?", "dis" in nghe.da_hoi)
sys.meta_path.remove(nghe)
