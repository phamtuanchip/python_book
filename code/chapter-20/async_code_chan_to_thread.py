"""Trộn sync và async: một lời gọi chặn (time.sleep, đọc file, thư viện không async)
làm đứng cả event loop; asyncio.to_thread đẩy nó sang thread. Kèm hai lỗi kinh điển:
quên await và gọi asyncio.run() khi loop đang chạy."""
from __future__ import annotations

import asyncio
import gc
import time
import warnings


def doc_file_excel_cu(giay: float) -> str:
    """Hàm đồng bộ 'cũ' (vd. thư viện đọc Excel không có bản async)."""
    time.sleep(giay)
    return "đã đọc"


async def nhip_tim(dem: list[int], dung: asyncio.Event) -> None:
    """Đập mỗi 20 ms; nếu loop bị chặn, nhịp tim sẽ 'ngừng'."""
    while not dung.is_set():
        dem[0] += 1
        await asyncio.sleep(0.02)


async def thu(cach: str) -> int:
    dem, dung = [0], asyncio.Event()
    tim = asyncio.create_task(nhip_tim(dem, dung))
    await asyncio.sleep(0)                       # cho nhịp tim chạy lần đầu
    truoc = dem[0]
    if cach == "gọi thẳng":
        doc_file_excel_cu(0.3)                   # SAI: chặn cả loop 0,3 giây
    else:
        await asyncio.to_thread(doc_file_excel_cu, 0.3)   # loop vẫn chạy trong lúc chờ
    so_nhip = dem[0] - truoc
    dung.set()
    await tim
    return so_nhip


async def quen_await() -> None:
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        asyncio.sleep(0.01)                      # SAI: tạo coroutine rồi vứt đi
        gc.collect()
    print("Quên await ->", w[0].category.__name__, ":", w[0].message)


async def run_long_nhau() -> None:
    coro = asyncio.sleep(0)
    try:
        asyncio.run(coro)                        # SAI: đang ở trong loop rồi
    except RuntimeError as e:
        coro.close()
        print("asyncio.run() trong loop ->", e)


async def main() -> None:
    chan = await thu("gọi thẳng")
    khong_chan = await thu("to_thread")
    print("Số nhịp tim trong 0,3 s khi gọi thẳng:", chan)
    print("Khi dùng to_thread có ít nhất 5 nhịp:", khong_chan >= 5)
    await quen_await()
    await run_long_nhau()


if __name__ == "__main__":
    asyncio.run(main())
