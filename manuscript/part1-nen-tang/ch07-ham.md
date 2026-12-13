---
chapter: 7
title: "Hàm: tham số, phạm vi, closure và functools"
part: 1
code: code/chapter-07
---

# Chương 7. Hàm: tham số, phạm vi, closure và functools

## Mục tiêu

Hàm là đơn vị tổ chức nhỏ nhất có tên trong một chương trình. Ở chương này, script của Lan chuyển từ một khối code dài từ trên xuống dưới thành các hàm có tên, có tham số rõ ràng, test được từng phần. Trên đường đi, chúng ta gặp cái bẫy nổi tiếng nhất của Python (giá trị mặc định khả biến) và cơ chế làm nên phần lớn sức mạnh của ngôn ngữ: hàm là đối tượng, và closure.

Đọc xong chương, bạn sẽ:

- định nghĩa hàm với đủ loại tham số: vị trí, từ khóa, mặc định, `*args`, `**kwargs`, chỉ-vị-trí (`/`), chỉ-từ-khóa (`*`); biết khi nào dùng loại nào;
- tránh bẫy giá trị mặc định khả biến, và dùng `sentinel` mới (từ Python 3.15, PEP 661) khi `None` là giá trị hợp lệ;
- nắm quy tắc phạm vi LEGB, `global`, `nonlocal`, và closure, kể cả bẫy "late binding" trong vòng lặp;
- dùng hàm như dữ liệu: `lambda`, `key=`, và các công cụ trong `functools`/`operator`: `partial`, `reduce`, `cache`, `lru_cache`, `singledispatch`, `itemgetter`;
- nhìn vào bên trong một hàm CPython: code object, `co_varnames`, `co_freevars`, cell, các lệnh `LOAD_FAST`/`LOAD_GLOBAL`/`LOAD_DEREF`, chi phí một lời gọi hàm và giới hạn đệ quy.

## Câu chuyện: copy-paste lần thứ năm

Cuối tháng 3/2026. Script của Lan đã dài gần hai trăm dòng. Chị Hà hỏi doanh thu tháng 12, Lan sao chép khối cộng tiền và sửa `"2026-12"`. Chị hỏi riêng nhóm Sách, Lan sao chép thêm lần nữa và thêm một `if`. Rồi doanh thu cửa hàng 17, rồi nhóm "Vở, bút" của cửa hàng 5. Đến lần thứ năm, Lan phát hiện một bản sao vẫn dùng `float` thay vì `Decimal`: cô đã sửa lỗi lệch một đồng ở chương 3 trong bốn bản, quên bản thứ năm.

Anh Quân nhìn cửa sổ soạn thảo, cuộn mãi không hết.

— Năm khối code giống nhau chín mươi phần trăm, khác nhau ở hai giá trị. Hai giá trị đó là tham số. Phần giống nhau là thân hàm. Em sửa lỗi ở một chỗ, cả năm báo cáo cùng đúng.

— Em có viết hàm rồi anh, — Lan nói, mở một hàm nhỏ ghi lại các dòng lỗi. — Nhưng hàm này lạ lắm. Em gọi cho cửa hàng 17 thì ra một lỗi, đúng. Gọi tiếp cho cửa hàng 5 thì nó ra *hai* lỗi, có cả lỗi của cửa hàng 17.

Anh Quân nhìn dòng `def ghi_loi(thong_bao, nhat_ky=[]):` và bật cười.

— Chúc mừng em. Mọi lập trình viên Python đều dính lỗi này đúng một lần. Để anh cho em xem cái list mặc định đó đang sống ở đâu.

## Kiến thức

### 1. Định nghĩa hàm và năm loại tham số

Câu lệnh `def` tạo một đối tượng hàm và gán nó cho một tên. Thân hàm không chạy lúc `def`; nó chạy mỗi lần hàm được gọi. Hàm trả về giá trị bằng `return`; không có `return` (hoặc `return` trống) thì trả về `None`.

Điều làm hàm Python linh hoạt là cách truyền đối số. Đây là phiên bản tách hàm của script doanh thu:

{{py:chapter-07/ham_tong_doanh_thu}}

{{out:chapter-07/ham_tong_doanh_thu}}

**Vị trí và từ khóa.** Mặc định, một tham số có thể nhận đối số theo vị trí (`f(1, 2)`) hoặc theo tên (`f(a=1, b=2)`). Gọi theo tên dễ đọc hơn và không phụ thuộc thứ tự, đặc biệt khi có nhiều tham số cùng kiểu.

**Chỉ-từ-khóa (`*`).** Mọi tham số đứng sau một dấu `*` trần trong danh sách tham số *bắt buộc* truyền theo tên. Trong `tong_doanh_thu(giao_dich, *, thang=None, nhom=None)`, gọi `tong_doanh_thu(ds, "2026-12")` là lỗi: output báo `takes 1 positional argument but 2 were given`. Đây là thiết kế có chủ đích. Một lời gọi `tong_doanh_thu(ds, "2026-12", "Sách")` buộc người đọc phải mở định nghĩa hàm ra mới biết đối số nào là tháng, đối số nào là nhóm; `tong_doanh_thu(ds, thang="2026-12", nhom="Sách")` thì tự giải thích. Quy tắc thực hành: tham số tùy chọn, đặc biệt là cờ boolean, nên là chỉ-từ-khóa.

**Chỉ-vị-trí (`/`).** Mọi tham số đứng *trước* dấu `/` chỉ nhận theo vị trí (từ Python 3.8, PEP 570). `doc_giao_dich(duong_dan=DATA)` báo lỗi `got some positional-only arguments passed as keyword arguments`. Vì sao muốn cấm điều này? Vì khi tên tham số không phải là một phần của API, bạn được tự do đổi tên sau này mà không phá code của ai. Nhiều hàm built-in viết bằng C vốn đã như vậy: `len(obj=[])` là lỗi. Ký hiệu `/` trong `help(len)` mà bạn có thể đã thấy chính là nó.

**Mặc định.** `ma_hoa: str = "utf-8"` cho tham số một giá trị mặc định. Tham số có mặc định phải đứng sau tham số không có mặc định (trừ khi đã sau `*`).

**`*args` và `**kwargs`.** `def cong_nhieu(*so_tien)` gom mọi đối số vị trí thừa vào một tuple; `def dinh_dang(so, **tuy_chon)` gom đối số từ khóa thừa vào một dict. Tên `args`/`kwargs` chỉ là quy ước; dấu `*`/`**` mới là cú pháp. Ở phía *gọi*, `*` và `**` làm điều ngược lại: `tong_doanh_thu(ds, **bo_loc)` mở gói dict `bo_loc` thành các đối số từ khóa. Kết quả 45.000 đồng là giao dịch Sách duy nhất của tháng 12.

Thứ tự đầy đủ trong một chữ ký: chỉ-vị-trí, `/`, thường, `*args` (hoặc `*` trần), chỉ-từ-khóa, `**kwargs`. Hiếm khi bạn cần cả năm cùng lúc. Lạm dụng `**kwargs` ("nhận gì cũng được") làm hàm mất khả năng tự mô tả và làm công cụ kiểm tra kiểu bất lực; dùng nó khi thật sự cần chuyển tiếp đối số cho hàm khác, như decorator ở chương 16.

> **Lưu ý:** Docstring là chuỗi đầu tiên trong thân hàm. `help(tong_doanh_thu)` và các IDE hiển thị nó. Type hint như `-> Decimal` không được kiểm tra lúc chạy; chúng là tài liệu cho người đọc và cho công cụ như mypy, sẽ học kỹ ở chương 14.

Phần test đi kèm cố định ba hành vi quan trọng, trong đó có "bộ lọc phải ghi tên":

{{code:chapter-07/test_ham_tong_doanh_thu.py}}

### 2. Bẫy giá trị mặc định khả biến

Quay lại hàm "lạ" của Lan:

{{py:chapter-07/ham_mac_dinh_bien_doi}}

{{out:chapter-07/ham_mac_dinh_bien_doi}}

Giá trị mặc định được tính *một lần*, tại thời điểm câu lệnh `def` chạy, và được lưu trong thuộc tính `__defaults__` của đối tượng hàm. Mỗi lời gọi không truyền `nhat_ky` đều nhận *cùng một* list đó. Lời gọi thứ nhất `append` vào list mặc định; lời gọi thứ hai nhận lại list đã có một phần tử. Output in `ghi_loi_sai.__defaults__` cho thấy cả hai thông báo đang nằm trong cái list sống bên trong hàm. Phần 4 của ví dụ chứng minh quy tắc theo cách khác: biểu thức mặc định `tang()` chỉ chạy một lần, dù `f()` được gọi ba lần.

Đây không phải lỗi thiết kế ngẫu nhiên. Nó là hệ quả của hai quy tắc đã học: `def` là một câu lệnh chạy lúc thực thi, và tên là nhãn trỏ tới đối tượng (chương 3). Với giá trị mặc định bất biến (`0`, `"utf-8"`, `None`, tuple, `frozendict`), chuyện dùng chung vô hại vì không ai sửa được nó.

**Cách sửa chuẩn:** dùng `None` làm mặc định, tạo đối tượng mới trong thân hàm. Phần 2 của output cho thấy mỗi cửa hàng giờ có nhật ký riêng.

**Khi `None` là giá trị hợp lệ.** Hàm `lay_ghi_chu` đọc cột ghi chú, nơi `None` nghĩa là "ô trống". Người gọi có thể muốn mặc định là `None` thật sự, nên ta cần một dấu hiệu khác để biết "không truyền gì". Trước đây người ta viết `_THIEU = object()`, nhưng `repr` của nó là một chuỗi xấu như `<object object at 0x...>` và không giữ được danh tính khi pickle. Từ Python 3.15, builtins có `sentinel` (PEP 661): `THIEU = sentinel("THIEU")` tạo một đối tượng duy nhất với `repr` là đúng tên của nó, như output cho thấy. So sánh luôn bằng `is`. Chương 3 đã giới thiệu `sentinel`; đây là chỗ dùng điển hình nhất của nó.

> **Mới trong Python 3.15:** `sentinel` là builtin (PEP 661). Code cần chạy trên phiên bản cũ hơn có thể dùng mẫu `object()` truyền thống.

### 3. Phạm vi LEGB, global, nonlocal và closure

Khi Python gặp một tên trong hàm, nó tìm theo thứ tự **LEGB**: **L**ocal (cục bộ của hàm), **E**nclosing (các hàm bao ngoài), **G**lobal (module), **B**uilt-in (`len`, `round`, `print`...).

{{py:chapter-07/ham_scope_closure}}

{{out:chapter-07/ham_scope_closure}}

**Phạm vi được quyết định lúc biên dịch.** Điểm then chốt mà phần 2 minh họa: nếu một tên được *gán* ở bất kỳ đâu trong thân hàm, nó là biến cục bộ trong *toàn bộ* hàm, kể cả những dòng đứng trước phép gán. `ty_le_vat += 0.02` vừa đọc vừa gán, nên `ty_le_vat` là cục bộ, và khi đọc nó chưa có giá trị: `UnboundLocalError`. Trình biên dịch quyết định điều này khi biên dịch hàm, không phải khi chạy dòng đó; Góc chuyên sâu sẽ cho thấy bằng chứng trong bytecode.

**`global` và `nonlocal`.** `global ten` khai báo rằng phép gán `ten` trong hàm sẽ sửa biến của module. `nonlocal ten` làm điều tương tự cho biến của hàm bao ngoài gần nhất. Dùng `global` để sửa trạng thái module là mùi code (*code smell*): hàm trở nên phụ thuộc ngầm, khó test. Ví dụ chương 5 dùng `global so_goi` chỉ để đếm cho mục đích minh họa.

**Closure.** `tao_bo_dem("cửa hàng 17")` trả về hàm con `dem_them`. Khi `tao_bo_dem` đã kết thúc, biến `dem` và `ten` của nó lẽ ra phải biến mất. Nhưng `dem_them` vẫn dùng được chúng, vì hàm con *đóng gói* (*close over*) các biến tự do của hàm cha. Mỗi lần gọi `tao_bo_dem` tạo một bộ biến riêng: bộ đếm của cửa hàng 17 lên 3, của cửa hàng 5 vẫn ở 1. Output cho thấy các biến tự do (`co_freevars`: `('dem', 'ten')`) và giá trị đang được giữ trong các *cell* (`[3, 'cửa hàng 17']`).

Closure là cơ chế đứng sau decorator (chương 16), callback, và nhiều mẫu "nhà máy hàm". Một closure với vài biến là cách nhẹ nhất để có "đối tượng có trạng thái" mà không cần viết class.

**Late binding.** Phần 4 là bẫy closure nổi tiếng thứ hai. `[lambda tien: tien * he_so for he_so in (1, 2, 3)]` tạo ba hàm, nhưng cả ba trả về 300. Closure nhớ *biến* `he_so`, không nhớ *giá trị* của nó tại lúc tạo lambda; khi các lambda được gọi, vòng lặp đã chạy xong và `he_so` là 3. Cách sửa phổ biến là biến nó thành giá trị mặc định: `lambda tien, he_so=he_so: ...`. Giá trị mặc định được tính lúc tạo hàm, đúng cái tính chất vừa gây rắc rối ở mục 2, nay lại được dùng để sửa lỗi. Cách sạch hơn là `functools.partial(mul, he_so)`.

**Hàm là đối tượng.** Phần 5: hàm có thể nằm trong dict, được truyền làm đối số (`key=` của `sorted`), được trả về từ hàm khác. `lambda` tạo hàm vô danh chỉ gồm một biểu thức; `__name__` của nó là `<lambda>`, điều làm traceback khó đọc. Quy tắc: lambda cho các hàm một dòng dùng ngay tại chỗ (`key=`); mọi thứ khác, dùng `def` có tên. Gán lambda cho một tên (`f = lambda x: ...`) bị PEP 8 khuyên tránh: đã cần tên thì dùng `def`.

### 4. functools và operator

Module `functools` gom các công cụ làm việc với hàm. Năm thứ dùng nhiều nhất:

{{py:chapter-07/ham_functools}}

{{out:chapter-07/ham_functools}}

**`partial`** cố định trước một số đối số, tạo hàm mới với chữ ký ngắn hơn. `partial(round, ndigits=-3)` cho một hàm làm tròn tới hàng nghìn; output cho thấy đối tượng partial giữ `func`, `args`, `keywords` để soi được. `partial` tốt hơn lambda tương đương vì nó không có bẫy late binding và pickle được (quan trọng khi gửi hàm sang tiến trình khác, chương 19).

**`reduce`** gộp một dãy về một giá trị bằng hàm hai đối số. Lãi kép 1% mỗi tháng sau 12 tháng là `reduce(mul, [1.01] * 12)`, gần 1,1268 lần. Guido van Rossum từng đề xuất bỏ `reduce` khỏi builtins vì vòng `for` thường dễ đọc hơn, và Python 3 đã chuyển nó vào `functools`. Với tổng, tích, max, min, dùng `sum`, `math.prod`, `max`, `min`.

**`cache` và `lru_cache`.** `@cache` (từ Python 3.9) ghi nhớ kết quả theo đối số: 5 lần gọi `phi_van_chuyen` chỉ tính thật 3 lần (3 tỉnh khác nhau), `cache_info()` báo `hits=2, misses=3`. `@lru_cache(maxsize=2)` giới hạn kích thước, loại bỏ mục ít dùng gần đây nhất (*least recently used*): chuỗi `VO, BUT, VO, THUOC, BUT` cho 1 lần trúng và 4 lần trượt vì `BUT` đã bị đẩy ra khi `THUOC` vào. Đây là cú pháp decorator `@`, chương 16 sẽ giải thích nó; tạm hiểu là "bọc hàm bên dưới bằng một lớp ghi nhớ".

Ba điều kiện để cache an toàn: hàm phải *thuần* (cùng đầu vào, cùng đầu ra, không tác dụng phụ), đối số phải hashable (dict và list làm đối số sẽ lỗi, `frozendict` thì được), và bạn chấp nhận bộ nhớ của cache. `@cache` không giới hạn kích thước: dùng nó trên một hàm nhận mã giao dịch của 2,4 triệu dòng là một vụ rò bộ nhớ có giấy phép. Một bẫy nữa: dùng `@cache` trên *phương thức* giữ tham chiếu tới `self`, khiến đối tượng không bao giờ được giải phóng.

**`itemgetter`** từ module `operator` tạo hàm lấy phần tử: `itemgetter(1, 2)` tương đương `lambda t: (t[1], t[2])`, nhưng chạy bằng C và đọc rõ hơn. Tương tự có `attrgetter` cho thuộc tính và `methodcaller`. Module `operator` cũng có mọi toán tử dưới dạng hàm (`mul`, `add`, `itemgetter`...), hợp với `reduce` và `map`.

**`singledispatch`** chọn cài đặt dựa trên kiểu của đối số đầu: một hàm `chuan_hoa_tien` chấp nhận `int` và chuỗi `"25.000 đ"`, ném lỗi rõ ràng với `float`. Kiểu được đọc từ type hint của từng cài đặt đăng ký. Đây là cách Python làm "nạp chồng hàm" (*overloading*) mà không có cú pháp riêng như Java.

## Góc chuyên sâu: bên trong một hàm CPython

"Em hỏi vì sao `ty_le_vat += 0.02` lỗi mà `print(ty_le_vat)` thì không," anh Quân nói. "Câu trả lời nằm trong code object."

{{py:chapter-07/ham_ben_trong}}

{{out:chapter-07/ham_ben_trong}}

### Hàm = code object + môi trường

Khi CPython biên dịch một module, mỗi thân hàm thành một **code object** bất biến (`types.CodeType`): bytecode, hằng số, tên biến, và siêu dữ liệu. Câu lệnh `def` lúc chạy chỉ làm việc nhẹ: tạo một **function object** gói code object đó với môi trường của nó: dict globals của module (`__globals__`), giá trị mặc định (`__defaults__`, `__kwdefaults__`), và với closure, một tuple các cell (`__closure__`). Gọi `ngoai(2)` hai lần tạo hai function object khác nhau nhưng cùng chung *một* code object.

Phần 1 của output giải phẫu hàm `trong`:

- `co_varnames = ('tien', 'tam')`: biến cục bộ, bắt đầu bằng tham số (`co_argcount = 1`).
- `co_freevars = ('he_so', 'phi')`: biến tự do, lấy từ hàm bao. Ở phía hàm bao, chính hai tên này xuất hiện trong `ngoai.__code__.co_cellvars`: hàm cha biết trước những biến nào sẽ bị con "mượn", nên cất chúng trong cell thay vì ô cục bộ thường.
- `co_names = ('round', 'VAT')`: các tên còn lại, tra ở globals rồi builtins.

Tất cả được quyết định **lúc biên dịch**. Trình biên dịch quét thân hàm, thấy tên nào bị gán thì xếp vào cục bộ, tên nào của hàm bao thì xếp vào tự do, phần còn lại là global. Chính vì thế, một phép gán ở dòng 10 làm tên đó thành cục bộ ngay cả ở dòng 1.

### Ba cách nạp một tên

Phần 2 lọc các lệnh nạp tên trong bytecode:

- `LOAD_FAST_BORROW tien` và `STORE_FAST tam`: biến cục bộ nằm trong một mảng cố định của frame, truy cập bằng chỉ số. Không có tra dict, không có băm: chỉ là `frame->localsplus[i]`. Hậu tố `_BORROW` (mới trong các bản gần đây) nghĩa là CPython mượn tham chiếu mà không tăng/giảm bộ đếm tham chiếu khi chứng minh được là an toàn, tiết kiệm thêm hai phép ghi bộ nhớ.
- `LOAD_DEREF he_so`: đọc qua cell. Thêm một bước gián tiếp: lấy cell, rồi lấy `cell_contents`.
- `LOAD_GLOBAL VAT` và `LOAD_GLOBAL round`: tra dict globals, không thấy thì tra dict builtins. Về lý thuyết là hai phép tra dict. Trên thực tế, từ Python 3.11 trình thông dịch chuyên biệt hóa (PEP 659) ghi nhớ kết quả vào một bộ đệm nội tuyến (*inline cache*) gắn với lệnh, kèm "số phiên bản" của các dict keys; chừng nào globals và builtins chưa bị thêm/xóa khóa, lần tra sau gần như rẻ như biến cục bộ. Chương 18 sẽ mổ xẻ cơ chế này.

Lời khuyên cổ điển "gán hàm global vào biến cục bộ trước vòng lặp nóng để tăng tốc" (`_round = round`) đến từ thời trước 3.11. Ngày nay lợi ích còn rất nhỏ; đừng làm code xấu đi vì nó trừ khi profiler (chương 21) chỉ ra đúng chỗ đó.

### Chi phí một lời gọi hàm

Phần 3 so sánh hai vòng lặp 10.000 bước: một vòng cộng tại chỗ `s += i`, một vòng gọi hàm `cong(s, i)` mỗi bước. Trên máy tác giả, phiên bản gọi hàm chậm hơn từ 1,5 lần trở lên (ví dụ chỉ in theo ngưỡng vì số đo dao động giữa các lần chạy). Mỗi lời gọi hàm Python phải: đánh giá đối số, cấp một frame (từ 3.11, frame của hàm Python được cấp trên một vùng stack riêng của trình thông dịch thay vì là một đối tượng heap đầy đủ, nhờ đó rẻ hơn nhiều so với 3.10), sao chép đối số vào mảng cục bộ, chạy, rồi dọn frame. Từ 3.11, lời gọi từ hàm Python sang hàm Python còn không đệ quy trên stack C (lời gọi được "nội tuyến" trong vòng lặp của trình thông dịch).

Kết luận *không* phải là "tránh hàm". Phần lớn code không nằm trong vòng lặp nóng, và một hàm có tên đáng giá hơn nhiều so với vài phần trăm tốc độ. Kết luận là: khi profiler chỉ ra một vòng lặp chạy hàng triệu lần với một hàm rất nhỏ bên trong, việc gộp thân hàm vào vòng lặp, hoặc tốt hơn, chuyển cả vòng lặp sang hàm built-in viết bằng C (`sum`, comprehension, numpy ở chương 21), là một tối ưu thật.

### Đệ quy và giới hạn độ sâu

Phần 4: `sys.getrecursionlimit()` mặc định là 1000. Đệ quy 500 tầng chạy tốt; 100.000 tầng ném `RecursionError`. Giới hạn này bảo vệ trình thông dịch khỏi tràn stack. Python không có tối ưu đệ quy đuôi (*tail call optimization*), và Guido van Rossum đã viết rõ lý do: nó xóa các frame khỏi traceback, làm gỡ lỗi khó hơn ([bài viết năm 2009](https://neopythonic.blogspot.com/2009/04/tail-recursion-elimination.html)). Vì vậy trong Python, thuật toán đệ quy sâu (duyệt cây thư mục hàng chục nghìn tầng, chẳng hạn) nên viết lại bằng vòng lặp với một list làm stack. `sys.setrecursionlimit` nâng được giới hạn, nhưng nâng quá cao có thể làm tiến trình sập thay vì ném ngoại lệ sạch sẽ.

## Lỗi thường gặp

**Giá trị mặc định khả biến.** `def f(x=[])`, `def f(d={})`, `def f(s=set())`. Dùng `None` (hoặc `sentinel`) rồi tạo mới trong thân hàm; hoặc dùng mặc định bất biến như `()`, `frozendict()`.

**Mặc định tính lúc `def`.** `def ghi(log, luc=datetime.now())` ghi cùng một thời điểm cho mọi lần gọi.

**`UnboundLocalError` khi sửa biến module.** Một phép gán bất kỳ trong hàm biến tên đó thành cục bộ. Truyền giá trị vào làm tham số và trả kết quả ra, thay vì `global`.

**Late binding trong vòng lặp.** Lambda/hàm con tạo trong vòng lặp cùng nhìn thấy giá trị cuối của biến lặp. Dùng tham số mặc định hoặc `partial`.

**Quên `return`.** Hàm tính xong mà quên `return` sẽ trả `None`; lỗi chỉ hiện ra xa hơn, kiểu `TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'`.

**Gọi hàm thay vì truyền hàm.** `sorted(ds, key=lay_tien())` gọi hàm ngay; đúng là `key=lay_tien`.

**`@cache` trên hàm không thuần hoặc đối số khổng lồ.** Kết quả cũ bị trả lại sau khi dữ liệu đã đổi; bộ nhớ phình không giới hạn.

**Lạm dụng `**kwargs`.** Gõ sai tên đối số (`thnag=`) bị nuốt im lặng thay vì báo lỗi. Khai báo tham số tường minh.

## Bài tập

1. **Chữ ký tốt.** Viết `loc_giao_dich(ds, /, *, tu_ngay=None, den_ngay=None, nhom=None)` trả về list giao dịch thỏa mọi bộ lọc đã cho. Giải thích vì sao `ds` là chỉ-vị-trí và các bộ lọc là chỉ-từ-khóa.
2. **Sửa bẫy mặc định.** Hàm `def them_mat_hang(ten, gio={})` có lỗi gì? Viết lại hai cách: với `None` và với `frozendict` (trả về `frozendict` mới mỗi lần thêm).
3. **Bộ đếm closure.** Viết `tao_bo_dem_theo_nhom()` trả về hai hàm `ghi(nhom, tien)` và `bao_cao()` dùng chung một dict trong closure. Không dùng class, không dùng `global`. In `bao_cao.__code__.co_freevars`.
4. **Late binding.** Đoạn `ham = [lambda: i for i in range(3)]` trả về gì khi gọi từng hàm? Sửa bằng ba cách: tham số mặc định, `partial`, và một hàm nhà máy.
5. **cache và đo.** Viết hàm đệ quy `so_cach_tra_tien(n, menh_gia)` đếm số cách trả n đồng bằng các mệnh giá `(1000, 2000, 5000, 10000)`. Đo thời gian với và không có `@cache` cho n = 50.000, in tỉ lệ. Rồi đổi sang phiên bản vòng lặp (quy hoạch động) để khỏi chạm giới hạn đệ quy.
6. **Thử thách: soi bytecode.** Viết một hàm có đủ biến cục bộ, biến global, biến builtin, biến của hàm bao và một biến khai báo `nonlocal`. Dùng `dis.get_instructions` đếm số lệnh mỗi loại `LOAD_*`/`STORE_*`, và giải thích vì sao biến `nonlocal` dùng `STORE_DEREF`.

Gợi ý: bài 4, cả ba hàm trả về 2. Bài 5, đệ quy với `@cache` vẫn có thể chạm giới hạn 1000 tầng nếu n lớn chia cho mệnh giá nhỏ nhất; quy hoạch động bằng một list kích thước n/1000 + 1 tránh được cả hai vấn đề.

## Tóm tắt

- `def` là câu lệnh tạo function object lúc chạy; thân hàm chạy khi gọi. Tham số có năm dạng; dùng `*` để buộc ghi tên các tùy chọn, `/` để giữ tự do đổi tên tham số.
- Giá trị mặc định tính một lần lúc `def` và sống trong `__defaults__`; đừng dùng đối tượng khả biến. `sentinel` (từ Python 3.15, PEP 661) cho trường hợp `None` là giá trị hợp lệ.
- Tên được tìm theo LEGB; phạm vi do trình biên dịch quyết định: gán ở đâu trong hàm thì tên là cục bộ trong cả hàm. `nonlocal` sửa biến hàm bao, `global` sửa biến module.
- Closure giữ biến (không phải giá trị) của hàm bao trong cell; đó là nguồn của bẫy late binding và nền móng của decorator.
- `functools`: `partial`, `reduce`, `cache`/`lru_cache`, `singledispatch`; `operator.itemgetter` cho `key=` nhanh và rõ.
- Bên dưới: code object bất biến + môi trường; `LOAD_FAST` (mảng), `LOAD_DEREF` (cell), `LOAD_GLOBAL` (dict, có inline cache từ 3.11). Lời gọi hàm có chi phí đo được; đệ quy giới hạn 1000 tầng mặc định, không có tối ưu đệ quy đuôi.

Script `tong_doanh_thu.py` của Lan giờ gồm năm hàm nhỏ, mỗi hàm có test. Phần 1 khép lại ở đây. Ở Phần 2, script đó sẽ lớn tới mức một tệp không còn đủ chỗ, và Lan phải học cách chia nó thành module và package.
