"""Context manager viết bằng lớp: __enter__/__exit__, rollback khi lỗi, nuốt hay không nuốt
ngoại lệ (giá trị trả về của __exit__)."""
import copy


class GiaoDichSoCai:
    """Sửa sổ cái "tất cả hoặc không gì cả": lỗi giữa chừng -> khôi phục bản cũ."""

    def __init__(self, so_cai: dict[str, int], nuot_loi: bool = False) -> None:
        self.so_cai = so_cai
        self.nuot_loi = nuot_loi

    def __enter__(self) -> dict[str, int]:
        self._ban_sao = copy.deepcopy(self.so_cai)
        print("  [enter] chụp lại", len(self._ban_sao), "tài khoản")
        return self.so_cai                    # giá trị gắn cho `as`

    def __exit__(self, exc_type, exc, tb) -> bool:
        if exc_type is None:
            print("  [exit] commit")
            return False
        self.so_cai.clear()
        self.so_cai.update(self._ban_sao)
        print(f"  [exit] rollback vì {exc_type.__name__}: {exc}")
        return self.nuot_loi                  # True = nuốt ngoại lệ


so_cai = {"tien_mat": 1_000_000, "doanh_thu": 0}

print("1. Thành công:")
with GiaoDichSoCai(so_cai) as sc:
    sc["tien_mat"] += 70_000
    sc["doanh_thu"] += 70_000
print("  ", so_cai)

print("2. Lỗi giữa chừng, không nuốt:")
try:
    with GiaoDichSoCai(so_cai) as sc:
        sc["tien_mat"] += 45_000
        raise ValueError("dòng 4.812: ngày 31/02")
except ValueError:
    print("   ngoại lệ vẫn bay ra ngoài; sổ cái:", so_cai)

print("3. Lỗi giữa chừng, nuốt lỗi:")
with GiaoDichSoCai(so_cai, nuot_loi=True) as sc:
    sc["doanh_thu"] -= 999
    1 / 0
print("   chạy tiếp sau with; sổ cái:", so_cai)

print("4. with tương đương (rút gọn) đoạn sau:")
mgr = GiaoDichSoCai(so_cai)
sc = type(mgr).__enter__(mgr)                 # tra trên KIỂU, như mọi dunder
try:
    sc["tien_mat"] += 1
except BaseException as e:
    if not type(mgr).__exit__(mgr, type(e), e, e.__traceback__):
        raise
else:
    type(mgr).__exit__(mgr, None, None, None)
print("  ", so_cai)
