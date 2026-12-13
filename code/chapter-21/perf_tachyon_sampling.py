"""Profiler lấy mẫu 'Tachyon' (profiling.sampling, từ Python 3.15, PEP 799): chạy chương
trình cần đo trong tiến trình con, đọc stack của nó ~1000 lần/giây từ bên ngoài, không
chèn hook vào từng lời gọi. Kết quả ghi theo DÒNG, nên thấy được cả chi phí của toán tử
`in` trên list (thứ mà profiler theo vết theo hàm không tách riêng được)."""
from __future__ import annotations

import linecache
import pstats
import subprocess
import sys
import tempfile
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent
MUC_TIEU = THU_MUC / "_perf_muc_tieu_tachyon.py"

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        ra = Path(tmp) / "mau.pstats"
        lenh = [sys.executable, "-m", "profiling.sampling", "run",
                "--pstats", "-o", str(ra), "--no-summary", str(MUC_TIEU)]
        r = subprocess.run(lenh, capture_output=True, text=True, cwd=THU_MUC)
        if r.returncode != 0 or not ra.exists():
            # Ví dụ: Linux chặn đọc bộ nhớ tiến trình khác (ptrace_scope), container hạn chế.
            print("Không lấy mẫu được trong môi trường này:", r.returncode)
            sys.exit(0)
        st = pstats.Stats(str(ra))

    bang = st.stats                                            # type: ignore[attr-defined]
    tong = sum(v[2] for v in bang.values())
    cua_ta = {k: v for k, v in bang.items() if Path(k[0]).name == "_bao_cao_hoa_mai.py"}
    (tep, dong, ham), v = max(cua_ta.items(), key=lambda kv: kv[1][2])
    nguon = linecache.getline(str(THU_MUC / "_bao_cao_hoa_mai.py"), dong).strip()
    print(f"Dòng nóng nhất: {Path(tep).name}:{dong} trong {ham}()")
    print("Mã nguồn dòng đó:", nguon)
    print("Dòng này chiếm hơn 40% số mẫu:", v[2] / tong > 0.4)
