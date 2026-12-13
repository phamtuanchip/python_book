"""HTTP chỉ là văn bản đi trên TCP: gửi một request viết tay qua socket, đọc response thô.

Server là http.server của thư viện chuẩn, chạy trên một thread, cổng do hệ điều hành
cấp (cổng 0), chỉ nghe 127.0.0.1. Các header thay đổi theo lần chạy (Date, Server) bị lược.
"""
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self) -> None:
        body = f'{{"ban_hoi": "{self.path}", "tong_vnd": 70000}}'.encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        pass  # tắt log ra stderr cho output gọn


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
port = server.server_address[1]

request = (
    "GET /bao-cao?thang=2026-12 HTTP/1.1\r\n"
    f"Host: 127.0.0.1:{port}\r\n"
    "Accept: application/json\r\n"
    "Connection: close\r\n"
    "\r\n"  # dòng trống: hết phần header
)
print("=== Request (đúng từng byte gửi đi) ===")
print(request.replace("\r\n", "\\r\\n\n").replace(str(port), "<cổng>"), end="")

with socket.create_connection(("127.0.0.1", port)) as sock:
    sock.sendall(request.encode("ascii"))
    raw = b""
    while chunk := sock.recv(4096):
        raw += chunk

head, _, body = raw.partition(b"\r\n\r\n")
print("=== Response ===")
for line in head.decode("latin-1").split("\r\n"):
    if not line.startswith(("Date:", "Server:")):
        print(line)
print()
print(body.decode())
print(f"Tổng: {len(raw)} byte thô, trong đó body {len(body)} byte")
server.shutdown()
server.server_close()
