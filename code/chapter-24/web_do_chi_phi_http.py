"""Góc chuyên sâu: một request đi qua bao nhiêu tầng, và mỗi tầng tốn bao nhiêu?

So 300 lần gọi app WSGI trực tiếp (chỉ là gọi hàm) với 300 request HTTP thật qua
wsgiref (mỗi request: kết nối TCP mới, phân tích header, dựng environ, một thread mới).
In tỉ lệ thay vì số tuyệt đối; con số cụ thể phụ thuộc máy.
"""
import http.client
import io
import threading
import time
from collections import Counter
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server
from socketserver import ThreadingMixIn

from _bao_cao_app import app

N = 300


class QuietHandler(WSGIRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass


class ThreadingWSGIServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True


def direct() -> None:
    environ = {"REQUEST_METHOD": "GET", "PATH_INFO": "/api/bao-cao",
               "QUERY_STRING": "thang=2026-12", "wsgi.input": io.BytesIO()}
    b"".join(app(environ, lambda status, headers: None))


seen_threads: Counter[str] = Counter()


def tracking_app(environ, start_response):
    seen_threads[threading.current_thread().name] += 1
    return app(environ, start_response)


httpd = make_server("127.0.0.1", 0, tracking_app, server_class=ThreadingWSGIServer,
                    handler_class=QuietHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()


def over_http() -> None:
    conn = http.client.HTTPConnection("127.0.0.1", httpd.server_port, timeout=5)
    conn.request("GET", "/api/bao-cao?thang=2026-12")
    conn.getresponse().read()
    conn.close()


timings = {}
for fn in (direct, over_http):
    start = time.perf_counter()
    for _ in range(N):
        fn()
    timings[fn.__name__] = (time.perf_counter() - start) / N

ratio = timings["over_http"] / timings["direct"]
print(f"Gọi trực tiếp: dưới 1 ms/lần? {timings['direct'] < 1e-3}")
print(f"Qua HTTP chậm hơn gọi trực tiếp ít nhất 10 lần? {ratio >= 10}")
print(f"{seen_threads.total()} request được phục vụ bởi {len(seen_threads)} thread khác nhau")
print("Hàm chạy trong mỗi thread:", sorted({n.split(" ")[1] for n in seen_threads}))
httpd.shutdown()
httpd.server_close()
