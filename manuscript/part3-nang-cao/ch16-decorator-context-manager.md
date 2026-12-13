---
chapter: 16
title: "Decorator và context manager"
part: 3
code: code/chapter-16
---

# Chương 16. Decorator và context manager

## Mục tiêu

Có những việc mà gần như hàm nào cũng cần làm, nhưng không hàm nào *muốn* làm: đo thời gian chạy, ghi log, thử lại khi mạng chập chờn, kiểm quyền, mở rồi nhớ đóng file, bắt đầu rồi nhớ commit hoặc rollback giao dịch. Viết chúng lặp đi lặp lại trong từng hàm thì code nghiệp vụ chìm giữa code thủ tục, và sớm muộn sẽ có chỗ quên. Python có hai công cụ để tách những việc "xung quanh" đó ra: **decorator** bọc quanh một *hàm*, **context manager** bọc quanh một *khối lệnh*. Đọc xong chương, bạn sẽ:

- viết được decorator từ đầu, hiểu cú pháp `@` chỉ là một phép gán, và biết vì sao phải dùng `functools.wraps`;
- viết decorator có tham số (ba tầng hàm) như `@thu_lai(so_lan=3)`, và giữ được type hint của hàm gốc bằng `ParamSpec`;
- viết context manager bằng lớp (`__enter__`/`__exit__`) và bằng generator (`@contextmanager`), hiểu chính xác quy tắc nuốt hay không nuốt ngoại lệ;
- dùng các công cụ của `contextlib`: `ExitStack`, `suppress`, `chdir`, `redirect_stdout`;
- đọc được bytecode của `@` và `with`, biết decorator chạy lúc nào và mỗi lớp bọc tốn bao nhiêu.

Chương này dựa trên Chương 7 (closure, hàm là đối tượng) và Chương 15 (giao thức dunder). Nếu còn mơ hồ về closure, hãy đọc lại mục closure của Chương 7 trước.

## Câu chuyện: bốn mươi dòng `perf_counter`

Giữa tháng 9/2026, Lan quyết định đo xem 40 phút của báo cáo mùa tựu trường đi đâu. Cách đầu tiên cô nghĩ ra là cách ai cũng nghĩ ra: thêm vào đầu và cuối mỗi hàm hai dòng.

```python
t0 = time.perf_counter()
...
print(f"doc_file: {time.perf_counter() - t0:.2f}s")
```

Đến chiều, có hai mươi hàm mang hai dòng đó. Ba hàm có nhiều lệnh `return` nên dòng in bị bỏ qua ở một vài nhánh. Một hàm ném ngoại lệ giữa chừng nên không bao giờ in. Và khi đo xong, Lan phải xóa bốn mươi dòng ấy bằng tay.

Cùng lúc đó, anh Bảo bên hạ tầng nhắn vào nhóm:

— API của cửa hàng 17 và 23 hay timeout vào giờ cao điểm. Code gọi API nào cũng nên thử lại hai, ba lần, chờ tăng dần. Đừng mỗi chỗ tự viết một vòng lặp `try` nhé, anh không muốn mỗi chỗ chờ một kiểu.

Anh Quân đọc tin nhắn, rồi nhìn màn hình của Lan.

— Hai chuyện này là một bài toán. Em có một việc muốn làm *quanh* rất nhiều hàm, mà không muốn sửa thân hàm. Python có cú pháp riêng cho việc đó, em dùng nó từ tháng 4 rồi mà không để ý: `@dataclass`.

— Đó là decorator ạ?

— Đó là decorator. Và em sẽ thấy nó đơn giản tới mức buồn cười.

## Kiến thức

### 1. Decorator là gì: một hàm nhận hàm

Từ Chương 7, chúng ta biết hàm trong Python là đối tượng: gán được cho biến, truyền được làm đối số, trả về được từ hàm khác. Một **decorator** chỉ là một hàm nhận vào một hàm và trả về một hàm (thường là một hàm mới bọc quanh hàm cũ). Cú pháp

```python
@dem_goi
def tong(a, b): ...
```

tương đương chính xác với

```python
def tong(a, b): ...
tong = dem_goi(tong)
```

Không hơn, không kém. Ví dụ sau xây decorator `dem_goi` đếm số lần gọi và in đối số mỗi lần:

{{py:chapter-16/decorator_dem_goi_wraps}}

{{out:chapter-16/decorator_dem_goi_wraps}}

Bên trong `dem_goi`, hàm `boc` (wrapper) là một closure: nó nhớ biến `f`, tức hàm gốc, từ phạm vi bao ngoài. Mỗi lần gọi `tong(...)`, thực chất là gọi `boc(...)`. `boc` làm việc "xung quanh" (tăng bộ đếm, in log), rồi gọi `f(*args, **kwargs)` để chuyển mọi đối số sang hàm gốc và trả về đúng kết quả của nó. Bộ đếm `so_lan` được gắn làm thuộc tính của chính hàm `boc`: hàm là đối tượng, nên có thể mang dữ liệu.

### 2. `functools.wraps`: đừng để hàm mất danh tính

Dòng 2 của output so sánh hai phiên bản. Phiên bản "trần" `dem_goi_tran` không dùng `wraps`, và hàm `tong_tran` sau khi được trang trí đã *mất* danh tính: `__name__` là `boc`, docstring là `None`, chữ ký là `(*args, **kwargs)`. Mọi công cụ dựa trên thông tin đó đều bị lừa: `help()`, thông báo lỗi, log, framework web định tuyến theo tên hàm, pytest hiển thị tên test, và cả hệ thống tài liệu tự sinh.

`@functools.wraps(f)` đặt trên hàm `boc` chép các thuộc tính của `f` sang `boc`. Trên Python 3.15, danh sách được chép là `functools.WRAPPER_ASSIGNMENTS`: `__module__`, `__name__`, `__qualname__`, `__doc__`, `__annotate__` (annotation trì hoãn, Chương 14) và `__type_params__`. Ngoài ra `__dict__` của `f` được trộn vào `__dict__` của `boc`. Quan trọng nhất, `wraps` đặt thuộc tính `__wrapped__` trỏ về hàm gốc. Nhờ đó, `inspect.signature()` lần theo `__wrapped__` và báo đúng chữ ký `(a: int, b: int) -> int`, và dòng 3 có thể gọi thẳng hàm gốc qua `tong.__wrapped__(1, 2)`, bỏ qua bộ đếm. Đây là cách viết test cho logic gốc của một hàm đã được trang trí.

Quy tắc đơn giản: **mọi decorator trả về hàm bọc đều phải dùng `functools.wraps`**. Không có ngoại lệ đáng kể.

Ví dụ còn có một chi tiết về type hint: `def dem_goi[**P, R](f: Callable[P, R]) -> Callable[P, R]`. `**P` là một **ParamSpec** (từ Python 3.10, PEP 612; cú pháp trong ngoặc vuông từ 3.12, PEP 695): biến kiểu đại diện cho *toàn bộ danh sách tham số* của hàm. Khai báo này nói với bộ kiểm tra tĩnh: "hàm trả về có cùng tham số và cùng kiểu trả về với hàm nhận vào". Thiếu nó, mọi hàm được trang trí sẽ có kiểu `Callable[..., Any]` trong mắt pyright hay mypy, và toàn bộ công sức chú thích kiểu ở Chương 14 mất trắng ở ranh giới decorator.

### 3. Xếp chồng decorator

Nhiều decorator có thể đặt chồng lên nhau. Chúng được áp **từ dưới lên**: `@the("b")` trên `@the("i")` trên `def chao` tương đương `chao = the("b")(the("i")(chao))`. Decorator gần hàm nhất bọc trước, nên nằm *trong cùng*. Dòng 4 của output in `<b><i>Chào Lan</i></b>`: thẻ `i` bọc trực tiếp kết quả, thẻ `b` bọc bên ngoài. Hàm `chong` tự viết cho cùng kết quả bằng vòng lặp `reversed`.

Thứ tự này quan trọng trong thực tế. `@thu_lai` đặt trên `@do_thoi_gian` đo thời gian của *từng lần thử*; đặt dưới thì đo *tổng* thời gian kể cả các lần chờ. Với framework web, `@cache` đặt trên `@yeu_cau_dang_nhap` có thể trả kết quả đã lưu đệm cho người chưa đăng nhập.

### 4. Decorator có tham số: ba tầng hàm

Decorator thử lại mà anh Bảo yêu cầu cần cấu hình: thử mấy lần, bắt những lỗi nào, chờ bao lâu. Cú pháp `@thu_lai(so_lan=3, loi=(TimeoutError,))` nghĩa là: *gọi* `thu_lai(...)` trước, lấy kết quả, rồi dùng kết quả đó làm decorator. Vậy `thu_lai` phải là một hàm *trả về* decorator. Ba tầng hàm lồng nhau:

{{py:chapter-16/decorator_thu_lai_co_tham_so}}

{{out:chapter-16/decorator_thu_lai_co_tham_so}}

Đọc từ ngoài vào. Tầng 1, `thu_lai(so_lan, loi, ...)`, chạy *một lần* lúc định nghĩa hàm, nhận cấu hình và kiểm tra nó (`so_lan` phải ≥ 1). Tầng 2, `decorator(f)`, cũng chạy một lần, nhận hàm cần bọc. Tầng 3, `boc(*args, **kwargs)`, chạy *mỗi lần gọi*, chứa vòng lặp thử lại. Mỗi tầng là một closure nhớ biến của các tầng ngoài.

Output cho thấy bốn tình huống.

Một: API của cửa hàng 17 hỏng hai lần đầu, thành công ở lần ba. Thời gian chờ tăng gấp đôi sau mỗi lần thất bại: 0,5 giây rồi 1 giây. Đây là **backoff lũy thừa** (exponential backoff), chiến lược chuẩn để không dội thêm tải vào một dịch vụ đang quá tải. Ví dụ không ngủ thật mà ghi thời gian chờ vào danh sách `nhat_ky_cho`, thông qua tham số `ngu` có thể thay thế. Đây đúng là kỹ thuật "điểm nối" của Chương 13: test thay `ngu` bằng hàm ghi lại, code thật để mặc định `time.sleep`. Trong production, nhóm còn thêm **jitter**, một lượng ngẫu nhiên vào thời gian chờ, để hàng trăm tiến trình cùng gặp lỗi không cùng thử lại vào đúng một thời điểm.

Hai: khi hết số lần thử, ngoại lệ cuối cùng được ném lại nguyên vẹn bằng `raise` trần, giữ nguyên traceback, kèm một ghi chú thêm bằng `add_note` (từ Python 3.11, Chương 10) cho biết đã thử bao nhiêu lần.

Ba: `ValueError` không nằm trong danh sách `loi`, nên bay ra ngay, không thử lại. Đây là nguyên tắc quan trọng nhất của thử lại: **chỉ thử lại lỗi tạm thời** (timeout, mất kết nối, HTTP 503), không bao giờ thử lại lỗi dữ liệu. Ngày 31/02 thử lại một nghìn lần vẫn là ngày 31/02. Mặc định `loi=(Exception,)` trong ví dụ chỉ để minh họa; decorator thật của Sổ nhỏ bắt buộc người dùng khai báo `loi`.

Bốn: quên ngoặc. `@thu_lai` (không có `()`) truyền thẳng hàm `quen_ngoac` vào tham số `so_lan`, và phép kiểm tra `so_lan < 1` ném `TypeError: '<' not supported between instances of 'function' and 'int'`. Thông báo khó hiểu, nhưng ít nhất là ngã ngay lúc định nghĩa. Nếu tầng 1 không kiểm tra gì, lỗi còn khó hiểu hơn: tên `quen_ngoac` sẽ trỏ tới hàm `decorator` ở tầng 2, và chỉ ngã khi ai đó gọi nó. Một số thư viện hỗ trợ cả hai cách viết bằng cách kiểm tra `callable(so_lan)` ở tầng 1. Cách đó tiện cho người dùng nhưng làm decorator khó đọc hơn; Sổ nhỏ chọn bắt buộc có ngoặc.

### 5. Decorator trong thư viện chuẩn

Trước khi tự viết, hãy kiểm tra xem thư viện chuẩn đã có chưa. Những decorator hay dùng nhất:

- `functools.cache` và `functools.lru_cache(maxsize=...)`: lưu đệm kết quả theo đối số (Chương 7). Hàm phải thuần và đối số phải băm được (Chương 15).
- `functools.cached_property`: thuộc tính tính một lần rồi lưu vào đối tượng.
- `functools.singledispatch`: chọn cài đặt theo kiểu của đối số đầu tiên.
- `property`, `classmethod`, `staticmethod` (Chương 9): decorator trên phương thức, cài đặt bằng descriptor (Chương 17).
- `dataclasses.dataclass`: decorator trên *lớp*. Decorator lớp nhận một lớp, sửa hoặc thay nó, rồi trả về lớp.
- `contextlib.contextmanager`: biến generator thành context manager, phần tiếp theo của chương.

### 6. Context manager: `with` và hai phương thức dunder

Decorator bọc quanh một hàm. Nhưng nhiều khi cái cần bọc là một *khối lệnh*: mở file thì phải đóng, lấy khóa thì phải nhả, bắt đầu giao dịch thì phải commit hoặc rollback, *bất kể khối lệnh kết thúc thế nào*. `try/finally` làm được, nhưng phải lặp lại ở mọi chỗ. Câu lệnh `with` (PEP 343) gói mẫu đó thành một giao thức gồm hai dunder:

- `__enter__(self)` chạy khi vào khối. Giá trị trả về được gán cho biến sau `as`.
- `__exit__(self, exc_type, exc, tb)` chạy khi ra khỏi khối, *luôn luôn*. Nếu khối kết thúc bình thường, ba tham số đều là `None`. Nếu có ngoại lệ, chúng mô tả ngoại lệ đó. **Nếu `__exit__` trả về giá trị đúng (truthy), ngoại lệ bị nuốt**; nếu trả về giá trị sai (kể cả `None`, tức không có `return`), ngoại lệ tiếp tục bay ra.

Sổ cái của Sổ nhỏ cần sửa "tất cả hoặc không gì cả": một lần nhập dữ liệu cộng tiền vào nhiều tài khoản, lỗi ở giữa thì phải trả mọi tài khoản về như cũ.

{{py:chapter-16/context_manager_giao_dich}}

{{out:chapter-16/context_manager_giao_dich}}

Lần 1: khối chạy hết, `__exit__` nhận ba `None`, commit, và sổ cái có thêm 70.000 đồng ở cả hai tài khoản.

Lần 2: khối cộng 45.000 vào `tien_mat` rồi gặp ngày 31/02. `__exit__` khôi phục bản chụp, và vì `nuot_loi=False` nên trả về `False`, ngoại lệ bay ra tới `except ValueError` bên ngoài. Sổ cái giữ nguyên như sau lần 1, không có khoản 45.000 dở dang nào.

Lần 3: `nuot_loi=True`. Phép chia cho 0 bị rollback *và* bị nuốt; chương trình chạy tiếp dòng sau `with` như không có gì xảy ra. Hãy cẩn thận với khả năng này. Nuốt ngoại lệ chỉ hợp lý khi context manager được thiết kế riêng cho mục đích đó, như `contextlib.suppress` ở mục sau. Một context manager giao dịch nuốt lỗi sẽ giấu mất sự cố khỏi người gọi.

Lần 4 viết lại câu `with` thành code tường minh để thấy nó làm gì: gọi `__enter__`, chạy khối trong `try`, gọi `__exit__` với thông tin ngoại lệ nếu có, và chỉ ném lại nếu `__exit__` trả về giá trị sai. Để ý `type(mgr).__enter__(mgr)`: giống mọi dunder ở Chương 15, `with` tra `__enter__` và `__exit__` trên *kiểu*, không phải trên đối tượng. Đoạn này rút gọn so với đặc tả đầy đủ trong PEP 343, nhưng đủ để thấy logic.

### 7. `@contextmanager`: context manager từ một generator

Viết một lớp với hai phương thức cho mỗi context manager là hơi nặng. `contextlib.contextmanager` biến một **generator** (Chương 11) có đúng một `yield` thành context manager: code trước `yield` là `__enter__`, giá trị được `yield` gán cho biến sau `as`, code sau `yield` là `__exit__`. Ngoại lệ trong khối `with` được *ném vào* generator ngay tại điểm `yield`, nên `try/except/finally` quanh `yield` xử lý được nó.

{{py:chapter-16/contextlib_exitstack_38_cua_hang}}

{{out:chapter-16/contextlib_exitstack_38_cua_hang}}

Phần 1 cho thấy cả ba nhánh. "Bắt đầu" in trước khối. Khối chia cho 0, `ZeroDivisionError` được ném vào generator ở `yield`, nhánh `except` bắt và *không* ném lại, nên ngoại lệ bị nuốt, tương đương `__exit__` trả về `True`. `finally` luôn chạy. Chương trình in "...chạy tiếp". Quy tắc cần nhớ: với `@contextmanager`, muốn ngoại lệ bay tiếp thì hoặc không bắt nó, hoặc bắt rồi `raise` lại. Lỗi phổ biến nhất là viết `try: yield finally: dọn dẹp` thì đúng, nhưng viết `yield` rồi `dọn dẹp` *không có* `try/finally` thì phần dọn dẹp bị bỏ qua khi khối ném lỗi.

Một context manager tạo bằng `@contextmanager` cũng dùng được làm decorator (nhờ lớp `ContextDecorator`): `@buoc("tính thuế")` đặt trên một hàm sẽ bọc toàn bộ thân hàm trong `with buoc("tính thuế"):`. Đây là chỗ hai công cụ của chương này gặp nhau.

### 8. `ExitStack` và những công cụ khác của `contextlib`

Nhóm Sổ nhỏ cần gộp file CSV của 38 cửa hàng, mở đồng thời để đọc song song từng dòng. Viết 38 câu `with` lồng nhau là không thể, và số cửa hàng còn thay đổi theo thời gian. `contextlib.ExitStack` là một context manager chứa *danh sách động* các context manager khác. Phần 2 của ví dụ mở 38 file bằng `stack.enter_context(...)` trong một list comprehension. Khi ra khỏi `with ExitStack()`, mọi file được đóng theo thứ tự ngược với thứ tự mở, kể cả khi có ngoại lệ giữa chừng: nếu file thứ 20 mở lỗi, 19 file trước đó vẫn được đóng. `stack.callback(f, ...)` đăng ký một hàm bất kỳ để gọi lúc dọn dẹp; output cho thấy callback chạy *trước* các file được đóng, vì nó được đăng ký sau cùng. Tổng doanh thu của 38 cửa hàng giả lập là 1.111.500 đồng, và không file nào còn mở.

Các công cụ nhỏ hơn trong phần 3 và 4:

- `contextlib.suppress(FileNotFoundError)` nuốt đúng những ngoại lệ được liệt kê. Gọn hơn `try/except: pass`, và nói rõ ý định.
- `contextlib.chdir(path)` (từ Python 3.11) đổi thư mục làm việc rồi trả lại khi ra khỏi khối. Lưu ý: thư mục làm việc là trạng thái của *cả tiến trình*, nên `chdir` không an toàn khi có nhiều thread (Chương 19).
- `contextlib.redirect_stdout(buf)` chuyển `print` sang một đối tượng file khác. Đây chính là cách ví dụ `chay_bo_test_ch13` ở Chương 13 bắt output của pytest.
- `contextlib.nullcontext()` là context manager không làm gì, tiện khi code cần một `with` "có điều kiện".
- `contextlib.closing(obj)` gọi `obj.close()` cho đối tượng có `close` nhưng không cài giao thức `with`.

Phiên bản bất đồng bộ (`async with`, `asynccontextmanager`, `AsyncExitStack`) có cùng ý tưởng, sẽ gặp ở Chương 20.

## Góc chuyên sâu: `@` và `with` trong bytecode

Anh Quân hỏi Lan hai câu: "Decorator chạy lúc nào? Và cái `with` của em, bên dưới có bao nhiêu chỉ thị?"

{{py:chapter-16/decorator_with_ben_trong}}

{{out:chapter-16/decorator_with_ben_trong}}

**Bytecode của decorator.** Đúng như lời hứa "chỉ là phép gán": `LOAD_NAME deco` tải decorator, `MAKE_FUNCTION` tạo hàm `f` từ code object, `CALL` gọi `deco(f)`, `STORE_NAME f` gán kết quả cho tên `f`. Trình biên dịch tải decorator *trước* khi tạo hàm. Nếu có nhiều decorator, chúng được tải theo thứ tự từ trên xuống, rồi được gọi từ dưới lên. Đáng chú ý: bytecode không bao giờ gán hàm gốc chưa trang trí vào tên `f`, kể cả trong chốc lát. Không có thời điểm nào mà code khác nhìn thấy phiên bản chưa bọc.

**Decorator chạy lúc nạp module.** Danh sách `log` cho thấy "đăng ký bao_cao_ngay" xuất hiện *trước* "module nạp xong". Decorator chạy đúng một lần, khi câu lệnh `def` được thực thi, tức khi module được import. Đây là nền tảng của mẫu **đăng ký** (registry): `@app.route("/bao-cao")` trong framework web, `@pytest.fixture`, `@atexit.register` đều ghi hàm vào một danh sách lúc import. Hệ quả ngược lại: decorator làm việc nặng ở tầng ngoài (đọc file cấu hình, kết nối mạng) sẽ làm chậm việc import, và ngã ngay lúc import nếu lỗi. Với `lazy import` (từ Python 3.15, PEP 810, Chương 8), việc này được hoãn tới lần đầu module thực sự được dùng, nhưng vẫn không biến mất.

**Bytecode của `with`.** Phần đầu là đường đi bình thường. `LOAD_NAME cm` tải context manager. `COPY` nhân đôi nó trên stack. `LOAD_SPECIAL __exit__` tra `__exit__` trên kiểu và để sẵn phương thức đã gắn trên stack, *trước* khi khối chạy. `LOAD_SPECIAL __enter__` rồi `CALL` gọi `__enter__`, và `STORE_NAME x` gán kết quả cho biến sau `as`. Thân khối (`pass`) không sinh lệnh nào. Cuối khối, ba lệnh `LOAD_COMMON_CONSTANT None` rồi `CALL` chính là lời gọi `__exit__(None, None, None)`.

Chỉ thị `LOAD_SPECIAL` là cách CPython hiện thực quy tắc "tra dunder trên kiểu" của Chương 15 cho riêng câu lệnh `with`. Vì `__exit__` được lấy ra trước khi khối chạy, nếu đối tượng không có `__exit__` thì `with` ngã ngay từ đầu, trước khi bất kỳ dòng nào trong khối kịp chạy.

Phần sau `RETURN_VALUE` đầu tiên là **trình xử lý ngoại lệ**, chỉ chạy khi khối ném lỗi. CPython dùng **bảng ngoại lệ** (exception table, từ Python 3.11) thay cho các lệnh thiết lập khối `try` lúc chạy. Khi không có ngoại lệ, cái giá của `try` gần như bằng không: không lệnh nào được thực thi để "vào" khối `try`. Khi có ngoại lệ, trình thông dịch tra bảng để nhảy tới `PUSH_EXC_INFO`. `WITH_EXCEPT_START` gọi `__exit__(type, value, traceback)`. `TO_BOOL` và `POP_JUMP_IF_TRUE` kiểm tra kết quả: đúng thì nhảy tới nhánh dọn stack và tiếp tục (ngoại lệ bị nuốt), sai thì `RERAISE` ném lại. Toàn bộ quy tắc "trả về truthy thì nuốt" nằm gọn trong ba chỉ thị đó.

**Chi phí một lớp bọc.** Mỗi lớp decorator thêm *ít nhất một* lời gọi hàm Python đầy đủ cho mỗi lần gọi: tạo frame mới, đóng gói `*args, **kwargs` thành tuple và dict, rồi giải gói chúng để gọi hàm bên trong. Với hàm `cong(a, b)` chỉ cộng hai số, ví dụ đo được một lớp bọc chậm hơn gọi trực tiếp, và ba lớp chậm hơn một lớp. Chênh lệch đủ ổn định trên máy tác giả để in `True`/`False` thay vì con số cụ thể. Dòng cuối dùng `inspect.unwrap()` lần theo chuỗi ba thuộc tính `__wrapped__` về đúng hàm gốc.

Kết luận thực tế cho Sổ nhỏ. Decorator trên một hàm gọi API mất 200 mili giây thì chi phí bọc không đáng kể. Decorator trên một hàm được gọi 2,4 triệu lần trong vòng lặp nóng thì chi phí bọc có thể vượt cả chi phí của chính hàm. Đặt decorator đo thời gian, log, thử lại ở **ranh giới**: hàm đọc một file, hàm gọi một API, hàm tạo một báo cáo. Đừng đặt chúng lên hàm xử lý một dòng.

Lan dùng decorator `do_thoi_gian` đặt trên đúng tám hàm cấp cao của báo cáo. Kết quả đầu tiên khiến cả nhóm im lặng: phần lớn trong 40 phút nằm trong một hàm duy nhất, hàm gộp giao dịch theo cửa hàng và theo ngày. Chương 18 và 21 sẽ mổ xẻ hàm đó.

## Lỗi thường gặp

**Quên `functools.wraps`.** Hàm mất tên, docstring, chữ ký; công cụ dựa trên chúng (log, help, framework, pytest) hiển thị sai.

**Quên `return` trong hàm bọc.** `boc` gọi `f(*args, **kwargs)` nhưng không trả về kết quả, nên mọi hàm được trang trí trả về `None`. Test của Chương 13 sẽ bắt được lỗi này, nếu có test.

**Quên ngoặc với decorator có tham số**, hoặc thêm ngoặc với decorator không tham số. `@thu_lai` thay cho `@thu_lai()`, hay `@dem_goi()` thay cho `@dem_goi`. Lỗi xuất hiện lúc định nghĩa hoặc lúc gọi đầu tiên, với thông báo khó hiểu.

**Trạng thái dùng chung ngoài ý muốn.** Biến đếm, bộ đệm đặt ở tầng 1 của decorator có tham số được *mọi lần gọi* của hàm được trang trí dùng chung, và với nhiều thread thì dùng chung không có khóa.

**Thử lại mọi ngoại lệ.** `@thu_lai(loi=(Exception,))` thử lại cả lỗi dữ liệu, lỗi lập trình, thậm chí `KeyboardInterrupt` nếu viết `BaseException`. Chỉ liệt kê lỗi tạm thời.

**`@contextmanager` không có `try/finally` quanh `yield`.** Phần dọn dẹp sau `yield` bị bỏ qua khi khối ném lỗi.

**`@contextmanager` yield hai lần**, hoặc không yield lần nào. Ném `RuntimeError: generator didn't stop` hoặc `generator didn't yield`.

**`__exit__` vô tình trả về giá trị truthy.** Ví dụ `return self.ket_noi.close()` khi `close()` trả về `True`, hoặc `return self` (một đối tượng luôn truthy). Ngoại lệ bị nuốt âm thầm. `__exit__` nên trả về `False` hoặc `None` tường minh, trừ khi chủ đích nuốt lỗi.

**Đặt decorator nặng lên hàm trong vòng lặp nóng.** Chi phí bọc nhân với số lần gọi.

## Bài tập

1. Viết decorator `do_thoi_gian` dùng `time.perf_counter`, ghi kết quả vào một `dict` toàn cục theo `__qualname__` của hàm (cộng dồn nếu gọi nhiều lần), và *vẫn ghi* khi hàm ném ngoại lệ. Kiểm tra bằng một hàm ném lỗi.
2. Mở rộng `thu_lai` để nhận tham số `jitter: float = 0.1`: mỗi lần chờ nhân với một số ngẫu nhiên trong `[1 - jitter, 1 + jitter]`, dùng một `random.Random` có seed truyền vào để test tất định. Viết test pytest cho nó, thay `ngu` bằng hàm ghi lại.
3. Viết decorator `chi_doc_cuoi_tuan` dùng `ParamSpec` sao cho pyright vẫn thấy đúng chữ ký của hàm gốc. Viết một lời gọi sai kiểu và kiểm tra rằng bộ kiểm tra tĩnh báo lỗi (nếu máy bạn có pyright hoặc mypy).
4. Viết lại `GiaoDichSoCai` bằng `@contextmanager` và so sánh độ dài hai phiên bản. Phiên bản nào dễ hỗ trợ tùy chọn `nuot_loi` hơn?
5. Dùng `ExitStack` viết hàm `mo_tat_ca(paths) -> list[IO]` *trả về* các file đang mở cho người gọi, và chỉ đóng chúng nếu có lỗi trong lúc mở (gợi ý: `stack.pop_all()`).
6. **Thử thách.** Viết decorator `gioi_han_goi(so_lan: int, trong_giay: float)` (rate limiter, thuật toán token bucket) cho hàm gọi API của cửa hàng, dùng một đồng hồ có thể thay thế (mặc định `time.monotonic`) để test tất định. Hàm phải an toàn với nhiều thread (dùng `threading.Lock`). Đo chi phí của decorator trên một hàm rỗng, gọi 100.000 lần, so với không có decorator, và in tỉ lệ.

*Gợi ý:* bài 1: đặt phần ghi kết quả trong `finally`. Bài 5: `with ExitStack() as stack: files = [...]; stack.pop_all(); return files`, vì `pop_all()` chuyển các callback dọn dẹp sang một `ExitStack` mới nên `with` hiện tại không đóng gì cả.

## Tóm tắt

- Decorator là hàm nhận hàm, trả về hàm; `@d def f` đúng bằng `f = d(f)`, chạy một lần lúc `def` thực thi, tức thường là lúc import.
- Luôn dùng `functools.wraps`: giữ `__name__`, `__doc__`, `__annotate__`, `__type_params__` và đặt `__wrapped__`; dùng `ParamSpec` (`def d[**P, R]`) để giữ type hint.
- Decorator xếp chồng được áp từ dưới lên. Decorator có tham số là ba tầng: cấu hình, nhận hàm, mỗi lần gọi.
- Thử lại chỉ cho lỗi tạm thời, với backoff lũy thừa và jitter; ném lại ngoại lệ gốc kèm `add_note`.
- Context manager: `__enter__` lúc vào, `__exit__` lúc ra *luôn luôn*; `__exit__` trả về truthy thì ngoại lệ bị nuốt. `@contextmanager` dựng context manager từ generator, nhớ `try/finally` quanh `yield`.
- `ExitStack` quản lý số lượng tài nguyên không biết trước; `suppress`, `chdir`, `redirect_stdout`, `nullcontext`, `closing` cho các mẫu nhỏ.
- Bên dưới, `@` là `CALL` rồi `STORE_NAME`; `with` dùng `LOAD_SPECIAL` để lấy `__enter__`/`__exit__` từ kiểu, và bảng ngoại lệ để xử lý lỗi với chi phí gần như bằng không khi không có lỗi. Mỗi lớp bọc thêm một lời gọi hàm Python, nên đặt decorator ở ranh giới, không đặt trong vòng lặp nóng.
