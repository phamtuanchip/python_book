"""Coroutine khác task thế nào: gọi hàm async chưa chạy gì cả; await tuần tự
cộng dồn thời gian chờ; create_task cho các lần chờ chồng lên nhau.
Phần cuối nhìn xuống bên dưới: opcode của `await`, tự tay send() vào coroutine,
và bộ nhớ của một task đang chờ (dùng ở Góc chuyên sâu)."""
from __future__ import annotations

import asyncio
import dis
import inspect
import time
import tracemalloc

nhat_ky: list[str] = []


async def keo_cua_hang(ma: int, tre: float) -> int:
    """Giả lập gọi API của một cửa hàng: chờ mạng rồi trả doanh thu (VND)."""
    nhat_ky.append(f"bắt đầu CH{ma:02d}")
    await asyncio.sleep(tre)          # nhường event loop trong lúc "chờ mạng"
    nhat_ky.append(f"xong CH{ma:02d}")
    return ma * 1_000_000


async def tuan_tu() -> float:
    t0 = time.perf_counter()
    for ma, tre in [(1, 0.15), (2, 0.10), (3, 0.05)]:
        await keo_cua_hang(ma, tre)   # chờ xong cửa hàng này mới sang cửa hàng kia
    return time.perf_counter() - t0


async def dong_thoi() -> float:
    t0 = time.perf_counter()
    tasks = [asyncio.create_task(keo_cua_hang(ma, tre))
             for ma, tre in [(1, 0.15), (2, 0.10), (3, 0.05)]]
    ket_qua = [await t for t in tasks]   # thứ tự kết quả = thứ tự task, không phải thứ tự xong
    print("Kết quả theo thứ tự task:", ket_qua)
    return time.perf_counter() - t0


async def lay(ma: int) -> int:
    await asyncio.sleep(0)
    return ma


def ma_lenh(fn: object) -> list[str]:
    return [i.opname for i in dis.get_instructions(fn)]        # type: ignore[arg-type]


async def tao_nhieu_task(n: int) -> int:
    su_kien = asyncio.Event()

    async def cho() -> None:
        await su_kien.wait()

    tracemalloc.start()
    truoc = tracemalloc.get_traced_memory()[0]
    tasks = [asyncio.create_task(cho()) for _ in range(n)]
    await asyncio.sleep(0)                                      # để mọi task chạy tới chỗ chờ
    sau = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    su_kien.set()
    await asyncio.gather(*tasks)
    return (sau - truoc) // n


def main() -> None:
    coro = keo_cua_hang(99, 0)
    print("Gọi hàm async trả về:", type(coro).__name__)
    print("Đã chạy dòng nào chưa?", bool(nhat_ky))
    print("Trạng thái coroutine:", inspect.getcoroutinestate(coro))
    coro.close()                       # dọn coroutine chưa từng chạy, tránh cảnh báo

    t_tuan_tu = asyncio.run(tuan_tu())
    print("Tuần tự  :", nhat_ky)
    nhat_ky.clear()
    t_dong_thoi = asyncio.run(dong_thoi())
    print("Đồng thời:", nhat_ky)
    # Tổng thời gian chờ là 0,30 giây; đồng thời chỉ mất bằng lần chờ dài nhất (0,15).
    print("Tuần tự ≈ tổng các lần chờ (>= 0,30 s):", t_tuan_tu >= 0.30)
    print("Đồng thời ≈ lần chờ dài nhất (< 0,25 s):", t_dong_thoi < 0.25)

    print("--- Bên dưới ---")
    quan_trong = [op for op in ma_lenh(lay) if op in {"RETURN_GENERATOR", "GET_AWAITABLE",
                  "SEND", "YIELD_VALUE", "END_SEND", "CLEANUP_THROW"}]
    print("Opcode then chốt của `await`:", quan_trong)
    coro2 = lay(1)
    coro2.send(None)                      # tự tay "làm event loop": chạy tới yield đầu tiên
    try:
        coro2.send(None)                  # lần hai: hàm return -> StopIteration mang giá trị
    except StopIteration as stop:
        print("Giá trị trả về nằm trong StopIteration.value:", stop.value)
    moi_task = asyncio.run(tao_nhieu_task(10_000))
    print("Bộ nhớ Python mỗi task đang chờ: khoảng", round(moi_task, -2), "byte")
    print("Dưới 2 KB/task:", moi_task < 2048)


if __name__ == "__main__":
    main()
