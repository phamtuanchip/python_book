"""Kiểm thử phần kéo dữ liệu song song: không vượt giới hạn đồng thời, quá hạn được ghi nhận."""
from __future__ import annotations

import asyncio

import async_keo_38_cua_hang as kq
from _may_chu_hoa_mai import SO_CUA_HANG, ThongKe, doanh_thu_mau, mo_may_chu


async def _chay(cham: float) -> tuple[dict[int, int], list[int]]:
    async with await mo_may_chu(ThongKe(), cham=cham) as server:
        return await kq.keo_tat_ca(server.sockets[0].getsockname()[1])


def test_du_38_cua_hang_khi_khong_ai_cham() -> None:
    kq.cao_nhat = 0
    ket_qua, loi = asyncio.run(_chay(cham=0.05))
    assert loi == []
    assert ket_qua == {m: doanh_thu_mau(m) for m in range(1, SO_CUA_HANG + 1)}
    assert kq.cao_nhat <= kq.GIOI_HAN_DONG_THOI


def test_cua_hang_cham_bi_danh_dau_qua_han() -> None:
    ket_qua, loi = asyncio.run(_chay(cham=0.6))
    assert loi == [17]
    assert 17 not in ket_qua and len(ket_qua) == SO_CUA_HANG - 1
