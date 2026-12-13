"""Test Chương 19: bộ đếm có Lock luôn đúng, bất kể số thread."""
import threading

import pytest


class BoDem:
    def __init__(self) -> None:
        self.n = 0
        self._khoa = threading.Lock()

    def tang(self) -> None:
        with self._khoa:
            self.n += 1


@pytest.mark.parametrize("so_thread", [1, 4, 16])
def test_bo_dem_co_khoa(so_thread):
    bd = BoDem()

    def chay():
        for _ in range(5_000):
            bd.tang()

    ds = [threading.Thread(target=chay) for _ in range(so_thread)]
    for t in ds:
        t.start()
    for t in ds:
        t.join()
    assert bd.n == so_thread * 5_000
