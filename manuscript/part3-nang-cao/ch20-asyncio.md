---
chapter: 20
title: "asyncio — một luồng, hàng trăm việc chờ"
part: 3
code: code/chapter-20
---

# Chương 20. asyncio — một luồng, hàng trăm việc chờ

## Mục tiêu

Chương 19 cho chúng ta thread và process: hai cách chạy nhiều việc cùng lúc bằng cách nhờ hệ điều hành chia thời gian CPU. Chương này đi theo hướng thứ ba, hướng mà phần lớn dịch vụ mạng Python hiện đại chọn: **một thread duy nhất**, nhưng không bao giờ ngồi không trong lúc chờ. Đọc xong chương, bạn sẽ:

- phân biệt rõ **coroutine**, **task** và **event loop**, và biết chính xác dòng code nào chạy khi nào;
- hiểu event loop bên dưới là gì: một vòng lặp gồm hàng đợi callback, hẹn giờ và lời gọi `select`/`epoll` tới hệ điều hành; chúng ta sẽ tự viết một cái trong 60 dòng;
- dùng thành thạo bộ công cụ "có cấu trúc" của asyncio hiện đại: `TaskGroup`, `asyncio.timeout`, `Semaphore`, hủy (cancel) đúng cách, async generator và `async with`;
- biết cách sống chung với code đồng bộ: `asyncio.to_thread`, và nhận ra ba lỗi kinh điển khi trộn sync với async;
- chọn đúng giữa thread, process và asyncio cho từng loại việc.

Ví dụ xuyên suốt: kéo số liệu của 38 cửa hàng Hoa Mai. Chúng ta không gọi mạng thật. Mọi "máy chủ" trong chương là máy chủ cục bộ dựng bằng `asyncio.start_server` hoặc giả lập bằng `asyncio.sleep`, nên ví dụ chạy được ở bất cứ đâu và cho ra cùng một kết quả.

## Câu chuyện: 38 lần chờ

Thứ Hai cuối tháng 11 năm 2026. Báo cáo mùa tựu trường của Hoa Mai đã nhanh hơn nhiều so với hồi tháng 9, nhưng chị Hà vẫn chưa hài lòng.

— Phần tính toán giờ chạy mấy chục giây, chị biết. Nhưng sáng nào cũng phải đợi gần chục phút mới bắt đầu được. Đợi cái gì vậy em?

Lan mở log ra. Trước khi tính, công cụ phải gọi API của từng cửa hàng để kéo giao dịch trong ngày. Ba mươi tám cửa hàng, gọi lần lượt. Mỗi lời gọi mất từ vài trăm mili giây tới vài giây tùy đường truyền, và cửa hàng số 17 (đúng cái cửa hàng từng có ngày 31/02 trong file ở Phần 2) thỉnh thoảng treo hẳn tới khi hết thời gian chờ mặc định.

— CPU gần như rảnh suốt mấy phút đó, — Lan nói. — Chương trình chỉ ngồi đợi mạng.

Anh Quân gật đầu:

— Vậy câu hỏi không phải là "làm sao tính nhanh hơn", mà là "làm sao đợi khéo hơn". Ba mươi tám lần đợi đó có phụ thuộc gì vào nhau không?

— Không ạ. Cửa hàng nào cũng độc lập.

— Thế thì đợi cả 38 cùng lúc. Tuần trước em dùng thread rồi, chạy được. Tuần này thử asyncio: một thread thôi, mà đợi được hàng trăm, hàng nghìn kết nối.

Anh Bảo, từ bàn bên kia, không ngẩng lên:

— Đợi cùng lúc thì được, nhưng đừng mở 38 kết nối một phát vào hệ thống của khách. Bên Hoa Mai họ chặn IP nếu quá 10 kết nối đồng thời đấy. Và cái cửa hàng 17 kia, đặt hạn chờ cho nó. Anh không muốn báo cáo cả chuỗi treo vì một cửa hàng.

Ba yêu cầu đó (song song, giới hạn số kết nối, có hạn chờ) chính là xương sống của chương này.

## Kiến thức

### 1. Vì sao cần asyncio khi đã có thread

Hãy nhìn công việc của Lan theo thời gian. Với mỗi cửa hàng, chương trình gửi yêu cầu (vài micro giây CPU), rồi chờ phản hồi (hàng trăm mili giây không làm gì), rồi phân tích JSON (vài mili giây CPU). Tỉ lệ "làm" trên "chờ" có thể là 1 trên 100. Loại việc này gọi là **I/O-bound**: giới hạn bởi tốc độ vào/ra, không phải tốc độ CPU.

Chương 19 đã giải bài này bằng thread: mỗi cửa hàng một thread, khi thread này chờ socket thì hệ điều hành cho thread khác chạy, và GIL được nhả ra trong lúc chờ I/O. Cách đó đúng và đơn giản. Nhưng nó có ba cái giá. Mỗi thread hệ điều hành giữ một stack riêng (thường cỡ MB bộ nhớ ảo được đặt trước), nên vài nghìn thread là bắt đầu nặng. Việc chuyển giữa các thread do hệ điều hành quyết định, ở bất kỳ điểm nào, nên mọi dữ liệu dùng chung đều cần khóa. Và không có cách gọn gàng nào để "hủy" một thread đang chờ.

asyncio đi hướng khác: **đa nhiệm hợp tác** (cooperative multitasking). Chỉ có một thread. Mỗi tác vụ tự nguyện nhường quyền điều khiển tại những điểm được đánh dấu rõ bằng từ khóa `await`. Một thành phần trung tâm gọi là **event loop** giữ danh sách mọi tác vụ đang chờ, hỏi hệ điều hành "socket nào đã có dữ liệu?", rồi đánh thức đúng tác vụ cần đánh thức. Vì việc chuyển chỉ xảy ra tại `await`, đoạn code giữa hai `await` chạy liền một mạch, không ai chen ngang, nên phần lớn trường hợp không cần khóa.

Cái giá của asyncio cũng rõ ràng: mọi thứ trên đường đi phải "biết async". Một lời gọi chặn (blocking) duy nhất, như `time.sleep` hay một thư viện HTTP đồng bộ, sẽ làm đứng toàn bộ chương trình. Chúng ta sẽ thấy điều đó bằng số đo ở mục 7.

### 2. Coroutine, task và event loop

Một hàm khai báo bằng `async def` là **hàm coroutine**. Điều đầu tiên làm người mới bối rối: gọi nó không chạy dòng nào trong thân hàm cả. Lời gọi chỉ tạo ra một đối tượng **coroutine**, một thứ giống generator (Chương 11) đang đứng yên ở vạch xuất phát. Muốn nó chạy, phải có ai đó "đẩy" nó: hoặc `await` nó từ một coroutine khác, hoặc giao nó cho event loop dưới dạng **task**.

`await x` có nghĩa là: "tạm dừng coroutine hiện tại cho tới khi `x` có kết quả; trong lúc đó, event loop cứ đi làm việc khác". Nếu ta `await` lần lượt ba coroutine, chúng chạy lần lượt, đúng như code đồng bộ. Muốn chúng chạy chồng lên nhau, phải bọc mỗi coroutine thành một `Task` bằng `asyncio.create_task`. Task là coroutine đã được đăng ký với event loop: loop sẽ tự đẩy nó chạy ngay khi có cơ hội, không cần ai `await`. `await task` sau đó chỉ là lấy kết quả.

{{py:chapter-20/async_coroutine_vs_task}}

{{out:chapter-20/async_coroutine_vs_task}}

Ba dòng đầu xác nhận điều vừa nói: gọi `keo_cua_hang(99, 0)` trả về một `coroutine` ở trạng thái `CORO_CREATED`, và nhật ký vẫn trống. Ta gọi `coro.close()` để dọn nó; nếu không, Python sẽ cảnh báo "coroutine was never awaited" khi bộ thu gom rác gặp nó.

Phần "Bên dưới" ở cuối output dành cho Góc chuyên sâu; tạm bỏ qua nó. Hai nhật ký sau đó là bài học quan trọng nhất của mục này. Bản tuần tự: bắt đầu 1, xong 1, bắt đầu 2, xong 2, như một hàng người xếp hàng. Bản dùng task: cả ba "bắt đầu" xảy ra trước, rồi ai chờ ngắn nhất xong trước (cửa hàng 3 chờ 0,05 giây, xong đầu tiên). Nhưng danh sách kết quả vẫn theo thứ tự task được tạo, vì ta `await` từng task theo đúng thứ tự đó. Thời gian tổng của bản đồng thời bằng lần chờ dài nhất, không phải tổng các lần chờ.

`asyncio.run(coro)` là cửa vào duy nhất mà phần lớn chương trình cần: nó tạo event loop mới, chạy coroutine tới khi xong, hủy mọi task còn sót, đóng loop. Một chương trình asyncio điển hình chỉ gọi `asyncio.run` đúng một lần, ở `if __name__ == "__main__":`.

> **Lưu ý:** Tài liệu cũ hay viết `loop = asyncio.get_event_loop(); loop.run_until_complete(...)`. Đừng chép kiểu đó vào code mới. Hệ thống "event loop policy" đứng sau nó đã bị đánh dấu lỗi thời từ Python 3.14 và trên 3.15.2 gọi `asyncio.get_event_loop_policy()` phát `DeprecationWarning` báo sẽ bị gỡ ở 3.16 (chúng tôi đã chạy thử). Dùng `asyncio.run`, hoặc `asyncio.Runner` nếu cần chạy nhiều coroutine trên cùng một loop.

### 3. Event loop bên dưới: tự viết một cái

"Event loop" nghe trừu tượng, nhưng thực chất nó là một vòng `while` với bốn bước, lặp lại tới khi hết việc:

```text
 ┌──────────────────────────────────────────────────────────────┐
 │ while còn việc:                                              │
 │   1. tính được phép ngủ bao lâu                              │
 │      (0 nếu hàng đợi còn callback, tới hẹn giờ gần nhất nếu  │
 │       không)                                                 │
 │   2. selector.select(timeout)  ← CHỖ DUY NHẤT loop "ngủ":    │
 │      hệ điều hành báo socket nào sẵn sàng đọc/ghi            │
 │   3. chuyển hẹn giờ đã tới hạn + socket sẵn sàng             │
 │      thành callback trong hàng đợi                           │
 │   4. chạy lần lượt mọi callback đang có trong hàng đợi       │
 └──────────────────────────────────────────────────────────────┘
```

Bước 2 dùng module `selectors` của thư viện chuẩn, một lớp bọc quanh cơ chế của hệ điều hành: `epoll` trên Linux, `kqueue` trên macOS/BSD, `select` trên Windows. Lời gọi này nói với nhân hệ điều hành: "tôi quan tâm tới những socket này; hãy cho tôi ngủ cho tới khi một trong số chúng có dữ liệu, hoặc tới khi hết `timeout` giây". Trong lúc ngủ, tiến trình không tốn CPU. Đó là lý do một event loop chờ mười nghìn kết nối vẫn gần như không tốn tài nguyên.

Phần còn lại là sổ sách: một hàng đợi (deque) các callback "chạy ngay ở vòng tới", một heap các callback hẹn giờ, và một bảng "socket này sẵn sàng thì gọi callback kia". Chúng ta tự viết đúng những thứ đó. Để khỏi lẫn với cú pháp `async`, tác vụ ở đây là generator thường: `yield ("ngu", giay)` nghĩa là "đánh thức tôi sau chừng đó giây", `yield ("doc", sock)` nghĩa là "đánh thức tôi khi socket có dữ liệu, và đưa dữ liệu vào cho tôi".

{{py:chapter-20/async_vong_lap_tu_che}}

{{out:chapter-20/async_vong_lap_tu_che}}

Ba "cửa hàng" ngủ 0,03, 0,06, 0,09 giây rồi gửi số liệu qua một cặp socket nối sẵn (`socket.socketpair`). Tác vụ tổng hợp chờ từng socket bằng `yield ("doc", s)`. Không có thread nào, không có lệnh `sleep` chặn nào trong tác vụ, vậy mà bốn tác vụ đan xen nhau đúng thứ tự thời gian, và cả chương trình chỉ cần chưa tới 20 vòng lặp.

Hàm `_buoc` là trái tim: nó gọi `tv.send(gia_tri)` để chạy generator tới `yield` kế tiếp, đọc "yêu cầu" mà generator đưa ra, rồi đăng ký callback tương ứng. Callback đó, khi tới lượt, lại gọi `_buoc` với kết quả. asyncio làm đúng như vậy với coroutine: `Task.__step` gọi `coro.send(None)`; coroutine `yield` ra một `Future` (đối tượng đại diện "kết quả sẽ có sau"); task gắn callback "khi future xong thì chạy tiếp tôi" vào future đó. Khi socket sẵn sàng, loop đặt kết quả vào future, future gọi callback, task chạy tiếp.

Có một chi tiết thực tế đáng biết: trên Windows, loop mặc định của asyncio **không** dùng `selectors` mà dùng `ProactorEventLoop`, dựa trên I/O Completion Ports (IOCP). Mô hình khác một chút: thay vì hỏi "socket nào sẵn sàng đọc?", proactor nói "hãy đọc giúp tôi, xong thì báo". Từ Python 3.8 proactor là mặc định trên Windows (xem [tài liệu asyncio về nền tảng](https://docs.python.org/3/library/asyncio-platforms.html)). Code của chúng ta không thấy khác biệt, vì cả hai đều đứng sau cùng một API.

### 4. Kéo 38 cửa hàng: TaskGroup, Semaphore, timeout

Giờ đến bài toán thật. Chúng ta dựng một máy chủ giả lập API của Hoa Mai bằng `asyncio.start_server`: client gửi một dòng `CH07`, máy chủ chờ một độ trễ cố định theo mã cửa hàng rồi trả một dòng JSON. Cửa hàng 17 cố ý chậm 1 giây. Máy chủ lắng nghe ở `127.0.0.1` cổng 0 (hệ điều hành tự chọn cổng trống), nên không đụng gì tới mạng bên ngoài.

{{code:chapter-20/_may_chu_hoa_mai.py}}

`asyncio.start_server` nhận một hàm callback `xu_ly(reader, writer)`; với mỗi kết nối đến, asyncio tạo một task chạy callback đó. `StreamReader.readline()` và `StreamWriter.drain()` là các điểm `await`: trong lúc chờ byte đến hoặc chờ bộ đệm gửi vơi bớt, loop đi phục vụ kết nối khác. Phía client, `asyncio.open_connection` trả về đúng cặp reader/writer tương tự.

Bây giờ là chương trình kéo số liệu, đáp ứng đủ ba yêu cầu của anh Bảo:

{{py:chapter-20/async_keo_38_cua_hang}}

{{out:chapter-20/async_keo_38_cua_hang}}

Ba công cụ làm nên chương trình này.

**`asyncio.TaskGroup`** (từ Python 3.11) là cách tạo task "có cấu trúc". Mọi task tạo bằng `tg.create_task` thuộc về nhóm, và khối `async with` chỉ kết thúc khi **tất cả** đã xong. Không có task nào bị "bỏ rơi" chạy ngầm sau khi hàm trả về. Nếu một task ném lỗi, nhóm hủy các task còn lại và gom lỗi thành `ExceptionGroup` (Chương 10); mục 5 sẽ xem kỹ hành vi này. Đây là thay thế được khuyên dùng cho kiểu cũ `asyncio.gather` cộng với `create_task` rời rạc.

**`asyncio.Semaphore(8)`** là cái đèn giao thông cho phép tối đa 8 tác vụ cùng ở trong khối `async with sem`. Tác vụ thứ chín đến sẽ `await` ở cửa cho tới khi một tác vụ bên trong đi ra. Ta vẫn tạo cả 38 task ngay lập tức (rất rẻ, như sẽ đo ở Góc chuyên sâu), nhưng chỉ 8 kết nối mở cùng lúc. Output xác nhận: số yêu cầu đồng thời cao nhất phía client là đúng 8, dưới ngưỡng 10 mà anh Bảo cảnh báo.

**`asyncio.timeout(0.3)`** (từ Python 3.11) đặt hạn chờ cho cả khối bên trong. Khi hết hạn, nó hủy task hiện tại tại điểm `await` đang chờ, rồi biến `CancelledError` đó thành `TimeoutError` khi ra khỏi khối. Cửa hàng 17 bị ghi vào danh sách quá hạn, 37 cửa hàng còn lại vẫn được tính, và tổng doanh thu 759.387.000 đ khớp với tổng tính trực tiếp từ hàm sinh dữ liệu.

Dòng cuối so thời gian: bản song song nhanh hơn bản tuần tự ít nhất 2 lần. Con số thật trên máy tác giả lớn hơn thế nhiều, nhưng chúng tôi chỉ in một ngưỡng an toàn để output không đổi giữa các lần chạy. Bản tuần tự phải chờ lần lượt 37 cửa hàng cộng 0,3 giây cho cửa hàng 17; bản song song bị chặn chủ yếu bởi chính 0,3 giây đó.

Có một bài học vận hành ẩn trong ví dụ này. Khi client bỏ cuộc sau 0,3 giây, **máy chủ không hề biết**: hàm `xu_ly` phía server vẫn ngủ đủ 1 giây rồi mới phát hiện kết nối đã đóng. Hạn chờ phía client bảo vệ client, không giải phóng tài nguyên phía server. Với hệ thống thật, đó là lý do các API tốt cho phép client gửi kèm "deadline" để server tự hủy việc dư thừa.

Bộ test của chương kiểm hai tình huống: khi không cửa hàng nào chậm thì lấy đủ 38 và không bao giờ vượt giới hạn đồng thời; khi cửa hàng 17 chậm thì đúng nó bị đánh dấu quá hạn.

{{code:chapter-20/test_async_keo_cua_hang.py}}

Lưu ý test gọi thẳng `asyncio.run` bên trong hàm test thường. Không cần plugin như `pytest-asyncio` cho trường hợp đơn giản này.

### 5. Hủy và lỗi: luật chơi của CancelledError

Hủy là thứ asyncio làm tốt hơn thread rất nhiều, nhưng nó có luật riêng phải thuộc. `task.cancel()` không giết task ngay. Nó chỉ đặt lịch: lần tới task được đánh thức, tại điểm `await` nó đang đứng, một ngoại lệ `asyncio.CancelledError` sẽ được ném vào. Ngoại lệ này đi ngược lên stack như mọi ngoại lệ khác, chạy qua các khối `finally` và `__aexit__`, nên kết nối được đóng, file được đóng, khóa được nhả.

{{py:chapter-20/async_huy_va_loi}}

{{out:chapter-20/async_huy_va_loi}}

Phần A cho thấy đường đi chuẩn: "mở kết nối", rồi bị hủy, khối `except CancelledError` ghi nhật ký và **ném lại**, khối `finally` đóng kết nối. Từ Python 3.8, `CancelledError` kế thừa `BaseException` chứ không phải `Exception`, chính để một `except Exception:` vô tình không nuốt mất nó. Nếu bạn bắt `CancelledError` mà không ném lại, task sẽ tiếp tục chạy như chưa có gì xảy ra; `TaskGroup` và `asyncio.timeout` vốn dựa vào việc hủy để hoạt động sẽ hỏng theo những cách rất khó gỡ.

Phần B là hành vi của `TaskGroup` khi có lỗi. Bốn task chạy: hai tác vụ tải file dài, cửa hàng 17 với ngày 31/02 (lỗi sau 0,02 giây), cửa hàng 18 với ngày 30/02 (sẽ lỗi sau 0,3 giây). Khi cửa hàng 17 lỗi, nhóm lập tức hủy ba task còn lại. Nhật ký cho thấy cả CH01 và CH02 đều đi qua nhánh dọn dẹp, và `ExceptionGroup` chỉ chứa một lỗi: cửa hàng 18 bị hủy trước khi kịp phát hiện ngày sai của mình. Ta bắt bằng `except* ValueError`, cú pháp từ Python 3.11 dành riêng cho nhóm ngoại lệ.

Phần C là lựa chọn ngược lại: `asyncio.gather(..., return_exceptions=True)` không hủy ai, và trả lỗi như một giá trị trong danh sách kết quả. Dùng nó khi bạn thật sự muốn "lấy được bao nhiêu thì lấy". Ví dụ ở mục 4 đạt hiệu quả tương tự theo cách tường minh hơn: mỗi task tự bắt `TimeoutError` của mình, nên nhóm không bao giờ thấy lỗi.

Phần D xác nhận hai cách đặt hạn chờ đều ném `TimeoutError` dựng sẵn (`builtins.TimeoutError`). Từ Python 3.11, `asyncio.TimeoutError` chỉ là bí danh của nó. `asyncio.wait_for(coro, timeout)` là API cũ, bọc một coroutine; `asyncio.timeout` bọc một khối code bất kỳ, có thể dời hạn giữa chừng bằng `cm.reschedule(...)`, và hỏi được `cm.expired()`.

### 6. async generator và async with

Không phải API nào cũng trả hết dữ liệu trong một lần. API giao dịch của Hoa Mai trả theo trang, mỗi trang vài trăm dòng. Ta muốn xử lý trang 1 trong khi trang 2 còn đang trên đường về, và muốn dừng sớm nếu đã tìm thấy thứ cần tìm. Đó là đất diễn của **async generator**: một hàm `async def` có `yield`. Nó vừa `await` được (chờ mạng) vừa `yield` được (trả từng phần). Phía dùng lặp qua nó bằng `async for`, hoặc dùng async comprehension `[x async for x in ...]`.

Song hành với nó là **async context manager**: đối tượng có `__aenter__` và `__aexit__` là coroutine, dùng với `async with`. Mở kết nối, bắt tay TLS, đóng kết nối đều có thể cần chờ mạng, nên chúng phải `await` được. Cách viết gọn nhất là `contextlib.asynccontextmanager`, phiên bản async của decorator ở Chương 16.

{{py:chapter-20/async_generator_phan_trang}}

{{out:chapter-20/async_generator_phan_trang}}

Nhật ký 1 là trường hợp đọc hết: ba trang (4 + 4 + 3 giao dịch), generator kết thúc, rồi kết nối mới đóng. Tổng 255.000 đ.

Nhật ký 2 là trường hợp đáng chú ý. Giao dịch GD003 (30.000 đ) nằm ngay trang 1, hàm `return` giữa chừng. Trang 2 và 3 không bao giờ được kéo về, đúng điều ta muốn. Và generator vẫn kịp in "kết thúc" **trước khi** kết nối đóng. Điều đó có được là nhờ `contextlib.aclosing` (từ Python 3.10): khi ra khỏi khối, nó gọi `await gen.aclose()`, ném `GeneratorExit` vào generator để khối `finally` của generator chạy ngay.

Không có `aclosing` thì sao? Với generator thường, CPython dọn ngay khi đếm tham chiếu về 0 (Chương 18). Với async generator thì không thể: `finally` của nó có thể chứa `await`, mà bộ thu gom rác không thể `await`. asyncio xử lý bằng cách đăng ký "hook" để lên lịch `aclose()` ở một vòng lặp sau, nghĩa là việc dọn dẹp xảy ra muộn, có khi sau khi kết nối cha đã đóng. Quy tắc thực hành: **async generator nào giữ tài nguyên và có thể bị dừng sớm thì bọc nó trong `aclosing`**.

### 7. Trộn sync và async: to_thread và ba lỗi kinh điển

Thế giới không hoàn toàn async. Thư viện đọc Excel mà kế toán Hoa Mai gửi kèm là đồng bộ. Driver cơ sở dữ liệu cũ là đồng bộ. Hàm băm mật khẩu là đồng bộ và tốn CPU. Đưa những thứ này vào chương trình asyncio phải cẩn thận, vì event loop chỉ có một thread: mọi mili giây code đồng bộ chiếm giữ là một mili giây mọi task khác đứng im.

Để thấy điều đó bằng số đo, ví dụ dưới chạy một "nhịp tim": task đếm lên mỗi 20 mili giây. Nếu loop bị chặn, nhịp tim ngừng.

{{py:chapter-20/async_code_chan_to_thread}}

{{out:chapter-20/async_code_chan_to_thread}}

Gọi thẳng hàm đồng bộ `doc_file_excel_cu(0.3)` trong coroutine: **0 nhịp** trong 0,3 giây. Không task nào khác được chạy, kể cả task đang phục vụ 37 cửa hàng kia. Thay bằng `await asyncio.to_thread(doc_file_excel_cu, 0.3)` (từ Python 3.9): hàm chạy trên một thread của thread pool mặc định, coroutine `await` kết quả như mọi I/O khác, và nhịp tim đập đều (ít nhất 5 nhịp).

`to_thread` giải quyết được **I/O chặn** và các hàm C nhả GIL. Nó **không** biến code Python tốn CPU thành song song: thread kia vẫn tranh GIL với event loop (trên bản build có GIL), loop chạy chậm lại dù không đứng hẳn. Việc tốn CPU nên đưa sang process bằng `loop.run_in_executor(ProcessPoolExecutor(), ...)`, hoặc chạy trên bản free-threaded như Chương 19 đã bàn.

Hai dòng cuối của output là hai lỗi kinh điển còn lại. **Quên `await`**: `asyncio.sleep(0.01)` không có `await` chỉ tạo coroutine rồi vứt đi; Python phát `RuntimeWarning: coroutine 'sleep' was never awaited` khi đối tượng bị thu gom. Lỗi này nguy hiểm vì chương trình không hỏng, chỉ âm thầm bỏ qua việc (với `writer.drain()` chẳng hạn, nghĩa là dữ liệu có thể không được gửi). **Gọi `asyncio.run` bên trong loop đang chạy**: thường gặp khi một hàm đồng bộ muốn "gọi tạm" một coroutine. Python từ chối thẳng. Cách đúng là làm hàm đó thành `async` và `await`, hoặc nếu thật sự ở trong thread khác thì dùng `asyncio.run_coroutine_threadsafe(coro, loop)`.

Bật chế độ debug (`asyncio.run(main(), debug=True)` hoặc biến môi trường `PYTHONASYNCIODEBUG=1`) giúp bắt cả hai: nó in vết tạo của coroutine bị quên và cảnh báo mọi callback chạy lâu hơn `loop.slow_callback_duration` (mặc định 0,1 giây), là dấu hiệu có code chặn lọt vào.

### 8. Thread, process hay asyncio?

Đến đây chúng ta có ba cách làm nhiều việc cùng lúc. Bảng dưới tóm tắt khi nào chọn cách nào; các con số "rẻ/đắt" là định tính, phần đo cụ thể cho task nằm ở Góc chuyên sâu.

| Tiêu chí | `threading` / `ThreadPoolExecutor` | `multiprocessing` / `ProcessPoolExecutor` | `asyncio` |
|---|---|---|---|
| Hợp với | I/O chặn, thư viện đồng bộ, số việc vừa phải (chục tới vài trăm) | Tính toán CPU thuần Python | I/O mạng nhiều kết nối (trăm tới chục nghìn), có thư viện async |
| Song song CPU thật | Không trên bản có GIL; có trên bản free-threaded (Chương 19) | Có | Không (một thread) |
| Chi phí mỗi đơn vị | Một thread hệ điều hành, stack riêng | Một tiến trình, bộ nhớ riêng, dữ liệu phải pickle | Một đối tượng task, khoảng 1 KB |
| Ai quyết định chuyển việc | Hệ điều hành, bất kỳ lúc nào | Hệ điều hành | Chính code, chỉ tại `await` |
| Dữ liệu dùng chung | Cần khóa | Không chia sẻ (trừ shared memory) | Thường không cần khóa giữa hai `await` |
| Hủy | Khó (không có API hủy thread) | `terminate()` thô bạo | `task.cancel()`, `timeout` có cấu trúc |
| Rủi ro chính | Race condition, deadlock | Chi phí khởi động, pickle | Một lời gọi chặn làm đứng tất cả |

Trong thực tế, ba thứ thường đi cùng nhau. Chương trình của Lan cuối cùng có dạng: asyncio kéo 38 cửa hàng, `to_thread` cho thư viện Excel đồng bộ, và phần tính toán nặng (Chương 21) chạy sau khi dữ liệu đã về đủ.

## Góc chuyên sâu: `await` dưới kính hiển vi

Anh Quân hay nói: "async chỉ là generator mặc áo mới". Câu đó đúng theo nghĩa đen. Hãy xem bytecode. Phần "Bên dưới" của ví dụ `async_coroutine_vs_task.py` ở mục 2 đã in ra những opcode then chốt; đây là toàn bộ `dis.dis` của hàm `lay` trên Python 3.15.2 (rút từ máy tác giả, bỏ vài dòng tiêu đề):

```text
   3           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0

   4           LOAD_GLOBAL              0 (asyncio)
               LOAD_ATTR                2 (sleep)
               PUSH_NULL
               LOAD_SMALL_INT           0
               CALL                     1
               GET_AWAITABLE            0
               PUSH_NULL
               LOAD_COMMON_CONSTANT     7 (None)
       L2:     SEND                     4 (to L5)
       L3:     YIELD_VALUE              1
       L4:     RESUME                   3
               JUMP_BACKWARD_NO_INTERRUPT 6 (to L2)
       L5:     END_SEND
               POP_TOP

   5           LOAD_FAST_BORROW         0 (ma)
               RETURN_VALUE

   4   L6:     CLEANUP_THROW
       L7:     JUMP_BACKWARD_NO_INTERRUPT 6 (to L5)
```

Đọc từ trên xuống. `RETURN_GENERATOR` là lệnh đầu tiên: gọi hàm `lay(1)` chỉ chạy đúng lệnh này, tạo đối tượng coroutine giữ frame của hàm rồi trả về ngay. Đó là lý do ở mục 2 nhật ký còn trống sau khi gọi hàm.

Dòng `await asyncio.sleep(0)` biên dịch thành một vòng lặp nhỏ L2 → L3 → L4 → L2. `GET_AWAITABLE` lấy đối tượng có thể `await` (gọi `__await__` nếu cần). `SEND` đẩy một giá trị vào coroutine con; nếu coroutine con chưa xong và `yield` ra thứ gì đó, `YIELD_VALUE` chuyển tiếp thứ đó **lên trên**, ra khỏi coroutine của ta, tới người đã gọi `send` ở tầng ngoài cùng, tức là `Task` của asyncio. Khi được đánh thức, `RESUME` rồi nhảy về `SEND` để đẩy tiếp. Khi coroutine con kết thúc, `SEND` nhảy tới `END_SEND` với giá trị trả về. `CLEANUP_THROW` ở cuối là đường đi khi có ngoại lệ được `throw()` vào giữa chừng, chính là đường của `CancelledError`.

Nói cách khác, một chuỗi `await` lồng nhau là một **ống dẫn**: `Future` mà tầng sâu nhất (`asyncio.sleep`) `yield` ra được chuyền thẳng qua mọi tầng lên tới `Task`, và giá trị gửi vào từ `Task` được chuyền thẳng xuống tầng sâu nhất. Đây đúng là cơ chế `yield from` của generator (Chương 11), PEP 380, mà PEP 492 (Python 3.5) đã đóng gói lại thành cú pháp `async`/`await` riêng.

Ví dụ ở mục 2 còn tự tay đóng vai event loop: `coro.send(None)` lần thứ nhất chạy tới `yield` bên trong `asyncio.sleep(0)` (hàm này `yield None` một lần đúng để nhường loop); lần thứ hai chạy hết hàm, và giá trị `return ma` đến dưới dạng `StopIteration.value` bằng 1. `Task.__step` của asyncio, viết bằng C trong module `_asyncio` (trên máy tác giả, `asyncio.Task` chính là `_asyncio.Task`), làm đúng việc này cộng với xử lý `Future`.

Dòng cuối của ví dụ đó đo chi phí bộ nhớ: tạo 10.000 task đang chờ một `Event`, đo bằng `tracemalloc`. Trên máy tác giả mỗi task chiếm khoảng 1.100 byte bộ nhớ Python, gồm đối tượng `Task`, coroutine, frame của nó và future của `Event.wait`. So với một thread hệ điều hành (mỗi thread được đặt trước stack cỡ MB bộ nhớ ảo, và chiếm thêm cấu trúc dữ liệu trong nhân), task rẻ hơn hàng nghìn lần về bộ nhớ đặt trước. Đó là lý do mô hình asyncio mở rộng được tới hàng chục nghìn kết nối trên một tiến trình, còn mô hình một-thread-một-kết-nối thì không.

Hai công cụ chẩn đoán mới đáng biết, đều đã chạy thử trên 3.15.2. Từ Python 3.14, `python -m asyncio ps <PID>` và `python -m asyncio pstree <PID>` in danh sách và cây task của một tiến trình **đang chạy** từ bên ngoài, rất hữu ích khi chương trình "treo mà không rõ treo ở đâu" (xem [What's New in Python 3.14](https://docs.python.org/3/whatsnew/3.14.html)). Từ bên trong, `asyncio.print_call_graph()` và `asyncio.capture_call_graph()` (cũng từ 3.14) in chuỗi "ai đang `await` ai" của task hiện tại, thứ mà traceback thường không cho thấy.

Một tối ưu nữa: `asyncio.eager_task_factory` (từ Python 3.12). Bình thường `create_task` chỉ xếp task vào hàng đợi; task chạy ở vòng lặp sau. Với eager task factory (`loop.set_task_factory(asyncio.eager_task_factory)`), coroutine chạy đồng bộ ngay lúc tạo cho tới `await` đầu tiên; nếu nó xong mà không cần chờ (ví dụ trúng cache), không cần lên lịch gì cả. Với khối lượng lớn task "thường xuyên trúng cache", điều này cắt đáng kể chi phí vòng lặp. Cái giá: thứ tự thực thi thay đổi, nên code phụ thuộc thứ tự có thể bất ngờ.

## Lỗi thường gặp

**Gọi hàm chặn trong coroutine.** `time.sleep`, `requests.get`, `open(...).read()` với file lớn, truy vấn cơ sở dữ liệu bằng driver đồng bộ: mỗi cái làm đứng cả loop. Dùng phiên bản async (`asyncio.sleep`, thư viện HTTP async), hoặc bọc trong `asyncio.to_thread`. Bật `debug=True` để loop cảnh báo callback chạy chậm.

**Quên `await`.** Coroutine không bao giờ chạy, chỉ có `RuntimeWarning` lúc thu gom. Các công cụ kiểm tra kiểu như mypy và các linter (Chương 29) bắt được phần lớn trường hợp này nếu hàm có type hint.

**Nuốt `CancelledError`.** `except BaseException: pass` hoặc bắt `CancelledError` mà không `raise` lại làm hỏng `TaskGroup` và `timeout`. Nếu thật sự cần nuốt (hiếm), phải gọi `task.uncancel()` và hiểu rõ mình đang làm gì.

**Task "mồ côi" bị thu gom.** `asyncio.create_task(...)` mà không giữ tham chiếu: event loop chỉ giữ tham chiếu yếu tới task, nên task có thể bị thu gom giữa chừng. Tài liệu chính thức cảnh báo rõ điều này. Dùng `TaskGroup` thì vấn đề biến mất.

**Mở quá nhiều kết nối cùng lúc.** `gather` 10.000 lời gọi HTTP không giới hạn sẽ cạn file descriptor của máy bạn hoặc bị máy chủ bên kia chặn. Luôn đặt `Semaphore` hoặc dùng giới hạn kết nối của thư viện client.

**Nghĩ asyncio làm code CPU nhanh hơn.** asyncio chỉ giúp khi có chờ. Một vòng lặp tính toán 2 giây trong coroutine vẫn mất 2 giây, và chặn mọi task khác suốt 2 giây đó.

**Dùng chung một đối tượng loop giữa các thread.** Hầu hết API của loop không an toàn với thread. Từ thread khác chỉ dùng `loop.call_soon_threadsafe` hoặc `asyncio.run_coroutine_threadsafe`.

## Bài tập

1. Sửa `async_coroutine_vs_task.py` để dùng `asyncio.TaskGroup` thay cho danh sách task tự quản. Kết quả và nhật ký có thay đổi không? Vì sao?

2. Trong `async_keo_38_cua_hang.py`, thêm cơ chế thử lại: cửa hàng quá hạn được thử lại tối đa 2 lần, mỗi lần hạn chờ gấp đôi. Viết test kiểm tra rằng khi cửa hàng 17 chậm 0,5 giây thì lần thử thứ hai lấy được số liệu.

3. Viết async generator `theo_lo(nguon, co)` nhận một async iterable và gom thành từng lô `co` phần tử. Dùng nó để ghi giao dịch vào "cơ sở dữ liệu" giả lập theo lô 100 dòng.

4. Đo bằng nhịp tim: thay `doc_file_excel_cu` bằng một hàm tính tổng `sum(i*i for i in range(5_000_000))` và chạy qua `to_thread`. Nhịp tim có đều không? Giải thích bằng GIL, rồi thử lại bằng `ProcessPoolExecutor` với `loop.run_in_executor`.

5. Mở rộng vòng lặp tự chế ở mục 3 để hỗ trợ `yield ("ghi", sock, du_lieu)`: chờ socket sẵn sàng ghi bằng `selectors.EVENT_WRITE` rồi mới gửi.

6. **Thử thách.** Viết lại vòng lặp tự chế để chạy được coroutine `async def` thật (không phải generator): định nghĩa một lớp `Cho` có `__await__` dùng `yield`, và một hàm `ngu(giay)` dạng `async def` `await Cho(...)`. Gợi ý: `__await__` phải trả về một iterator; `yield self` bên trong nó sẽ chuyển `self` lên tới vòng lặp của bạn qua chuỗi `SEND`/`YIELD_VALUE` đã thấy ở Góc chuyên sâu.

Gợi ý lời giải: (1) Nhật ký giữ nguyên, kết quả lấy qua `t.result()` sau khối `async with`. (2) Bọc vòng thử trong `keo_co_han`, tính hạn bằng `HAN_CHO * 2**lan`. (4) Nhịp tim thưa hẳn vì thread tính toán giữ GIL tới hết khoảng chuyển (mặc định 5 mili giây, `sys.getswitchinterval()`); với process thì đều trở lại. (6) `class Cho: def __init__(self, giay): ...; def __await__(self): yield self` và vòng lặp nhận `self` từ `coro.send(None)`.

## Tóm tắt

- asyncio là đa nhiệm hợp tác trên một thread: việc chuyển giữa các tác vụ chỉ xảy ra tại `await`. Nó hợp với I/O nhiều kết nối, không giúp gì cho tính toán CPU.
- Gọi hàm `async def` chỉ tạo coroutine; `await` chạy nó tuần tự; `create_task` hoặc `TaskGroup` cho nó chạy chồng lên các việc khác.
- Event loop là vòng lặp gồm hàng đợi callback, heap hẹn giờ, và `selectors` (epoll/kqueue/select) hoặc IOCP trên Windows. Chỗ duy nhất loop ngủ là lời gọi hỏi hệ điều hành.
- Bộ công cụ hiện đại: `TaskGroup` (3.11) cho task có cấu trúc, `asyncio.timeout` (3.11) cho hạn chờ, `Semaphore` cho giới hạn đồng thời, `aclosing` cho async generator dừng sớm.
- Hủy là ném `CancelledError` vào điểm `await`; luôn để nó đi qua (`finally` để dọn dẹp, `raise` lại nếu đã bắt).
- Code đồng bộ chặn đi vào `asyncio.to_thread`; code CPU nặng đi vào process.
- Bên dưới, `await` là `SEND`/`YIELD_VALUE` chuyền `Future` qua chuỗi coroutine lên tới `Task`. Mỗi task đang chờ tốn khoảng 1 KB bộ nhớ Python, rẻ hơn thread rất nhiều.

Dữ liệu của 38 cửa hàng giờ về trong chưa tới một giây. Phần còn lại của bài toán 40 phút nằm ở chỗ khác: chính đoạn code tính báo cáo. Chương 21 sẽ đo nó, tìm chỗ nóng, và đưa nó xuống còn vài giây.
