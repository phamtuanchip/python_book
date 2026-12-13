"""ASGI: phiên bản async của WSGI. Ứng dụng là một coroutine app(scope, receive, send).

Không cần uvicorn: ta tự đóng vai server, đưa scope + các message vào, gom message ra.
Hai request chậm (mỗi cái "đợi DB" 0,2 giây) chạy chồng lên nhau trên MỘT thread.
"""
import asyncio
import json
import time


async def app(scope: dict, receive, send) -> None:
    assert scope["type"] == "http"
    await receive()  # message "http.request" (body rỗng với GET)
    await asyncio.sleep(0.2)  # giả lập chờ truy vấn cơ sở dữ liệu bất đồng bộ
    body = json.dumps({"duong_dan": scope["path"], "tong_vnd": 70000}).encode()
    await send({"type": "http.response.start", "status": 200,
                "headers": [(b"content-type", b"application/json")]})
    await send({"type": "http.response.body", "body": body})


async def fake_server(path: str) -> list[dict]:
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
             "method": "GET", "path": path, "query_string": b"", "headers": []}
    sent: list[dict] = []

    async def receive() -> dict:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict) -> None:
        sent.append(message)

    await app(scope, receive, send)
    return sent


async def main() -> None:
    start = time.perf_counter()
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(fake_server(p)) for p in ("/hm01", "/hm17")]
    elapsed = time.perf_counter() - start
    for task in tasks:
        for message in task.result():
            print(message)
    print(f"Hai request mỗi cái chờ 0,2 s, tổng thời gian dưới 0,35 s: {elapsed < 0.35}")


asyncio.run(main())
