"""Chạy trọn vòng đời Sổ nhỏ trên thư mục tạm: nhập -> nhập lại -> xung đột -> báo cáo -> API.

Gọi đúng các hàm mà người dùng chạm tới: cli.main(argv) như gõ lệnh `so-nho ...`,
và app WSGI qua một server thật trên 127.0.0.1 (cổng do hệ điều hành cấp).
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import threading
from pathlib import Path
from urllib.request import urlopen
from wsgiref.simple_server import WSGIRequestHandler, make_server

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "so_nho" / "src"))  # như đã `pip install` gói

from so_nho.api import make_app  # noqa: E402
from so_nho.cli import main  # noqa: E402


def so_nho(*argv: str) -> None:
    """Chạy một lệnh CLI, in lại như trên terminal (thay đường dẫn tạm cho gọn)."""
    shown = " ".join(Path(a).name if ("/" in a or "\\" in a) else a for a in argv)
    print(f"$ so-nho {shown}")
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        code = main(list(argv))
    for line in err.getvalue().splitlines():
        print("  [stderr]", line)
    print(f"  (mã thoát {code})")


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    db = str(work / "so_nho.sqlite3")
    hm01 = work / "hm01_thang12.csv"
    shutil.copy(HERE.parent / "data" / "sales.csv", hm01)  # 3 giao dịch mẫu của sách
    hm17 = work / "hm17_thang12.csv"
    hm17.write_text("txn_id,sold_on,category,amount_vnd\n"
                    "A001,2026-12-05,Lịch 2027,120000\n"
                    "A002,2026-12-06,Sách,65000\n", encoding="utf-8")
    sua_tay = work / "hm01_sua_tay.csv"
    sua_tay.write_text("txn_id,sold_on,category,amount_vnd\n"
                       "A004,2026-12-20,Thiệp,15000\n"
                       "A002,2026-12-02,\"Vở, bút\",52000\n", encoding="utf-8")
    loi_ngay = work / "hm17_loi.csv"
    loi_ngay.write_text("txn_id,sold_on,category,amount_vnd\nB001,2026-02-31,Sách,1000\n",
                        encoding="utf-8")

    so_nho("--db", db, "bao-cao", "2026-12")          # chưa nhập gì
    so_nho("--db", db, "nhap", "--cua-hang", "HM01", str(hm01))
    so_nho("--db", db, "nhap", "--cua-hang", "HM01", str(hm01))   # chạy lại: idempotent
    so_nho("--db", db, "nhap", "--cua-hang", "HM17", str(hm17))
    so_nho("--db", db, "nhap", "--cua-hang", "HM01", str(sua_tay))  # sửa tay số tiền A002
    so_nho("--db", db, "nhap", "--cua-hang", "HM17", str(loi_ngay))
    so_nho("--db", db, "bao-cao", "2026-12")
    so_nho("--db", db, "bao-cao", "2026-12", "--cua-hang", "HM01", "--json")

    class Quiet(WSGIRequestHandler):
        def log_message(self, *args: object) -> None:
            pass

    with make_server("127.0.0.1", 0, make_app(Path(db)), handler_class=Quiet) as httpd:
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        for path in ("/api/suc-khoe", "/api/bao-cao?thang=2027-01"):
            with urlopen(f"http://127.0.0.1:{httpd.server_port}{path}", timeout=5) as resp:
                print(f"GET {path} -> {resp.status}", json.loads(resp.read()))
        httpd.shutdown()
