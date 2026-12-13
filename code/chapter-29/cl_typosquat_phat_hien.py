"""Phát hiện tên gói "na ná" (typosquatting) trước khi `uv add`.

Kẻ tấn công đăng gói có tên gần giống gói phổ biến, chờ người gõ nhầm
(hoặc AI "bịa" ra tên gói). Ta chuẩn hóa tên theo PEP 503 rồi đo khoảng cách
chỉnh sửa (Damerau-Levenshtein rút gọn) so với danh sách gói tin cậy của dự án.
"""
import re

TRUSTED = ["numpy", "pytest", "requests", "pandas", "python-dateutil", "urllib3", "ruff", "mypy"]


def normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def distance(a: str, b: str) -> int:
    """Khoảng cách chỉnh sửa: chèn, xóa, thay, và đổi chỗ hai ký tự kề nhau."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def review(requested: str) -> str:
    name = normalize(requested)
    trusted = {normalize(t) for t in TRUSTED}
    if name in trusted:
        return "OK (trong danh sách tin cậy)"
    near = sorted((distance(name, t), t) for t in trusted)
    dist, best = near[0]
    if dist <= 2:
        return f"NGHI NGỜ: cách '{best}' {dist} ký tự — có gõ nhầm không?"
    return "CHƯA BIẾT: cần người duyệt (đọc trang dự án, người bảo trì, ngày tạo)"


for req in ["NumPy", "python_dateutil", "reqeusts", "nunpy", "pytest-cov", "urlib3", "polars"]:
    print(f"{req:16} -> {review(req)}")
