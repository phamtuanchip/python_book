"""Bên trong module `this`: Zen được lưu dưới dạng mã hóa ROT13.

Tim Peters viết Zen, còn file `this.py` giấu nó bằng ROT13 như một trò đùa:
chính mã nguồn của module vi phạm câu "Beautiful is better than ugly". Ví dụ này giải mã lại bằng codec có sẵn của thư viện chuẩn.
"""
import codecs
import contextlib
import io

with contextlib.redirect_stdout(io.StringIO()):
    import this

encoded_first_line = this.s.splitlines()[0]
print("Chuỗi lưu trong this.s :", encoded_first_line)
print("Giải bằng codecs rot13 :", codecs.decode(encoded_first_line, "rot13"))

# Bảng tra `this.d` chính là cách module tự giải mã.
decoded = "".join(this.d.get(ch, ch) for ch in encoded_first_line)
print("Giải bằng bảng this.d  :", decoded)
print("Kích thước bảng this.d :", len(this.d), "cặp ký tự")
