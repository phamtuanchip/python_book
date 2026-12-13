"""Máy chủ giả lập API của 38 cửa hàng Hoa Mai, chạy cục bộ bằng asyncio.start_server.

Giao thức dòng chữ đơn giản: client gửi "CH07\n", server chờ một độ trễ cố định theo
mã cửa hàng (giả lập mạng/CSDL chậm) rồi trả một dòng JSON. Không gọi mạng ngoài."""
from __future__ import annotations

import asyncio
import json
import random
from dataclasses import dataclass, field

SO_CUA_HANG = 38
CUA_HANG_CHAM = 17          # cửa hàng số 17 "quen mặt" từ Phần 2: lần này mạng chập chờn


def doanh_thu_mau(ma: int) -> int:
    """Doanh thu ngày (VND) tất định theo mã cửa hàng."""
    return random.Random(ma).randrange(5_000_000, 40_000_000, 1_000)


def do_tre(ma: int, cham: float = 1.0) -> float:
    return cham if ma == CUA_HANG_CHAM else 0.02 + (ma % 4) * 0.01


@dataclass
class ThongKe:
    dang_xu_ly: int = 0
    dong_thoi_cao_nhat: int = 0
    da_phuc_vu: list[int] = field(default_factory=list)


async def mo_may_chu(tk: ThongKe, cham: float = 1.0) -> asyncio.Server:
    async def xu_ly(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        tk.dang_xu_ly += 1
        tk.dong_thoi_cao_nhat = max(tk.dong_thoi_cao_nhat, tk.dang_xu_ly)
        try:
            ma = int((await reader.readline()).decode().strip().removeprefix("CH"))
            await asyncio.sleep(do_tre(ma, cham))
            tk.da_phuc_vu.append(ma)
            writer.write(json.dumps({"ma": ma, "doanh_thu": doanh_thu_mau(ma)}).encode() + b"\n")
            await writer.drain()
        except ConnectionError:
            pass                      # client đã bỏ đi (timeout): không có gì để trả
        finally:
            tk.dang_xu_ly -= 1
            writer.close()

    return await asyncio.start_server(xu_ly, "127.0.0.1", 0)   # cổng 0: hệ điều hành tự chọn


async def keo_mot(cong: int, ma: int) -> int:
    """Client: mở kết nối, hỏi doanh thu một cửa hàng."""
    reader, writer = await asyncio.open_connection("127.0.0.1", cong)
    try:
        writer.write(f"CH{ma:02d}\n".encode())
        await writer.drain()
        return int(json.loads(await reader.readline())["doanh_thu"])
    finally:
        writer.close()
        await writer.wait_closed()
