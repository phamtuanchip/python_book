"""Chạy toàn bộ ví dụ Python, kiểm ảnh SVG và kiểm thử dự án."""
import os
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
book = (ROOT / "MANUSCRIPT.md").read_text(encoding="utf-8")
pattern = r"^~~~python\n# ([a-z0-9_]+\.py)\n(.*?)^~~~$"
examples = re.findall(pattern, book, flags=re.M | re.S)
assert len(examples) == 14 and len({name for name, _ in examples}) == 14
expected = {
    "compare.py": "70000", "ch01.py": "100,000 VND", "ch02.py": "7.93\n70000",
    "ch03.py": "45000", "ch04.py": "70000 [3, 4]", "ch05.py": "70000",
    "ch06.py": "01/12/2026", "ch07.py": "Vở, bút", "ch08.py": "Dòng 3:",
    "ch09.py": "45000\n25000\n[]", "ch10.py": "Ran 2 tests",
    "ch11.py": "Rollback: [('A1',)]", "ch12.py": "Hiển thị tối đa 10 mục",
    "ch13.py": "['A.CSV', 'B.CSV']",
}
assert set(expected) == {name for name, _ in examples}
assets = re.findall(r"\]\((images/[^)]+\.svg)\)", book)
assert len(set(assets)) == 8
for name in assets:
    ET.parse(ROOT / name)
env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
for name, body in examples:
    target = ROOT / "code" / name
    assert target.read_text(encoding="utf-8") == f"# {name}\n{body}", name
    result = subprocess.run([sys.executable, str(target)], check=True, cwd=ROOT,
                            capture_output=True, encoding="utf-8", env=env, timeout=15)
    assert expected[name] in result.stdout + result.stderr, (name, repr(result))
    print(f"OK {name}", flush=True)
subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
               check=True, cwd=ROOT, env=env, timeout=60)
print(f"OK {len(examples)} ví dụ Python và {len(set(assets))} sơ đồ SVG")
