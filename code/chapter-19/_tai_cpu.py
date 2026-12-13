"""Module phụ trợ Chương 19: một tác vụ CPU thuần Python (để process/interpreter con import được)."""


def tinh_checksum(seed: int, n: int = 1_500_000) -> int:
    """Mô phỏng việc kiểm tra tổng các dòng của một cửa hàng: thuần CPU, không I/O."""
    x = seed
    tong = 0
    for i in range(n):
        x = (x * 1_103_515_245 + 12_345) % 2_147_483_648
        tong += x % 1000
    return tong
