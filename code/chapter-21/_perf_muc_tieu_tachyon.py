"""Chương trình 'nạn nhân' cho profiler lấy mẫu: chạy báo cáo bản chậm hai lần."""
from _bao_cao_hoa_mai import bao_cao_cham, sinh_du_lieu

dong = sinh_du_lieu(8_000)
for _ in range(2):
    bao_cao_cham(dong)
