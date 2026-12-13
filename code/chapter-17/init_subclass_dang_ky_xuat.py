"""__init_subclass__: lớp con tự đăng ký vào registry, không cần metaclass.

Bài toán: Sổ nhỏ xuất báo cáo ra nhiều định dạng; thêm định dạng mới chỉ
cần viết một lớp con, không phải sửa danh sách ở nơi khác.
"""
from typing import ClassVar


class BoXuat:
    registry: ClassVar[dict[str, type["BoXuat"]]] = {}
    duoi: ClassVar[str]

    def __init_subclass__(cls, /, duoi: str, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        if duoi in BoXuat.registry:
            raise TypeError(f"đuôi .{duoi} đã do {BoXuat.registry[duoi].__name__} đăng ký")
        cls.duoi = duoi
        BoXuat.registry[duoi] = cls

    def xuat(self, dong: list[tuple[str, int]]) -> str:
        raise NotImplementedError


class XuatCSV(BoXuat, duoi="csv"):
    def xuat(self, dong):
        return "\n".join(f"{ma},{tien}" for ma, tien in dong)


class XuatMarkdown(BoXuat, duoi="md"):
    def xuat(self, dong):
        return "\n".join(["| mã | tiền |", "|---|---|"] + [f"| {m} | {t:,} |" for m, t in dong])


du_lieu = [("A001", 45000), ("A002", 25000)]
print("registry:", {k: v.__name__ for k, v in BoXuat.registry.items()})
for duoi in ("csv", "md"):
    print(f"--- .{duoi}")
    print(BoXuat.registry[duoi]().xuat(du_lieu))

try:
    class XuatCSV2(BoXuat, duoi="csv"):
        pass
except TypeError as e:
    print("lỗi khi định nghĩa lớp:", e)
print("XuatCSV2 có trong registry?", "XuatCSV2" in [c.__name__ for c in BoXuat.registry.values()])
