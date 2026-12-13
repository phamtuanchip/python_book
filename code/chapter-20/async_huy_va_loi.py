"""Hủy (cancel) và lỗi trong asyncio: CancelledError đi qua finally, TaskGroup hủy anh em
khi một task lỗi và gom lỗi thành ExceptionGroup, so với gather(return_exceptions=True)."""
from __future__ import annotations

import asyncio

nhat_ky: list[str] = []


async def tai_file_lon(ma: int) -> None:
    nhat_ky.append(f"CH{ma:02d}: mở kết nối")
    try:
        await asyncio.sleep(10)                  # điểm await = điểm có thể bị hủy
        nhat_ky.append(f"CH{ma:02d}: xong")      # không bao giờ tới đây
    except asyncio.CancelledError:
        nhat_ky.append(f"CH{ma:02d}: bị hủy -> dọn dẹp")
        raise                                    # PHẢI ném lại, đừng nuốt
    finally:
        nhat_ky.append(f"CH{ma:02d}: đóng kết nối")


async def doc_ngay(ma: int, ngay: str, tre: float) -> str:
    await asyncio.sleep(tre)
    d, m = map(int, ngay.split("/")[:2])
    if m == 2 and d > 29:
        raise ValueError(f"CH{ma:02d}: ngày không tồn tại {ngay}")
    return f"CH{ma:02d} ok"


async def phan_a_cancel() -> None:
    task = asyncio.create_task(tai_file_lon(5))
    await asyncio.sleep(0.01)                    # cho task chạy tới điểm await đầu tiên
    task.cancel()                                # chỉ "đặt lịch" ném CancelledError vào task
    try:
        await task
    except asyncio.CancelledError:
        pass
    print("A) task.cancelled():", task.cancelled())
    print("   nhật ký:", nhat_ky)


async def phan_b_taskgroup() -> None:
    nhat_ky.clear()
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(tai_file_lon(1))
            tg.create_task(doc_ngay(17, "31/02/2026", 0.02))   # lỗi sau 0,02 giây
            tg.create_task(doc_ngay(18, "30/02/2026", 0.30))   # bị hủy trước khi kịp lỗi
            tg.create_task(tai_file_lon(2))
    except* ValueError as nhom:
        print("B) TaskGroup ném", type(nhom).__name__, "gồm",
              [str(e) for e in nhom.exceptions])
    print("   nhật ký:", nhat_ky)


async def phan_c_gather() -> None:
    kq = await asyncio.gather(doc_ngay(3, "15/02/2026", 0.01),
                              doc_ngay(17, "31/02/2026", 0.01),
                              return_exceptions=True)    # lỗi thành giá trị trong danh sách
    print("C) gather(return_exceptions=True):", [repr(x) for x in kq])


async def phan_d_timeout() -> None:
    try:
        async with asyncio.timeout(0.05) as cm:
            await asyncio.sleep(1)
    except TimeoutError:
        print("D) timeout: TimeoutError; cm.expired() =", cm.expired())
    try:
        await asyncio.wait_for(asyncio.sleep(1), timeout=0.05)
    except TimeoutError:
        print("   wait_for cũng ném TimeoutError (là builtins.TimeoutError:",
              asyncio.TimeoutError is TimeoutError, ")")


async def main() -> None:
    await phan_a_cancel()
    await phan_b_taskgroup()
    await phan_c_gather()
    await phan_d_timeout()


if __name__ == "__main__":
    asyncio.run(main())
