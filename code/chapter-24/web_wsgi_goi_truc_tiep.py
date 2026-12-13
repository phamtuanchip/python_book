"""WSGI chỉ là một hàm: app(environ, start_response) -> các khối bytes.

Gọi app trực tiếp, không mạng, không server: dựng environ bằng wsgiref.util, ghi lại
status/headers qua start_response giả. Đây cũng là cách test ứng dụng web nhanh nhất.
"""
import io
import json
import sys
from wsgiref.util import setup_testing_defaults
from wsgiref.validate import validator

from _bao_cao_app import TOKEN, app


def call(method: str, path: str, query: str = "", body: bytes = b"",
         headers: dict[str, str] | None = None) -> None:
    environ: dict = {"REQUEST_METHOD": method, "SCRIPT_NAME": "", "PATH_INFO": path,
                     "QUERY_STRING": query,
                     "CONTENT_LENGTH": str(len(body)), "wsgi.input": io.BytesIO(body)}
    for k, v in (headers or {}).items():
        environ["HTTP_" + k.upper().replace("-", "_")] = v
    setup_testing_defaults(environ)  # điền SERVER_NAME, wsgi.version, wsgi.errors...
    captured = {}

    def start_response(status, response_headers, exc_info=None):
        captured["status"], captured["headers"] = status, response_headers
        return lambda data: None  # hàm write() cũ, WSGI hiện đại không dùng

    # validator() kiểm app có tuân chuẩn PEP 3333 không (sai sẽ ném AssertionError).
    result = validator(app)(environ, start_response)
    data = b"".join(result)
    result.close()
    print(f"{method} {path}{'?' + query if query else ''} -> {captured['status']}")
    print("   ", json.loads(data))
    return environ


env = call("GET", "/api/bao-cao", "thang=2026-12")
call("GET", "/api/bao-cao", "thang=2026-13")
call("POST", "/api/bao-cao")
call("POST", "/api/giao-dich", body=b'{"txn_id": "A009"}')
sale = json.dumps({"txn_id": "A009", "sold_on": "2026-12-24",
                   "category": "Thiệp", "amount_vnd": 15000}).encode()
auth = {"Authorization": f"Bearer {TOKEN}"}
call("POST", "/api/giao-dich", body=sale, headers=auth)
call("POST", "/api/giao-dich", body=sale, headers=auth)  # gửi lại: không nhân đôi
call("GET", "/api/bao-cao", "thang=2026-12")
call("GET", "/khong-co")

print("environ là dict thường với", len(env), "khóa, ví dụ:",
      {k: env[k] for k in ("REQUEST_METHOD", "PATH_INFO", "SERVER_PROTOCOL", "wsgi.url_scheme")})
print("sys.getsizeof(environ) =", sys.getsizeof(env), "byte (chỉ bảng băm, chưa kể giá trị)")
