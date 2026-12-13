---
chapter: 21
title: "Hiệu năng — đo trước, sửa sau"
part: 3
code: code/chapter-21
---

# Chương 21. Hiệu năng — đo trước, sửa sau

## Mục tiêu

Phần 3 mở đầu bằng một câu hỏi của chị Hà: "sao báo cáo chạy 40 phút?". Bốn chương vừa qua đã cho chúng ta hiểu CPython bên trong, chạy song song bằng thread và process, kéo dữ liệu 38 cửa hàng bằng asyncio. Chương này khép lại câu chuyện đó: đưa phần tính toán của báo cáo xuống còn vài giây, và quan trọng hơn, học một **quy trình** để làm điều đó với bất kỳ chương trình nào. Đọc xong chương, bạn sẽ:

- coi "đo trước" là luật, và biết đo đúng cách bằng `timeit` (lấy min, lặp lại, không tin một lần chạy);
- dùng hai loại profiler mà Python 3.15 xếp chung vào namespace `profiling`: profiler theo vết `profiling.tracing` (tức `cProfile`) và profiler lấy mẫu `profiling.sampling` mang tên "Tachyon" (PEP 799), cùng `pstats` để đọc kết quả;
- đo bộ nhớ bằng `tracemalloc`, và biết `__slots__`, tuple, mảng numpy tiết kiệm bao nhiêu;
- nhận ra rằng chọn đúng cấu trúc dữ liệu và thuật toán thường thắng mọi mẹo vi tối ưu cộng lại;
- vector hóa bằng numpy, dùng `functools.cache` đúng chỗ;
- biết khi nào phải rời Python thuần: Cython, mypyc, và Rust qua PyO3.

## Câu chuyện: con số 40 phút nằm ở đâu

Đầu tháng 12 năm 2026. Dữ liệu 38 cửa hàng giờ về trong chưa tới một giây nhờ asyncio. Nhưng sau đó màn hình vẫn đứng im rất lâu trước khi báo cáo hiện ra.

Lan đã có sẵn ba ý tưởng tối ưu trong đầu, và nói ra cả ba trong buổi họp sáng: đổi phép cộng chuỗi sang `join`, đổi vòng lặp sang list comprehension, và chạy phần tính toán trên 8 process.

Anh Quân nghe hết, rồi hỏi một câu:

— Em đã đo chưa? Ba chỗ đó chiếm bao nhiêu phần trăm thời gian?

Lan im lặng. Cô chưa đo.

— Không sao, ai cũng thế lần đầu, — anh nói. — Nhưng từ hôm nay có một luật: không ai sửa code vì hiệu năng khi chưa có số đo chỉ ra chỗ cần sửa. Donald Knuth viết câu này từ năm 1974: "premature optimization is the root of all evil", tối ưu sớm là gốc rễ của mọi điều tồi tệ. Người ta hay quên vế sau của ông: đừng bỏ lỡ 3% code thật sự quan trọng. Việc của mình là tìm ra 3% đó.

Tú ghé qua, tay cầm cốc cà phê:

— Nếu là cộng dồn theo cửa hàng với ngày thì để numpy làm. Một triệu dòng nó cộng trong nháy mắt.

— Có thể, — anh Quân đáp. — Nhưng đo đã rồi mới biết numpy cứu được phần nào.

Anh Bảo thêm một câu từ bàn bên kia, như mọi khi:

— Và đừng đổi ra Rust hay C khi chưa chắc. Thêm một ngôn ngữ là thêm một bộ công cụ build, một kiểu lỗi mới, một người phải biết bảo trì nó.

Cả buổi chiều hôm đó, Lan không sửa một dòng nào. Cô chỉ đo.

## Kiến thức

### 1. Quy trình: đo, tìm chỗ nóng, sửa, đo lại

Tối ưu hiệu năng là một vòng lặp có kỷ luật, không phải một cảm hứng:

```text
 ┌─────────────────┐   ┌──────────────────────┐   ┌──────────────────┐
 │ 1. Đặt mục tiêu │──►│ 2. Đo cả chương trình│──►│ 3. Profile: chỗ  │
 │ ("báo cáo < 10s │   │ với dữ liệu thật,    │   │ nào chiếm nhiều  │
 │  trên 2,4 triệu │   │ ghi lại con số gốc   │   │ thời gian nhất?  │
 │  dòng")         │   └──────────────────────┘   └────────┬─────────┘
 └─────────────────┘                                       │
        ▲                                                  ▼
 ┌──────┴──────────┐   ┌──────────────────────┐   ┌──────────────────┐
 │ 6. Đạt mục tiêu │◄──│ 5. Đo lại + test xác │◄──│ 4. Sửa ĐÚNG chỗ  │
 │ thì DỪNG        │   │ nhận kết quả không đổi│  │ đó, một thay đổi │
 └─────────────────┘   └──────────────────────┘   │ một lần          │
                                                  └──────────────────┘
```

Hai bước hay bị bỏ qua nhất là bước 1 và bước 6. Không có mục tiêu thì không biết khi nào dừng, và tối ưu là việc không bao giờ hết. Bước 5 có hai nửa: đo lại để biết thay đổi có giúp không, và **chạy test** để biết thay đổi không làm sai kết quả. Một báo cáo chạy nhanh gấp trăm lần mà cộng sai một đồng là một báo cáo hỏng.

Trong chương này, mọi ví dụ dùng chung một bộ dữ liệu giả lập và ba phiên bản hàm báo cáo, đặt trong module phụ trợ `_bao_cao_hoa_mai.py`. Mỗi dòng giao dịch là một chuỗi CSV; khoảng 2% số dòng bị nhập trùng, đúng loại sự cố Lan gặp từ Phần 1.

{{code:chapter-21/_bao_cao_hoa_mai.py}}

`bao_cao_cham` là code "viết tự nhiên", rất giống bản gốc của Sổ nhỏ: chống trùng bằng một list, phân tích ngày bằng `datetime.strptime` cho từng dòng, tìm giá sản phẩm bằng vòng lặp. Không có gì sai về logic. Nó chỉ chưa từng được đo.

### 2. timeit: đo một đoạn code nhỏ cho đúng

Đo thời gian nghe đơn giản: lấy giờ trước, lấy giờ sau, trừ nhau. Nhưng một lần đo đơn lẻ chứa đầy nhiễu: CPU đang ở tần số thấp vì vừa nghỉ, hệ điều hành chen một tiến trình khác vào, bộ thu gom rác chạy đúng lúc, cache CPU còn lạnh. Module `timeit` xử lý những chuyện đó: chạy đoạn code nhiều vòng để mỗi lần đo đủ dài, tắt GC trong lúc đo (mặc định), và lặp lại nhiều lần.

Một quy tắc then chốt: **lấy giá trị nhỏ nhất, không lấy trung bình**. Nhiễu chỉ có thể làm chương trình chậm đi, không bao giờ làm nó nhanh hơn tốc độ thật của nó. Giá trị nhỏ nhất là ước lượng tốt nhất cho "code này chạy nhanh cỡ nào khi không bị quấy rầy". (Trung bình và phân bố vẫn có ích khi bạn quan tâm tới độ trễ mà người dùng thực sự cảm nhận, nhưng đó là câu hỏi khác.)

Từ dòng lệnh, cách nhanh nhất là:

```bash
uv run --project code python -m timeit -s "MA=[str(i) for i in range(10000)]" "'9999' in MA"
```

Lệnh trên in dạng `2000 loops, best of 5: ... usec per loop`: `timeit` tự chọn số vòng, đo 5 lần và báo lần tốt nhất. Trong code, ta làm tương tự với `Timer.autorange()` và `Timer.repeat()`:

{{py:chapter-21/perf_timeit_do_truoc}}

{{out:chapter-21/perf_timeit_do_truoc}}

Để output không đổi giữa các máy, ví dụ chỉ in các phán đoán theo ngưỡng, không in mili giây. Ba phán đoán kể ba câu chuyện khác nhau.

Kiểm tra `in` trên list 10.000 phần tử chậm hơn trên set ít nhất 100 lần. Trên máy tác giả khoảng cách thật còn lớn hơn nhiều, vì list phải so sánh lần lượt từng phần tử (O(n)) còn set chỉ băm rồi nhìn vào một ô (O(1) trung bình). Đây là loại khác biệt đáng để ý.

Hai ý tưởng còn lại của Lan thì khác. `join` có nhanh hơn `+=`, nhưng chưa tới 10 lần, và CPython có một tối ưu riêng cho `s += ...` khi chuỗi chỉ có một tham chiếu (nó mở rộng chuỗi tại chỗ thay vì sao chép), nên khoảng cách nhỏ hơn nhiều người nghĩ. List comprehension và generator expression trong `sum` chênh nhau dưới 2 lần. Cả hai đều là vi tối ưu: đúng là nhanh hơn một chút, nhưng nếu đoạn code đó chỉ chiếm 1% thời gian của báo cáo thì nhanh gấp đôi nó cũng chỉ tiết kiệm 0,5%.

`timeit` trả lời câu hỏi "A hay B nhanh hơn?" cho một đoạn code nhỏ. Nó không trả lời câu hỏi quan trọng hơn: "trong chương trình 40 phút này, thời gian đi đâu?". Đó là việc của profiler.

### 3. Profiler theo vết: profiling.tracing (cProfile) và pstats

Profiler theo vết (tracing, hay deterministic profiler) gắn một cái móc vào **mọi** lời gọi và trả về hàm. Mỗi lần có hàm được gọi, nó ghi giờ; mỗi lần hàm trả về, nó ghi giờ và cộng dồn. Cuối cùng ta có, cho từng hàm: số lần gọi (`ncalls`), thời gian ở trong chính hàm đó không tính hàm con (`tottime`), và thời gian tính cả hàm con (`cumtime`).

> **Mới trong Python 3.15:** PEP 799 gom các profiler vào namespace `profiling`. `profiling.tracing` là tên mới của profiler theo vết viết bằng C (`cProfile.Profile` và `profiling.tracing.Profile` là cùng một lớp, chúng tôi đã kiểm tra trên 3.15.2); `cProfile` vẫn dùng được. Module `profile` viết bằng Python thuần bị đánh dấu lỗi thời: `import profile` trên 3.15.2 phát `DeprecationWarning` báo sẽ bị gỡ ở Python 3.17. Xem [PEP 799](https://peps.python.org/pep-0799/).

Dùng từ dòng lệnh, cách quen thuộc nhất:

```bash
uv run --project code python -m cProfile -s tottime bao_cao.py
uv run --project code python -m profiling.tracing -o bao_cao.prof bao_cao.py
```

Trong code, `Profile` là một context manager. Ví dụ dưới profile bản báo cáo chậm trên 8.000 dòng, rồi đọc kết quả bằng `pstats`:

{{py:chapter-21/perf_profile_bao_cao}}

{{out:chapter-21/perf_profile_bao_cao}}

Đọc output như một thám tử. `tim_san_pham` và `_strptime` (hàm bên trong `datetime.strptime`) đều nằm trong top 5, mỗi hàm được gọi 7.823 lần, tức là đúng một lần cho mỗi giao dịch không trùng (8.000 dòng trừ 177 dòng trùng). Hai hàm đó là nghi phạm rõ ràng, và chúng ta sẽ xử lý chúng.

Nhưng hàm đứng đầu theo `tottime` lại là chính `bao_cao_cham`, hàm chỉ được gọi **một** lần, và hơn nửa tổng thời gian nằm trong thân của nó, không phải trong hàm con nào. Profiler theo vết đo theo đơn vị hàm, nên nó chỉ nói được "có gì đó trong thân hàm này rất tốn", không nói được "dòng nào". Ở đây, thủ phạm là `if ma_gd in da_thay:`. Toán tử `in` trên list chạy hoàn toàn trong C (`list.__contains__`), không phải một lời gọi hàm Python, nên không xuất hiện như một dòng riêng trong bảng. Ta cần một công cụ nhìn được theo từng dòng.

Hai dòng cuối là kết quả sau khi sửa ba chỗ: set thay list, dict `GIA_THEO_MA` thay vòng lặp tìm sản phẩm, `functools.cache` cho hàm chuẩn hóa ngày. Kết quả không đổi, và nhanh hơn ít nhất 20 lần ngay trên 8.000 dòng. Với 2,4 triệu dòng, khoảng cách còn lớn hơn rất nhiều, vì phần O(n²) tăng theo bình phương số dòng.

### 4. Profiler lấy mẫu: Tachyon

Profiler theo vết có hai nhược điểm. Thứ nhất, nó làm chương trình chậm đi, và chậm đi **không đều**: hàm nhỏ được gọi hàng triệu lần bị phóng đại chi phí nhiều hơn hàm lớn gọi một lần, vì mỗi lời gọi đều phải trả "phí móc". Thứ hai, như vừa thấy, nó chỉ nhìn theo hàm.

Profiler lấy mẫu (sampling profiler) làm ngược lại: không móc vào gì cả. Cứ khoảng một mili giây, nó chụp stack hiện tại của chương trình, ghi lại "đang ở dòng nào, trong hàm nào, ai gọi". Sau vài nghìn lần chụp, dòng nào xuất hiện trong 60% số mẫu thì chiếm khoảng 60% thời gian. Kết quả là thống kê, có sai số, nhưng chi phí gần như bằng không và thấy được từng dòng.

> **Mới trong Python 3.15:** `profiling.sampling`, profiler lấy mẫu có tên mã "Tachyon", nằm ngay trong thư viện chuẩn (PEP 799). Nó chạy trong một tiến trình riêng và đọc bộ nhớ của tiến trình đích từ bên ngoài, nên có thể gắn vào một chương trình **đang chạy** trong production mà không cần khởi động lại. Ngoài bảng thống kê kiểu pstats, nó xuất được flamegraph HTML, heatmap theo dòng, định dạng cho Firefox Profiler, và có chế độ `--live` như lệnh `top`.

Các lệnh chính (đã chạy thử `--help` trên 3.15.2):

```bash
# chạy và profile một script, in bảng thống kê theo dòng
uv run --project code python -m profiling.sampling run bao_cao.py
# xuất flamegraph HTML
uv run --project code python -m profiling.sampling run --flamegraph -o bao_cao.html bao_cao.py
# gắn vào tiến trình đang chạy (PID 1234), giao diện kiểu top
uv run --project code python -m profiling.sampling attach --live 1234
```

Vì đọc bộ nhớ tiến trình khác, Tachyon cần hệ điều hành cho phép. Trên Linux, chế độ `attach` vào một tiến trình không phải con của mình thường cần quyền tương ứng (`ptrace_scope`, capability `CAP_SYS_PTRACE`, hoặc chạy bằng root); trên macOS có thể cần `sudo`. Chế độ `run` khởi chạy chương trình đích như tiến trình con, nên thường không vướng. Trên máy tác giả (Windows), chế độ `run` chạy được trong verify, nên ví dụ dưới chạy thật: nó gọi Tachyon trong tiến trình con, ghi kết quả ra file pstats tạm, rồi đọc lại.

{{py:chapter-21/perf_tachyon_sampling}}

{{out:chapter-21/perf_tachyon_sampling}}

Tachyon chỉ thẳng vào dòng 44 của `_bao_cao_hoa_mai.py`: `if ma_gd in da_thay:`, chiếm hơn 40% số mẫu. Đó chính là thứ mà profiler theo vết chỉ gọi mơ hồ là "thân hàm `bao_cao_cham`". Nếu môi trường không cho phép lấy mẫu (ví dụ một container bị hạn chế), ví dụ in một dòng thông báo thay vì thất bại.

Hai loại profiler bổ sung cho nhau. Dùng Tachyon trước để thấy bức tranh tổng thể với chi phí thấp, kể cả trên production; dùng `profiling.tracing` khi cần số lần gọi chính xác (ví dụ: "hàm này có thật sự bị gọi 7.823 lần không, hay 7.823 bình phương?").

### 5. tracemalloc: thời gian không phải là tất cả

2,4 triệu giao dịch, mỗi giao dịch giữ trong bộ nhớ dưới dạng một dict. Bao nhiêu RAM? Câu hỏi này quan trọng không kém tốc độ: chương trình dùng hết RAM sẽ bị hệ điều hành chuyển sang swap và chậm đi hàng trăm lần, hoặc bị giết.

`tracemalloc` (từ Python 3.4) theo dõi mọi lần cấp phát bộ nhớ của trình thông dịch, ghi lại kích thước và dòng code đã gây ra nó. `get_traced_memory()` trả về bộ nhớ hiện tại và đỉnh; `take_snapshot().statistics("lineno")` cho biết dòng nào cấp phát nhiều nhất. Ví dụ dưới đo cùng 100.000 giao dịch (cửa hàng, ngày, số tiền) theo bảy cách biểu diễn:

{{py:chapter-21/perf_tracemalloc_slots}}

{{out:chapter-21/perf_tracemalloc_slots}}

Số liệu (trên máy tác giả, 64 bit, làm tròn bội 4) bao gồm cả đối tượng `int` của số tiền và ô con trỏ trong list chứa chúng. Vài điều đáng chú ý.

Dict là cách tốn nhất, khoảng 224 byte mỗi giao dịch cho ba con số. Mỗi dict có bảng băm riêng, dù cả trăm nghìn dict có cùng ba khóa.

Class thường chỉ khoảng 136 byte, ít hơn dict nhiều. Lý do là một tối ưu của CPython hiện đại: thuộc tính của đối tượng được lưu "inline" ngay trong đối tượng, dùng chung một bảng khóa giữa mọi đối tượng của cùng class, và dict `__dict__` **chỉ được tạo khi có ai đó đòi nó**. Dòng "class (chạm `__dict__`)" chứng minh điều đó: chỉ cần truy cập `g.__dict__` một lần, mỗi đối tượng phình lên khoảng 200 byte. Bài học thực tế: thư viện nào duyệt `__dict__` của đối tượng (một số thư viện serialize, debug) có thể âm thầm làm tăng bộ nhớ.

`__slots__` (Chương 9) bỏ hẳn khả năng có `__dict__`: class khai báo trước tên các thuộc tính, CPython đặt chúng vào các ô cố định như một struct C. Khoảng 96 byte, tiết kiệm hơn 20% so với class thường, và đối tượng không có `__dict__`. `@dataclass(slots=True)` (từ Python 3.10) cho kết quả y hệt mà viết gọn hơn. Cái giá: không thêm được thuộc tính mới lúc chạy, và đa kế thừa với nhiều class có slots bị hạn chế.

Ba cột numpy khoảng 12 byte mỗi giao dịch: 1 byte cho cửa hàng (`int8`), 1 byte cho ngày, 8 byte cho số tiền (`int64`), cộng phần đầu mảng chia đều. Nhỏ hơn dict hơn 15 lần, vì không còn đối tượng Python nào cho từng con số. Đó cũng chính là lý do numpy nhanh, như mục 7 sẽ cho thấy.

Dòng cuối minh họa snapshot: dòng code cấp phát nhiều nhất khi tạo bản dict chính là dòng lambda tạo dict. Trong chương trình thật, đó là cách tìm "ai ăn hết RAM".

### 6. Cấu trúc dữ liệu và thuật toán thắng vi tối ưu

Mọi thứ ta thấy tới giờ dẫn tới một kết luận: tối ưu có giá trị nhất thường là **đổi độ phức tạp**, không phải làm mỗi bước nhanh hơn một chút. Ví dụ dưới so hai cách đếm giao dịch trùng khi dữ liệu tăng 4 lần (từ 3.000 lên 12.000 dòng), và đo tác dụng của `functools.cache`:

{{py:chapter-21/perf_cache_thuat_toan}}

{{out:chapter-21/perf_cache_thuat_toan}}

Cả hai cách cho cùng kết quả (59 và 266 dòng trùng). Nhưng khi dữ liệu tăng 4 lần, thời gian của cách dùng list tăng hơn 8 lần (lý thuyết là 16 lần, vì O(n²)), còn cách dùng set thì không (lý thuyết là 4 lần, O(n)). Ngoại suy lên 2,4 triệu dòng, tức gấp 200 lần 12.000: bản list chậm thêm khoảng 40.000 lần, bản set chậm thêm khoảng 200 lần. Đó là toàn bộ bí mật của con số 40 phút: một dòng `in` trên list, vô hại với file 3 giao dịch ở Phần 1, trở thành thảm họa ở 2,4 triệu dòng.

Bảng nhỏ dưới tóm tắt độ phức tạp các thao tác hay dùng (Chương 6 có bảng đầy đủ):

| Thao tác | list | set / dict | Ghi chú |
|---|---|---|---|
| `x in c` | O(n) | O(1) trung bình | Dùng set/dict để tra |
| Thêm cuối / thêm phần tử | O(1) khấu hao | O(1) trung bình | |
| Chèn/xóa ở đầu | O(n) | không áp dụng | Dùng `collections.deque` |
| Lấy theo chỉ số | O(1) | không áp dụng | |
| Sắp xếp | O(n log n) | không áp dụng | `sorted`, Timsort/Powersort |

`functools.cache` (từ Python 3.9) là mẹo thứ hai: với một hàm **thuần** (cùng đầu vào luôn cho cùng đầu ra, không có tác dụng phụ) được gọi lặp lại với ít đầu vào khác nhau, hãy nhớ kết quả. 50.000 lời gọi `doc_ngay` chỉ có 30 ngày khác nhau: `cache_info()` báo 49.970 lần trúng, 30 lần trượt, và nhanh hơn ít nhất 5 lần. `cache` là `lru_cache(maxsize=None)`: không bao giờ xóa, nên chỉ dùng khi tập đầu vào hữu hạn và nhỏ. Với đầu vào không giới hạn (như mã giao dịch), dùng `lru_cache(maxsize=...)` hoặc đừng cache. Đối số phải hashable. Và đừng đặt `@cache` lên phương thức của đối tượng sống lâu: cache giữ tham chiếu tới `self`, đối tượng không bao giờ được giải phóng.

### 7. Vector hóa bằng numpy

Phần cộng dồn doanh thu theo (cửa hàng, ngày) là đất của Tú. Với vòng lặp Python, mỗi giao dịch tốn hàng chục lệnh bytecode: lấy phần tử từ ba list, tạo tuple khóa, format chuỗi ngày, băm, tra dict, cộng hai đối tượng `int`, tạo đối tượng `int` mới cho kết quả. Với numpy, dữ liệu là ba mảng số nguyên `int64` nằm liền nhau trong bộ nhớ, và một lời gọi như `np.bincount` chạy một vòng lặp C duy nhất trên đó: không tạo đối tượng, không tra kiểu, CPU đọc bộ nhớ tuần tự nên cache hoạt động tốt.

{{py:chapter-21/perf_numpy_vector_hoa}}

{{out:chapter-21/perf_numpy_vector_hoa}}

Một triệu giao dịch giả lập, 1.140 nhóm (38 cửa hàng nhân 30 ngày), tổng doanh thu tháng 9 là 38.218.608.000 đ. Hai cách cho cùng kết quả, và numpy nhanh hơn ít nhất 10 lần. Kỹ thuật cốt lõi trong `bao_cao_numpy` là gộp hai khóa thành một số (`ch * 31 + ngay`) rồi dùng `np.bincount(khoa, weights=tien)` để cộng theo nhóm.

Lọc cũng vector hóa được: `(CH == 17) & (NGAY >= 25)` tạo một mảng boolean (mặt nạ), `TIEN[mat_na]` lấy đúng các phần tử thỏa điều kiện. Cửa hàng 17 từ 25/9 có 5.192 giao dịch, 201.663.000 đ. Lưu ý phải dùng `&` và ngoặc, không dùng `and`.

Dòng cuối là cái bẫy cần nhớ suốt đời khi dùng numpy: **dtype cố định thì tràn số âm thầm**. Ép số tiền về `int16` (tối đa 32.767) cho ra số âm vô nghĩa, không có lỗi, không có cảnh báo. `int` của Python không bao giờ tràn; `int64` của numpy tràn ở khoảng 9,2 tỉ tỉ. Với tiền VND, luôn dùng `int64`. Và nhớ rằng `bincount` với `weights` trả về `float64`, chính xác tuyệt đối cho số nguyên tới 2^53 (khoảng 9 triệu tỉ), đủ cho doanh thu của Hoa Mai nhưng không phải cho mọi bài toán. Với tiền có phần lẻ, quay về `Decimal` (Chương 3) hoặc lưu theo đơn vị nhỏ nhất bằng số nguyên.

Có một sự thật mà ví dụ này cố ý không giấu: trong `_bao_cao_hoa_mai.py`, hàm `sang_cot` (biến chuỗi CSV thành cột numpy) vẫn là vòng lặp Python thuần, và trên máy tác giả nó tốn thời gian xấp xỉ bản `bao_cao_nhanh` toàn bộ. Vector hóa chỉ cứu phần tính toán sau khi dữ liệu đã nằm trong mảng. Nếu chương trình dành phần lớn thời gian để phân tích chuỗi, numpy không giúp được bao nhiêu; lúc đó cần đọc thẳng vào cột (bằng `np.loadtxt`, hoặc các thư viện như pandas/polars ở Chương 25), hoặc nhận dữ liệu ở định dạng nhị phân ngay từ đầu. Profiler sẽ cho bạn biết mình đang ở trường hợp nào.

### 8. Kết quả của Sổ nhỏ, và bộ test giữ cho nó đúng

Sau hai tuần đo và sửa, báo cáo của Hoa Mai có hình dạng như sau: asyncio kéo dữ liệu 38 cửa hàng (Chương 20); phân tích chuỗi một lần, chống trùng bằng set; giá tra bằng dict; ngày chuẩn hóa có cache; cộng dồn bằng numpy. Không cần đổi ngôn ngữ, không cần 8 process. Báo cáo 40 phút giờ chạy trong vài giây.

Và quan trọng nhất, có một bộ test đảm bảo ba phiên bản luôn cho cùng kết quả trên nhiều bộ dữ liệu, kể cả trường hợp rỗng, một dòng, và dòng trùng:

{{code:chapter-21/test_perf_bao_cao.py}}

Bản chậm `bao_cao_cham` được giữ lại trong code, không xóa. Nó là **bản tham chiếu**: đơn giản tới mức dễ tin là đúng, dùng để kiểm bản nhanh. Đây là mẫu hình rất hay dùng trong code hiệu năng cao: mỗi bản tối ưu đi kèm một bản ngây thơ và một test so sánh hai bản.

### 9. Khi Python thuần không đủ: Cython, mypyc, PyO3 + Rust

Đôi khi đo xong mà chỗ nóng là một thuật toán không vector hóa được: một vòng lặp có điều kiện phức tạp, phụ thuộc giữa các bước, phải chạy trên từng phần tử. Lúc đó mới tới lượt các công cụ biên dịch. Ba lựa chọn phổ biến:

| Công cụ | Viết bằng | Cách hoạt động | Hợp khi |
|---|---|---|---|
| [Cython](https://cython.org/) | Python mở rộng với khai báo kiểu C (`cdef int i`) | Dịch sang C, biên dịch thành module mở rộng | Vòng lặp số, gọi thư viện C có sẵn |
| [mypyc](https://mypyc.readthedocs.io/) | Python thuần có type hint | Dùng type hint (Chương 14) để dịch module sang C | Code đã có type hint đầy đủ, muốn tăng tốc mà không đổi ngôn ngữ |
| [PyO3](https://pyo3.rs/) + [maturin](https://www.maturin.rs/) | Rust | Viết hàm Rust, xuất thành module Python | Cần hiệu năng cao, an toàn bộ nhớ, song song thật không vướng GIL |

Mypyc là trường hợp thú vị: chính mypy, công cụ kiểm tra kiểu ở Chương 14, được biên dịch bằng mypyc (theo [tài liệu mypyc](https://mypyc.readthedocs.io/en/latest/introduction.html)). Cái hay là code vẫn là Python hợp lệ, chạy được không cần biên dịch; biên dịch chỉ làm nó nhanh hơn.

PyO3 là con đường mà rất nhiều công cụ Python thế hệ mới đã chọn: lõi viết bằng Rust, giao diện là Python. Nếu bạn muốn đi con đường đó, cuốn [Lập trình Rust](https://phamtuanchip.github.io/rust_book/) cùng tác giả là điểm xuất phát tự nhiên: ownership và borrow checker của Rust giải quyết đúng những lỗi bộ nhớ mà phần mở rộng C viết tay hay mắc.

Nhưng hãy nhớ câu của anh Bảo. Mỗi lựa chọn trên thêm vào dự án một bước build, một bộ công cụ, và với Rust, một ngôn ngữ mà cả nhóm phải đọc được. Trước khi đi tới đó, hãy chắc chắn rằng: thuật toán đã đúng độ phức tạp, cấu trúc dữ liệu đã đúng, numpy hoặc thư viện chuẩn không làm được, và profiler chỉ ra một chỗ nóng đủ nhỏ để viết lại. Trong câu chuyện của Sổ nhỏ, chưa điều kiện nào trong số đó xảy ra.

Còn hai hướng nữa không cần đổi code, nhắc lại từ các chương trước. JIT thử nghiệm của CPython (PEP 744, từ 3.13) không có trong bản build trên máy tác giả, nên chúng tôi không đo được. Bản free-threaded (Chương 19) cho song song CPU thật với thread, hữu ích khi phần nóng chia được thành các khối độc lập.

## Góc chuyên sâu: profiler nhìn chương trình của bạn bằng cách nào

Hai profiler trong `profiling` dựa trên hai cơ chế hoàn toàn khác nhau, và hiểu cơ chế giúp đọc đúng kết quả.

**Profiler theo vết sống bên trong trình thông dịch.** Từ Python 3.12, CPython có `sys.monitoring` (PEP 669), một API cho phép công cụ đăng ký nhận sự kiện (bắt đầu hàm, trả về, gọi hàm C...) với chi phí thấp hơn cơ chế `sys.setprofile` cũ. Trên 3.15.2, khi bật `profiling.tracing.Profile`, chúng tôi thấy nó chiếm chỗ công cụ số 2 trong `sys.monitoring`:

```pycon
>>> import sys, profiling.tracing as t
>>> [sys.monitoring.get_tool(i) for i in range(6)]
[None, None, None, None, None, None]
>>> p = t.Profile(); p.enable()
>>> [sys.monitoring.get_tool(i) for i in range(6)]
[None, None, 'cProfile', None, None, None]
```

Số 2 là `sys.monitoring.PROFILER_ID`, chỗ dành sẵn cho profiler. Mỗi sự kiện gọi/trả về chạy một đoạn code C nhỏ của `_lsprof` để đọc đồng hồ và cập nhật bảng thống kê. Chi phí đó cố định cho mỗi lời gọi, nên hàm càng nhỏ và gọi càng nhiều thì bị phóng đại càng nặng. Ngược lại, công việc diễn ra hoàn toàn trong C mà không đi qua lời gọi hàm Python, như `list.__contains__` trong `x in list`, được tính hết vào `tottime` của hàm Python bao quanh. Đó chính xác là những gì ta thấy ở mục 3.

**Profiler lấy mẫu sống bên ngoài.** Tachyon không chạy trong tiến trình đích. Nó dùng module nội bộ `_remote_debugging` của CPython (đã có trên 3.15.2, với lớp `RemoteUnwinder`) để đọc trực tiếp bộ nhớ của tiến trình đích: tìm cấu trúc trạng thái của trình thông dịch, đi theo danh sách thread, rồi đi ngược chuỗi frame của từng thread, đọc mã nguồn và số dòng đang chạy. Trên Linux việc đọc dùng `process_vm_readv`, trên Windows dùng API đọc bộ nhớ tiến trình tương ứng của hệ điều hành. Tiến trình đích không hề biết mình đang bị quan sát, không có móc nào, không có chi phí trên mỗi lời gọi. Đổi lại, kết quả là ước lượng thống kê: với 1.000 mẫu mỗi giây, một hàm chạy dưới một mili giây có thể không bao giờ bị "chụp" trúng.

Chính cơ chế đọc bộ nhớ từ ngoài này cũng là thứ đứng sau `python -m asyncio ps` ở Chương 20, và là lý do Tachyon có thể `attach` vào một dịch vụ đang chạy trong production. Python 3.15 còn bật frame pointer mặc định khi build (PEP 831), giúp các profiler cấp hệ thống như `perf` trên Linux đi ngược stack C nhanh và đáng tin hơn, kết hợp được với stack Python.

**Vì sao `x in list` đắt hơn vẻ ngoài.** Mỗi phép so sánh trong `list.__contains__` không phải là so hai con số: nó là `PyObject_RichCompare` trên hai con trỏ, đi qua kiểm tra danh tính (`is`) trước, rồi gọi so sánh chuỗi nếu khác đối tượng. Với mã giao dịch dạng `"GD0001234"`, hai chuỗi khác nhau thường khác nhau ở cuối, nên phải so gần hết chiều dài. Set thì khác: chuỗi trong Python lưu sẵn giá trị băm sau lần tính đầu tiên, nên tra set chỉ là đọc giá trị băm, nhảy tới một ô, và so sánh đúng một hoặc vài lần.

**Vì sao numpy nhỏ và nhanh.** Một `int` Python lớn hơn 256 là một đối tượng riêng trên heap: 28 byte (`sys.getsizeof(100000)` trên máy 64 bit) gồm bộ đếm tham chiếu, con trỏ kiểu, độ dài và các chữ số, cộng 8 byte con trỏ trong list. Một phần tử `int64` của numpy là đúng 8 byte, nằm liền kề phần tử kế tiếp. Vòng lặp C của numpy xử lý dữ liệu liền kề, trình biên dịch có thể dùng lệnh SIMD xử lý nhiều số một lúc, và CPU nạp trước dữ liệu vào cache. Vòng lặp Python thì phải đi theo con trỏ tới từng đối tượng rải rác trên heap, kiểm tra kiểu, tăng giảm bộ đếm tham chiếu. Khoảng cách 10 lần hay 100 lần không phải là phép màu của numpy, mà là chi phí của tính động trong Python được trả một lần cho cả mảng thay vì một lần cho mỗi phần tử.

## Lỗi thường gặp

**Tối ưu trước khi đo.** Ba ý tưởng ban đầu của Lan (join, comprehension, 8 process) đều không chạm vào chỗ nóng thật. Luôn profile trước.

**Đo một lần và tin con số đó.** Dùng `timeit` hoặc tự lặp lại, lấy min. So sánh trên cùng máy, cùng phiên bản Python, cùng dữ liệu. Đừng so một lần chạy cache nóng với một lần cache lạnh.

**Đo trên dữ liệu đồ chơi.** Thuật toán O(n²) trông vô hại với 3 dòng. Profile với dữ liệu cỡ thật, hoặc ít nhất đo ở hai kích thước để thấy thời gian tăng thế nào.

**Tối ưu mà không có test.** Mỗi lần tối ưu là một lần viết lại logic. Giữ bản tham chiếu đơn giản và test so sánh.

**Đọc sai `tottime` và `cumtime`.** `cumtime` lớn chỉ có nghĩa là hàm này *hoặc thứ nó gọi* tốn thời gian; hàm `main` luôn có `cumtime` gần 100%. Tìm chỗ nóng bằng `tottime`, tìm đường dẫn tới nó bằng `cumtime`.

**Quên rằng profiler theo vết bóp méo kết quả.** Hàm nhỏ gọi nhiều lần bị phóng đại. Đối chiếu với profiler lấy mẫu khi kết quả trông lạ.

**`@cache` không giới hạn trên đầu vào không giới hạn.** Rò rỉ bộ nhớ chậm rãi, đặc biệt trên dịch vụ chạy lâu.

**Vòng lặp Python trên mảng numpy.** `for x in mang: ...` chậm hơn cả vòng lặp trên list, vì mỗi phần tử phải được "đóng hộp" thành đối tượng Python. Hoặc vector hóa hẳn, hoặc dùng list.

**Tràn số với dtype nhỏ.** Không có cảnh báo. Kiểm tra dtype của mọi mảng chứa tiền.

## Bài tập

1. Dùng `timeit` từ dòng lệnh so sánh `dict.get(k, 0)` với `k in d and d[k]` và với `try: d[k] except KeyError:` trong hai trường hợp: khóa thường có và khóa thường không có. Kết luận nào thay đổi theo trường hợp?

2. Chạy `python -m profiling.tracing -s cumtime` trên `_perf_muc_tieu_tachyon.py`. Giải thích vì sao `bao_cao_cham` có `cumtime` gần bằng tổng thời gian nhưng `tottime` chỉ hơn một nửa.

3. Chạy Tachyon với `--flamegraph -o bao_cao.html` trên cùng file và mở trong trình duyệt. Tìm "tháp" của `_strptime`. Sau đó sửa `bao_cao_cham` thành `bao_cao_nhanh` và chạy lại: tháp nào biến mất?

4. Dùng `tracemalloc` đo bộ nhớ của 1 triệu chuỗi mã giao dịch `"GD0000001"`... trong list, rồi so với cùng dữ liệu lưu dưới dạng mảng numpy `int64` (chỉ lưu phần số). Tiết kiệm bao nhiêu lần?

5. Viết hàm vector hóa tìm 5 cửa hàng có doanh thu tháng 9 cao nhất từ ba mảng `CH`, `NGAY`, `TIEN` của `perf_numpy_vector_hoa.py`, không dùng vòng lặp Python. Gợi ý: `np.bincount` rồi `np.argsort`.

6. **Thử thách.** Viết lại hàm `sang_cot` sao cho không còn vòng lặp Python trên từng dòng: ghép mọi dòng thành một khối văn bản và dùng `np.loadtxt` (hoặc `np.genfromtxt`) với `delimiter=","` và `usecols`, xử lý cột mã sản phẩm bằng cách tách phần số. Chống trùng bằng `np.unique(..., return_index=True)`. Đo lại bằng Tachyon: phần nào giờ là chỗ nóng? Thêm trường hợp vào `test_perf_bao_cao.py` để chứng minh kết quả không đổi.

Gợi ý lời giải: (1) Thường thấy: khi khóa hầu như luôn có, `try` nhanh nhất; khi thường không có, ngoại lệ đắt và `get` thắng. (2) `tottime` không tính `tim_san_pham` và `strptime`; phần còn lại là `in` trên list. (4) Cỡ vài lần: mỗi chuỗi ngắn tốn khoảng 50 byte cộng con trỏ, so với 8 byte. (5) `tong = np.bincount(CH, weights=TIEN); np.argsort(tong)[::-1][:5]`. (6) Khóa là `np.unique` trên mã giao dịch dạng số, rồi lọc các cột bằng chỉ số trả về.

## Tóm tắt

- Quy trình: đặt mục tiêu, đo, profile, sửa đúng chỗ nóng, đo lại và chạy test, đạt mục tiêu thì dừng.
- `timeit`: lặp nhiều lần, lấy min. Trả lời "A hay B nhanh hơn" cho đoạn code nhỏ.
- `profiling.tracing` (tức `cProfile`, PEP 799 ở Python 3.15) đếm chính xác số lần gọi và thời gian theo hàm, dựa trên `sys.monitoring`, có overhead theo từng lời gọi. Đọc bằng `pstats`: `tottime` tìm chỗ nóng, `cumtime` tìm đường dẫn.
- `profiling.sampling` "Tachyon" (từ Python 3.15) lấy mẫu stack từ bên ngoài tiến trình, chi phí thấp, thấy được từng dòng, gắn được vào tiến trình đang chạy.
- `tracemalloc` đo bộ nhớ theo dòng code. Dict tốn nhất; class thường nhờ thuộc tính inline rẻ hơn dict; `__slots__` rẻ hơn nữa; numpy không có đối tượng cho từng phần tử.
- Đổi độ phức tạp (list → set, vòng lặp tìm → dict) thắng mọi vi tối ưu. `functools.cache` cho hàm thuần có ít đầu vào.
- numpy vector hóa trả chi phí tính động một lần cho cả mảng; coi chừng dtype tràn số và phần phân tích chuỗi vẫn là Python.
- Cython, mypyc, PyO3 + Rust là bước cuối, chỉ khi profiler chỉ ra một chỗ nóng nhỏ mà Python thuần và numpy không giải quyết được.

Báo cáo 40 phút giờ chạy trong vài giây. Chị Hà không hỏi "sao chậm thế" nữa. Câu hỏi tiếp theo của chị, ở Phần 4, là: "làm sao để chi nhánh nhập dữ liệu hai lần mà không bị cộng hai lần?"
