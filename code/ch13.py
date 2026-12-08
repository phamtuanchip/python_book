# ch13.py
from concurrent.futures import ThreadPoolExecutor
from time import sleep

def read_one(source: str) -> str:
    sleep(0.02)  # mô phỏng chờ I/O, không gọi mạng
    return source.upper()

with ThreadPoolExecutor(max_workers=2) as pool:
    print(list(pool.map(read_one, ["a.csv", "b.csv"])))
