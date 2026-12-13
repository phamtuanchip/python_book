"""Kéo doanh thu 38 cửa hàng Hoa Mai song song: TaskGroup + Semaphore + asyncio.timeout.
Máy chủ giả lập chạy cục bộ (xem _may_chu_hoa_mai.py); cửa hàng 17 cố ý trả lời chậm."""
from __future__ import annotations

import asyncio
import time

from _may_chu_hoa_mai import SO_CUA_HANG, ThongKe, doanh_thu_mau, keo_mot, mo_may_chu

GIOI_HAN_DONG_THOI = 8      # không mở quá 8 kết nối cùng lúc tới hệ thống của khách
HAN_CHO = 0.3               # giây cho mỗi cửa hàng
dang_bay = cao_nhat = 0     # đếm số yêu cầu đang "bay" phía client


async def keo_co_han(cong: int, ma: int, sem: asyncio.Semaphore,
                     ket_qua: dict[int, int], loi: list[int]) -> None:
    global dang_bay, cao_nhat
    async with sem:                               # chờ tới lượt nếu đã đủ 8 kết nối
        dang_bay += 1
        cao_nhat = max(cao_nhat, dang_bay)
        try:
            async with asyncio.timeout(HAN_CHO):  # quá hạn -> hủy task con, ném TimeoutError
                ket_qua[ma] = await keo_mot(cong, ma)
        except TimeoutError:
            loi.append(ma)
        finally:
            dang_bay -= 1


async def keo_tat_ca(cong: int) -> tuple[dict[int, int], list[int]]:
    sem = asyncio.Semaphore(GIOI_HAN_DONG_THOI)
    ket_qua: dict[int, int] = {}
    loi: list[int] = []
    async with asyncio.TaskGroup() as tg:         # ra khỏi khối = mọi task đã xong
        for ma in range(1, SO_CUA_HANG + 1):
            tg.create_task(keo_co_han(cong, ma, sem, ket_qua, loi))
    return ket_qua, loi


async def keo_tuan_tu(cong: int) -> dict[int, int]:
    ket_qua: dict[int, int] = {}
    for ma in range(1, SO_CUA_HANG + 1):
        try:
            async with asyncio.timeout(HAN_CHO):
                ket_qua[ma] = await keo_mot(cong, ma)
        except TimeoutError:
            pass
    return ket_qua


async def main() -> None:
    tk = ThongKe()
    async with await mo_may_chu(tk) as server:
        cong = server.sockets[0].getsockname()[1]

        t0 = time.perf_counter()
        tuan_tu = await keo_tuan_tu(cong)
        t_tuan_tu = time.perf_counter() - t0

        t0 = time.perf_counter()
        ket_qua, loi = await keo_tat_ca(cong)
        t_song_song = time.perf_counter() - t0

    mong_doi = sum(doanh_thu_mau(m) for m in range(1, SO_CUA_HANG + 1) if m not in loi)
    print(f"Lấy được {len(ket_qua)}/{SO_CUA_HANG} cửa hàng; quá hạn: {['CH%02d' % m for m in loi]}")
    print(f"Tổng doanh thu đã lấy: {sum(ket_qua.values()):,} đ (khớp kiểm tra: {sum(ket_qua.values()) == mong_doi})")
    print("Tuần tự cũng ra cùng kết quả:", tuan_tu == ket_qua)
    print("Số yêu cầu đồng thời cao nhất phía client:", cao_nhat)
    print("Song song nhanh hơn tuần tự ít nhất 2 lần:", t_tuan_tu / t_song_song >= 2)


if __name__ == "__main__":
    asyncio.run(main())
