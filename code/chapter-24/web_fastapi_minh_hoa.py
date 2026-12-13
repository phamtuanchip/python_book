"""Cùng API báo cáo viết bằng FastAPI — chỉ để so sánh, KHÔNG chạy trong verify.

Yêu cầu: pip/uv add fastapi uvicorn (không có trong môi trường ví dụ của sách).
Chạy thử: uvicorn web_fastapi_minh_hoa:app --host 127.0.0.1 --port 8000
"""
# verify: skip-run
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from _bao_cao_app import HttpError, report

app = FastAPI(title="Sổ nhỏ — báo cáo nội bộ")


class BaoCao(BaseModel):
    thang: str
    so_giao_dich: int
    tong_vnd: int
    theo_hang_muc: dict[str, int]


@app.get("/api/bao-cao", response_model=BaoCao)
def bao_cao(thang: Annotated[str, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]) -> dict:
    # FastAPI tự kiểm tra pattern, trả 422 kèm mô tả lỗi nếu sai; tự sinh tài liệu /docs.
    try:
        return report(thang)
    except HttpError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
