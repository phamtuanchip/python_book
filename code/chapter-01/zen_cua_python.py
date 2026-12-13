"""Đọc "Zen of Python" (PEP 20) như một dữ liệu, không chỉ như một bài thơ.

Module `this` in Zen ra màn hình ngay khi được import. Ta bắt phần in đó
vào bộ nhớ đệm để đếm số câu và lọc ra những câu nhóm Sổ nhỏ hay nhắc tới.
"""
import contextlib
import io

buffer = io.StringIO()
with contextlib.redirect_stdout(buffer):
    import this  # noqa: F401  — import là để lấy tác dụng phụ: in ra Zen

lines = [line for line in buffer.getvalue().splitlines() if line.strip()]
title, aphorisms = lines[0], lines[1:]

print(title)
print(f"Số câu cách ngôn: {len(aphorisms)}")

# Những câu anh Quân dán trên bảng trắng của nhóm.
favourites = ("Explicit", "Readability", "Errors should", "In the face")
for number, line in enumerate(aphorisms, start=1):
    if line.startswith(favourites):
        print(f"{number:>2}. {line}")
