---
chapter: 19
title: "Thread, process và free-threading"
part: 3
code: code/chapter-19
---

# Chương 19. Thread, process và free-threading

## Mục tiêu

Máy tính bán ra hôm nay hiếm khi có dưới 8 lõi CPU. Vậy mà một chương trình Python viết theo kiểu Chương 1–18 chỉ dùng một lõi. Chương này trả lời câu hỏi "làm sao dùng hết máy", và quan trọng hơn: "khi nào làm vậy là đáng". Đọc xong chương, bạn sẽ:

- phân biệt **đồng thời** (concurrency) và **song song** (parallelism), việc **chờ I/O** và việc **nặng CPU**;
- dùng `threading` và `ThreadPoolExecutor` cho I/O chặn;
- hiểu **GIL** là gì, vì sao nó tồn tại, nó bảo vệ gì và **không** bảo vệ gì;
- nhận diện **race condition** và sửa bằng `Lock`;
- dùng `multiprocessing`/`ProcessPoolExecutor` cho việc nặng CPU, biết chi phí của nó;
- dùng `concurrent.interpreters` và `InterpreterPoolExecutor` (từ Python 3.14, PEP 734);
- hiểu bản **free-threaded** (PEP 703, chính thức hỗ trợ từ 3.14 theo PEP 779), tự phát hiện nó, và biết giá phải trả.

Chương 20 sẽ nói về `asyncio`, lựa chọn thứ tư cho I/O. Chương này đặt nền: hiểu rõ thread và process trước, để thấy asyncio giải quyết vấn đề gì.

## Câu chuyện: tám lõi, một lõi bận

Đầu tháng 11, sau Chương 18, Lan đã hiểu vì sao từng dòng Python tốn kém. Báo cáo xuống còn 22 phút nhờ chuẩn hóa kiểu dữ liệu ngay lúc đọc. Vẫn quá chậm. Cô mở Task Manager trong lúc báo cáo chạy: tám ô biểu đồ CPU, một ô kịch trần 100%, bảy ô gần như phẳng.

— Máy có tám lõi mà nó chỉ dùng một, — Lan nói. — Em chia cho tám thread là xong nhỉ?

Anh Quân không trả lời ngay. Anh mở một file khác: script kéo dữ liệu tồn kho từ API của 38 cửa hàng Hoa Mai, mỗi cửa hàng một request, chạy tuần tự mất gần hai phút mỗi sáng.

— Có hai loại chậm, em ạ. Cái script này chậm vì **chờ**: 38 lần gửi request, mỗi lần ngồi đợi mạng. CPU gần như ngủ. Còn báo cáo của em chậm vì **tính**: CPU làm việc thật, liên tục. Thread chữa được bệnh thứ nhất rất tốt. Bệnh thứ hai thì… em thử đi rồi kể anh nghe.

Chiều hôm đó, Lan quay lại với vẻ mặt bối rối: tám thread, báo cáo vẫn 22 phút. Có lần còn chậm hơn.

Anh Bảo, đang uống trà ở bàn bên, nói vọng sang:

— GIL đấy. Hồi anh chạy Python năm 2010 nó đã ở đó rồi.

— Nhưng năm nay thì khác, — anh Quân cười. — Python 3.14 có bản không GIL được hỗ trợ chính thức. Ta xem cả hai.

## Kiến thức

### 1. Đồng thời, song song, và hai loại việc

**Đồng thời** (concurrency) là có nhiều việc *đang dở dang* cùng lúc: bắt đầu việc B trước khi việc A xong. **Song song** (parallelism) là nhiều việc *thực sự chạy* cùng một thời điểm trên nhiều lõi. Một người đầu bếp vừa canh nồi canh vừa thái rau là đồng thời; hai người đầu bếp mỗi người một việc là song song. Đồng thời không cần nhiều lõi; song song thì cần.

Việc của chương trình chia làm hai loại, và đây là câu hỏi đầu tiên phải trả lời trước khi chọn công cụ:

- **I/O-bound** (chờ vào/ra): phần lớn thời gian chờ mạng, ổ đĩa, cơ sở dữ liệu. CPU rảnh. Muốn nhanh hơn thì cần *đồng thời*: trong lúc chờ việc A, làm tiếp việc B.
- **CPU-bound** (nặng CPU): CPU bận liên tục — phân tích, tính toán, nén, kiểm tra dữ liệu. Muốn nhanh hơn thì cần *song song*, hoặc làm ít việc hơn (thuật toán, numpy — Chương 21).

![Chọn cách chạy đồng thời theo loại công việc](assets/images/concurrency.svg)

Hình trên là cây quyết định mà nhóm Sổ nhỏ dán cạnh màn hình. Mọi nhánh đều bắt đầu bằng **đo**: đoán sai loại việc là nguyên nhân số một của những lần "thêm thread mà không nhanh hơn".

### 2. Thread cho I/O chặn

Một **thread** (luồng) là một dòng thực thi trong cùng tiến trình: chung bộ nhớ, chung biến toàn cục, chung đối tượng. Tạo thread rẻ hơn tạo tiến trình nhiều, và chia sẻ dữ liệu giữa các thread không cần sao chép. Thư viện chuẩn có module `threading` ở tầng thấp, và `concurrent.futures.ThreadPoolExecutor` ở tầng cao: một nhóm thread cố định nhận việc từ hàng đợi. Gần như luôn nên dùng tầng cao.

{{py:chapter-19/thread_keo_du_lieu_io}}

{{out:chapter-19/thread_keo_du_lieu_io}}

Mạng được mô phỏng bằng `time.sleep(0.05)`: một hàm chặn, như `urllib.request.urlopen` hay `socket.recv`. 38 lần chờ nối tiếp nhau là khoảng 1,9 giây; với 8 thread, các lần chờ chồng lên nhau, kết quả nhanh hơn trên 4 lần (lý thuyết tối đa với 38 việc và 8 thread là 38/5 ≈ 7,6 lần, vì việc chia thành 5 "đợt"). Trong truyện, áp cách này vào script tồn kho, anh Quân đưa thời gian từ gần hai phút xuống còn chừng hai mươi giây.

Ba điều cần chú ý trong code. `max_workers=8` là **giới hạn có chủ ý**: 38 cửa hàng có thể dùng 38 thread, nhưng 3.800 cửa hàng mà mở 3.800 kết nối cùng lúc thì API phía bên kia sẽ chặn bạn. `as_completed` trả kết quả theo thứ tự **xong trước**, không theo thứ tự gửi; cần đúng thứ tự thì dùng `pool.map`. Và `with` bảo đảm mọi thread đã kết thúc khi ra khỏi khối (dòng cuối: chỉ còn thread chính).

`fut.result()` cũng là chỗ exception từ thread worker được ném lại trong thread chính. Một ngoại lệ trong `threading.Thread` thuần thì chỉ được in ra stderr và biến mất — một lý do nữa để dùng executor.

### 3. GIL: khóa toàn cục của interpreter

Bây giờ thí nghiệm của Lan: việc nặng CPU, chạy bằng thread.

{{code:chapter-19/_tai_cpu.py}}

{{py:chapter-19/gil_cpu_thread_process}}

{{out:chapter-19/gil_cpu_thread_process}}

Dòng `ThreadPoolExecutor` xác nhận điều Lan gặp: bốn thread **không nhanh hơn đáng kể** so với chạy tuần tự. Lý do là **GIL** (Global Interpreter Lock): trong bản CPython thường, tại mỗi thời điểm chỉ **một** thread được chạy bytecode Python. Các thread khác phải chờ lấy khóa. Bốn thread chia nhau một lõi, cộng thêm chi phí chuyển đổi.

Vì sao CPython có GIL? Chương 18 đã cho câu trả lời: mỗi đối tượng có một **bộ đếm tham chiếu**, và mọi thao tác đọc tên, gán biến, gọi hàm đều tăng/giảm bộ đếm. Nếu hai thread cùng sửa bộ đếm của một đối tượng mà không có khóa, một lần tăng có thể bị mất, đối tượng bị giải phóng khi vẫn còn người dùng: crash. Khóa từng đối tượng thì quá chậm cho chương trình đơn luồng (đa số chương trình). GIL là lời giải đơn giản: một khóa lớn, đơn luồng chạy nhanh, thư viện C dễ viết đúng.

GIL được **nhả ra** trong hai trường hợp quan trọng:

- Khi thread gọi một thao tác chặn: đọc/ghi socket, file, `time.sleep`, chờ `Lock`. Đó là lý do ví dụ I/O ở mục 2 tăng tốc tốt.
- Khi thư viện C chủ động nhả nó trong lúc tính toán dài trên dữ liệu thô: nhiều hàm của `hashlib`, `zlib`, numpy làm vậy. Thread vẫn tăng tốc được cho những việc đó.

Ngoài ra, interpreter buộc thread đang giữ GIL nhường lại định kỳ, mặc định mỗi 5 mili giây (`sys.getswitchinterval()` trả về `0.005` trên máy tác giả), để thread khác không bị đói.

### 4. Race condition: GIL không bảo vệ logic của bạn

Hiểu lầm phổ biến nhất về GIL: "có GIL thì code thread an toàn". GIL bảo vệ **cấu trúc bên trong interpreter** (bộ đếm tham chiếu, nội bộ của list, dict), không bảo vệ **logic** gồm nhiều bước của bạn.

{{py:chapter-19/thread_race_lock}}

{{out:chapter-19/thread_race_lock}}

`cong_khong_khoa` làm ba bước: đọc số dư, (nhường CPU), ghi số dư mới. Nếu thread A đọc 5.000, rồi thread B đọc 5.000, A ghi 6.000, B ghi 6.000, thì một lần cộng 1.000 đã biến mất. Đó là **race condition**: kết quả phụ thuộc vào thứ tự chen nhau của các thread. Ví dụ cố ý chèn `time.sleep(0)` để race luôn lộ ra và output ổn định; trong code thật, khoảng hở có thể chỉ là vài lệnh bytecode giữa `LOAD_ATTR` và `STORE_ATTR` của `self.gia_tri += tien`, nên lỗi chỉ xuất hiện một lần trong mười nghìn — tức là xuất hiện ở production, không bao giờ ở máy bạn.

Sửa bằng `threading.Lock`: `with self.khoa:` bảo đảm chỉ một thread ở trong đoạn găng (critical section) tại một thời điểm. Kết quả luôn đúng 1.600.000. Test pytest đi kèm chương kiểm tra bộ đếm có khóa với 1, 4 và 16 thread:

{{code:chapter-19/test_thread_so_du.py}}

Vài công cụ đồng bộ khác trong `threading`: `RLock` (khóa vào lại được trong cùng thread), `Event` (báo hiệu "đã xong"), `Semaphore` (giới hạn số thread cùng làm một việc, như số kết nối tới một API), `Condition`, `Barrier`. Và `queue.Queue`, thường là lựa chọn tốt nhất: thay vì chia sẻ dữ liệu và khóa, các thread **gửi dữ liệu cho nhau** qua hàng đợi đã được khóa sẵn bên trong.

### 5. Process: song song thật bằng nhiều interpreter riêng

Nếu một interpreter chỉ chạy một thread Python một lúc, thì chạy **nhiều interpreter**. `multiprocessing` và `ProcessPoolExecutor` khởi động các **tiến trình** Python riêng, mỗi tiến trình có bộ nhớ riêng, GIL riêng, chạy trên lõi riêng. Dòng `ProcessPoolExecutor` trong output của mục 3 cho thấy: **nhanh hơn rõ rệt**. Trên máy tác giả, với 4 worker và 8 việc, tỉ lệ thường rơi vào khoảng 2,5–3 lần (không đạt 4 lần vì chi phí khởi động tiến trình).

Cái giá:

- **Khởi động đắt.** Trên Windows (và từ Python 3.14 trên Linux, mặc định đổi từ `fork` sang `forkserver`), tiến trình con được tạo bằng cách khởi động một Python mới và import lại module chính. Đó là lý do bắt buộc có `if __name__ == "__main__":` — nếu không, tiến trình con import module chính sẽ lại tạo pool, đệ quy vô tận. Trên Windows chỉ có phương thức `spawn` (`multiprocessing.get_all_start_methods()` trả về `['spawn']` trên máy tác giả).
- **Dữ liệu phải được pickle.** Tham số và kết quả được tuần tự hóa bằng `pickle`, gửi qua pipe, giải tuần tự ở đầu kia. Gửi 2,4 triệu dòng cho worker nghĩa là sao chép 2,4 triệu dòng. Hàm `lambda`, hàm lồng, đối tượng giữ file/socket không pickle được.
- **Bộ nhớ nhân lên.** Mỗi tiến trình có interpreter, module đã import và dữ liệu riêng.

Quy tắc: chia việc thành ít phần lớn, mỗi phần gửi ít dữ liệu vào (ví dụ: tên file, khoảng dòng) và nhận ít dữ liệu ra (tổng theo cửa hàng), thay vì gửi từng dòng.

### 6. `concurrent.futures`: một giao diện, nhiều cách chạy

Bạn để ý rằng trong `gil_cpu_thread_process.py`, cả ba cách chạy dùng đúng một hàm `chay_pool(Lop)`: chỉ thay tên lớp executor. Đó là giá trị của `concurrent.futures` (từ Python 3.2, PEP 3148): `submit()` trả về một `Future`, `map()` trả về kết quả theo thứ tự, `as_completed()` theo thứ tự hoàn thành, `wait()` chờ theo điều kiện, và mọi executor đều là context manager. Bắt đầu bằng `ThreadPoolExecutor`, đo, đổi sang `ProcessPoolExecutor` nếu cần — một dòng code.

| Cách chạy | Song song CPU (bản có GIL) | Chi phí khởi động | Chia sẻ dữ liệu | Hợp với |
|---|---|---|---|---|
| `ThreadPoolExecutor` | không | rất thấp | chung bộ nhớ, cần khóa | I/O chặn, thư viện C nhả GIL |
| `ProcessPoolExecutor` | có | cao (tiến trình mới) | pickle qua pipe | việc CPU lớn, chia được thành khối |
| `InterpreterPoolExecutor` | có (GIL riêng mỗi interpreter) | trung bình | sao chép/shareable | việc CPU thuần Python, cùng tiến trình |
| `asyncio` (Chương 20) | không | rất thấp | chung, một thread | rất nhiều kết nối I/O có API async |
| thread trên bản free-threaded | có | rất thấp | chung bộ nhớ, cần khóa | việc CPU thuần Python, thư viện đã hỗ trợ |

### 7. Subinterpreter: `concurrent.interpreters` (từ Python 3.14, PEP 734)

Giữa thread (rẻ, chung bộ nhớ, bị GIL chặn) và process (đắt, tách biệt, song song) có một lựa chọn thứ ba: **nhiều interpreter trong cùng một tiến trình**. Từ Python 3.12 (PEP 684), mỗi subinterpreter có thể có **GIL riêng**; Python 3.14 đưa ra API Python công khai: module `concurrent.interpreters` và `concurrent.futures.InterpreterPoolExecutor`.

{{py:chapter-19/interpreter_con_kenh}}

{{out:chapter-19/interpreter_con_kenh}}

Mỗi interpreter có `sys.modules`, biến toàn cục, `__main__` riêng: gán `DEM = 999` bên trong không đụng tới `DEM` bên ngoài. Đối tượng **không** được chia sẻ tùy ý giữa interpreter (nếu được, ta lại cần một GIL chung). Dữ liệu đi qua bằng ba cách: giá trị trả về của `call()` (được sao chép), `Queue` (truyền trực tiếp các đối tượng "shareable" như số, chuỗi, bytes, tuple của chúng; đối tượng khác được pickle), và `prepare_main()` để đặt biến vào `__main__` của interpreter con. `is_shareable([1, 2])` là `False` vì list khả biến; tuple số thì `True`. Lỗi bên trong interpreter con thành `ExecutionFailed` bên ngoài, mang theo tên kiểu và thông báo gốc.

Quay lại output mục 3: `InterpreterPoolExecutor` cũng **nhanh hơn rõ rệt** — song song thật, trong một tiến trình. Khởi động một interpreter rẻ hơn khởi động một tiến trình, nhưng vẫn phải import lại module cần dùng.

Hai giới hạn quan trọng. Thứ nhất, module mở rộng viết bằng C phải khai báo hỗ trợ nhiều interpreter; nhiều thư viện bên thứ ba chưa làm, và sẽ báo lỗi khi import trong interpreter con. Thứ hai, hàm gửi cho interpreter con phải import được theo tên (đó là lý do `tinh_checksum` nằm trong module `_tai_cpu.py` riêng, không định nghĩa trong file chạy). Một lưu ý nhỏ khi tự thử: `print()` bên trong interpreter con ghi thẳng ra stdout với bộ đệm riêng, nên thứ tự dòng in có thể lẫn với interpreter chính; ví dụ của chúng ta lấy dữ liệu ra bằng giá trị trả về và `Queue` thay vì in từ bên trong.

### 8. Free-threading: Python không GIL (PEP 703, PEP 779)

PEP 703 (Sam Gross) đề xuất một bản build CPython **không có GIL**. Nó vào Python 3.13 ở dạng thử nghiệm, và theo PEP 779, từ Python 3.14 bản free-threaded được **hỗ trợ chính thức** (không còn là thử nghiệm, nhưng vẫn là bản build riêng, không phải mặc định). Tên tệp chạy có hậu tố `t`: `python3.15t`. Với uv:

```bash
uv python install 3.15t
uv run --python 3.15t python free_threading_phat_hien.py
```

Bỏ GIL đòi hỏi thay đổi sâu: refcount "thiên vị" (biased reference counting — thread sở hữu đối tượng tăng/giảm không cần phép toán nguyên tử, thread khác mới cần), đối tượng bất tử (Chương 18), khóa nhỏ trên từng list/dict để chúng không bị hỏng khi nhiều thread cùng sửa, bộ cấp phát mimalloc thay cho pymalloc, và gc phải dừng mọi thread khi quét.

Ví dụ của chương **tự phát hiện** môi trường thay vì giả định:

{{py:chapter-19/free_threading_phat_hien}}

{{out:chapter-19/free_threading_phat_hien}}

Output trên được ghi bởi bản thường (verify của sách chạy bằng Python 3.15.2 có GIL): bản build không phải free-threaded, GIL bật, 4 thread không nhanh hơn. Có hai câu hỏi khác nhau: `sysconfig.get_config_var("Py_GIL_DISABLED")` cho biết bản **build** có hỗ trợ không GIL; `sys._is_gil_enabled()` (từ Python 3.13) cho biết **lúc này** GIL có bật không. Hai câu trả lời có thể khác nhau: trên bản free-threaded, nếu bạn import một module C chưa khai báo hỗ trợ free-threading, CPython **tự bật lại GIL** (và in cảnh báo) để an toàn; có thể ép tắt bằng `PYTHON_GIL=0` hoặc `-X gil=0`, tự chịu rủi ro.

**Trên máy tác giả** (Windows, 8 lõi logic, `uv python install 3.15t` cài được Python 3.15.2 free-threading build), chạy cùng file trên bằng `python3.15t` cho kết quả "nhanh hơn từ 1,5 lần trở lên — các thread chạy song song thật". Đo chi tiết hơn với 8 việc `tinh_checksum`, mỗi cấu hình lấy lần nhanh nhất trong hai lần:

| Số thread | Bản thường (GIL) | Bản 3.15t (không GIL) |
|---|---|---|
| 1 | khoảng 3,4–4,1 giây | khoảng 3,0–3,3 giây |
| 4 | khoảng 3,6 giây (không nhanh hơn) | khoảng 1,05 giây (khoảng 3 lần) |
| 8 | khoảng 3,4–4,0 giây | khoảng 0,75–0,85 giây (khoảng 4 lần) |

Đây là số đo trên một máy đang chạy cả việc khác, nên dao động khá lớn; hãy đọc nó như **độ lớn**, không phải con số chính xác. Trên bản 3.15t, `gil_cpu_thread_process.py` báo cả ba executor đều "nhanh hơn rõ rệt". Còn chi phí cho code đơn luồng: theo What's New của Python 3.14, bản free-threaded chậm hơn bản thường khoảng 5–10% với code đơn luồng, tùy nền tảng và trình biên dịch C ([nguồn](https://docs.python.org/3/whatsnew/3.14.html)); trên máy tác giả, chênh lệch đơn luồng nằm trong độ nhiễu của phép đo nên chúng tôi không đưa con số riêng.

Free-threading **không** làm biến mất race condition ở mục 4; ngược lại, nó làm chúng dễ xuất hiện hơn vì các thread thật sự chạy cùng lúc. Mọi điều về `Lock`, `Queue` vẫn đúng, chỉ quan trọng hơn. Và hệ sinh thái cần thời gian: mỗi thư viện có phần mở rộng C phải được kiểm tra và phát hành bản cho free-threading (wheel có thẻ `cp315t`). Trước khi chuyển production sang `3.15t`, hãy kiểm tra `sys._is_gil_enabled()` sau khi import toàn bộ dependency: nếu nó là `True`, bạn đang trả chi phí free-threading mà không nhận lợi ích.

> **Lưu ý:** Sổ nhỏ quyết định gì? Cho báo cáo 2,4 triệu dòng, nhóm chọn `ProcessPoolExecutor` chia theo cửa hàng (38 khối, mỗi worker đọc file của cửa hàng mình và trả về tổng) — chạy được trên mọi bản Python, không phụ thuộc thư viện có hỗ trợ free-threading hay không. Bản `3.15t` được đưa vào CI để theo dõi, chờ dependency sẵn sàng. Kết quả cuối cùng xuống còn vài giây đến từ Chương 21: numpy và thuật toán, không phải từ thêm lõi.

## Góc chuyên sâu: GIL được trao tay thế nào, và vì sao thread CPU đôi khi chậm hơn

Hãy đi xuống `Python/ceval_gil.c` (tên file và cơ chế trên CPython 3.15, có thể đổi giữa các phiên bản).

**Eval breaker.** Vòng lặp interpreter không kiểm tra "có ai đang chờ GIL không" sau mỗi lệnh — quá đắt. Thay vào đó, mỗi thread state có một từ máy gọi là *eval breaker*, gồm các bit cờ: "có thread chờ GIL", "có tín hiệu (Ctrl+C) cần xử lý", "có async exception", "gc cần chạy"... Interpreter chỉ kiểm tra từ này ở một số điểm: đầu hàm (`RESUME`), các lệnh nhảy ngược của vòng lặp (`JUMP_BACKWARD`), một số lời gọi. Một vòng lặp `for` Python vì vậy luôn có điểm nhường; một lời gọi C dài (ví dụ `sorted()` một list khổng lồ của số nguyên) thì không, nếu hàm C đó không tự nhả GIL.

**Yêu cầu nhường.** Thread B muốn chạy, thấy GIL đang bị A giữ, nó chờ trên một biến điều kiện tối đa *switch interval* (5 ms). Hết thời gian mà A chưa nhả, B bật bit "drop request" trong eval breaker. Lần tới A đi qua một điểm kiểm tra, nó thấy bit, nhả GIL, và **chờ cho tới khi một thread khác thực sự lấy được GIL** trước khi tranh lại. Bước cuối này (cơ chế "forced switching", có từ Python 3.2 khi GIL được viết lại) ngăn A lấy lại GIL ngay lập tức nhờ vẫn đang nóng trên lõi CPU.

**Vì sao 4 thread CPU có thể chậm hơn 1 thread.** Mỗi lần trao tay là một lần đánh thức thread qua hệ điều hành (vài micro giây), một lần chuyển ngữ cảnh, và quan trọng hơn, thread mới thường chạy trên **lõi khác** với cache L1/L2 lạnh — dữ liệu của nó vẫn nằm ở cache của lõi cũ. Thêm thread vào việc CPU-bound dưới GIL chỉ thêm các chi phí này mà không thêm lõi nào làm việc. Trong số đo ở mục 8, bản có GIL với 2 và 8 thread đôi khi chậm hơn 1 thread là vì vậy.

**Thread I/O và "convoy effect".** Ngược lại, khi trộn một thread nặng CPU với nhiều thread I/O, mỗi lần thread I/O nhận dữ liệu xong muốn chạy tiếp thì phải chờ tới 5 ms để thread CPU nhả GIL. Với 1.000 request nhỏ, độ trễ cộng dồn đáng kể. Cách chữa: tách việc CPU sang process riêng, hoặc giảm `sys.setswitchinterval()` (đánh đổi lấy nhiều lần trao tay hơn).

**Bên trong bản free-threaded,** không có GIL để trao tay. Thay vào đó: mỗi đối tượng có trường `ob_tid` (thread sở hữu) và hai bộ đếm tham chiếu — một cục bộ cho thread sở hữu (không nguyên tử, nhanh), một dùng chung (nguyên tử). Mỗi list/dict có một khóa nhỏ (`PyMutex`, 1 byte) chỉ dùng khi ghi; đọc list/dict dùng kỹ thuật lạc quan, không khóa, kiểm tra lại sau. Interpreter chuyên biệt hóa (Chương 18) được bật lại trong bản free-threaded từ Python 3.14, sau khi các lệnh chuyên biệt được làm cho an toàn với nhiều thread. Mỗi thứ nhỏ này tốn vài phần trăm; cộng lại là khoảng 5–10% chậm hơn cho code đơn luồng mà What's New 3.14 nêu.

Bài học thực dụng: với bản có GIL, đo **thời gian thực** (wall time) chứ không đo CPU time, và thử số worker bằng số lõi vật lý trước. Với bản free-threaded, đo thêm với 1 thread để biết bạn đang trả bao nhiêu cho phần đơn luồng.

## Lỗi thường gặp

**Dùng thread cho việc CPU-bound trên bản có GIL rồi kết luận "Python chậm".** Đo trước: CPU một lõi kịch trần là CPU-bound. Chuyển sang process, subinterpreter, numpy, hoặc thử bản free-threaded.

**Quên `if __name__ == "__main__":` với process.** Trên Windows (và từ 3.14 trên Linux với `forkserver`), tiến trình con import lại module chính; code tạo pool ở cấp module sẽ chạy lại trong mỗi con. Python phát hiện và ném `RuntimeError`, nhưng chỉ sau khi bạn đã mất thời gian đọc thông báo dài.

**Tin rằng "có GIL thì không cần khóa".** `x += 1`, `if k not in d: d[k] = ...`, "đọc số dư rồi ghi" đều là nhiều bước; thread khác chen vào giữa được. Cần khóa, hoặc thiết kế để mỗi thread chỉ ghi vào dữ liệu riêng rồi gộp ở cuối.

**Gửi dữ liệu lớn cho process worker.** Pickle 2,4 triệu dòng sang worker có thể lâu hơn chính việc tính. Gửi tên file hoặc khoảng chỉ số, để worker tự đọc.

**Mở quá nhiều thread cho I/O.** Một `ThreadPoolExecutor(max_workers=500)` gọi API của đối tác có thể bị chặn vì "tấn công". Đặt giới hạn bằng số worker hoặc `Semaphore`, và xem asyncio (Chương 20) nếu cần hàng nghìn kết nối.

**Nuốt exception trong thread.** Exception trong `threading.Thread` thuần chỉ in ra stderr. Với executor, exception nằm trong `Future` và chỉ ném ra khi gọi `result()`: một `submit()` không ai gọi `result()` là một lỗi không ai biết.

**Bật bản free-threaded nhưng GIL lặng lẽ bật lại.** Một dependency C chưa hỗ trợ là đủ. Kiểm tra `sys._is_gil_enabled()` sau khi import, trong test hoặc lúc khởi động dịch vụ.

## Bài tập

1. Sửa `thread_keo_du_lieu_io.py` để một cửa hàng (số 17) ném `ConnectionError`. Thu thập các cửa hàng lỗi vào danh sách riêng, các cửa hàng còn lại vẫn có kết quả.
2. Thử `max_workers` từ 1 tới 38 cho ví dụ I/O; in thời gian (làm tròn tới 0,1 giây) theo số worker. Đường cong có dạng gì, vì sao nó đi ngang theo bậc?
3. Viết lại `SoDu` bằng `queue.Queue`: các thread chỉ `put` số tiền vào hàng đợi, một thread duy nhất cộng vào số dư. So sánh độ phức tạp với cách dùng `Lock`.
4. Chia việc tổng doanh thu theo cửa hàng cho `ProcessPoolExecutor`: tạo 38 file CSV tạm (seed cố định), mỗi worker nhận một **đường dẫn** và trả về `(ma_cua_hang, tong)`. So sánh với cách gửi cả list dòng cho worker.
5. Dùng `concurrent.interpreters` tạo 4 interpreter, mỗi interpreter nhận việc qua một `Queue` vào và trả kết quả qua một `Queue` ra, chạy trong 4 thread. Đây là cách `InterpreterPoolExecutor` làm bên dưới — đọc `Lib/concurrent/futures/interpreter.py` để đối chiếu.
6. **Thử thách:** cài `uv python install 3.15t`, chạy `thread_race_lock.py` nhưng bỏ `time.sleep(0)` trong `cong_khong_khoa`. Trên bản có GIL và bản free-threaded, mỗi bản mất tiền bao nhiêu lần trong 20 lần chạy? Giải thích chênh lệch bằng eval breaker và việc các thread chạy song song thật.

**Gợi ý lời giải.** (1) Bọc `fut.result()` trong `try/except ConnectionError`, dùng dict `tuong_lai` để biết cửa hàng nào lỗi. (2) Thời gian ≈ `ceil(38 / n) × 0,05` giây, nên đường cong đi theo bậc của `ceil`. (3) `Queue` đã có khóa bên trong; chỉ một thread ghi số dư nên không còn đoạn găng. (4) Gửi đường dẫn tránh pickle dữ liệu; thời gian tổng chủ yếu là đọc và tính, không phải truyền. (5) `interp.prepare_main(vao=q_vao, ra=q_ra)` rồi `interp.exec(...)` một vòng lặp đọc `vao`, ghi `ra`; mỗi `exec` chạy trong một `threading.Thread`. (6) Bản có GIL hiếm khi (có thể không lần nào) mất tiền vì đoạn `đọc–cộng–ghi` ngắn và điểm nhường thưa; bản free-threaded mất tiền gần như mọi lần chạy.

## Tóm tắt

- Trước khi chọn công cụ, đo xem việc là **chờ I/O** hay **nặng CPU**.
- **Thread** (`ThreadPoolExecutor`) hợp với I/O chặn: GIL được nhả khi chờ. Giới hạn số worker; lấy kết quả và exception qua `Future`.
- **GIL** cho phép một thread chạy bytecode tại một thời điểm, để bảo vệ refcount và nội bộ interpreter; nó không bảo vệ logic nhiều bước. **Race condition** sửa bằng `Lock` hoặc `Queue`.
- **Process** (`ProcessPoolExecutor`) cho song song thật, đổi lại chi phí khởi động, pickle, bộ nhớ; bắt buộc `if __name__ == "__main__":`.
- **`concurrent.interpreters`, `InterpreterPoolExecutor`** (từ 3.14, PEP 734): nhiều interpreter, mỗi cái GIL riêng, trong một tiến trình; dữ liệu qua giá trị trả về và `Queue`.
- **Free-threading** (PEP 703; chính thức hỗ trợ từ 3.14 theo PEP 779): `python3.15t`, thread chạy song song thật; trên máy tác giả 8 thread nhanh hơn khoảng 4 lần cho việc CPU. Tự phát hiện bằng `Py_GIL_DISABLED` và `sys._is_gil_enabled()`; race condition còn nguy hiểm hơn.

Chương 20 chuyển sang `asyncio`: thay vì nhiều thread chờ mạng, một thread duy nhất điều phối hàng nghìn kết nối.
