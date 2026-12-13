"""argparse với lệnh con (subcommand): một chương trình, nhiều động từ.

Gọi main() với danh sách đối số giả lập thay vì gõ lệnh thật, nhờ vậy test được CLI
như một hàm bình thường. SystemExit của argparse được bắt để thấy mã thoát.
"""
import argparse
import contextlib
import io


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="so-nho", description="Sổ nhỏ: nhập và báo cáo")
    parser.add_argument("--db", default="so_nho.sqlite3", help="file SQLite (mặc định: %(default)s)")
    parser.add_argument("-v", "--verbose", action="count", default=0, help="in thêm chi tiết")
    sub = parser.add_subparsers(dest="command", required=True, metavar="LỆNH")

    p_import = sub.add_parser("import", help="nhập một file CSV")
    p_import.add_argument("csv_file", help="đường dẫn file CSV")
    p_import.add_argument("--cua-hang", required=True, metavar="MÃ", help="vd. HM17")

    p_report = sub.add_parser("report", help="báo cáo một tháng")
    p_report.add_argument("thang", metavar="YYYY-MM")
    p_report.add_argument("--dinh-dang", choices=["bang", "json"], default="bang")
    return parser


def main(argv: list[str]) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    print("  ->", vars(args))
    return 0


def run(argv: list[str]) -> None:
    print("$ so-nho", " ".join(argv))
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            code = main(argv)
    except SystemExit as exc:  # argparse gọi sys.exit(2) khi đối số sai
        code = exc.code
    for line in err.getvalue().splitlines():
        print("  [stderr]", line)
    print("  mã thoát:", code)


run(["import", "hm17.csv", "--cua-hang", "HM17"])
run(["-vv", "--db", "thu.sqlite3", "report", "2026-12", "--dinh-dang", "json"])
run(["report", "2026-12", "--dinh-dang", "jsn"])
run(["import", "hm17.csv"])
run([])

print("\n--- so-nho report --help ---")
with contextlib.redirect_stdout(io.StringIO()) as help_text:
    try:
        main(["report", "--help"])
    except SystemExit:
        pass
print(help_text.getvalue())
