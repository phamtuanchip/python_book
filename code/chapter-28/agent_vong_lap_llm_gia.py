"""Vòng lặp agent + tool calling, với một "LLM giả" trả lời theo kịch bản.

Không gọi API thật. Hình dạng tin nhắn mô phỏng Messages API của Anthropic:
assistant trả về khối `tool_use`, chương trình chạy công cụ rồi gửi lại `tool_result`.
Mô hình chỉ ĐỀ XUẤT lời gọi; chính vòng lặp của ta quyết định có chạy hay không.
"""
from __future__ import annotations

import csv
import json
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"

TOOLS = [
    {"name": "liet_ke_cot", "description": "Liệt kê tên cột của bảng giao dịch.",
     "input_schema": {"type": "object", "properties": {}, "required": []}},
    {"name": "tong_doanh_thu", "description": "Tổng doanh thu (VND) và số giao dịch của một tháng.",
     "input_schema": {"type": "object", "properties": {"thang": {"type": "string",
                      "pattern": r"^\d{4}-\d{2}$"}}, "required": ["thang"]}},
]


def liet_ke_cot() -> dict:
    with DATA.open(encoding="utf-8", newline="") as f:
        return {"cot": next(csv.reader(f))}


def tong_doanh_thu(thang: str) -> dict:
    total, count = Decimal(0), 0
    with DATA.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["sold_on"].startswith(thang):
                total += Decimal(row["amount_vnd"])
                count += 1
    return {"thang": thang, "so_giao_dich": count, "tong_vnd": int(total)}


REGISTRY = {"liet_ke_cot": liet_ke_cot, "tong_doanh_thu": tong_doanh_thu}


class FakeLLM:
    """Kịch bản cố định: hỏi cột -> gọi tổng tháng -> trả lời bằng lời."""

    def __init__(self) -> None:
        self.turn = 0

    def create(self, messages: list[dict], tools: list[dict]) -> dict:
        self.turn += 1
        if self.turn == 1:
            return {"stop_reason": "tool_use", "content": [
                {"type": "text", "text": "Tôi cần xem bảng có những cột nào."},
                {"type": "tool_use", "id": "toolu_01", "name": "liet_ke_cot", "input": {}}]}
        if self.turn == 2:
            return {"stop_reason": "tool_use", "content": [
                {"type": "tool_use", "id": "toolu_02", "name": "tong_doanh_thu",
                 "input": {"thang": "2026-12"}}]}
        ket_qua = json.loads(messages[-1]["content"][0]["content"])
        tong = f"{ket_qua['tong_vnd']:,}".replace(",", ".")  # 70.000 kiểu Việt Nam
        return {"stop_reason": "end_turn", "content": [{"type": "text", "text":
                f"Tháng 12/2026 có {ket_qua['so_giao_dich']} giao dịch, tổng {tong} đồng."}]}


def run_agent(question: str, llm: FakeLLM, max_turns: int = 5) -> str:
    messages: list[dict] = [{"role": "user", "content": question}]
    for turn in range(1, max_turns + 1):
        response = llm.create(messages, TOOLS)
        messages.append({"role": "assistant", "content": response["content"]})
        if response["stop_reason"] == "end_turn":
            return next(b["text"] for b in response["content"] if b["type"] == "text")
        results = []
        for block in response["content"]:
            if block["type"] != "tool_use":
                continue
            print(f"[lượt {turn}] mô hình xin gọi {block['name']}({block['input']})")
            fn = REGISTRY.get(block["name"])
            if fn is None:  # mô hình "bịa" ra công cụ không tồn tại
                results.append({"type": "tool_result", "tool_use_id": block["id"],
                                "content": "không có công cụ này", "is_error": True})
                continue
            schema = next(t["input_schema"] for t in TOOLS if t["name"] == block["name"])
            if set(block["input"]) != set(schema["required"]):  # kiểm tra đầu vào tối thiểu
                results.append({"type": "tool_result", "tool_use_id": block["id"],
                                "content": "tham số không hợp lệ", "is_error": True})
                continue
            output = fn(**block["input"])
            print(f"          -> {output}")
            results.append({"type": "tool_result", "tool_use_id": block["id"],
                            "content": json.dumps(output, ensure_ascii=False)})
        messages.append({"role": "user", "content": results})
    return "Dừng: quá số lượt cho phép."


answer = run_agent("Tháng 12 năm nay bán được bao nhiêu?", FakeLLM())
print("Trả lời chị Hà:", answer)
