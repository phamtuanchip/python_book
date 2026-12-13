"""sonho_mini — bản tách module đầu tiên của công cụ Sổ nhỏ (chương 8).

Gói này chỉ "re-export" những gì người dùng cần; chi tiết nằm trong module con.
"""
from .doc_tep import doc_giao_dich
from .tien import dinh_dang, tong_tien

__all__ = ["doc_giao_dich", "tong_tien", "dinh_dang"]
__version__ = "0.1.0"
