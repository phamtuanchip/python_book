"""Đếm tham chiếu, đối tượng bất tử và bộ thu gom chu trình (gc).

Chỉ in chênh lệch refcount (ổn định), không in số tuyệt đối.
"""
import gc
import sys
import weakref


class Dong:
    def __init__(self, ma: str) -> None:
        self.ma = ma
        self.ke: "Dong | None" = None


bao_cao: list[str] = []
goc = sys.getrefcount(bao_cao)
a = bao_cao
b = [bao_cao, bao_cao]
print("thêm 1 tên + 2 chỗ trong list -> refcount tăng", sys.getrefcount(bao_cao) - goc)
del a, b
print("xóa đi -> chênh lệch còn", sys.getrefcount(bao_cao) - goc)

# Đối tượng bất tử (PEP 683, từ Python 3.12): refcount không đổi.
print("None bất tử?", sys._is_immortal(None), "| 7 bất tử?", sys._is_immortal(7),
      "| list bất tử?", sys._is_immortal(bao_cao))
r0 = sys.getrefcount(None)
ds = [None] * 1000
print("tạo 1000 tham chiếu tới None, refcount đổi?", sys.getrefcount(None) != r0)

# Refcount về 0 -> giải phóng ngay, không đợi gc.
x = Dong("A001")
w = weakref.ref(x)
del x
print("không chu trình: còn sống sau del?", w() is not None)

# Chu trình: refcount không bao giờ về 0, phải nhờ gc.
gc.disable()
p, q = Dong("A002"), Dong("A003")
p.ke, q.ke = q, p
wp = weakref.ref(p)
del p, q
print("chu trình: còn sống sau del?", wp() is not None)
thu = gc.collect()
print("gc.collect() thu hồi được >= 2 đối tượng?", thu >= 2, "| còn sống?", wp() is not None)
gc.enable()

print("ngưỡng gc (gen0, gen1, gen2):", gc.get_threshold())
print("số thế hệ gc:", len(gc.get_stats()))
print("int có được gc theo dõi?", gc.is_tracked(12345), "| list?", gc.is_tracked([]))
