"""Entry point là gì: một chuỗi "module:hàm" trong pyproject.toml, không hơn.

Đọc [project.scripts] của gói ví dụ bằng tomllib, dựng EntryPoint giống hệt cái
installer ghi vào entry_points.txt, rồi .load() và gọi nó như file .exe/.sh sinh ra sẽ làm.
"""
import sys
import tomllib
from importlib.metadata import EntryPoint
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "tong_hop_doanh_thu"
SALES = HERE.parent / "data" / "sales.csv"

with (PROJECT / "pyproject.toml").open("rb") as f:  # tomllib đòi file mở ở chế độ nhị phân
    pyproject = tomllib.load(f)

meta = pyproject["project"]
print("Tên phân phối :", meta["name"], meta["version"])
print("Backend build :", pyproject["build-system"]["build-backend"])
print("Scripts       :", meta["scripts"])

# Cài đặt "giả": cho src/ vào sys.path, đúng như site-packages sau khi cài wheel.
sys.path.insert(0, str(PROJECT / "src"))

for name, value in meta["scripts"].items():
    ep = EntryPoint(name=name, value=value, group="console_scripts")
    print(f"EntryPoint    : module={ep.module!r}, attr={ep.attr!r}")
    main = ep.load()  # = importlib.import_module(module) rồi getattr(attr)
    print("Đã nạp       :", main.__module__ + "." + main.__qualname__)
    print("--- gọi như lệnh: tong-hop-doanh-thu tong sales.csv --thang 2026-12")
    code = main(["tong", str(SALES), "--thang", "2026-12"])
    print("--- mã thoát:", code)
