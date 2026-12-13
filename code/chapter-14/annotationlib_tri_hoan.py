"""Annotation trì hoãn (từ Python 3.14, PEP 649/749) và module annotationlib.

Annotation không còn được tính lúc `def`; CPython sinh hàm __annotate__ và chỉ
gọi nó khi có người hỏi. Ví dụ đếm số lần biểu thức annotation thực sự chạy.
"""
import dis
from annotationlib import Format, get_annotations

dem = 0


def kieu_dat_tien(ten: str) -> type:
    """Một "kiểu" có tác dụng phụ để biết lúc nào annotation được tính."""
    global dem
    dem += 1
    return int


def tong(a: kieu_dat_tien("a"), b: CuaHang) -> kieu_dat_tien("ret"):  # CuaHang chưa có!
    return a + b


print("1. sau def, số lần tính annotation:", dem)
print("2. Format.STRING   :", get_annotations(tong, format=Format.STRING))
print("   (dem =", dem, ")")
fr = get_annotations(tong, format=Format.FORWARDREF)
print("3. Format.FORWARDREF: b ->", type(fr["b"]).__name__, repr(fr["b"].__forward_arg__),
      "| dem =", dem)
try:
    get_annotations(tong)  # Format.VALUE: tính thật -> CuaHang chưa định nghĩa
except NameError as e:
    print("4. Format.VALUE    :", type(e).__name__, "-", e)


class CuaHang:
    ma: int
    ten: str


print("5. sau khi có CuaHang:", get_annotations(tong))
print("   dem =", dem, "(lần VALUE lỗi ở bước 4 không được lưu đệm)")
get_annotations(tong)
print("   hỏi lại lần nữa: dem =", dem, "(kết quả đã lưu đệm trong __annotations__)")
print("6. __annotate__ là:", type(tong.__annotate__).__name__,
      "| CuaHang.__annotations__:", CuaHang.__annotations__)

print("7. Bytecode tạo hàm: annotation đi kèm như một hàm con")
src = "def f(a: int) -> str: ..."
for ins in dis.get_instructions(compile(src, "<demo>", "exec")):
    if ins.opname in ("MAKE_FUNCTION", "SET_FUNCTION_ATTRIBUTE", "STORE_NAME"):
        print(f"   {ins.opname:<24} {ins.argrepr}")

print("8. So với `from __future__ import annotations` (PEP 563):")
ns: dict = {}
exec("from __future__ import annotations\ndef g(x: KhongTonTai) -> int: ...", ns)
print("   g.__annotations__ =", ns["g"].__annotations__)
