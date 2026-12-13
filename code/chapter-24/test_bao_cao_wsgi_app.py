"""Test ứng dụng WSGI bằng cách gọi hàm trực tiếp: nhanh, không cần cổng mạng."""
import io
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _bao_cao_app import app  # noqa: E402


def call(method: str, path: str, query: str = "", body: bytes = b"",
         headers: dict[str, str] | None = None) -> tuple[str, dict]:
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path, "QUERY_STRING": query,
               "CONTENT_LENGTH": str(len(body)), "wsgi.input": io.BytesIO(body)}
    environ |= {"HTTP_" + k.upper().replace("-", "_"): v for k, v in (headers or {}).items()}
    got: dict[str, str] = {}
    chunks = app(environ, lambda status, hdrs: got.update(status=status))
    return got["status"], json.loads(b"".join(chunks))


def test_bao_cao_thang_12() -> None:
    status, data = call("GET", "/api/bao-cao", "thang=2026-12")
    assert status == "200 OK"
    assert data["tong_vnd"] >= 70000 and data["theo_hang_muc"]["Vở, bút"] == 25000


@pytest.mark.parametrize("thang", ["", "2026-13", "2026-1", "2026-12' OR 1=1"])
def test_thang_sai_tra_400(thang: str) -> None:
    assert call("GET", "/api/bao-cao", f"thang={thang}")[0] == "400 Bad Request"


def test_ghi_can_token() -> None:
    status, data = call("POST", "/api/giao-dich", body=b"{}",
                        headers={"Authorization": "Bearer sai"})
    assert status == "401 Unauthorized" and "token" in data["loi"]


def test_khong_lo_traceback() -> None:
    status, data = call("POST", "/api/giao-dich", body=b"x" * 10_000)
    assert status.startswith("413") and "Traceback" not in json.dumps(data)
