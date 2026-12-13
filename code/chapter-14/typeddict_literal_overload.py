"""TypedDict, Literal, overload và TypeIs — những gì còn lại lúc chạy, và những gì không."""
from typing import (Literal, NotRequired, ReadOnly, TypedDict, TypeIs,
                    get_overloads, get_type_hints, overload)

type KenhBan = Literal["cua_hang", "online"]


class DongCSV(TypedDict):
    txn_id: ReadOnly[str]
    sold_on: str
    amount_vnd: int
    kenh: NotRequired[KenhBan]


dong: DongCSV = {"txn_id": "A001", "sold_on": "2026-12-01", "amount_vnd": 45000}
print("1. TypedDict lúc chạy chỉ là:", type(dong).__name__)
print("   khóa bắt buộc:", sorted(DongCSV.__required_keys__))
print("   khóa tùy chọn:", sorted(DongCSV.__optional_keys__))
print("   khóa chỉ đọc :", sorted(DongCSV.__readonly_keys__))
sai: DongCSV = {"txn_id": "A002", "amount_vnd": "25.000"}  # type: ignore[typeddict-item]
print("   dict sai kiểu vẫn tạo được:", sai)


@overload
def doc_tien(x: str) -> int: ...
@overload
def doc_tien(x: None) -> None: ...
def doc_tien(x: str | None) -> int | None:
    return None if x is None else int(x.replace(".", ""))


print("2. doc_tien:", doc_tien("45.000"), doc_tien(None))
print("   số overload đăng ký:", len(get_overloads(doc_tien)))
print("   chữ ký các overload:",
      [get_type_hints(f)["return"] for f in get_overloads(doc_tien)])


def la_kenh(x: str) -> TypeIs[KenhBan]:
    return x in ("cua_hang", "online")


for kenh in ("online", "zalo"):
    print(f"3. la_kenh({kenh!r}) ->", la_kenh(kenh))
print("   Literal giữ lại giá trị:", KenhBan.__value__.__args__)
