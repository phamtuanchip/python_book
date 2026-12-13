---
chapter: 11
title: "Iterator, generator và comprehension"
part: 2
code: code/chapter-11
---

# Chương 11. Iterator, generator và comprehension

## Mục tiêu

Vòng `for` là câu lệnh Python bạn viết nhiều nhất, và cũng là câu lệnh ít người hỏi "bên dưới nó làm gì". Chương này trả lời câu hỏi đó, rồi dùng câu trả lời để xử lý dữ liệu lớn hơn bộ nhớ. Đọc xong chương, bạn sẽ:

- hiểu giao thức iterator (`__iter__`, `__next__`, `StopIteration`) và phân biệt *iterable* với *iterator*;
- viết generator bằng `yield`, ghép chúng thành pipeline xử lý từng dòng một;
- dùng `yield from`, giá trị `return` của generator, `send()` và `close()`;
- dùng thành thạo `itertools` (`groupby`, `batched`, `islice`, `accumulate`, `pairwise`, `chain`) và bốn loại comprehension, kể cả cú pháp unpack mới `[*x for x in xs]` (từ Python 3.15, PEP 798);
- biết một generator thật ra là một frame bị "đông lạnh", nó tốn bao nhiêu byte, và vì sao `sum(x for x in ...)` có đỉnh bộ nhớ gần như bằng không.

## Câu chuyện: một gigabyte cho một con số

Cuối tháng 6/2026, chị Hà cần một con số cho buổi họp gia hạn hợp đồng với Hoa Mai: tổng doanh thu cả năm 2025 của nhóm hàng "Sách". Hoa Mai gửi một file CSV gộp cả năm của 38 cửa hàng, gần một triệu dòng.

Lan chạy công cụ nhập vừa viết lại ở Chương 10. Quạt laptop rú lên. Task Manager cho thấy tiến trình Python leo dần tới gần 1 GB RAM. Ba phút sau cô có con số, nhưng máy đơ tới mức Zalo không gửi nổi tin nhắn.

— Em cần bao nhiêu dòng trong bộ nhớ cùng lúc để cộng một cột? — anh Quân hỏi khi nhìn màn hình.

Lan nghĩ một lúc. — Một dòng ạ.

— Vậy mà code của em giữ cả triệu. Dòng nào đây?

Anh chỉ vào một dòng quen thuộc trong hàm đọc:

```python
rows = list(csv.DictReader(f))
```

— Cái `list(...)` này nói với Python: "đọc hết đi, cất hết vào RAM, rồi mới làm gì thì làm". Bỏ nó đi, và học cách nói với Python: "đưa tôi từng dòng một, khi nào tôi cần". Đó là iterator. Còn cách *viết* ra iterator dễ dàng thì gọi là generator.

## Kiến thức

### 1. Giao thức iterator: vòng for thật ra làm gì

Trong Python, `for x in obj:` không biết gì về list, file hay dict. Nó chỉ biết một giao thức hai bước:

1. Gọi `iter(obj)`, tức `type(obj).__iter__(obj)`, để lấy một **iterator**.
2. Gọi `next(it)`, tức `it.__next__()`, lặp đi lặp lại, cho tới khi nó ném `StopIteration`.

Một đối tượng có `__iter__` gọi là **iterable** (có thể duyệt). Một đối tượng có cả `__next__` và `__iter__` trả về chính nó gọi là **iterator** (con trỏ duyệt, nhớ vị trí). Hai khái niệm này hay bị lẫn, và sự lẫn lộn đó gây ra lỗi thật.

{{py:chapter-11/iter_giao_thuc}}

{{out:chapter-11/iter_giao_thuc}}

`ChuoiCuaHang` là iterable: mỗi lần `iter()` nó tạo một `DuyetCuaHang` mới, bắt đầu từ đầu. Vì vậy `list(hoa_mai)` lần 1 và lần 2 cho cùng kết quả. `DuyetCuaHang` là iterator: nó giữ chỉ số `_i`, và khi đã đi hết thì cạn vĩnh viễn. Output "iterator lần 2: []" là cái bẫy cần nhớ nhất của chương: **duyệt một iterator đã cạn không báo lỗi, chỉ trả về rỗng**. Nếu bạn truyền một iterator vào một hàm duyệt nó hai lần (một lần đếm, một lần cộng), lần thứ hai sẽ âm thầm thấy không có gì, và tổng doanh thu bằng 0.

Vòng `while` trong ví dụ là bản dịch chính xác của `for`: lấy iterator, gọi `next`, bắt `StopIteration` để thoát. Ở mức bytecode, CPython có lệnh riêng là `GET_ITER` và `FOR_ITER`, và chuyên biệt hóa `FOR_ITER` cho list, range, tuple, generator để không phải thật sự ném và bắt `StopIteration` mỗi lần. Nhưng ý nghĩa thì đúng như vòng `while`.

Bảng cuối cho thấy các đối tượng quen thuộc thuộc loại nào. `list` và `range` là iterable: duyệt bao nhiêu lần cũng được. `zip`, `map`, `filter`, `enumerate` và file đã mở là iterator: chỉ đi một lần. Khi gặp lỗi "lần thứ hai không thấy dữ liệu", hãy kiểm tra `iter(x) is x`.

Dòng cuối dùng dạng hai tham số ít người biết: `iter(ham, gia_tri_canh)` gọi `ham()` liên tục cho tới khi nó trả về `gia_tri_canh`. Dạng này tiện khi đọc theo khối: `iter(lambda: f.read(65536), b"")` cho các khối 64 KiB tới hết file.

### 2. Generator: iterator viết bằng một hàm

Viết iterator bằng class như trên tốn hơn chục dòng cho một việc đơn giản: nhớ vị trí và trả phần tử tiếp theo. Generator làm cùng việc đó bằng một hàm thường có từ khóa `yield`. Gọi hàm generator **không chạy thân hàm**; nó trả về một đối tượng generator. Mỗi lần `next()`, thân hàm chạy tiếp tới `yield` kế tiếp, trả giá trị ra, rồi *tạm dừng* với mọi biến cục bộ còn nguyên.

Đây là pipeline mà Lan viết lại, chạy trên file mẫu `code/data/sales.csv` của sách (3 giao dịch), có in vết từng bước:

{{py:chapter-11/gen_pipeline_doanh_thu}}

{{out:chapter-11/gen_pipeline_doanh_thu}}

Hãy đọc output thật chậm, vì nó là toàn bộ ý tưởng của chương.

Dòng đầu: sau khi "dựng" pipeline bằng ba lời gọi lồng nhau, *chưa có dòng nào được đọc*. `pipeline` chỉ là một đối tượng `generator`. Mọi việc bắt đầu khi `sum()` gọi `next()` lần đầu. Lời gọi đó kéo `loc_thang`, `loc_thang` kéo `phan_tich`, `phan_tich` kéo `doc_dong`, và `doc_dong` đọc đúng *một* dòng. Dòng A001 đi hết pipeline ("đọc, tách, giữ") trước khi A002 được đọc. A003 được đọc và tách, nhưng không được "giữ" vì thuộc tháng 1/2027. Tổng là 70.000 đồng, khớp với con số cố định của sách.

Đây là luồng **kéo** (*pull*): người tiêu thụ ở cuối quyết định nhịp độ. Tại mọi thời điểm, cả pipeline chỉ giữ một dòng trong bộ nhớ, dù file có ba dòng hay ba triệu dòng. Dòng "(đã đóng file)" xuất hiện khi `doc_dong` chạy hết vòng `for` và ra khỏi khối `with`. Generator giữ file mở *suốt thời gian* nó còn được duyệt, và đóng đúng lúc.

**Generator expression** là phiên bản một dòng: `(biểu_thức for x in nguồn if điều_kiện)`, ngoặc tròn thay cho ngoặc vuông của list comprehension. Khi là tham số duy nhất của một hàm, có thể bỏ ngoặc tròn thừa: `sum(int(r[...]) for r in ...)`. Đó là cách viết Lan dùng trong buổi chiều hôm đó, và quạt laptop im bặt.

Phần cuối ví dụ là bẫy đối xứng với điều trên: `doc_sai` *return* một generator expression từ bên trong khối `with`. Khi hàm trả về, khối `with` kết thúc và file đóng. Generator được tạo ra nhưng chưa đọc gì; tới lúc `next()` thì file đã đóng, và Python ném `ValueError: I/O operation on closed file.` Quy tắc: tài nguyên phải được mở *bên trong* generator (dùng `yield`, như `doc_dong`), không phải bên ngoài nó.

**Khi nào không nên dùng generator.** Khi dữ liệu nhỏ và cần duyệt nhiều lần, cần truy cập ngẫu nhiên (`x[i]`), cần `len()`, hoặc cần sắp xếp: hãy dùng list. Sắp xếp *bắt buộc* phải nhìn thấy mọi phần tử, nên `sorted(generator)` vẫn tạo list bên trong. Generator cũng không nhanh hơn list về CPU; thường còn chậm hơn một chút vì mỗi phần tử phải đi qua một lần tạm dừng và tiếp tục frame. Lợi thế của nó là bộ nhớ và khả năng bắt đầu xử lý trước khi đọc xong.

### 3. `yield from`, `return`, `send()` và `close()`

Generator có nhiều hơn `yield`. Ví dụ sau dùng ba tính năng ít gặp nhưng rất hữu ích:

{{py:chapter-11/gen_yield_from_send}}

{{out:chapter-11/gen_yield_from_send}}

**`yield from`** (từ Python 3.3, PEP 380) ủy quyền cho một generator con: mọi giá trị con phát ra được chuyển thẳng ra ngoài, và khi con kết thúc, *giá trị `return` của con* trở thành giá trị của biểu thức `yield from`. `doc_ca_chuoi` dùng điều này để vừa phát từng số tiền, vừa đếm số dòng của mỗi cửa hàng. Bản thân `doc_ca_chuoi` cũng `return` một dict; người gọi nhận được nó qua `StopIteration.value`. Output: tổng 100.000, cửa hàng 3 có 2 dòng, cửa hàng 17 có 1 dòng. Nếu chỉ cần nối các nguồn mà không cần giá trị trả về, `itertools.chain` gọn hơn.

**`send(x)`** đẩy một giá trị *vào* generator: biểu thức `yield` đang tạm dừng sẽ nhận giá trị đó. `trung_binh_chay` là một generator hai chiều: nhận số tiền qua `send`, trả lại trung bình hiện tại. Trước lần `send` đầu tiên, generator phải được "mồi" bằng `next()` để chạy tới `yield` đầu tiên; quên mồi thì Python báo `TypeError: can't send non-None value to a just-started generator` như output cuối. Đây là tổ tiên của coroutine trong asyncio: trước Python 3.5, `async`/`await` chưa tồn tại và asyncio được xây trên `yield from`. Chương 20 sẽ cho thấy cùng cơ chế tạm dừng frame đó vẫn là nền móng của coroutine hiện đại.

**`close()`** ném `GeneratorExit` vào điểm `yield` đang tạm dừng. Khối `finally` chạy, in "dọn dẹp: đã nhận 3 giá trị". Generator bị thu hồi bộ nhớ khi còn đang dở dang cũng được `close()` tự động, nên `doc_dong` ở mục 2 vẫn đóng file nếu người tiêu thụ dừng sớm (ví dụ chỉ lấy 10 dòng đầu bằng `islice`). Nhưng "tự động" ở đây phụ thuộc vào thời điểm đối tượng bị thu hồi: tức thì nhờ đếm tham chiếu trong CPython, nhưng có thể muộn trên các bản cài Python khác hoặc khi có vòng tham chiếu. Khi cần chắc chắn, gọi `close()` hoặc bọc bằng `contextlib.closing`.

### 4. itertools và comprehension

Module `itertools` là hộp đồ nghề cho iterator: mọi hàm trong đó đều lười, nhận iterable và trả về iterator, viết bằng C nên nhanh.

{{py:chapter-11/gen_itertools_comprehension}}

{{out:chapter-11/gen_itertools_comprehension}}

**`groupby`** gom các phần tử *liền nhau* có cùng khóa. Dòng đầu output là bẫy kinh điển: không sắp xếp trước thì cửa hàng 17 xuất hiện hai lần, vì hai giao dịch của nó không nằm cạnh nhau. Phải `sorted` theo cùng khóa trước. Nếu dữ liệu đã sắp sẵn (file xuất theo cửa hàng), `groupby` chỉ giữ một nhóm trong bộ nhớ tại một thời điểm, rất hợp cho file lớn. Nếu chưa sắp, một `dict` cộng dồn hoặc `collections.Counter` thường đơn giản và rẻ hơn sắp xếp.

**`batched(it, n)`** (từ Python 3.12) cắt thành các lô `n` phần tử, lô cuối có thể ngắn hơn (tham số `strict=True` từ 3.13 biến lô thiếu thành lỗi). Đây là thứ bạn cần khi ghi vào cơ sở dữ liệu theo lô 1.000 dòng ở Chương 22. **`islice`** cắt iterator như cắt list nhưng không cần đọc hết. **`accumulate`** cho tổng lũy kế. **`pairwise`** (từ Python 3.10) cho các cặp liền kề, tiện để tính chênh lệch ngày giữa hai lần bán. **`chain`** nối nhiều iterable.

**Comprehension** có bốn dạng: list `[...]`, set `{...}`, dict `{k: v ...}`, và generator `(...)`. Ba dạng đầu dựng toàn bộ kết quả ngay; dạng cuối thì lười. Dòng "dict lớn nhất" lợi dụng một chi tiết: khi cùng khóa xuất hiện nhiều lần, giá trị sau đè giá trị trước, nên sắp tăng dần theo số tiền rồi dựng dict sẽ giữ giao dịch lớn nhất của mỗi cửa hàng. Mẹo này gọn nhưng khó đọc; trong code thật, hãy viết tường minh hơn.

**Unpack trong comprehension** (từ Python 3.15, PEP 798). Trước 3.15, để làm phẳng một list các list, ta viết comprehension hai tầng `[ma for lo in lo_theo_ngay for ma in lo]`, thứ tự `for` ngược với trực giác của nhiều người. Python 3.15 cho phép dùng `*` và `**` ngay ở vị trí phần tử:

```python
[*lo for lo in lo_theo_ngay]          # làm phẳng thành list
{*lo for lo in lo_theo_ngay}          # làm phẳng thành set
{**d for d in cau_hinh}               # gộp nhiều dict, khóa sau đè khóa trước
(*lo for lo in lo_theo_ngay)          # generator, vẫn lười
```

Output xác nhận bốn dạng đều chạy trên 3.15.2 và cho kết quả giống cách viết cũ. Dạng `{**d for d in ...}` đặc biệt tiện khi gộp cấu hình nhiều tầng (mặc định → theo chuỗi → theo cửa hàng): thuế 8 bị đè thành 10, khóa `cua_hang` được thêm vào. Cú pháp này dễ đọc vì nó dùng lại đúng ý nghĩa của `*` và `**` mà bạn đã biết từ `[*a, *b]` và `{**a, **b}`. Code cần chạy trên Python cũ hơn 3.15 thì giữ cách viết hai tầng `for` hoặc `itertools.chain.from_iterable`.

Dòng cuối nhắc lại một điều đã đúng từ Python 3: biến vòng lặp của comprehension nằm trong phạm vi riêng, không rò ra ngoài. `ma` vẫn là "giữ nguyên". Tới Python 3.11, mỗi comprehension thực chất là một hàm lồng được gọi ngay; từ 3.12 (PEP 709) CPython *inline* comprehension vào hàm chứa nó để bỏ chi phí tạo hàm, nhưng vẫn giữ phạm vi riêng cho biến vòng lặp.

> **Lưu ý:** comprehension là để *xây dựng* một tập hợp. Nếu bạn chỉ cần tác dụng phụ (in, ghi file), dùng vòng `for` thường. `[print(x) for x in xs]` tạo ra một list toàn `None` vô ích và làm người đọc bối rối.

## Góc chuyên sâu: generator là một frame bị đông lạnh

Tối hôm đó Lan hỏi một câu mà anh Quân rõ ràng chờ từ lâu: "Khi generator dừng ở `yield`, các biến cục bộ của nó nằm ở đâu? Hàm thường trả về thì frame bị hủy mà."

{{py:chapter-11/gen_frame_bo_nho}}

{{out:chapter-11/gen_frame_bo_nho}}

**Generator sở hữu frame của nó.** Khi bạn gọi một hàm thường, CPython cấp một *frame* (cấu trúc C `_PyInterpreterFrame`, chứa con trỏ lệnh, biến cục bộ, ngăn xếp tính toán) trên một vùng nhớ dạng ngăn xếp của luồng, và bỏ nó đi khi hàm trả về. Với hàm generator, trình biên dịch đặt cờ `CO_GENERATOR` lên code object (output: `True`), và lệnh đầu tiên của bytecode là `RETURN_GENERATOR`. Lệnh này *sao chép frame vào bên trong một đối tượng generator mới cấp phát trên heap*, rồi trả đối tượng đó về cho người gọi ngay lập tức, không chạy dòng nào của thân hàm. Từ đó trở đi, frame sống cùng đối tượng generator, không phụ thuộc vào ngăn xếp gọi hàm.

Mỗi lần `next()`, CPython "đẩy" frame đó lên chuỗi frame đang chạy và tiếp tục từ lệnh sau `YIELD_VALUE` cuối cùng (lệnh `RESUME` đứng ngay sau mỗi `YIELD_VALUE` trong output là điểm vào lại). Gặp `yield` tiếp theo, `YIELD_VALUE` lưu con trỏ lệnh và gỡ frame ra, giữ nguyên biến cục bộ. Không có luồng, không có ngăn xếp riêng: chỉ là một frame được cất đi và lấy lại.

**Bốn trạng thái**, đọc qua `inspect.getgeneratorstate`, khớp với các dòng 1 tới 5 của output:

- `GEN_CREATED`: vừa tạo, chưa chạy. `gi_frame` đã tồn tại, và `f_lineno` đang trỏ ở dòng `def` (độ lệch 0 so với dòng đầu hàm).
- `GEN_SUSPENDED`: đang dừng ở một `yield`. `gi_suspended` là `True`, và `gi_frame.f_locals` cho thấy các biến cục bộ đang được cất: đã phát 2 giá trị, `i` đang là 1.
- `GEN_RUNNING`: đang thực thi. Chỉ quan sát được *từ bên trong* chính generator, như hàm `tu_nhin`. Gọi `next()` lên một generator đang chạy sẽ ném `ValueError: generator already executing`.
- `GEN_CLOSED`: đã chạy hết, bị `close()`, hoặc ném ngoại lệ ra ngoài. `gi_frame` thành `None`: frame đã được giải phóng, và mọi biến cục bộ (file đang mở, list lớn) được nhả theo.

Hệ quả thực tế của trạng thái `GEN_SUSPENDED`: một generator dừng giữa chừng *giữ mọi biến cục bộ của nó còn sống*, giống như traceback ở Chương 10. Một generator đọc file mà bị bỏ dở và vẫn còn được tham chiếu ở đâu đó sẽ giữ file mở. Đó là lý do nên tiêu thụ hết, hoặc `close()` chủ động.

**Chi phí bộ nhớ.** `sys.getsizeof` cho một đối tượng generator là 232 byte trên máy tác giả, *bất kể* nó sẽ phát ra 10 hay một triệu phần tử. Con số này gồm header đối tượng và frame nhúng bên trong; frame lớn hơn nếu hàm có nhiều biến cục bộ hoặc cần ngăn xếp tính toán sâu hơn. Ngược lại, một list một triệu phần tử có riêng mảng con trỏ đã là 7.812 KiB (8 byte mỗi con trỏ), chưa kể các đối tượng `int` mà chúng trỏ tới.

Phép đo `tracemalloc` cho bức tranh đầy đủ. `sum([x * 3 for x in range(N)])` phải dựng xong list trước khi `sum` bắt đầu: đỉnh khoảng 39 MiB, gồm mảng con trỏ 8 MB cộng gần một triệu đối tượng `int` (khoảng 32 byte mỗi đối tượng với giá trị cỡ này, vì chỉ các số từ -5 tới 256 được CPython dùng chung sẵn). `sum(x * 3 for x in range(N))` có đỉnh dưới 1 KiB: mỗi `int` được tạo, cộng vào tổng, rồi giải phóng ngay khi số đếm tham chiếu về 0, trước khi phần tử tiếp theo ra đời. Bộ nhớ của generator là O(1); của list là O(n).

Đây chính là lời giải cho câu chuyện đầu chương. Với file một triệu dòng, mỗi dòng là một `dict` từ `DictReader` (vài trăm byte cộng các chuỗi), giữ hết trong list dễ dàng chạm mức gần 1 GB như Lan đã thấy; đi theo luồng thì chỉ giữ một dòng.

Đọc thêm trong kho https://github.com/python/cpython: `Objects/genobject.c` (đối tượng generator, `gen_send_ex`), `Include/internal/pycore_frame.h` (`_PyInterpreterFrame`), và tài liệu `InternalDocs/frames.md`, `InternalDocs/generators.md` mô tả cách frame của generator được nhúng và chuyển trạng thái.

## Lỗi thường gặp

**Duyệt một iterator hai lần.** `dong = csv.DictReader(f); n = sum(1 for _ in dong); tong = sum(...)` cho `tong = 0`. Hoặc gộp hai phép tính vào một vòng `for`, hoặc chuyển thành list khi dữ liệu nhỏ, hoặc mở lại nguồn.

**Trả về generator từ bên trong `with`.** Như `doc_sai` ở mục 2: file đóng trước khi được đọc. Mở tài nguyên bên trong hàm generator.

**`groupby` không sắp xếp.** Nhóm bị tách vụn mà không báo lỗi. Sắp theo đúng khóa trước, hoặc dùng dict/`Counter`.

**Gọi `len()` hoặc `x[0]` trên generator.** `TypeError: object of type 'generator' has no len()`. Generator không biết trước độ dài và không truy cập ngẫu nhiên được. Nếu chỉ cần phần tử đầu: `next(gen, mặc_định)`.

**Nhầm `yield` với `return` trong hàm muốn trả một list.** Thêm một `yield` vào bất kỳ đâu trong thân hàm (kể cả trong nhánh không bao giờ chạy) biến *cả hàm* thành generator. Lời gọi sẽ trả về đối tượng generator thay vì kết quả.

**Ném `StopIteration` thủ công bên trong generator.** Từ Python 3.7 (PEP 479), `StopIteration` thoát ra từ thân generator bị đổi thành `RuntimeError`, để tránh lỗi bị nuốt âm thầm. Muốn kết thúc generator, dùng `return`.

**Lạm dụng comprehension lồng nhiều tầng.** Ba tầng `for` và hai `if` trong một comprehension là lúc nên viết vòng lặp thường, hoặc tách thành pipeline generator có tên.

## Bài tập

1. Viết class `DocTheoKhoi` là iterable (không phải iterator) đọc một file nhị phân theo khối `n` byte. Chứng minh có thể duyệt hai lần. Sau đó viết lại bằng một hàm generator và bằng `iter(callable, sentinel)`.
2. Viết pipeline generator cho `sales.csv`: đọc → bỏ dòng có `amount_vnd` không phải số → chuyển sang `(thang, nhom, tien)` → tính tổng theo `(thang, nhom)` trong một lượt duyệt duy nhất. Kiểm tra tổng tháng 12/2026 là 70.000.
3. Dùng `itertools.batched` để ghi một generator một triệu số vào `io.StringIO` theo lô 10.000 dòng. Đo đỉnh bộ nhớ bằng `tracemalloc` và so với việc `"\n".join` toàn bộ.
4. Viết lại `[ma for lo in lo_theo_ngay for ma in lo if ma.startswith("A")]` bằng cú pháp PEP 798. Lưu ý điều kiện `if` giờ lọc *lô* chứ không lọc *mã*; làm sao để vẫn lọc từng mã?
5. Viết generator `cua_so_truot(it, k)` phát ra các tuple `k` phần tử liên tiếp (bản tổng quát của `pairwise`) dùng `collections.deque(maxlen=k)`. Dùng nó tính trung bình 7 ngày của doanh thu.
6. **Thử thách.** Viết một hàm generator có 1, 10 và 50 biến cục bộ, đo `sys.getsizeof` của đối tượng generator trong từng trường hợp. Giải thích sự khác biệt dựa trên `co_nlocalsplus` và `co_stacksize` của code object. Sau đó dùng `gi_frame.f_locals` để viết một hàm "chụp trạng thái" in ra mọi biến của một generator đang dừng.

Gợi ý: (1) `__iter__` của class mở file và `yield` từng khối. (4) `[*(m for m in lo if m.startswith("A")) for lo in lo_theo_ngay]`. (6) kích thước tăng khoảng 8 byte cho mỗi ô cục bộ hoặc ô ngăn xếp; đo rồi kiểm chứng.

## Tóm tắt

- `for` gọi `iter()` một lần rồi `next()` tới khi gặp `StopIteration`. Iterable duyệt lại được; iterator chỉ đi một lần, và iterator cạn trả về rỗng mà không báo lỗi.
- Generator là iterator viết bằng `yield`; gọi hàm không chạy thân hàm. Pipeline generator xử lý từng phần tử một, bộ nhớ O(1), file đóng đúng lúc khi được mở bên trong generator.
- `yield from` ủy quyền và nhận giá trị `return` của con; `send()` đẩy giá trị vào (phải mồi trước); `close()` kích hoạt `finally`.
- `itertools`: `groupby` cần dữ liệu đã sắp, `batched` (3.12), `pairwise` (3.10), `islice`, `accumulate`, `chain`. Python 3.15 thêm unpack trong comprehension: `[*x for x in xs]`, `{**d for d in ds}` (PEP 798).
- Generator là một frame được `RETURN_GENERATOR` chuyển lên heap; trạng thái CREATED → SUSPENDED → RUNNING → CLOSED, `gi_frame` thành `None` khi đóng. Trên máy tác giả, một generator 232 byte bất kể số phần tử; `sum([...])` một triệu phần tử có đỉnh khoảng 39 MiB, `sum(...)` dưới 1 KiB.

Với pipeline generator, tiến trình nhập cả năm của Lan đứng yên ở vài chục MB và laptop không còn rú quạt. Nhưng cô vẫn mở file bằng `open` một cách hơi tùy tiện, và lần tới Hoa Mai gửi file nén từ máy Windows cũ với một encoding lạ. Chương 12 nói về tệp: đường dẫn, encoding, CSV, JSON, TOML và nén.
