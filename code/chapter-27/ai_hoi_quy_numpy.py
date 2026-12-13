"""Hồi quy tuyến tính bằng numpy thuần: gradient descent so với lời giải đóng.

Tú muốn ước lượng doanh thu tuần mùa tựu trường của một cửa hàng Hoa Mai
theo số học sinh trong bán kính 1 km. Dữ liệu là giả lập (hư cấu), seed cố định.
Ví dụ cho thấy "huấn luyện" chỉ là lặp: dự đoán -> đo sai số -> đạo hàm -> sửa tham số.
"""
import numpy as np

rng = np.random.default_rng(seed=2027)

# 38 cửa hàng: x = số học sinh (nghìn em), y = doanh thu tuần (triệu đồng).
x = rng.uniform(1.0, 12.0, size=38)
y = 4.0 + 2.5 * x + rng.normal(0.0, 1.0, size=38)  # "sự thật" ẩn: y ≈ 4 + 2,5x

# Chuẩn hóa x giúp gradient descent hội tụ nhanh và ổn định.
x_mean, x_std = x.mean(), x.std()
xs = (x - x_mean) / x_std

w, b = 0.0, 0.0
learning_rate = 0.1
for epoch in range(201):
    y_pred = w * xs + b                 # dự đoán cho cả 38 cửa hàng một lúc
    err = y_pred - y
    loss = float(np.mean(err**2))       # sai số bình phương trung bình (MSE)
    grad_w = 2.0 * float(np.mean(err * xs))
    grad_b = 2.0 * float(np.mean(err))
    w -= learning_rate * grad_w
    b -= learning_rate * grad_b
    if epoch in (0, 10, 50, 200):
        print(f"epoch {epoch:3d}  MSE = {loss:8.4f}")

# Đổi tham số về thang đo gốc của x.
slope = w / x_std
intercept = b - w * x_mean / x_std
print(f"Gradient descent : y ≈ {intercept:.3f} + {slope:.3f}·x")

# Lời giải đóng (bình phương tối thiểu) bằng đại số tuyến tính.
A = np.column_stack([np.ones_like(x), x])
(c0, c1), *_ = np.linalg.lstsq(A, y, rcond=None)
print(f"np.linalg.lstsq  : y ≈ {c0:.3f} + {c1:.3f}·x")
print("Hai cách trùng nhau (sai lệch < 1e-3):",
      abs(c0 - intercept) < 1e-3 and abs(c1 - slope) < 1e-3)

du_doan = intercept + slope * 8.0
print(f"Cửa hàng có 8 nghìn học sinh: dự đoán ≈ {du_doan:.1f} triệu đồng/tuần")
