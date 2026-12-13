"""Một event loop tự chế ~60 dòng: hàng đợi callback + hẹn giờ + selectors.
Tác vụ là generator; `yield ("doc", sock)` nghĩa là "đánh thức tôi khi sock có dữ liệu",
`yield ("ngu", giay)` nghĩa là "đánh thức tôi sau chừng ấy giây". asyncio làm đúng
những việc này, chỉ là đầy đủ và nhanh hơn nhiều."""
from __future__ import annotations

import heapq
import itertools
import selectors
import socket
import time
from collections import deque
from collections.abc import Callable, Generator

type TacVu = Generator[tuple[str, object], object, None]


class VongLapNho:
    def __init__(self) -> None:
        self.san_sang: deque[Callable[[], None]] = deque()   # callback chạy ở vòng tới
        self.hen_gio: list[tuple[float, int, Callable[[], None]]] = []
        self.dem = itertools.count()                          # phá hòa khi trùng giờ
        self.sel = selectors.DefaultSelector()                # epoll/kqueue/select tùy OS
        self.so_vong = 0

    def call_soon(self, cb: Callable[[], None]) -> None:
        self.san_sang.append(cb)

    def call_later(self, giay: float, cb: Callable[[], None]) -> None:
        heapq.heappush(self.hen_gio, (time.monotonic() + giay, next(self.dem), cb))

    def spawn(self, tv: TacVu) -> None:
        self.call_soon(lambda: self._buoc(tv, None))

    def _buoc(self, tv: TacVu, gia_tri: object) -> None:
        try:
            lenh, doi_so = tv.send(gia_tri)                   # chạy tới yield kế tiếp
        except StopIteration:
            return
        if lenh == "ngu":
            self.call_later(doi_so, lambda: self._buoc(tv, None))   # type: ignore[arg-type]
        elif lenh == "doc":
            sock: socket.socket = doi_so                       # type: ignore[assignment]
            def khi_doc_duoc() -> None:
                self.sel.unregister(sock)
                self._buoc(tv, sock.recv(1024))
            self.sel.register(sock, selectors.EVENT_READ, khi_doc_duoc)

    def run(self) -> None:
        while self.san_sang or self.hen_gio or self.sel.get_map():
            self.so_vong += 1
            # 1) Tính được ngủ bao lâu: 0 nếu còn việc sẵn, tới hẹn giờ gần nhất nếu không.
            cho = 0.0 if self.san_sang else (
                max(0.0, self.hen_gio[0][0] - time.monotonic()) if self.hen_gio else None)
            # 2) Hỏi hệ điều hành: socket nào đã có dữ liệu? (chỗ duy nhất loop "ngủ")
            if self.sel.get_map():
                for key, _ in self.sel.select(cho):
                    self.call_soon(key.data)
            elif cho:
                time.sleep(cho)
            # 3) Chuyển hẹn giờ đã tới hạn sang hàng đợi, 4) chạy các callback sẵn sàng.
            while self.hen_gio and self.hen_gio[0][0] <= time.monotonic():
                self.call_soon(heapq.heappop(self.hen_gio)[2])
            for _ in range(len(self.san_sang)):
                self.san_sang.popleft()()


def cua_hang(ten: str, sock: socket.socket, tre: float, doanh_thu: int) -> TacVu:
    yield ("ngu", tre)                                         # "xử lý" ở phía cửa hàng
    sock.send(f"{ten}:{doanh_thu}".encode())
    print(f"  [{ten}] đã gửi số liệu")


def tong_hop(socks: list[socket.socket]) -> TacVu:
    tong = 0
    for s in socks:
        du_lieu = yield ("doc", s)                             # chờ, không chặn ai khác
        ten, so = bytes(du_lieu).decode().split(":")           # type: ignore[arg-type]
        tong += int(so)
        print(f"  [tổng hợp] nhận {ten} -> cộng dồn {tong:,} đ")


if __name__ == "__main__":
    loop = VongLapNho()
    cap = [socket.socketpair() for _ in range(3)]
    for i, (a, _b) in enumerate(cap):
        loop.spawn(cua_hang(f"CH{i + 1:02d}", a, tre=0.03 * (i + 1), doanh_thu=(i + 1) * 45_000))
    loop.spawn(tong_hop([b for _a, b in cap]))
    loop.run()
    print("Số vòng lặp đã chạy ít hơn 20:", loop.so_vong < 20)
    for a, b in cap:
        a.close(); b.close()
