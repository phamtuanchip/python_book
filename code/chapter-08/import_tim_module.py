"""import làm gì: tìm (finder) -> nạp (loader) -> chạy code module MỘT lần -> lưu vào sys.modules."""
import importlib
import importlib.util
import sys
from pathlib import Path

print("1) __name__ của script đang chạy:", __name__)
print("   sys.path[0] là thư mục của script:", Path(sys.path[0]).name)

print("\n2) import lần đầu chạy code module; lần sau lấy từ cache sys.modules")
import _dem_nap  # noqa: E402
import _dem_nap as lan_hai  # noqa: E402
print("   cùng một đối tượng:", _dem_nap is lan_hai is sys.modules["_dem_nap"])
importlib.reload(_dem_nap)          # reload: chạy lại code, giữ nguyên đối tượng module
print("   sau reload vẫn là đối tượng cũ:", _dem_nap is sys.modules["_dem_nap"])

print("\n3) Mỗi module được tìm thấy ở đâu (find_spec không nạp module):")
for ten in ["sys", "_dem_nap", "json", "csv", "khong_ton_tai"]:
    spec = importlib.util.find_spec(ten)
    if spec is None:
        print(f"   {ten:<14} -> không tìm thấy (import sẽ ném ModuleNotFoundError)")
        continue
    nguon = spec.origin if spec.origin in ("built-in", "frozen") else Path(spec.origin).name
    loader = spec.loader if isinstance(spec.loader, type) else type(spec.loader)
    print(f"   {ten:<14} -> {nguon:<12} loader={loader.__name__}"
          f"{'  (package)' if spec.submodule_search_locations is not None else ''}")

print("\n4) Module là một đối tượng bình thường, có namespace riêng:")
print("   type(_dem_nap):", type(_dem_nap).__name__, "| _dem_nap.SO_LAN =", _dem_nap.SO_LAN)
print("   thuộc tính đặc biệt:", sorted(k for k in vars(_dem_nap) if k.startswith("__"))[:6])
print("   sys.modules có hơn 20 module dù script chỉ import 5:", len(sys.modules) > 20)
