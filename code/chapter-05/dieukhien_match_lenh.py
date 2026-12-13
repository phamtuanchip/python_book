"""Structural pattern matching: match/case (PEP 634, Python 3.10).

Công cụ của Lan nhận "lệnh" ở nhiều dạng: danh sách token từ dòng lệnh,
dict đọc từ JSON, và đối tượng GiaoDich. Một khối match xử lý cả ba.
"""
from dataclasses import dataclass


@dataclass
class GiaoDich:
    ma: str
    so_tien: int
    cua_hang: int


def xu_ly(lenh: object) -> str:
    match lenh:
        case ["tong"]:
            return "tính tổng toàn chuỗi"
        case ["tong", cua_hang] if cua_hang.isdigit():
            return f"tính tổng cửa hàng số {int(cua_hang)}"
        case ["nhap", *cac_tep] if cac_tep:
            return f"nhập {len(cac_tep)} tệp: {', '.join(cac_tep)}"
        case ["thoat" | "quit" | "q"]:
            return "thoát"
        case {"loai": "hoan_tien", "ma": str(ma), **_khac}:
            return f"hoàn tiền cho giao dịch {ma}"
        case {"loai": loai}:
            return f"loại lệnh JSON chưa hỗ trợ: {loai!r}"
        case GiaoDich(so_tien=tien) if tien < 0:
            return f"giao dịch âm {tien:,} đ — cần kiểm tra"
        case GiaoDich(ma=ma, cua_hang=17 | 23 as ch):
            return f"{ma} thuộc cửa hàng {ch} (đang được kiểm toán)"
        case GiaoDich(ma=ma, so_tien=tien):
            return f"{ma}: {tien:,} đ"
        case str() as chuoi:
            return f"chuỗi thô, hãy tách token trước: {chuoi!r}"
        case _:
            return f"không hiểu lệnh kiểu {type(lenh).__name__}"


if __name__ == "__main__":
    cac_lenh: list[object] = [
        ["tong"],
        ["tong", "17"],
        ["tong", "mười bảy"],
        ["nhap", "hoa_mai_03.csv", "hoa_mai_04.csv"],
        ["q"],
        {"loai": "hoan_tien", "ma": "B118", "ly_do": "trả vở"},
        {"loai": "xoa_het"},
        GiaoDich("B118", -45_000, 5),
        GiaoDich("A777", 99_000, 17),
        GiaoDich("A001", 45_000, 2),
        "tong 17",
        3.14,
    ]
    for lenh in cac_lenh:
        print(f"{lenh!r:<55} -> {xu_ly(lenh)}")
