"""Đọc uv.lock bằng tomllib và kiểm tra vài tính chất chuỗi cung ứng.

1. Mọi gói lấy từ registry đều có hash sha256 cho từng file (wheel/sdist).
2. Mọi dependency khai báo trong pyproject.toml đều có trong lockfile.
3. Minh họa: pip/uv so hash ra sao khi tải về (dùng bytes giả trong bộ nhớ).
"""
import hashlib
import re
import tomllib
from pathlib import Path

CODE = Path(__file__).resolve().parent.parent
lock = tomllib.loads((CODE / "uv.lock").read_text(encoding="utf-8"))
project = tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))

packages = {p["name"]: p for p in lock["package"]}
print(f"uv.lock phiên bản định dạng {lock['version']}, requires-python {lock['requires-python']}")

registry = [p for p in packages.values() if "registry" in p.get("source", {})]
thieu_hash = []
so_file = 0
for p in registry:
    files = p.get("wheels", []) + ([p["sdist"]] if "sdist" in p else [])
    so_file += len(files)
    if not files or not all(f.get("hash", "").startswith("sha256:") for f in files):
        thieu_hash.append(p["name"])
print(f"{len(registry)} gói từ registry, {so_file} file, gói thiếu hash: {thieu_hash or 'không có'}")


def ten_chuan_hoa(spec: str) -> str:
    """Tên theo PEP 503: chữ thường, gộp '-', '_', '.' thành '-'."""
    name = re.match(r"[A-Za-z0-9._-]+", spec).group(0)
    return re.sub(r"[-_.]+", "-", name).lower()


for spec in project["project"]["dependencies"]:
    name = ten_chuan_hoa(spec)
    pkg = packages.get(name)
    print(f"  {spec:<14} -> {'khóa ở ' + pkg['version'] if pkg else 'THIẾU trong lockfile'}")

# Mô phỏng bước installer kiểm hash: lệch 1 byte là từ chối cài.
goc = b"noi dung wheel that"
hash_trong_lock = "sha256:" + hashlib.sha256(goc).hexdigest()
for ten, du_lieu in (("bản tải đúng", goc), ("bản bị tráo", goc + b"!")):
    ok = "sha256:" + hashlib.sha256(du_lieu).hexdigest() == hash_trong_lock
    print(f"{ten:14}: {'cài' if ok else 'TỪ CHỐI (hash không khớp)'}")
