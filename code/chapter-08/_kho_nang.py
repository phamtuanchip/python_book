"""Module phụ trợ "nặng": giả lập thời gian khởi tạo đáng kể và báo khi được nạp."""
print("   >>> _kho_nang: đang nạp (tốn kém)...")
BANG_GIA = {f"SP{i:05d}": i * 100 for i in range(200_000)}
