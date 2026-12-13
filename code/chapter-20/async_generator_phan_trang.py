"""Async generator và async with: đọc giao dịch theo từng trang từ "API" của cửa hàng,
xử lý tới đâu kéo tới đó; dừng sớm vẫn đóng kết nối đúng lúc nhờ aclosing()."""
from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import aclosing, asynccontextmanager
from decimal import Decimal

nhat_ky: list[str] = []
DU_LIEU = [(f"GD{i:03d}", Decimal(15_000 + 5_000 * (i % 4))) for i in range(1, 12)]


@asynccontextmanager
async def ket_noi(ma: int) -> AsyncIterator[str]:
    await asyncio.sleep(0.01)                     # "bắt tay" với máy chủ
    nhat_ky.append(f"mở CH{ma:02d}")
    try:
        yield f"phiên-CH{ma:02d}"
    finally:
        await asyncio.sleep(0)                    # đóng cũng có thể cần await
        nhat_ky.append(f"đóng CH{ma:02d}")


async def tung_trang(phien: str, co_trang: int = 4) -> AsyncIterator[list[tuple[str, Decimal]]]:
    """Async generator: vừa có await (chờ mạng) vừa có yield (trả từng trang)."""
    try:
        for dau in range(0, len(DU_LIEU), co_trang):
            await asyncio.sleep(0.01)             # chờ trang kế tiếp
            nhat_ky.append(f"{phien}: trang {dau // co_trang + 1}")
            yield DU_LIEU[dau:dau + co_trang]
    finally:
        nhat_ky.append(f"{phien}: generator kết thúc")


async def tong_tat_ca() -> Decimal:
    async with ket_noi(3) as phien:
        return sum([gd[1] async for trang in tung_trang(phien) for gd in trang], Decimal(0))


async def tim_giao_dich_lon(nguong: Decimal) -> str | None:
    async with ket_noi(4) as phien:
        async with aclosing(tung_trang(phien)) as cac_trang:   # đảm bảo aclose() khi thoát
            async for trang in cac_trang:
                for ma, tien in trang:
                    if tien >= nguong:
                        return ma                  # dừng sớm: không kéo các trang còn lại
    return None


async def main() -> None:
    print("Tổng 11 giao dịch:", f"{await tong_tat_ca():,} đ")
    print("Nhật ký 1:", nhat_ky)
    nhat_ky.clear()
    print("Giao dịch đầu tiên >= 30.000 đ:", await tim_giao_dich_lon(Decimal(30_000)))
    print("Nhật ký 2:", nhat_ky)


if __name__ == "__main__":
    asyncio.run(main())
