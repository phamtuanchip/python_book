"""concurrent.interpreters (từ Python 3.14, PEP 734): nhiều interpreter trong một tiến trình.

Mỗi interpreter có module, biến toàn cục và (trên bản có GIL) GIL riêng.
Dữ liệu qua lại bằng Queue hoặc giá trị trả về; không chia sẻ đối tượng tùy ý.
"""
from concurrent import interpreters

from _tai_cpu import tinh_checksum

interp = interpreters.create()
print("số interpreter đang có:", len(interpreters.list_all()))

# 1. Gọi hàm import được, lấy giá trị trả về (được sao chép qua ranh giới).
print("checksum từ interpreter con:", interp.call(tinh_checksum, 1, 10_000))
print("tính ở interpreter chính   :", tinh_checksum(1, 10_000))

# 2. Biến toàn cục tách biệt: gán trong interp không ảnh hưởng bên ngoài.
DEM = 0
interp.exec("DEM = 999")
print("DEM ở interpreter chính vẫn là:", DEM)

# 3. Truyền dữ liệu bằng Queue: chỉ đối tượng "shareable" mới qua được trực tiếp.
q = interpreters.create_queue()
interp.prepare_main(q=q)
interp.exec("q.put(('CH17', 4812, 3.5))")
print("nhận qua Queue:", q.get())
print("list có shareable?", interpreters.is_shareable([1, 2]),
      "| tuple số?", interpreters.is_shareable((1, 2)))

# 4. Lỗi bên trong interpreter con thành ExecutionFailed bên ngoài.
try:
    interp.exec("raise ValueError('ngày 31/02 ở dòng 4812')")
except interpreters.ExecutionFailed as e:
    print("ExecutionFailed:", e.excinfo.type.__name__, "-", e.excinfo.msg)

interp.close()
print("sau close, số interpreter:", len(interpreters.list_all()))
