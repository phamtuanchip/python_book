"""Lỗi "Sách" và "Sách" là hai mặt hàng: NFC và NFD trong tiếng Việt.

macOS (và nhiều trình gõ) có thể lưu chữ có dấu dạng tách rời: "a" + dấu
sắc kết hợp (NFD). Windows thường lưu dạng dựng sẵn "á" (NFC). Nhìn giống
hệt nhau nhưng so sánh bằng == thì khác.
"""
import unicodedata

from_windows = "S\u00e1ch"              # "Sách" dạng dựng sẵn (NFC)
from_mac = "Sa\u0301ch"                 # "Sách" dạng tổ hợp (NFD)


def normalize_item_name(name: str) -> str:
    """Chuẩn hóa tên mặt hàng trước khi dùng làm khóa: NFC, gọn khoảng trắng, casefold."""
    return " ".join(unicodedata.normalize("NFC", name).split()).casefold()


if __name__ == "__main__":
    print("Hiển thị       :", from_windows, "|", from_mac)
    print("Bằng nhau (==) :", from_windows == from_mac)
    print("len            :", len(from_windows), "vs", len(from_mac))
    for ch in from_mac:
        print(f"   U+{ord(ch):04X} {unicodedata.name(ch)}")

    totals: dict[str, int] = {}
    for name, amount in [(from_windows, 45_000), (from_mac, 30_000), ("  SÁCH ", 10_000)]:
        totals[name] = totals.get(name, 0) + amount
    print("Gộp thô        :", len(totals), "mặt hàng")

    fixed: dict[str, int] = {}
    for name, amount in [(from_windows, 45_000), (from_mac, 30_000), ("  SÁCH ", 10_000)]:
        key = normalize_item_name(name)
        fixed[key] = fixed.get(key, 0) + amount
    print("Gộp chuẩn hóa  :", fixed)

    # Chữ "ệ" có tới hai dấu: NFD tách thành 3 điểm mã.
    for form in ("NFC", "NFD"):
        s = unicodedata.normalize(form, "Hiệu sách")
        print(f"{form}: {len(s)} điểm mã, đã chuẩn {form}? {unicodedata.is_normalized(form, s)}")
