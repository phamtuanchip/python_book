"""CLI và API được test như hàm: main(argv) và app(environ, start_response)."""
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from so_nho.api import make_app
from so_nho.cli import main

SRC = Path(__file__).resolve().parents[1] / "src"


def test_cli_nhap_roi_bao_cao(make_csv, db_path, capsys) -> None:
    csv_file = make_csv()
    assert main(["--db", str(db_path), "nhap", "--cua-hang", "HM01", str(csv_file)]) == 0
    assert json.loads(capsys.readouterr().out) == {"inserted": 3, "duplicates": 0}
    assert main(["--db", str(db_path), "bao-cao", "2026-12", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert (report["so_giao_dich"], report["tong_vnd"]) == (2, 70000)


def test_cli_loi_ra_stderr_ma_1(db_path, capsys) -> None:
    assert main(["--db", str(db_path), "bao-cao", "2026-12"]) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and "chưa có database" in captured.err


def test_cli_sai_cu_phap_ma_2() -> None:
    with pytest.raises(SystemExit) as exc:
        main(["nhap", "x.csv"])  # thiếu --cua-hang
    assert exc.value.code == 2


def test_python_m_chay_duoc(tmp_path) -> None:
    r = subprocess.run([sys.executable, "-m", "so_nho", "--version"], capture_output=True,
                       text=True, env=dict(os.environ, PYTHONPATH=str(SRC)),
                       timeout=30)
    assert r.returncode == 0 and r.stdout.strip() == "so-nho 1.0.0"


def call(app, path: str, query: str = "", method: str = "GET") -> tuple[str, dict]:
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path, "QUERY_STRING": query,
               "wsgi.input": io.BytesIO()}
    got: dict[str, str] = {}
    body = b"".join(app(environ, lambda status, headers: got.update(status=status)))
    return got["status"], json.loads(body)


def test_api(make_csv, db_path, capsys) -> None:
    main(["--db", str(db_path), "nhap", "--cua-hang", "HM01", str(make_csv())])
    app = make_app(db_path)
    assert call(app, "/api/suc-khoe") == ("200 OK", {"ok": True, "phien_ban": "1.0.0"})
    status, data = call(app, "/api/bao-cao", "thang=2026-12&cua_hang=HM01")
    assert status == "200 OK" and data["tong_vnd"] == 70000
    assert call(app, "/api/bao-cao", "thang=2026-13")[0] == "400 Bad Request"
    assert call(app, "/api/bao-cao", "thang=2026-12&cua_hang=x' OR 1=1")[0] == "400 Bad Request"
    assert call(app, "/api/bao-cao", method="POST")[0] == "405 Method Not Allowed"
    assert call(app, "/khong-co")[0] == "404 Not Found"


def test_api_khi_chua_co_db(tmp_path) -> None:
    status, data = call(make_app(tmp_path / "khong.sqlite3"), "/api/bao-cao", "thang=2026-12")
    assert status == "400 Bad Request" and "chưa có database" in data["loi"]
