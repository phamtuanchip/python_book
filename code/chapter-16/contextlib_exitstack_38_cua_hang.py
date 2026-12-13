"""contextlib: @contextmanager, suppress, chdir, redirect_stdout và ExitStack
mở số lượng file KHÔNG biết trước (38 file của 38 cửa hàng Hoa Mai)."""
import contextlib
import csv
import io
import os
import tempfile
from pathlib import Path


@contextlib.contextmanager
def buoc(ten: str):
    """Generator thành context manager: trước yield = __enter__, sau = __exit__."""
    print(f"  bắt đầu: {ten}")
    try:
        yield ten.upper()
    except ZeroDivisionError:
        print(f"  {ten}: chia cho 0, bỏ qua")   # nuốt: không raise lại
    finally:
        print(f"  kết thúc: {ten}")


print("1. @contextmanager")
with buoc("tính tỉ lệ") as nhan:
    print("  trong khối, nhãn =", nhan)
    1 / 0
print("   ...chạy tiếp")

with tempfile.TemporaryDirectory() as goc:
    goc = Path(goc)
    for ma in range(1, 39):
        (goc / f"cua_hang_{ma:02}.csv").write_text(
            f"txn_id,amount_vnd\nCH{ma}-1,{ma * 1000}\nCH{ma}-2,{ma * 500}\n", encoding="utf-8")

    print("2. ExitStack mở cùng lúc 38 file, đóng hết kể cả khi lỗi")
    tong = 0
    with contextlib.ExitStack() as stack:
        files = [stack.enter_context(p.open(encoding="utf-8"))
                 for p in sorted(goc.glob("cua_hang_*.csv"))]
        stack.callback(print, "  (callback) đã đóng", len(files), "file")
        for f in files:
            tong += sum(int(r["amount_vnd"]) for r in csv.DictReader(f))
    print("   tổng 38 cửa hàng:", f"{tong:,}".replace(",", "."), "đ |",
          "còn file nào mở?", any(not f.closed for f in files))

    print("3. suppress + chdir (từ Python 3.11)")
    with contextlib.suppress(FileNotFoundError):
        (goc / "khong_co.csv").unlink()
    print("   xóa file không tồn tại: im lặng")
    truoc = os.getcwd()
    with contextlib.chdir(goc):
        print("   trong chdir thấy", len(os.listdir(".")), "file")
    print("   ra khỏi chdir, quay về thư mục cũ:", os.getcwd() == truoc)

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    print("dòng này không ra màn hình")
print("4. redirect_stdout bắt được:", repr(buf.getvalue()))
