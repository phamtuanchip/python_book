"""Sổ nhỏ: nhập giao dịch bán hàng, lưu SQLite, báo cáo tháng."""

from so_nho.mo_hinh import ConflictError, InputError, Sale

__version__ = "1.0.0"
__all__ = ["ConflictError", "InputError", "Sale", "__version__"]
