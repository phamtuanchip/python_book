"""Góc chuyên sâu: open() thật ra trả về ba tầng đối tượng xếp chồng.

TextIOWrapper (giải mã, xuống dòng) -> BufferedReader (bộ đệm)
-> FileIO (gọi hệ điều hành). Đếm số lần "gọi hệ điều hành" khi đọc
từng dòng với các kích thước bộ đệm khác nhau, bằng một tầng raw giả lập.
"""
import io
import tempfile
from pathlib import Path


class RawDem(io.RawIOBase):
    """Tầng raw giả lập: mỗi readinto() tương ứng một lời gọi read() của HĐH."""

    def __init__(self, du_lieu: bytes) -> None:
        self._du_lieu, self._vi_tri, self.so_lan_goi = du_lieu, 0, 0

    def readable(self) -> bool:
        return True

    def readinto(self, b) -> int:
        self.so_lan_goi += 1
        phan = self._du_lieu[self._vi_tri:self._vi_tri + len(b)]
        b[:len(phan)] = phan
        self._vi_tri += len(phan)
        return len(phan)


with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "x.csv"
    p.write_text("txn_id,amount_vnd\nA001,45000\n", encoding="utf-8")
    with open(p, encoding="utf-8", newline="") as f:
        print("tầng văn bản :", type(f).__name__, "| encoding:", f.encoding)
        print("tầng đệm     :", type(f.buffer).__name__)
        print("tầng raw     :", type(f.buffer.raw).__name__)
    with open(p, "rb") as f:
        print("mở 'rb' trả về:", type(f).__name__)
    with open(p, "rb", buffering=0) as f:
        print("mở 'rb', buffering=0:", type(f).__name__)
print("io.DEFAULT_BUFFER_SIZE =", io.DEFAULT_BUFFER_SIZE)

DONG = 50_000
du_lieu = "".join(f"H{i:07d},2026-09-15,Vở bút,{i % 997 * 500}\n" for i in range(DONG)).encode()
print(f"\n{DONG:_} dòng, {len(du_lieu):_} byte")
print(f"{'cách đọc':<28} {'lần gọi HĐH':>12} {'dòng / lần gọi':>15}")


def in_dong(ten: str, raw: RawDem) -> None:
    print(f"{ten:<28} {raw.so_lan_goi:>12_} {DONG / raw.so_lan_goi:>15.2f}")


raw = RawDem(du_lieu)
while raw.read(1):  # không đệm: mỗi byte một lần gọi HĐH
    pass
in_dong("không đệm, từng byte", raw)
for kich_thuoc in (64, 8 * 1024, 128 * 1024):  # nhị phân, đọc từng dòng
    raw = RawDem(du_lieu)
    for _ in io.BufferedReader(raw, buffer_size=kich_thuoc):
        pass
    in_dong(f"nhị phân, đệm {kich_thuoc:_} B", raw)
for kich_thuoc in (64, 128 * 1024):  # văn bản: tầng trên đọc theo khối riêng
    raw = RawDem(du_lieu)
    with io.TextIOWrapper(io.BufferedReader(raw, buffer_size=kich_thuoc), encoding="utf-8") as f:
        for _ in f:
            pass
        khoi = f._CHUNK_SIZE
    in_dong(f"văn bản, đệm {kich_thuoc:_} B", raw)
print("khối giải mã của TextIOWrapper (_CHUNK_SIZE):", khoi)

# Ở tầng văn bản, tell()/seek() là "cookie" mờ, không phải số byte
f = io.TextIOWrapper(io.BytesIO("Vở\nbút\n".encode()), encoding="utf-8")
f.readline()
print("\nsau 'Vở\\n': tell() =", f.tell(), "| số ký tự đã đọc = 3")
