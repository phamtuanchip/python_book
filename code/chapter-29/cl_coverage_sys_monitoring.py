"""Coverage tự làm bằng sys.monitoring (từ Python 3.12, PEP 669).

coverage.py dùng chính cơ chế này làm mặc định từ Python 3.14 ("sysmon" core).
Điểm mấu chốt: callback LINE trả về sys.monitoring.DISABLE để tắt sự kiện tại
dòng đó sau lần đầu -> chi phí gần như bằng 0 cho các lần chạy sau.
"""
import inspect
import sys

mon = sys.monitoring
TOOL = mon.COVERAGE_ID


def phi_van_chuyen(tong_vnd: int, noi_thanh: bool) -> int:
    if tong_vnd >= 500_000:
        return 0
    if noi_thanh:
        return 15_000
    return 30_000


code = phi_van_chuyen.__code__
first = code.co_firstlineno
executed: set[int] = set()
calls = 0


def on_line(code_obj, line: int):
    global calls
    calls += 1
    if code_obj is code:
        executed.add(line - first)
    return mon.DISABLE  # chỉ cần biết dòng đã chạy, không cần mỗi lần


mon.use_tool_id(TOOL, "coverage-mini")
mon.register_callback(TOOL, mon.events.LINE, on_line)
mon.set_local_events(TOOL, code, mon.events.LINE)
try:
    for _ in range(1000):                 # 1.000 lần gọi, cùng một nhánh
        phi_van_chuyen(120_000, noi_thanh=True)
finally:
    mon.set_local_events(TOOL, code, 0)
    mon.free_tool_id(TOOL)

src = inspect.getsource(phi_van_chuyen).splitlines()
for offset, text in enumerate(src):
    if offset == 0:
        continue
    mark = ">>" if offset in executed else "!!"
    print(f"{mark} {offset:2d} | {text}")
body = len(src) - 1
print(f"Phủ {len(executed)}/{body} dòng thân hàm; callback chỉ chạy {calls} lần cho 1.000 lần gọi")
