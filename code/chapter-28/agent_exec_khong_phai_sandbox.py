"""Vì sao `exec` với built-in bị tước KHÔNG phải sandbox.

Mọi đối tượng Python đều nối về `object`; từ một tuple rỗng có thể đi ngược lên
`object` rồi xuống mọi lớp đã nạp trong tiến trình, kể cả lớp của module `os`.
Audit hook (PEP 578) nhìn thấy sự kiện nhưng tài liệu chính thức nói rõ nó
không phải sandbox. Ranh giới an toàn thật phải nằm ở hệ điều hành/ảo hóa.
"""
import sys

# 1) "Sandbox" ngây thơ: không cho built-in nào cả.
naive_globals = {"__builtins__": {}}
try:
    exec("open('bi_mat.txt')", naive_globals)
except NameError as e:
    print("Chặn được open:", e)

# 2) Nhưng chuỗi thuộc tính dunder không cần built-in nào.
escape = "found = [c for c in ().__class__.__base__.__subclasses__() if c.__name__ == '_wrap_close']"
exec(escape, naive_globals)
cls = naive_globals["found"][0]
print("Tìm thấy lớp:", cls.__name__, "từ module", cls.__module__)
mod_globals = cls.__init__.__globals__          # globals của module os
print("Với tới được os.system:", "system" in mod_globals)

# 3) Đếm số lớp "lộ ra" qua object.__subclasses__() trong tiến trình này.
print("Số lớp con trực tiếp của object > 100:", len(object.__subclasses__()) > 100)

# 4) Audit hook: quan sát được, nhưng chỉ là camera, không phải tường.
events: list[str] = []


def hook(event: str, args: tuple) -> None:
    if event in {"open", "os.system", "exec", "compile"}:
        events.append(event)


sys.addaudithook(hook)  # không thể gỡ bỏ sau khi thêm
exec("x = 1 + 1", {})
print("Audit hook ghi nhận:", sorted(set(events)))
