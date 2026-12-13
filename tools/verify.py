"""Chạy mọi ví dụ trong code/chapter-*/ và ghi output thật vào code/chapter-*/out/<tên>.txt.

Dùng (từ thư mục gốc repo):
    uv run --project code python tools/verify.py                 # tất cả chương + pytest
    uv run --project code python tools/verify.py chapter-04 chapter-05
    uv run --project code python tools/verify.py --no-tests

Quy ước:
- Ví dụ là file code/chapter-NN/<ten>.py; tên duy nhất trong toàn sách.
- Không chạy: file bắt đầu bằng "_" hoặc "test_", conftest.py, file trong thư mục con.
- Chỉ dẫn trong file (một dòng comment bất kỳ):
    # verify: skip-run    -> chỉ kiểm cú pháp (vd. server chạy mãi, cần mạng, cần GPU)
    # verify: allow-fail  -> chương trình cố ý ném lỗi / exit != 0; ghi cả stderr
    # verify: stdin=<chuỗi>  -> đưa chuỗi (có thể chứa \\n) vào stdin
- Mọi ví dụ chạy với cwd = thư mục chương, PYTHONHASHSEED=0, UTF-8.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "code"


def normalize(text: str) -> str:
    """Bỏ đường dẫn máy tác giả để output giống nhau trên mọi máy."""
    text = text.replace("\r\n", "\n")
    for base in {str(ROOT), ROOT.as_posix()}:
        text = text.replace(base + os.sep, "").replace(base + "/", "").replace(base, ".")
    # code\chapter-10\x.py -> code/chapter-10/x.py
    text = re.sub(r"code\\[^\s\"']+", lambda m: m.group(0).replace("\\", "/"), text)
    return text


def main(argv: list[str]) -> int:
    only = [a for a in argv if not a.startswith("--")]
    run_tests = "--no-tests" not in argv
    chapters = sorted(
        d for d in CODE.iterdir()
        if d.is_dir() and re.fullmatch(r"chapter-\d+", d.name) and (not only or d.name in only)
    )
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONHASHSEED="0",
               PYTHONDONTWRITEBYTECODE="1", NO_COLOR="1", PYTHON_COLORS="0", COLUMNS="80")
    seen: dict[str, str] = {}
    n = failed = 0
    for ch in chapters:
        for f in sorted(ch.glob("*.py")):
            name = f.stem
            if name.startswith(("_", "test_")) or name == "conftest":
                continue
            n += 1
            if name in seen:
                print(f"Trùng tên ví dụ '{name}': {seen[name]} và {ch.name}", file=sys.stderr)
                failed += 1
            seen[name] = ch.name
            src = f.read_text(encoding="utf-8")
            try:
                compile(src, str(f), "exec")
            except SyntaxError as e:
                print(f"FAIL {ch.name}/{name}: lỗi cú pháp\n{e}", file=sys.stderr)
                failed += 1
                continue
            if re.search(r"#\s*verify:\s*skip-run", src):
                print(f"ok   {ch.name}/{name} (chỉ kiểm cú pháp)")
                continue
            allow_fail = bool(re.search(r"#\s*verify:\s*allow-fail", src))
            m = re.search(r"#\s*verify:\s*stdin=(.*)$", src, re.M)
            stdin = m.group(1).encode().decode("unicode_escape") if m else ""
            try:
                r = subprocess.run([sys.executable, f.name], cwd=ch, env=env, input=stdin,
                                   capture_output=True, encoding="utf-8", timeout=180)
            except subprocess.TimeoutExpired:
                print(f"FAIL {ch.name}/{name}: quá 180 giây", file=sys.stderr)
                failed += 1
                continue
            if r.returncode != 0 and not allow_fail:
                print(f"FAIL {ch.name}/{name} (exit {r.returncode})\n{r.stdout}\n{r.stderr}", file=sys.stderr)
                failed += 1
                continue
            out = r.stdout
            if allow_fail or r.stderr.strip():
                if r.stderr.strip():
                    out += f"--- stderr ---\n{r.stderr}"
                if allow_fail:
                    out += f"--- exit code: {r.returncode} ---\n"
            (ch / "out").mkdir(exist_ok=True)
            (ch / "out" / f"{name}.txt").write_text(normalize(out), encoding="utf-8", newline="\n")
            print(f"ok   {ch.name}/{name}")
    print(f"{n - failed}/{n} ví dụ đạt.")
    if run_tests:
        targets = [str(c) for c in chapters if any(c.glob("test_*.py")) or any(c.glob("*/test_*.py"))]
        if targets:
            r = subprocess.run([sys.executable, "-m", "pytest", *targets], cwd=CODE, env=env)
            if r.returncode != 0:
                print("pytest thất bại.", file=sys.stderr)
                failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
