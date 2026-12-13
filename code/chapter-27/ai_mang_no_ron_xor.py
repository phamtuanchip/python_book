"""Mạng nơ-ron hai lớp học hàm XOR, viết bằng numpy thuần (không framework).

Đây là "bộ xương" của mọi framework học sâu: lan truyền xuôi (forward),
tính mất mát, lan truyền ngược (backward, quy tắc chuỗi) và cập nhật trọng số.
PyTorch/JAX tự động hóa bước backward và chạy các phép nhân ma trận trên GPU.
"""
import numpy as np

rng = np.random.default_rng(seed=42)

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=np.float64)
y = np.array([[0], [1], [1], [0]], dtype=np.float64)

# 2 đầu vào -> 8 nơ-ron ẩn (tanh) -> 1 đầu ra (sigmoid).
W1 = rng.normal(0.0, 1.0, size=(2, 8))
b1 = np.zeros((1, 8))
W2 = rng.normal(0.0, 1.0, size=(8, 1))
b2 = np.zeros((1, 1))


def sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-z))


lr = 0.5
for step in range(3001):
    # Forward: mỗi dòng là một phép nhân ma trận chạy trong mã C/BLAS.
    h = np.tanh(X @ W1 + b1)            # (4, 8)
    p = sigmoid(h @ W2 + b2)            # (4, 1)
    loss = float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

    # Backward: đạo hàm của cross-entropy + sigmoid gọn thành (p - y).
    dz2 = (p - y) / len(X)              # (4, 1)
    dW2 = h.T @ dz2
    db2 = dz2.sum(axis=0, keepdims=True)
    dh = dz2 @ W2.T                     # (4, 8)
    dz1 = dh * (1.0 - h**2)             # đạo hàm tanh
    dW1 = X.T @ dz1
    db1 = dz1.sum(axis=0, keepdims=True)

    for param, grad in ((W1, dW1), (b1, db1), (W2, dW2), (b2, db2)):
        param -= lr * grad              # cập nhật tại chỗ (in-place)

    if step in (0, 500, 1000, 3000):
        print(f"bước {step:4d}  loss = {loss:.4f}")

print("Dự đoán sau huấn luyện:")
for xi, pi in zip(X, p.ravel()):
    print(f"  XOR{tuple(int(v) for v in xi)} ≈ {pi:.3f} -> {int(pi > 0.5)}")
so_tham_so = W1.size + b1.size + W2.size + b2.size
print(f"Tổng số tham số: {so_tham_so}")
