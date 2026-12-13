"""JSON cho trao đổi dữ liệu, TOML cho cấu hình.

Minh họa: json.dumps với tiếng Việt, Decimal và date (default=),
đọc số tiền thành Decimal (parse_float=), và tomllib (từ Python 3.11,
PEP 680) đọc cấu hình chỉ-đọc ở chế độ nhị phân.
"""
import json
import tempfile
import tomllib
from datetime import date
from decimal import Decimal
from pathlib import Path

bao_cao = {"thang": "2026-12", "nhom": "Vở, bút", "tong": Decimal("70000.50"),
           "lap_ngay": date(2026, 12, 10)}

try:
    json.dumps(bao_cao)
except TypeError as exc:
    print("TypeError:", exc)


def ma_hoa_them(o: object) -> str:
    """Gọi cho mọi đối tượng json không tự biết cách ghi."""
    if isinstance(o, Decimal):
        return str(o)  # chuỗi: không mất chính xác như float
    if isinstance(o, date):
        return o.isoformat()
    raise TypeError(f"không ghi được {type(o).__name__}")


print(json.dumps(bao_cao, default=ma_hoa_them))
s = json.dumps(bao_cao, default=ma_hoa_them, ensure_ascii=False, sort_keys=True)
print(s)
print("byte UTF-8:", len(s.encode()), "| với ensure_ascii=True:",
      len(json.dumps(bao_cao, default=ma_hoa_them).encode()))

# Đọc số thực thành Decimal để cộng tiền không sai số
doc = json.loads('{"a": 0.1, "b": 0.2}', parse_float=Decimal)
print("float  :", sum(json.loads('[0.1, 0.2]')), "| Decimal:", doc["a"] + doc["b"])

CAU_HINH = """\
# sonho.toml - cấu hình nhập dữ liệu (hư cấu)
chuoi = "Văn phòng phẩm Hoa Mai"
so_cua_hang = 38
bat_dau = 2026-03-01           # TOML có kiểu ngày thật

[nhap]
thu_muc = 'D:\\du_lieu\\hoa_mai'  # chuỗi nháy đơn: không xử lý \\
encoding = "utf-8-sig"
cot_bat_buoc = ["txn_id", "sold_on", "category", "amount_vnd"]

[[cua_hang]]
ma = 3
[[cua_hang]]
ma = 17
"""

with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "sonho.toml"
    p.write_text(CAU_HINH, encoding="utf-8")
    with p.open("rb") as f:  # tomllib bắt buộc mở nhị phân
        cfg = tomllib.load(f)
print("chuỗi:", cfg["chuoi"], "| số cửa hàng:", cfg["so_cua_hang"])
print("bat_dau:", repr(cfg["bat_dau"]))
print("thư mục:", cfg["nhap"]["thu_muc"], "| cửa hàng:", [c["ma"] for c in cfg["cua_hang"]])
try:
    tomllib.loads("so_cua_hang = 38\nso_cua_hang = 39\n")
except tomllib.TOMLDecodeError as exc:
    print("TOMLDecodeError:", exc)
print("ghi TOML trong thư viện chuẩn?", hasattr(tomllib, "dump"))
