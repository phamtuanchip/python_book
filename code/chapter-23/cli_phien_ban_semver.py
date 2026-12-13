"""Số phiên bản: vì sao không được so sánh như chuỗi, và semver nói gì.

Tự viết một bộ phân tích tối giản cho MAJOR.MINOR.PATCH[-pre] (đủ dùng trong gói
nội bộ), so với thứ tự chuỗi, rồi kiểm tra một ràng buộc kiểu ">=0.9,<1.0".
"""
import re
from functools import total_ordering

PATTERN = re.compile(r"(\d+)\.(\d+)\.(\d+)(?:-(?P<pre>[0-9A-Za-z.]+))?")


@total_ordering
class Version:
    def __init__(self, text: str) -> None:
        m = PATTERN.fullmatch(text)
        if m is None:
            raise ValueError(f"không phải semver: {text!r}")
        self.text = text
        self.release = tuple(int(x) for x in m.groups()[:3])
        self.pre = m["pre"]

    def _key(self) -> tuple:
        # Bản pre-release (0.9.0-rc.1) đứng TRƯỚC bản chính thức (0.9.0).
        pre = () if self.pre is None else tuple(
            (0, int(p), "") if p.isdigit() else (1, 0, p) for p in self.pre.split("."))
        return (self.release, self.pre is None, pre)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Version) and self._key() == other._key()

    def __lt__(self, other: "Version") -> bool:
        return self._key() < other._key()

    def __repr__(self) -> str:
        return self.text

    def bump(self, part: str) -> "Version":
        major, minor, patch = self.release
        match part:
            case "major": return Version(f"{major + 1}.0.0")
            case "minor": return Version(f"{major}.{minor + 1}.0")
            case "patch": return Version(f"{major}.{minor}.{patch + 1}")
        raise ValueError(part)


history = ["0.9.0", "0.10.0", "0.9.1", "1.0.0-rc.1", "0.10.0-beta", "1.0.0", "0.2.0"]
print("Sắp như chuỗi :", sorted(history))
print("Sắp như semver:", sorted(history, key=Version))
print("'0.10.0' > '0.9.0' khi so chuỗi?", "0.10.0" > "0.9.0")

current = Version("0.4.2")
print(f"Từ {current}: sửa lỗi -> {current.bump('patch')}, thêm lệnh -> {current.bump('minor')},"
      f" đổi schema không tương thích -> {current.bump('major')}")

lo, hi = Version("0.9.0"), Version("1.0.0")
for v in ["0.8.9", "0.9.0", "0.10.3", "1.0.0-rc.1", "1.0.0"]:
    print(f"  {v:<11} thỏa '>=0.9.0,<1.0.0'? {lo <= Version(v) < hi}")
