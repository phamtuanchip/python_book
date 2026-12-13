"""Gom nhiều lỗi thay vì dừng ở lỗi đầu: ExceptionGroup và except*
(từ Python 3.11, PEP 654); except không ngoặc (từ Python 3.14, PEP 758).
"""
from datetime import date


class LoiNgay(ValueError):
    pass


class LoiSoTien(ValueError):
    pass


DU_LIEU = {  # cửa hàng -> các dòng (ngày, số tiền), hư cấu
    3: [("2026-02-10", "45000")],
    17: [("2026-02-31", "30000"), ("2026-02-11", "-5000")],
    21: [("2026-02-12", "12.000đ")],
    30: [("2026-02-30", "20000")],
}


def kiem_tra(cua_hang: int, dong: list[tuple[str, str]]) -> None:
    loi: list[Exception] = []
    for i, (ngay, tien) in enumerate(dong, start=2):
        try:
            date.fromisoformat(ngay)
        except ValueError:
            loi.append(LoiNgay(f"CH{cua_hang} dòng {i}: ngày {ngay}"))
        try:
            if int(tien) < 0:
                loi.append(LoiSoTien(f"CH{cua_hang} dòng {i}: số tiền âm {tien}"))
        except ValueError:
            loi.append(LoiSoTien(f"CH{cua_hang} dòng {i}: không đọc được {tien!r}"))
    if loi:
        raise ExceptionGroup(f"cửa hàng {cua_hang}: {len(loi)} lỗi", loi)


def dem_la(g: BaseExceptionGroup) -> int:
    """Đếm ngoại lệ "lá" trong một cây ExceptionGroup lồng nhau."""
    return sum(dem_la(e) if isinstance(e, BaseExceptionGroup) else 1 for e in g.exceptions)


def kiem_tra_tat_ca() -> None:
    nhom: list[Exception] = []
    for ch, dong in DU_LIEU.items():
        try:
            kiem_tra(ch, dong)
        except ExceptionGroup as eg:
            nhom.append(eg)
    if nhom:
        raise ExceptionGroup("lượt nhập tháng 2", nhom)


try:
    kiem_tra_tat_ca()
except* LoiNgay as eg:  # eg chỉ còn các LoiNgay, giữ nguyên cấu trúc lồng
    print(f"Ngày sai ({len(eg.exceptions)} cửa hàng):")
    for e in eg.exceptions:
        print("  ", e.message, [str(x) for x in e.exceptions])
except* LoiSoTien as eg:
    print("Số tiền sai:")
    for ch_eg in eg.exceptions:
        for x in ch_eg.exceptions:
            print("  ", x)

# split(): tách thủ công một nhóm theo kiểu
try:
    kiem_tra_tat_ca()
except ExceptionGroup as eg:
    ngay, con_lai = eg.split(LoiNgay)
    print("split -> ngày:", len(ngay.exceptions), "| còn lại:", len(con_lai.exceptions))
    print("tổng số lỗi lá:", dem_la(eg))

# PEP 758: nhiều kiểu trong except không cần ngoặc (khi không có "as")
try:
    int("12.000đ")
except ValueError, TypeError:
    print("except ValueError, TypeError: bắt được")
