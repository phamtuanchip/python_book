"""yield from, giá trị return của generator, send() và close().

Minh họa: ghép nhiều nguồn bằng yield from (và nhận lại kết quả con),
một coroutine-generator tính trung bình chạy, và finally khi close().
"""
from collections.abc import Generator


def doc_cua_hang(ma: int, tien: list[int]) -> Generator[int, None, int]:
    """Phát từng số tiền; khi xong trả về số dòng đã phát."""
    for t in tien:
        yield t
    return len(tien)  # trở thành StopIteration.value


def doc_ca_chuoi(du_lieu: dict[int, list[int]]) -> Generator[int, None, dict[int, int]]:
    so_dong = {}
    for ma, tien in du_lieu.items():
        so_dong[ma] = yield from doc_cua_hang(ma, tien)  # nhận giá trị return của con
    return so_dong


gen = doc_ca_chuoi({3: [45_000, 25_000], 17: [30_000]})
tong = 0
while True:
    try:
        tong += next(gen)
    except StopIteration as stop:
        print("tổng:", tong, "| số dòng mỗi cửa hàng:", stop.value)
        break


def trung_binh_chay() -> Generator[float, int, None]:
    """Nhận số qua send(), trả lại trung bình hiện tại."""
    tong, dem, tb = 0, 0, 0.0
    try:
        while True:
            x = yield tb
            tong, dem = tong + x, dem + 1
            tb = tong / dem
    finally:
        print(f"  dọn dẹp: đã nhận {dem} giá trị")


tb = trung_binh_chay()
next(tb)  # "mồi": chạy tới yield đầu tiên
for x in (45_000, 25_000, 30_000):
    print("send", x, "->", round(tb.send(x)))
tb.close()  # ném GeneratorExit vào chỗ yield -> finally chạy

# Không mồi mà send giá trị khác None ngay -> TypeError
try:
    trung_binh_chay().send(1)
except TypeError as exc:
    print("TypeError:", exc)
