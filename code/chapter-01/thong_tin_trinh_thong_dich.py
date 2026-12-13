"""Python là một đặc tả; CPython là một bản hiện thực. Ta đang chạy cái nào?

In ra những thông tin giúp trả lời câu hỏi "bên dưới là gì": tên bản hiện
thực, phiên bản, GIL có bật không, JIT có sẵn không. Kết quả là của máy
tác giả (Windows, Python 3.15.2 cài bằng uv).
"""
import platform
import sys

impl = sys.implementation
print("Bản hiện thực      :", platform.python_implementation())
print("sys.implementation :", impl.name, "| cache_tag =", impl.cache_tag)
major, minor, micro = sys.version_info[:3]
print(f"Phiên bản ngôn ngữ : {major}.{minor}.{micro} ({sys.version_info.releaselevel})")
print("Hệ điều hành       :", platform.system())
print("Số bit con trỏ     :", 64 if sys.maxsize > 2**32 else 32)

# GIL: từ 3.13 có hàm kiểm tra; bản free-threaded (3.15t) sẽ trả False.
gil = sys._is_gil_enabled() if hasattr(sys, "_is_gil_enabled") else True
print("GIL đang bật       :", gil)

# JIT thử nghiệm (PEP 744): chỉ có khi CPython được build kèm JIT.
jit = getattr(sys, "_jit", None)
print("JIT có sẵn         :", jit.is_available() if jit else "không có sys._jit")

# File .pyc nằm cạnh mã nguồn sẽ mang tên theo cache_tag này.
print("Tên file bytecode  : tong_doanh_thu." + impl.cache_tag + ".pyc")
