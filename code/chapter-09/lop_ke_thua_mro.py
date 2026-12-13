"""Kế thừa, super() và MRO qua các bộ nhập dữ liệu của Sổ nhỏ.

Minh họa: lớp cơ sở định nghĩa khung, lớp con ghi đè một bước; mixin
ghép thêm hành vi; super() đi theo MRO chứ không phải "lớp cha".
"""
import csv
import io


class BoNhap:
    """Khung chung: đọc thô -> chuẩn hóa từng dòng -> trả list."""

    def doc_tho(self, nguon: str) -> list[dict[str, str]]:
        raise NotImplementedError

    def chuan_hoa(self, dong: dict[str, str]) -> dict[str, object]:
        print(f"  BoNhap.chuan_hoa({dong['txn_id']})")
        return {"ma": dong["txn_id"], "so_tien": int(dong["amount_vnd"])}

    def nhap(self, nguon: str) -> list[dict[str, object]]:
        return [self.chuan_hoa(d) for d in self.doc_tho(nguon)]


class BoNhapCsv(BoNhap):
    def doc_tho(self, nguon: str) -> list[dict[str, str]]:
        return list(csv.DictReader(io.StringIO(nguon)))


class GhiVetMixin:
    """Mixin: không đứng một mình, chỉ thêm hành vi khi ghép vào lớp khác."""

    def chuan_hoa(self, dong):
        print(f"  GhiVetMixin trước -> gọi super() tới {self._ke_tiep('GhiVetMixin')}")
        return super().chuan_hoa(dong)

    def _ke_tiep(self, ten: str) -> str:
        mro = [k.__name__ for k in type(self).__mro__]
        return mro[mro.index(ten) + 1]


class BoLocAmMixin:
    def chuan_hoa(self, dong):
        print(f"  BoLocAmMixin kiểm tra -> gọi super() tới {self._ke_tiep('BoLocAmMixin')}")
        kq = super().chuan_hoa(dong)
        if kq["so_tien"] < 0:
            raise ValueError(f"{kq['ma']}: số tiền âm")
        return kq


class BoNhapHoaMai(GhiVetMixin, BoLocAmMixin, BoNhapCsv):
    """Bộ nhập cho Hoa Mai: CSV + ghi vết + chặn số âm."""


print("MRO:", " -> ".join(k.__name__ for k in BoNhapHoaMai.__mro__))
du_lieu = "txn_id,amount_vnd\nA001,45000\n"
print(BoNhapHoaMai().nhap(du_lieu))

# isinstance/issubclass đi theo MRO
b = BoNhapHoaMai()
print("là BoNhap?", isinstance(b, BoNhap), "| là GhiVetMixin?", isinstance(b, GhiVetMixin))


# MRO bất khả: C3 linearization từ chối thứ tự mâu thuẫn.
class X: pass
class Y(X): pass
try:
    class Z(X, Y):  # X đứng trước Y, nhưng Y lại là con của X
        pass
except TypeError as exc:
    print("TypeError:", exc)
