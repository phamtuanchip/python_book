"""Giao thức iterator: vòng for thật ra làm gì, iterable khác iterator ra sao,
và vì sao một iterator chỉ đi được một lần.
"""


class ChuoiCuaHang:
    """Iterable: mỗi lần iter() trả về một iterator MỚI."""

    def __init__(self, ma_list: list[int]) -> None:
        self._ma = ma_list

    def __iter__(self) -> "DuyetCuaHang":
        return DuyetCuaHang(self._ma)


class DuyetCuaHang:
    """Iterator: nhớ vị trí, có __next__, và __iter__ trả về chính nó."""

    def __init__(self, ma_list: list[int]) -> None:
        self._ma, self._i = ma_list, 0

    def __iter__(self) -> "DuyetCuaHang":
        return self

    def __next__(self) -> str:
        if self._i >= len(self._ma):
            raise StopIteration
        self._i += 1
        return f"CH{self._ma[self._i - 1]:02d}"


hoa_mai = ChuoiCuaHang([3, 17, 21])

# for x in hoa_mai: ...  tương đương với vòng while dưới đây
it = iter(hoa_mai)
while True:
    try:
        x = next(it)
    except StopIteration:
        break
    print("thăm", x)

print("lần 1:", list(hoa_mai))
print("lần 2:", list(hoa_mai))  # iterable: duyệt lại được

mot_lan = iter(hoa_mai)
print("iterator lần 1:", list(mot_lan))
print("iterator lần 2:", list(mot_lan))  # đã cạn: rỗng, không báo lỗi!
print("iter(it) is it:", iter(mot_lan) is mot_lan)

# Nhiều thứ quen thuộc là iterator, tức chỉ dùng được một lần
for ten, doi_tuong in [("list", [1]), ("zip", zip([1], [2])), ("map", map(str, [1])),
                       ("file-like", open(__file__, encoding="utf-8")), ("range", range(1))]:
    print(f"{ten:<9} là iterator? {iter(doi_tuong) is doi_tuong}")
    if hasattr(doi_tuong, "close"):
        doi_tuong.close()

# Hai tham số của iter(): gọi hàm tới khi gặp giá trị canh
dong = iter(["A001", "A002", "", "A003"])
print("đọc tới dòng trống:", list(iter(lambda: next(dong), "")))
