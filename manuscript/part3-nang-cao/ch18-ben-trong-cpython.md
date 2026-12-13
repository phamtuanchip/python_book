---
chapter: 18
title: "Bên trong CPython"
part: 3
code: code/chapter-18
---

# Chương 18. Bên trong CPython

## Mục tiêu

Mười bảy chương trước, chúng ta viết Python và tin rằng "Python chạy nó". Chương này mở nắp máy. Không phải để bạn viết C, mà để mỗi khi đứng trước một đoạn code chậm hay một con số bộ nhớ khó hiểu, bạn biết đặt câu hỏi đúng chỗ. Đọc xong chương, bạn sẽ:

- đi được con đường từ file `.py` tới **bytecode**, đọc được output của `dis`;
- hiểu **code object** (bản dịch tĩnh của một hàm) và **frame** (một lần chạy của hàm đó);
- hiểu cách CPython quản lý bộ nhớ: **đếm tham chiếu**, đối tượng bất tử, **bộ thu gom chu trình** theo thế hệ, bộ cấp phát **pymalloc**;
- biết vì sao `257 is 257` có khi đúng có khi sai, và `sys.getsizeof` nói gì (và không nói gì);
- thấy tận mắt **interpreter chuyên biệt hóa** (PEP 659) thay opcode theo kiểu dữ liệu, bằng `dis(adaptive=True)`;
- biết JIT copy-and-patch (PEP 744) và interpreter tail-calling là gì, có trên máy bạn hay không.

Mọi điều trong chương là **chi tiết cài đặt của CPython 3.15**, không phải đặc tả ngôn ngữ. PyPy, GraalPy làm khác. Bản CPython sau có thể khác. Chúng ta sẽ luôn đo trên chính phiên bản đang chạy thay vì ghi cứng con số.

## Câu chuyện: bốn mươi phút

Giữa tháng 10, chị Hà đặt cốc cà phê xuống bàn Lan.

— Báo cáo tổng hợp mùa tựu trường chạy bốn mươi phút. Bên Hoa Mai họp lúc chín giờ, mà tám giờ năm mươi mới có số. Em xem được không?

Lan mở code. Không có gì "sai": đọc 2,4 triệu dòng, kiểm tra từng dòng bằng các descriptor vừa viết ở Chương 17, cộng dồn theo cửa hàng, theo mặt hàng. Cô thử thêm vài chỗ "tối ưu" đọc được trên mạng: gán `len` vào biến cục bộ, đổi `+=` thành `sum()`. Có chỗ nhanh hơn một chút, có chỗ chậm đi. Cô không biết vì sao.

Anh Quân kéo ghế lại.

— Em đang đoán. Trước khi đo bằng profiler, việc của Chương 21, anh muốn em hiểu máy đang chạy cái gì. Python không chạy file `.py` của em. Nó chạy một thứ khác.

Anh viết lên bảng trắng: `tong += tien`.

— Dòng này là mấy lệnh máy?

— Một ạ?

— Với C, có thể là một. Với CPython, là ba lệnh bytecode, mỗi lệnh là vài chục tới vài trăm lệnh máy, cộng một lần tăng và một lần giảm bộ đếm tham chiếu, cộng kiểm tra kiểu. Nhân với 2,4 triệu dòng, nhân với số trường. Đó là chỗ bốn mươi phút của em đi về. Ta xem tận mắt nhé.

## Kiến thức

### 1. Từ mã nguồn tới bytecode

Khi bạn chạy `python tong_doanh_thu.py`, CPython làm bốn bước:

```text
mã nguồn (.py)
   │  tokenizer: chuỗi ký tự -> token (NAME, OP, NUMBER...)
   ▼
   │  parser (PEG, PEP 617): token -> cây cú pháp trừu tượng (AST, module ast)
   ▼
   │  compiler: AST -> bảng ký hiệu -> code object (bytecode + hằng + tên)
   ▼
   │  interpreter (ceval): chạy bytecode trên một "máy ngăn xếp"
   ▼
kết quả
```

Với module được import, code object được ghi ra `__pycache__/<ten>.cpython-315.pyc` để lần sau bỏ qua ba bước đầu (phần `cpython-315` chính là `sys.implementation.cache_tag`). File chạy trực tiếp như `python x.py` thì không được cache.

**Bytecode** là chuỗi lệnh cho một máy ảo kiểu **stack machine**: lệnh đẩy giá trị lên một ngăn xếp giá trị, lệnh khác lấy giá trị xuống để tính rồi đẩy kết quả lên. Module `dis` (disassembler) dịch bytecode ra dạng người đọc được:

{{py:chapter-18/cpython_dis_tong_doanh_thu}}

{{out:chapter-18/cpython_dis_tong_doanh_thu}}

Đọc output theo cột: số dòng mã nguồn, nhãn nhảy (`L1`, `L2`...), tên lệnh, tham số, và phần giải nghĩa trong ngoặc. Dòng 12 (`tong += tien`) đúng là ba lệnh, như anh Quân nói: `LOAD_FAST_BORROW_LOAD_FAST_BORROW` đẩy `tong` và `tien` lên ngăn xếp (hai lệnh nạp được trình biên dịch gộp làm một, gọi là *superinstruction*), `BINARY_OP 13 (+=)` lấy hai giá trị xuống và đẩy tổng lên, `STORE_FAST` cất về biến `tong`.

Vài chi tiết đáng chú ý của 3.15:

- `LOAD_FAST_BORROW` (từ Python 3.14) nạp biến cục bộ mà **không tăng bộ đếm tham chiếu**, khi trình biên dịch chứng minh được biến sống lâu hơn giá trị trên ngăn xếp. Mỗi lần tăng/giảm refcount tránh được là một lần ghi bộ nhớ đỡ phải làm.
- `LOAD_SMALL_INT 0` đẩy số nguyên nhỏ mà không cần tra bảng hằng `co_consts`.
- `NOT_TAKEN` là lệnh đánh dấu cho công cụ đo nhánh (module `sys.monitoring`, PEP 669); interpreter gần như không tốn gì cho nó.
- `co_code` dài 68 byte cho 21 lệnh: mỗi lệnh 2 byte (opcode + tham số), cộng các ô **inline cache** nằm ngay sau một số lệnh. Ô cache là chỗ interpreter chuyên biệt hóa ghi nhớ thông tin (mục 7).

Biến cục bộ được đánh số (`STORE_FAST 2` là "ô số 2", tức `tong` trong `co_varnames`), nên đọc biến cục bộ là truy cập mảng theo chỉ số. Biến toàn cục và built-in thì dùng `LOAD_GLOBAL` theo **tên**, tức tra dict. Đó là nguồn gốc của mẹo cũ "gán `len` vào biến cục bộ cho nhanh". Như mục 7 sẽ cho thấy, từ Python 3.11 mẹo này đáng giá ít hơn nhiều.

### 2. Code object và frame

**Code object** là kết quả biên dịch, bất biến, dùng chung: mọi lần gọi `tong_doanh_thu` dùng cùng một `__code__`. Nó chứa bytecode, bảng hằng `co_consts`, tên biến `co_varnames`, độ sâu ngăn xếp tối đa `co_stacksize`, bảng số dòng, bảng ngoại lệ. Hàm (`function`) chỉ là code object cộng thêm môi trường: `__globals__`, giá trị mặc định, closure.

**Frame** là **một lần chạy** của code object: giữ giá trị các biến cục bộ, ngăn xếp giá trị, vị trí lệnh đang chạy, và con trỏ tới frame của hàm gọi nó. Traceback mà bạn đọc ở Chương 10 chính là chuỗi frame này, in từ ngoài vào trong.

{{py:chapter-18/cpython_frame_ngan_xep}}

{{out:chapter-18/cpython_frame_ngan_xep}}

Đi theo `f_back`, chúng ta thấy đúng chuỗi lời gọi `<module>` → `chay_bao_cao` → `nhap_file` → `doc_dong`, kèm biến cục bộ của từng tầng. Từ Python 3.11, CPython không còn tạo đối tượng frame Python cho mỗi lời gọi: nó dùng một cấu trúc C gọn (`_PyInterpreterFrame`) cấp phát trên một vùng nhớ liền kề kiểu ngăn xếp, và chỉ "vật chất hóa" thành đối tượng `frame` khi có ai hỏi tới (như `sys._getframe()`, traceback, debugger). Theo What's New của Python 3.11, thay đổi "frame rẻ và lười" này đóng góp khoảng 3–7% tốc độ trên pyperformance ([nguồn](https://docs.python.org/3/whatsnew/3.11.html)). Cũng từ 3.11, gọi hàm Python từ Python không còn đệ quy trong C stack (inline call), giúp thêm 1–3%.

Hai dòng cuối là một bài học bộ nhớ: frame của `tao_frame` đã chạy xong nhưng vì còn biến `fr` trỏ tới, nó giữ luôn list 1.000 phần tử. Giữ traceback hay frame lâu (ví dụ cất exception vào một list để "báo cáo sau") là cách rò rỉ bộ nhớ kinh điển. `f_locals` từ Python 3.13 (PEP 667) trả về `FrameLocalsProxy`, một view sống vào biến cục bộ thay vì bản chụp dict như trước.

### 3. Đếm tham chiếu

Mỗi đối tượng CPython bắt đầu bằng một header chứa **bộ đếm tham chiếu** (`ob_refcnt`) và con trỏ tới kiểu (`ob_type`). Mỗi khi một tên, một ô của list, một thuộc tính trỏ tới đối tượng, bộ đếm tăng; khi tham chiếu biến mất, bộ đếm giảm. **Về 0 là giải phóng ngay lập tức**, gọi `__del__` nếu có, trả bộ nhớ cho bộ cấp phát. Đây là lý do file mở bằng `open()` trong CPython thường được đóng ngay khi biến ra khỏi phạm vi, và cũng là lý do bạn vẫn nên dùng `with` (Chương 16): các bản Python khác như PyPy không đếm tham chiếu.

{{py:chapter-18/cpython_dem_tham_chieu_gc}}

{{out:chapter-18/cpython_dem_tham_chieu_gc}}

Ví dụ chỉ in **chênh lệch** refcount, vì con số tuyệt đối của `sys.getrefcount` có thêm 1 cho chính tham số truyền vào hàm, và có thể khác giữa các phiên bản nhỏ khi trình biên dịch tối ưu khác đi (chẳng hạn `LOAD_FAST_BORROW` bớt đi những tham chiếu tạm). Thêm một tên và hai ô trong list làm refcount tăng đúng 3; `del` trả về như cũ.

Dòng thứ ba nói về **đối tượng bất tử** (immortal objects, từ Python 3.12, PEP 683). `None`, `True`, `False`, số nguyên nhỏ, nhiều chuỗi trong lõi interpreter có refcount được đặt ở một giá trị đặc biệt rất lớn và **không bao giờ thay đổi**: tạo thêm 1.000 tham chiếu tới `None` không làm số đó nhúc nhích. Lợi ích có hai: không phải ghi bộ nhớ mỗi lần dùng `None` (tốt cho cache CPU và cho tiến trình con `fork` chia sẻ trang nhớ), và là nền móng cho free-threading (Chương 19), nơi tăng/giảm refcount từ nhiều thread phải tốn phép toán nguyên tử. `sys._is_immortal()` (có từ Python 3.14) cho phép kiểm tra trực tiếp; tên có dấu gạch dưới nghĩa là API chi tiết cài đặt.

### 4. Bộ thu gom chu trình (gc)

Đếm tham chiếu có một điểm mù: **chu trình**. Trong ví dụ, `p.ke = q` và `q.ke = p`. Sau `del p, q`, không còn ai từ bên ngoài trỏ tới chúng, nhưng mỗi đối tượng vẫn có refcount 1 (từ đối tượng kia). Chúng sẽ sống mãi nếu chỉ có đếm tham chiếu. Weakref `wp()` vẫn trả về đối tượng xác nhận điều đó.

Module `gc` giải quyết điểm mù này. Nó chỉ theo dõi các đối tượng **có thể** chứa tham chiếu tới đối tượng khác (list, dict, instance của lớp người dùng...); `int`, `str`, `float` không bao giờ tạo chu trình nên không được theo dõi (`gc.is_tracked(12345)` là `False`). Thuật toán, rút gọn: với tập đối tượng đang xét, copy refcount ra một trường tạm; với mỗi đối tượng, duyệt các tham chiếu nó giữ (`tp_traverse`) và trừ 1 vào bản copy của đối tượng được trỏ tới. Đối tượng nào còn số dương nghĩa là có tham chiếu từ **bên ngoài** tập, nó sống, và mọi thứ nó trỏ tới cũng sống. Phần còn lại là rác chu trình, bị dọn.

Để không phải quét toàn bộ heap mỗi lần, gc chia đối tượng theo **thế hệ**, dựa trên quan sát "đa số đối tượng chết trẻ". Đối tượng mới vào thế hệ 0; sống sót qua một lần quét thì lên thế hệ 1, rồi thế hệ 2. Thế hệ 0 được quét khi số lần cấp phát trừ giải phóng vượt `threshold0` (2000 trên 3.15.2, như output in ra; Python 3.11 trên máy tác giả là 700); thế hệ trẻ được quét thường xuyên, thế hệ già hiếm hơn.

> **Mới trong Python 3.14, rồi rút lại:** Python 3.14.0–3.14.4 phát hành với gc **incremental** (chỉ hai thế hệ, quét già từng phần để giảm thời gian dừng). Do nhiều báo cáo về áp lực bộ nhớ trong production, từ 3.14.5 và trong 3.15, CPython quay về gc theo thế hệ của 3.13 ([What's New 3.15, mục gc](https://docs.python.org/3.15/whatsnew/3.15.html)). Đây là ví dụ tốt về việc "chi tiết cài đặt" thay đổi cả giữa các bản vá — lý do ví dụ của chúng ta in `gc.get_threshold()` thay vì ghi cứng.

Hai công cụ thực tế: `gc.freeze()` chuyển mọi đối tượng hiện có vào một thế hệ "vĩnh viễn" mà gc bỏ qua, hữu ích trước khi `fork` các worker để tránh gc chạm vào (và làm bẩn) các trang nhớ chia sẻ. `gc.disable()` tạm tắt gc trong một đoạn tạo hàng triệu đối tượng không có chu trình (như đọc 2,4 triệu dòng thành tuple), để gc không bị kích hoạt hàng nghìn lần vô ích — nhớ bật lại bằng `try/finally`. Đếm tham chiếu thì không tắt được và vẫn chạy bình thường.

### 5. pymalloc: bộ cấp phát cho đối tượng nhỏ

Python tạo và hủy đối tượng nhỏ với tần suất khủng khiếp: mỗi `int` trung gian, mỗi tuple `(ma, tien)`. Gọi `malloc`/`free` của hệ điều hành cho từng cái là quá chậm. CPython dùng **pymalloc** cho yêu cầu **từ 512 byte trở xuống**, chia thành 32 cỡ (size class) bội số của 16 byte. Bộ nhớ được xin từ hệ điều hành theo **arena** 1 MiB, mỗi arena chia thành **pool** 16 KiB, mỗi pool chỉ chứa block của một cỡ. Cấp phát là lấy block đầu danh sách trống của pool đúng cỡ, vài lệnh máy. Yêu cầu lớn hơn 512 byte đi thẳng tới bộ cấp phát hệ thống.

Bạn có thể xem trạng thái pymalloc bằng `sys._debugmallocstats()` (in ra stderr). Trên máy tác giả, dòng đầu là `Small block threshold = 512, in 32 size classes.`, và phần tổng kết ghi `arenas * 1048576 bytes/arena` và `unused pools * 16384 bytes`, khớp với mô tả ở trên. Hệ quả thực tế: arena chỉ được trả về hệ điều hành khi **toàn bộ** pool trong nó trống. Một chương trình tạo hàng triệu đối tượng nhỏ rồi xóa đi có thể vẫn giữ RSS cao vì vài đối tượng sống sót nằm rải rác ở nhiều arena — "Python không trả bộ nhớ" mà anh Bảo hay than phiền là vì vậy.

Bản free-threaded (Chương 19) không dùng pymalloc mà dùng **mimalloc**, bộ cấp phát an toàn với thread do Microsoft phát triển.

### 6. Số nguyên nhỏ, interning, và kích thước đối tượng

Vì `int` là bất biến, CPython tạo sẵn một dãy số nhỏ lúc khởi động và luôn trả về cùng đối tượng. Phạm vi này là chi tiết cài đặt, nên ví dụ dò nó lúc chạy:

{{py:chapter-18/cpython_so_nho_interning}}

{{out:chapter-18/cpython_so_nho_interning}}

Trên 3.15.2, cache trải từ -5 tới 1024; chạy cùng đoạn dò trên Python 3.11 ở máy tác giả cho -5 tới 256, phạm vi mà rất nhiều tài liệu cũ vẫn ghi. Bài học không phải là thuộc con số, mà là: **không bao giờ dùng `is` để so sánh số hay chuỗi**. `is` so sánh danh tính đối tượng; kết quả phụ thuộc cache, phụ thuộc trình biên dịch có gộp hằng hay không, phụ thuộc phiên bản. Dùng `==`. Từ Python 3.8, trình biên dịch còn cảnh báo `SyntaxWarning` khi bạn viết `x is 1000`.

**Interning** là cơ chế tương tự cho chuỗi: CPython tự intern các chuỗi giống định danh xuất hiện trong mã nguồn (tên biến, tên thuộc tính, khóa dict viết trực tiếp), để so sánh tên khi tra dict thuộc tính chỉ cần so con trỏ. Chuỗi ghép lúc chạy thì không; `sys.intern()` intern thủ công. Một ứng dụng thực tế: 2,4 triệu dòng giao dịch có cột tên cửa hàng chỉ gồm 38 giá trị khác nhau; intern chuỗi lúc đọc giúp 2,4 triệu ô cùng trỏ tới 38 đối tượng thay vì 2,4 triệu bản copy.

**`sys.getsizeof`** trả về kích thước **của chính đối tượng**, không tính các đối tượng nó trỏ tới. List rỗng 56 byte nhưng list chứa một triệu chuỗi thì `getsizeof` chỉ tính mảng con trỏ (8 byte mỗi phần tử), không tính một triệu chuỗi. Vài điều output cho thấy:

- `int 0` chiếm 28 byte trên máy 64 bit: header (refcount + kiểu = 16 byte), độ dài, và một "chữ số" 30 bit. `2**100` cần bốn chữ số 30 bit nên 40 byte. `int` của Python là số nguyên độ dài tùy ý, không có tràn số, và trả giá bằng bộ nhớ.
- `str` theo PEP 393 chọn 1, 2 hoặc 4 byte mỗi ký tự theo ký tự "rộng nhất" trong chuỗi. `'Hoa Mai'` toàn ASCII: 1 byte/ký tự. `'Hoà Mai'` có `à` (U+00E0) vẫn nằm trong Latin-1 nhưng không phải ASCII, nên CPython dùng bố cục khác với header lớn hơn. Một chữ như `ệ` (U+1EC7) vượt Latin-1 sẽ buộc **cả chuỗi** dùng 2 byte/ký tự. Tiếng Việt có dấu tốn bộ nhớ hơn tiếng Anh, theo đúng nghĩa đen.
- List cấp phát lại khi độ dài đạt 1, 5, 9, 17, 25, 33: CPython cấp dư (over-allocate) theo cấp số để `append` có chi phí trung bình O(1) (xem bảng độ phức tạp ở Chương 6).

### 7. Interpreter chuyên biệt hóa (PEP 659)

Đây là trái tim của chương trình "Faster CPython" bắt đầu từ Python 3.11. Ý tưởng: bytecode `BINARY_OP (+)` phải xử lý mọi kiểu — int, float, str, list, `Decimal`, lớp của bạn với `__add__`. Mỗi lần chạy, nó phải hỏi "a là kiểu gì, b là kiểu gì, gọi hàm nào". Nhưng trong thực tế, một dòng code cụ thể gần như luôn gặp cùng một kiểu. PEP 659 mô tả một interpreter "chuyên biệt hóa mạnh tay, nhưng trên vùng rất nhỏ" ([PEP 659](https://peps.python.org/pep-0659/)): sau một số lần chạy (lệnh được "làm nóng"), interpreter ghi đè chính lệnh bytecode đó bằng một phiên bản chuyên biệt cho kiểu đã gặp, kèm một **guard** kiểm tra giả định. Guard sai thì lệnh "trượt" (deoptimize) về đường chung, và sau một thời gian chờ sẽ thử chuyên biệt lại.

`dis.dis(..., adaptive=True)` cho thấy bytecode **sau khi** chuyên biệt hóa:

{{py:chapter-18/cpython_chuyen_biet_hoa_jit}}

{{out:chapter-18/cpython_chuyen_biet_hoa_jit}}

Cùng một mã nguồn `return a + b`, ba hàm chạy với ba kiểu dữ liệu cho ra ba lệnh khác nhau: `BINARY_OP_ADD_INT`, `BINARY_OP_ADD_UNICODE`, `BINARY_OP_ADD_FLOAT`. Và khi `cong()` vốn đã nóng với int bị gọi 1.000 lần với chuỗi, lệnh của nó trượt rồi chuyên biệt lại thành `BINARY_OP_ADD_UNICODE`. Trên 3.15.2 có 91 lệnh chuyên biệt như vậy (đếm bằng `len(dis._specialized_opmap)`), phủ các thao tác nóng nhất: đọc thuộc tính (`LOAD_ATTR_INSTANCE_VALUE`, `LOAD_ATTR_SLOT` mà Chương 17 đã gặp), biến toàn cục (`LOAD_GLOBAL_MODULE`, `LOAD_GLOBAL_BUILTIN`), lời gọi (`CALL_PY_EXACT_ARGS`, `CALL_LEN`, `CALL_LIST_APPEND`), so sánh (`COMPARE_OP_INT`, `COMPARE_OP_STR`), vòng lặp (`FOR_ITER_LIST`, `FOR_ITER_RANGE`).

`LOAD_GLOBAL_BUILTIN` giải thích vì sao mẹo "gán `len` vào biến cục bộ" giờ đáng giá ít: lệnh chuyên biệt kiểm tra version của dict globals và dict builtins (hai số nguyên), đúng thì đọc thẳng giá trị đã cache trong ô inline cache, không tra dict nào cả.

Theo What's New của Python 3.11, nhờ PEP 659 và các tối ưu đi kèm, "CPython 3.11 nhanh hơn trung bình 25% so với CPython 3.10" trên pyperformance, và tùy workload có thể từ 10% tới 60% ([nguồn](https://docs.python.org/3/whatsnew/3.11.html)).

Hệ quả cho cách viết code: **code đơn hình (monomorphic) nhanh hơn code đa hình**. Một hàm lúc nhận `int`, lúc nhận `Decimal`, lúc nhận `str` sẽ liên tục trượt khỏi lệnh chuyên biệt. Với báo cáo của Lan, cột tiền nên được chuẩn hóa về một kiểu ngay khi đọc, thay vì để lẫn `int` và `Decimal` chảy qua vòng lặp.

### 8. JIT copy-and-patch (PEP 744) và interpreter tail-calling

Từ Python 3.13, CPython có một **trình biên dịch JIT thử nghiệm** (PEP 744). Thiết kế của nó là chuỗi ba tầng: bytecode chuyên biệt (tầng 1) → các đoạn code nóng được dịch thành chuỗi **micro-op** đơn giản hơn và tối ưu ở mức "superblock" (tầng 2) → micro-op được biến thành mã máy bằng kỹ thuật **copy-and-patch**. Ý tưởng copy-and-patch: lúc **build** CPython, LLVM biên dịch sẵn mỗi micro-op thành một khuôn mã máy (stencil) có các "lỗ" cho hằng số và địa chỉ; lúc **chạy**, JIT chỉ việc copy các khuôn nối tiếp nhau và vá các lỗ. Không cần LLVM lúc chạy, không cần bộ tối ưu nặng, thời gian biên dịch gần như bằng không. Đổi lại, chất lượng mã không bằng JIT kiểu V8 hay PyPy.

JIT chỉ có khi CPython được build với `--enable-experimental-jit`; trên bản có JIT, bật/tắt bằng biến môi trường `PYTHON_JIT=1`/`0`. Từ Python 3.14, bản cài chính thức cho Windows và macOS có hỗ trợ JIT thử nghiệm ([What's New 3.14](https://docs.python.org/3/whatsnew/3.14.html)); 3.15 ghi nhận JIT "được nâng cấp đáng kể" ([What's New 3.15](https://docs.python.org/3.15/whatsnew/3.15.html)). Bản Python mà `uv` cài trên máy tác giả **không có** JIT: ví dụ ở trên tự phát hiện qua `sys._jit.is_available()` và in `False`. Nếu bạn chạy ví dụ trên một bản có JIT, dòng đó sẽ khác — đó chính là mục đích của việc tự phát hiện thay vì ghi cứng.

**Interpreter tail-calling** (từ Python 3.14) là thay đổi ở tầng thấp hơn nữa: thay vì một hàm C khổng lồ với một câu lệnh `switch` cho mọi opcode, mỗi opcode là một hàm C nhỏ, và cuối mỗi hàm là một lời gọi đuôi (tail call) nhảy thẳng sang hàm của opcode kế tiếp. Trình biên dịch C sinh mã tốt hơn cho những hàm nhỏ (phân bổ thanh ghi, dự đoán nhánh). Theo What's New 3.14, bản này nhanh hơn 3–5% (trung bình nhân trên pyperformance) so với 3.14 build bằng Clang 19 không có nó, và ban đầu chỉ hoạt động với Clang 19 trở lên trên x86-64 và AArch64 ([nguồn](https://docs.python.org/3/whatsnew/3.14.html)). Từ 3.15, bản cài chính thức Windows 64-bit dùng interpreter tail-calling. Không có API Python công khai để hỏi interpreter đang dùng kiểu dispatch nào; với người viết Python, khác biệt duy nhất là tốc độ.

> **Lưu ý:** JIT, tail-calling, chuyên biệt hóa đều **trong suốt**: code của bạn không phải đổi gì. Nhưng chúng thưởng cho cùng một kiểu code: vòng lặp nóng, kiểu dữ liệu ổn định, hàm nhỏ. Và không cái nào biến Python thành C: vòng lặp cộng 2,4 triệu số bằng Python thuần vẫn chậm hơn hàng chục lần so với numpy (Chương 21).

## Góc chuyên sâu: một lệnh `BINARY_OP_ADD_INT` làm gì

Hãy theo một lệnh từ đầu tới cuối, để hiểu "chi phí của một dòng Python".

**Cấu trúc trong bộ nhớ.** Trong `co_code`, lệnh `BINARY_OP` chiếm 2 byte (opcode, tham số 13 cho `+=`), theo sau là các ô inline cache (mỗi ô 2 byte). Ô đầu tiên là **bộ đếm** (counter). Khi code object mới tạo, lệnh là `BINARY_OP` chung với bộ đếm khởi đầu. Mỗi lần chạy, bộ đếm giảm; khi chạm ngưỡng, interpreter gọi hàm *specializer* (`_Py_Specialize_BinaryOp` trong `Python/specialize.c`), hàm này nhìn kiểu thật của hai toán hạng trên ngăn xếp và **ghi đè byte opcode** trong `co_code` (bản trong bộ nhớ, không phải file `.pyc`) thành `BINARY_OP_ADD_INT`. Đó là lý do ví dụ của chúng ta phải chạy hàm 1.000 lần trước khi gọi `dis(adaptive=True)`.

**Thân lệnh chuyên biệt** làm, theo thứ tự: (1) guard — kiểm tra cả hai toán hạng đúng là `int` *chính xác* (không phải lớp con của `int`, không phải `bool`); sai thì nhảy sang đường deopt; (2) cộng hai số. Với số "compact" (vừa một chữ số 30 bit, đa số số tiền VND), phép cộng là cộng hai số nguyên C; (3) lấy hoặc tạo đối tượng kết quả — nếu kết quả nằm trong cache số nhỏ (-5..1024 trên 3.15.2) thì dùng đối tượng bất tử có sẵn, không cấp phát; ngược lại, cấp phát một `int` mới; (4) giảm refcount hai toán hạng — nếu toán hạng là giá trị trung gian, refcount về 0 và nó được giải phóng ngay; (5) đẩy kết quả lên ngăn xếp.

**Dòng `tong += tien`** với `tien = 45.000` và `tong` hàng triệu, vì vậy, gồm: một lệnh nạp kép không đụng refcount (`LOAD_FAST_BORROW_LOAD_FAST_BORROW`), một guard hai kiểu, một phép cộng C, **một lần cấp phát `int` mới** (vì tổng vượt 1024), một lần giải phóng `int` cũ của `tong` khi `STORE_FAST` ghi đè, cộng chi phí dispatch giữa các lệnh. Một `tong += tien` trong C là một lệnh `add`. Đây là khoảng cách mà numpy (Chương 21) xóa bỏ, bằng cách để một vòng lặp C chạy trên mảng số nguyên thô, không có header, không có refcount, không có guard mỗi phần tử.

**Quan sát chuyên biệt hóa ở quy mô lớn.** `_opcode.get_specialization_stats()` trả về thống kê chi tiết (lệnh nào chuyên biệt thành công, trượt bao nhiêu lần) nhưng chỉ khi CPython được build với `--enable-pystats`; trên bản thường nó trả về `None` (đã kiểm chứng trên 3.15.2). Với bản thường, `dis(adaptive=True)` trên các hàm nóng của bạn sau khi chạy một tập dữ liệu đại diện là cách rẻ nhất để biết: lệnh nào còn ở dạng chung (`LOAD_ATTR`, `BINARY_OP`, `CALL`) sau hàng nghìn lần chạy là dấu hiệu code đa hình hoặc dùng tính năng mà specializer không hỗ trợ (như descriptor tự viết ở Chương 17).

**Áp vào báo cáo 40 phút.** Anh Quân và Lan chạy `dis(adaptive=True)` trên hàm cộng dồn sau khi xử lý 10.000 dòng mẫu. Ba phát hiện: đọc `gd.don_gia` vẫn là `LOAD_ATTR` chung (descriptor Python, mỗi lần đọc là một lời gọi hàm và một lần kiểm tra lại dữ liệu đã kiểm tra lúc nhập); phép cộng tiền là `BINARY_OP` chung vì cột tiền lẫn `int` và `Decimal`; và `COMPARE_OP` trên ngày tháng là so sánh chuỗi `'31/08/2026'` mỗi dòng. Cả ba đều sửa được mà không cần đổi ngôn ngữ — câu chuyện đó tiếp tục ở Chương 19 và 21.

## Lỗi thường gặp

**So sánh số hoặc chuỗi bằng `is`.** `a is b` với số chỉ "tình cờ đúng" trong phạm vi cache, và phạm vi đó đã đổi giữa 3.11 và 3.15. Luôn dùng `==`. Chỉ dùng `is` với singleton: `None`, `True`/`False`, sentinel (Chương 3).

**Tin `sys.getsizeof` là "dung lượng thật".** Nó không tính đối tượng con. Để đo bộ nhớ của cả cấu trúc, dùng `tracemalloc` (Chương 21) hoặc đo trước/sau.

**Tối ưu theo mẹo cũ mà không đo.** "Gán built-in vào biến cục bộ", "tránh gọi hàm", "dùng `map` thay vòng for": nhiều mẹo đúng thời Python 2/3.6 nhưng giờ chênh lệch nhỏ hoặc ngược lại, nhờ chuyên biệt hóa và inline call. Đo trên phiên bản bạn đang chạy.

**Giữ frame hoặc traceback lâu.** Cất `sys.exc_info()` hay đối tượng exception vào một list toàn cục giữ sống toàn bộ biến cục bộ của mọi frame trong traceback, kèm chu trình exception ↔ frame mà chỉ gc mới dọn được.

**Tắt gc mà quên bật lại.** `gc.disable()` đặt trong `try/finally` hoặc context manager. Chương trình có chu trình (cây có con trỏ cha, đồ thị, closure tự tham chiếu) mà tắt gc vĩnh viễn sẽ rò rỉ bộ nhớ chậm nhưng chắc.

**Dựa vào chi tiết cài đặt trong logic.** Code đọc `sys.getrefcount` để quyết định hành vi, dựa vào `__del__` được gọi ngay, dựa vào thứ tự gc, sẽ vỡ trên PyPy, trên bản free-threaded, hoặc ở bản vá sau (như gc incremental 3.14.0–3.14.4 đã cho thấy).

## Bài tập

1. Dùng `dis` so sánh bytecode của `[x * 2 for x in ds]` và vòng `for` với `append`. Từ Python 3.12 (PEP 709), comprehension được "inline" — bạn thấy dấu hiệu nào trong bytecode? (Gợi ý: tìm `LOAD_FAST_AND_CLEAR`.)
2. Viết hàm `kich_thuoc_sau(obj)` tính tổng `sys.getsizeof` của một cấu trúc lồng nhau (list, dict, tuple, set, str, int), dùng một set `id()` đã thăm để không đếm trùng. So với `getsizeof` của list chứa 10.000 chuỗi tên cửa hàng, trước và sau khi `sys.intern`.
3. Tạo chu trình giữa hai đối tượng có `__del__` in ra thông báo. Chạy `gc.collect()`: `__del__` có được gọi không, thứ tự nào? (Từ Python 3.4, PEP 442, đối tượng có `__del__` trong chu trình được thu gom.)
4. Viết hàm `cong(a, b)`, làm nóng với `int`, sau đó gọi với `bool` (`True + True`). Dùng `dis(adaptive=True)` để xem lệnh còn là `BINARY_OP_ADD_INT` không. Giải thích bằng guard "int chính xác".
5. Đo thời gian tạo 2 triệu tuple `(ma, tien)` vào một list, khi gc bật và khi tắt bằng `gc.disable()`. In tỉ lệ làm tròn. Vì sao có chênh lệch, khi các tuple không hề tạo chu trình?
6. **Thử thách:** dùng `sys.monitoring` (PEP 669, từ Python 3.12) đăng ký sự kiện `BRANCH_LEFT`/`BRANCH_RIGHT` (hoặc `BRANCH` tùy phiên bản; tra tài liệu 3.15) để đếm số lần nhánh `if tien >= nguong` được lấy và bỏ qua trong `tong_doanh_thu`. So sánh chi phí với cách cũ `sys.settrace`.

**Gợi ý lời giải.** (1) Comprehension inline không còn `MAKE_FUNCTION` + `CALL` cho hàm ẩn danh; thay vào đó có `LOAD_FAST_AND_CLEAR`/`STORE_FAST` để lưu và khôi phục biến vòng lặp. (2) Đệ quy theo kiểu container; chuỗi intern làm số đối tượng phân biệt giảm còn 38. (3) Có, cả hai `__del__` được gọi, thứ tự không được đảm bảo. (4) Guard kiểm tra `type(x) is int`; `bool` là lớp con nên trượt; trên 3.15.2, sau 1.000 lần gọi với `bool`, lệnh nằm lại ở dạng chung `BINARY_OP` vì không có bản chuyên biệt nào cho `bool + bool`. (5) Mỗi tuple là đối tượng được gc theo dõi, nên ngưỡng `threshold0` bị vượt liên tục và gc quét thế hệ trẻ (rồi già) hàng nghìn lần mà không thu được gì. (6) `sys.monitoring.use_tool_id`, `register_callback`, `set_local_events` trên `tong_doanh_thu.__code__`; trả `sys.monitoring.DISABLE` để tắt sự kiện ở vị trí đã thấy.

## Tóm tắt

- CPython dịch mã nguồn thành **code object** chứa bytecode cho một máy ngăn xếp; `dis` đọc được bytecode. Mỗi lần gọi hàm tạo một **frame** (từ 3.11 là cấu trúc C rẻ, chỉ thành đối tượng khi cần).
- Bộ nhớ: **đếm tham chiếu** giải phóng ngay khi về 0; **đối tượng bất tử** (PEP 683) không bao giờ đổi refcount; **gc** theo thế hệ dọn chu trình (3.14.0–3.14.4 từng dùng gc incremental, 3.15 quay về theo thế hệ). **pymalloc** phục vụ đối tượng ≤ 512 byte bằng arena 1 MiB và pool 16 KiB.
- Small int cache trên 3.15.2 là -5..1024 (3.11: -5..256); không dùng `is` cho số/chuỗi. `sys.getsizeof` không tính đối tượng con; chuỗi có dấu tiếng Việt tốn nhiều byte hơn.
- **Interpreter chuyên biệt hóa** (PEP 659, từ 3.11) thay lệnh chung bằng lệnh theo kiểu thật, có guard; xem bằng `dis(adaptive=True)`. Code đơn hình được thưởng.
- **JIT copy-and-patch** (PEP 744, thử nghiệm từ 3.13) và **interpreter tail-calling** (từ 3.14) là các tầng tăng tốc trong suốt; bản trên máy tác giả không có JIT, và ví dụ tự phát hiện điều đó.
- Mọi điều trên là chi tiết cài đặt: đo trên phiên bản đang chạy, đừng ghi cứng.

Chương 19 chuyển sang câu hỏi tiếp theo của Lan: máy có 8 lõi, sao báo cáo chỉ dùng một?
