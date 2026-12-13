---
chapter: 15
title: "Mô hình dữ liệu: khi đối tượng của bạn cư xử như kiểu có sẵn"
part: 3
code: code/chapter-15
---

# Chương 15. Mô hình dữ liệu: khi đối tượng của bạn cư xử như kiểu có sẵn

## Mục tiêu

Mỗi khi viết `len(x)`, `a + b`, `x[0]`, `for g in so_cai` hay `ma in cac_ma`, chúng ta đang dùng một bộ quy ước mà tài liệu Python gọi là **mô hình dữ liệu** (data model). Đó là bản hợp đồng giữa ngôn ngữ và đối tượng: ngôn ngữ cung cấp cú pháp, đối tượng cung cấp các phương thức có tên đặc biệt dạng `__ten__`, gọi là **dunder** (viết tắt của *double underscore*). Đọc xong chương, bạn sẽ:

- hiểu vì sao Python viết `len(x)` chứ không phải `x.length()`, và hàm có sẵn này nối với `__len__` thế nào;
- viết được một kiểu giá trị (tiền VND) có biểu diễn, so sánh, băm và phép toán đúng chuẩn, kể cả trả về `NotImplemented` đúng chỗ;
- nắm vững hợp đồng giữa `__eq__` và `__hash__`, và hai cái bẫy làm mất dữ liệu trong `dict`/`set`;
- viết một container đầy đủ (`__len__`, `__getitem__`, `__contains__`, slice) và dùng `collections.abc` để có thêm phương thức miễn phí;
- biết CPython tìm phương thức dunder ở đâu (trên *kiểu*, không phải trên đối tượng), thứ tự thử `__add__`/`__radd__`, và chi phí thật của một phương thức dunder viết bằng Python.

Đây là chương mở đầu Phần 3, và là nền cho mọi chương sau: decorator, descriptor, iterator bất đồng bộ đều là những giao thức dunder khác.

## Câu chuyện: ba nghìn giao dịch đếm hai lần

Sáng thứ Ba, ngày thứ hai của "cuộc khủng hoảng 40 phút", Lan chưa kịp động tới tốc độ. Chị Hà mang tới một vấn đề khác.

— Tổng doanh thu mùa tựu trường lệch so với số Hoa Mai tự cộng. Mình cao hơn họ khoảng một trăm triệu.

Lan biết ngay chuyện gì có thể xảy ra. Bộ phận kế toán của Hoa Mai đổ dữ liệu theo từng đợt; một số cửa hàng gửi lại file của tuần trước kèm file mới. Cô đã lường trước điều đó từ Phần 1: trước khi cộng, mọi giao dịch được cho vào một `set` để loại trùng. Cô mở code.

```python
cac_giao_dich = set()
for dong in doc_tat_ca_file():
    cac_giao_dich.add(GiaoDich(dong["txn_id"], dong["amount_vnd"]))
```

`GiaoDich` là một lớp thường mà cô viết hồi tháng 4, trước khi biết tới `dataclass`. Cô in thử `len(cac_giao_dich)`: đúng bằng số dòng, 2,4 triệu. Không một dòng trùng nào bị loại.

— Hai đối tượng `GiaoDich("A001", 45000)` có bằng nhau không? — anh Quân hỏi.

— Có chứ anh, cùng mã, cùng số tiền.

— Với em thì có. Với Python thì không. Em chưa dạy nó.

Lan thêm phương thức `__eq__` so sánh mã giao dịch. Chạy lại. Lần này chương trình ngã ngay dòng đầu tiên:

```text
TypeError: cannot use 'GiaoDich' as a set element (unhashable type: 'GiaoDich')
```

— Thêm `__eq__` thì mất luôn khả năng cho vào `set`? — Lan ngẩn ra.

— Đúng. Và đó là Python đang bảo vệ em. Cả tối nay mình nói về chuyện đó. Trước khi làm cho nó nhanh, phải làm cho đối tượng của em cư xử đúng đã.

## Kiến thức

### 1. Python gọi dunder thay bạn

Trong Java, độ dài của một danh sách là `list.size()`, của mảng là `array.length`, của chuỗi là `s.length()`. Trong Python, mọi thứ đều là `len(x)`. Lý do không phải sở thích cú pháp, mà là thiết kế: `len()` là một **giao thức**. Hàm có sẵn `len` gọi phương thức `__len__` của kiểu của `x`. Bất kỳ lớp nào định nghĩa `__len__` đều dùng được với `len()`, và mọi công cụ khác dựa trên `len()` như `bool()`, `sorted()`, `reversed()` cũng nhận ra nó.

Quy ước chung: **bạn định nghĩa dunder, nhưng hiếm khi gọi trực tiếp**. Python gọi chúng khi gặp cú pháp hoặc hàm có sẵn tương ứng:

| Bạn viết | Python gọi | Nhóm |
|---|---|---|
| `repr(x)`, `str(x)`, `f"{x:>10}"` | `__repr__`, `__str__`, `__format__` | biểu diễn |
| `a == b`, `a < b` | `__eq__`, `__lt__` | so sánh |
| `hash(x)`, `x` làm khóa `dict` | `__hash__` | băm |
| `a + b`, `3 * a`, `a += b` | `__add__`/`__radd__`, `__rmul__`, `__iadd__` | số học |
| `bool(x)`, `if x:` | `__bool__`, hoặc `__len__` | giá trị chân lý |
| `len(x)`, `x[i]`, `v in x`, `for v in x` | `__len__`, `__getitem__`, `__contains__`, `__iter__` | container |
| `f(...)` | `__call__` | gọi được |
| `with x:` | `__enter__`, `__exit__` | context manager (Chương 16) |
| `x.ten` khi không tìm thấy | `__getattr__` | thuộc tính (Chương 17) |

Mục "Data model" trong Language Reference liệt kê hàng chục phương thức đặc biệt như vậy. Chương này đi qua những nhóm dùng nhiều nhất, qua hai ví dụ chạy dọc chương: một kiểu tiền `TienVND` và một sổ cái `SoCai`.

### 2. Biểu diễn: `__repr__`, `__str__`, `__format__`

Sổ nhỏ dùng số nguyên đồng cho tiền từ Chương 3. Nhưng một `int` trần không mang nghĩa: `45000` là tiền, là số lượng hay là mã cửa hàng? Một lớp `TienVND` gói số nguyên đó lại, và nhờ data model, nó dùng tự nhiên như một kiểu có sẵn:

{{py:chapter-15/tien_vnd_dunder}}

{{out:chapter-15/tien_vnd_dunder}}

Ba phương thức biểu diễn có ba người đọc khác nhau.

`__repr__` dành cho lập trình viên: REPL, debugger, log, và bên trong `repr()` của list, dict. Quy ước là trả về chuỗi trông giống biểu thức Python tạo lại được đối tượng, ở đây `TienVND(45000)`. Nếu chỉ viết một phương thức biểu diễn, hãy viết `__repr__`.

`__str__` dành cho người dùng cuối: `print()` và `str()` gọi nó, ở đây `45.000 đ`. Không định nghĩa thì `str()` dùng lại `__repr__`.

`__format__` nhận phần đặc tả sau dấu hai chấm trong f-string. `f"[{ds[1]:>12}]"` truyền `">12"` vào `__format__`; lớp ủy quyền cho `format(str(self), spec)` để căn phải chuỗi đã định dạng trong 12 ký tự. Nhờ vậy báo cáo có thể căn cột mà không cần gọi `str()` trước.

### 3. So sánh và `NotImplemented`

Mặc định, `a == b` với hai đối tượng của lớp tự viết nghĩa là `a is b`: cùng một đối tượng trong bộ nhớ. Đó chính là lý do tập hợp của Lan không loại được dòng trùng nào: 2,4 triệu đối tượng `GiaoDich` khác nhau, đôi một "không bằng nhau".

Định nghĩa `__eq__` thay đổi điều đó. Có một chi tiết quan trọng trong `TienVND.__eq__`: khi `other` không phải `TienVND`, phương thức **trả về** `NotImplemented`, không phải `False` và không ném lỗi. `NotImplemented` là một hằng đặc biệt nói với trình thông dịch: "tôi không biết so với kiểu này, hãy hỏi phía bên kia". Python khi đó thử phương thức phản chiếu của vế phải (`int.__eq__(5, TienVND(5))`), cũng nhận `NotImplemented`, và cuối cùng với `==` thì quay về so sánh danh tính, kết quả `False`. Với `<` thì không có phương án dự phòng, nên Python ném `TypeError: '<' not supported between instances of 'TienVND' and 'int'`, như dòng cuối của output.

Trả về `False` thay vì `NotImplemented` có vẻ tương đương, nhưng nó tước mất cơ hội của vế phải. Nếu một ngày có lớp `TienUSD` biết cách so sánh với `TienVND`, lớp đó chỉ được hỏi khi `TienVND.__eq__` trả về `NotImplemented`.

Viết đủ sáu phép so sánh (`__eq__`, `__ne__`, `__lt__`, `__le__`, `__gt__`, `__ge__`) là nhàm chán. `__ne__` mặc định đã là phủ định của `__eq__`. Decorator `functools.total_ordering` sinh bốn phép còn lại từ `__eq__` và một trong bốn phép thứ tự; dòng `<= nhờ total_ordering: True` là `__le__` được sinh tự động. Có `__lt__` là `sorted()`, `max()`, `min()` dùng được, như dòng `max/sorted`.

### 4. Băm: hợp đồng giữa `__eq__` và `__hash__`

`dict` và `set` là bảng băm (Chương 6). Để tìm khóa `k`, chúng tính `hash(k)` để chọn ô, rồi dùng `==` để xác nhận đúng khóa trong ô. Từ đó suy ra **hợp đồng băm**, quy tắc duy nhất không được vi phạm:

> Nếu `a == b` thì bắt buộc `hash(a) == hash(b)`.

Chiều ngược lại không cần: hai đối tượng khác nhau có thể trùng hash (va chạm), bảng băm xử lý được. Nhưng nếu hai đối tượng bằng nhau mà hash khác nhau, chúng rơi vào hai ô khác nhau, và `set` sẽ giữ cả hai. Loại trùng thất bại, đúng như lỗi của Lan.

Để bảo vệ hợp đồng này, Python có một quy tắc mà ít người để ý: **lớp nào định nghĩa `__eq__` mà không định nghĩa `__hash__` thì `__hash__` bị đặt thành `None`**. Lớp đó trở thành không băm được. Hash mặc định dựa trên danh tính đối tượng, và nó chắc chắn vi phạm hợp đồng ngay khi bạn định nghĩa "bằng nhau" theo giá trị. Python thà làm chương trình ngã còn hơn để nó âm thầm sai.

{{py:chapter-15/hash_eq_cai_bay}}

{{out:chapter-15/hash_eq_cai_bay}}

Dòng 1 là chính lỗi của Lan: `MatHang.__hash__` là `None`, và cho vào `set` thì `TypeError`.

Dòng 2 là cái bẫy nguy hiểm hơn, vì nó không ngã. `MatHangSua` có `__hash__` dựa trên thuộc tính `ma`, nhưng `ma` sửa được. Sau khi đối tượng đã nằm trong `dict` với hash tính từ `"BUT-01"`, đổi `ma` thành `"BUT-02"` làm hash mới chỉ tới một ô khác. Tìm bằng chính đối tượng đó: `False`, vì Python tìm ở ô của `"BUT-02"`. Tìm bằng một đối tượng mới có `ma` là `"BUT-01"`: cũng `False`, vì tìm đúng ô cũ nhưng so `==` với đối tượng nằm đó (giờ có `ma` là `"BUT-02"`) thì không bằng. Phần tử vẫn chiếm chỗ trong dict nhưng không cách nào tra được nữa. Quy tắc rút ra: **hash chỉ được tính từ những thứ không đổi trong suốt đời đối tượng**.

Cách đơn giản nhất để có đủ `__eq__`, `__hash__` và tính bất biến là `@dataclass(frozen=True)` (dòng 3). Một `dataclass` không frozen thì `__hash__` bị đặt `None` (dòng 4), đúng theo quy tắc trên. Lời giải của Lan cuối cùng là một dòng: đổi `GiaoDich` thành `@dataclass(frozen=True, slots=True)`, với `__eq__` và `__hash__` sinh từ các trường.

Hai dòng cuối là những chi tiết của hàm băm số trong CPython. `hash(-1)` bằng `hash(-2)`, vì ở tầng C, hàm băm trả về `-1` nghĩa là "có lỗi", nên CPython đổi kết quả `-1` thành `-2`. Và `hash(1) == hash(1.0) == hash(True)`: vì `1 == 1.0 == True`, hợp đồng băm buộc chúng có cùng hash. Hệ quả hơi bất ngờ: `{1, 1.0, True}` chỉ có một phần tử.

### 5. Số học: `__add__`, `__radd__` và `sum()`

`TienVND(45000) + TienVND(25000)` gọi `TienVND.__add__`. Phương thức trả về một `TienVND` *mới*, không sửa đối tượng cũ: kiểu giá trị nên bất biến, giống `int` và `str`.

Phép toán có hai phía. Với `3 * TienVND(12000)`, Python thử `int.__mul__(3, TienVND(12000))` trước. `int` không biết `TienVND`, trả về `NotImplemented`. Python thử phương thức **phản chiếu** (reflected) của vế phải, `TienVND.__rmul__(TienVND(12000), 3)`, và lần này thành công. Trong lớp, dòng `__rmul__ = __mul__` dùng chung một hàm vì phép nhân với số lượng có tính giao hoán.

`__radd__` có một lý do tồn tại thực dụng hơn: hàm `sum()`. Theo tài liệu, `sum(iterable)` bắt đầu từ giá trị khởi đầu mặc định là `0`, nên phép cộng đầu tiên là `0 + TienVND(45000)`. `int.__add__` trả về `NotImplemented`, Python gọi `TienVND.__radd__(TienVND(45000), 0)`, và lớp xử lý riêng trường hợp `other == 0`. Thiếu `__radd__`, `sum(ds)` sẽ ném `TypeError`, và người dùng phải viết `sum(ds, TienVND(0))`.

`TienVND(5) + 5` thì ném `TypeError` có chủ đích: cộng tiền với một số trần không đơn vị là lỗi nghiệp vụ, và lớp từ chối bằng `NotImplemented` ở cả hai phía.

Hai nhóm dunder số học khác nên biết. Phép gán tăng `a += b` gọi `__iadd__` nếu có (cho phép sửa tại chỗ, như `list`), nếu không thì quay về `a = a + b`. Với kiểu bất biến, đừng định nghĩa `__iadd__`. Và `__bool__` quyết định giá trị chân lý: `if tien:` là `False` khi số tiền bằng 0. Không có `__bool__` thì Python dùng `__len__` (rỗng là `False`), không có cả hai thì mọi đối tượng là `True`.

### 6. Giao thức container

Sổ cái của Sổ nhỏ là danh sách giao dịch, nhưng có thêm nghiệp vụ: tra theo mã giao dịch phải nhanh, cắt lát phải ra một sổ cái mới chứ không phải một `list` trần. Kế thừa `list` có vẻ là đường tắt, nhưng nó kéo theo hơn bốn mươi phương thức mà ta không kiểm soát (`append` có kiểm trùng không? `sort` có giữ chỉ mục không?). Cách Python là tự viết đúng những dunder cần thiết:

{{py:chapter-15/so_cai_container}}

{{out:chapter-15/so_cai_container}}

Phần 1 cho thấy một điều ít người biết: lớp `SoCaiToiGian` *chỉ* có `__getitem__`, không có `__iter__`, vậy mà `for` vẫn chạy. Đây là **giao thức tuần tự cũ** có từ trước khi Python có iterator: khi không thấy `__iter__`, hàm `iter()` tạo một iterator gọi `__getitem__(0)`, `__getitem__(1)`... cho tới khi gặp `IndexError`. Phép `in` cũng chạy, bằng cách duyệt tuần tự. Giao thức này còn được giữ để tương thích, nhưng code mới nên định nghĩa `__iter__` tường minh (Chương 11).

Lớp `SoCai` đầy đủ hơn. `__len__` cho `len()`. `__getitem__` nhận cả số nguyên lẫn đối tượng `slice`: khi viết `sc[1:]`, Python truyền vào `slice(1, None, None)`, và lớp trả về một `SoCai` mới, đúng như dòng 3. `__contains__` định nghĩa phép `in` theo cách riêng: tra trong một `dict` theo mã, độ phức tạp O(1) thay vì duyệt O(n), và chấp nhận cả mã chuỗi lẫn đối tượng `GiaoDich`. Không có `__contains__`, `in` sẽ quay về duyệt tuần tự qua `__iter__` hoặc `__getitem__`.

Lớp kế thừa `collections.abc.Sequence`. Đây không phải để có code chạy (giao thức là duck typing, không cần kế thừa), mà để có **phương thức mixin**: `Sequence` cung cấp sẵn `__iter__`, `__reversed__`, `index()`, `count()` và một `__contains__` mặc định, tất cả xây trên hai phương thức trừu tượng `__len__` và `__getitem__`. Dòng 5 dùng `index()` và `count()` mà lớp không hề viết. Phần 7 cho thấy mặt kia: thiếu phương thức trừu tượng thì không tạo được đối tượng, lỗi xuất hiện ngay khi khởi tạo chứ không đợi tới lúc gọi.

Module `collections.abc` có một họ đầy đủ: `Container`, `Sized`, `Iterable`, `Collection`, `Sequence`, `MutableSequence`, `Mapping`, `MutableMapping`, `Set`... Muốn viết một kiểu dict tùy biến, kế thừa `MutableMapping` và viết năm phương thức (`__getitem__`, `__setitem__`, `__delitem__`, `__iter__`, `__len__`); bạn có thêm `get`, `pop`, `update`, `setdefault`, `keys`, `items`... miễn phí. Đây là cách đúng thay cho kế thừa `dict`. Kế thừa `dict` gây bất ngờ vì các phương thức viết bằng C của nó, như `update`, không gọi lại `__setitem__` mà bạn ghi đè.

### 7. Những giao thức khác trong một đoạn

`__call__` biến đối tượng thành thứ gọi được như hàm: một bộ tính thuế có cấu hình `thue = BoTinhThue(ty_le=8)` rồi `thue(tien)`. `__iter__` và `__next__` là giao thức iterator đã học ở Chương 11. `__enter__`/`__exit__` là context manager, chủ đề của Chương 16. `__getattr__`, `__setattr__`, `__get__`/`__set__` điều khiển việc truy cập thuộc tính, chủ đề của Chương 17. `__aiter__`, `__anext__`, `__aenter__` là các phiên bản bất đồng bộ, Chương 20. Khi đã quen với ý tưởng "cú pháp gọi dunder", toàn bộ phần còn lại của Python trở nên dễ đoán.

## Góc chuyên sâu: dunder được tìm ở đâu, và giá của nó

Anh Quân mở REPL và gõ một đoạn mà Lan nghĩ chắc chắn sẽ in ra 99.

{{py:chapter-15/dunder_ben_trong}}

{{out:chapter-15/dunder_ben_trong}}

**Dòng 1: dunder được tra trên kiểu, không phải trên đối tượng.** `h.__len__ = lambda: 99` gắn một thuộc tính vào chính đối tượng `h`. Gọi tường minh `h.__len__()` tìm thấy thuộc tính đó, ra 99. Nhưng `len(h)` ra 3: hàm `len` không tra thuộc tính của `h` mà đi thẳng vào **kiểu** của `h`. Đây là quy tắc chung của mọi phép toán ngầm định: Python tra phương thức đặc biệt trên `type(x)`, bỏ qua `__dict__` của đối tượng và cả `__getattribute__`. Lý do có hai. Một là đúng đắn: nếu tra trên đối tượng thì `hash(int)` sẽ tìm thấy `int.__hash__`, phương thức chưa gắn dành cho *các số nguyên*, chứ không phải hàm băm của chính đối tượng lớp `int`. Hai là tốc độ, như phần dưới đây.

Bên dưới, mỗi kiểu trong CPython là một struct C tên `PyTypeObject`. Struct này có các **slot**, những con trỏ hàm C cho từng giao thức: `tp_hash`, `tp_richcompare`, `tp_iter`, và các nhóm con như `tp_as_number->nb_add`, `tp_as_sequence->sq_length`, `tp_as_mapping->mp_subscript`. Hàm `len()` viết bằng C gọi `PyObject_Size()`, hàm này đọc thẳng slot `sq_length` hoặc `mp_length` của kiểu. Không có tra từ điển nào. Với `list`, slot đó trỏ thẳng tới hàm C trả về độ dài đã lưu sẵn.

Khi bạn viết lớp Python có `def __len__`, CPython vẫn điền slot `sq_length` của lớp đó, nhưng bằng một hàm C trung gian (`slot_sq_length` trong `Objects/typeobject.c`). Hàm này tra `__len__` trên kiểu, gọi hàm Python, rồi kiểm tra kết quả là số nguyên không âm. Dòng 6 nhìn thấy hai phía của cầu nối: `list.__len__` là một `wrapper_descriptor` (bọc slot C để Python gọi được), còn `Hop.__len__` là một `function` Python thuần mà slot sẽ gọi tới.

**Dòng 2: cú pháp thành bytecode.** `a + b` biên dịch thành một chỉ thị `BINARY_OP` với đối số `+`. `x[0]` cũng là `BINARY_OP`, với đối số `[]`: trên 3.15, phép lấy phần tử theo chỉ số dùng chung chỉ thị với các toán tử hai ngôi; Python 3.11 vẫn còn chỉ thị riêng `BINARY_SUBSCR`. Còn `len(x)` thì *không* có chỉ thị riêng; nó là một lời gọi hàm bình thường: `LOAD_NAME len` rồi `CALL`.

**Dòng 3: thứ tự `__add__` và `__radd__`.** Với `a + b`, CPython (hàm `binary_op1` trong `Objects/abstract.c`) làm như sau. Bình thường thì thử slot của vế trái trước; nếu trả về `NotImplemented` thì thử phương thức phản chiếu của vế phải. `Trai() + Phai()` theo đúng thứ tự đó. Nhưng có một ngoại lệ: nếu kiểu của vế phải là **lớp con** của kiểu vế trái và ghi đè phương thức phản chiếu, nó được thử *trước*. `Trai() + PhaiCon()` gọi `PhaiCon.__radd__` dù `PhaiCon` cũng có `__add__` và `Trai` đứng bên trái. Quy tắc này cho phép lớp con chuyên biệt hóa phép toán với lớp cha. Ví dụ, một lớp con của `TienVND` có quy đổi tiền tệ sẽ được quyền quyết định kết quả của `TienVND(...) + TienQuyDoi(...)`.

**Dòng 4: giá của một dunder.** Gọi `xs.__len__()` tường minh chậm hơn `len(xs)`. Đường đi của `xs.__len__()` là: tra thuộc tính `__len__` trên kiểu `list`, tìm thấy `wrapper_descriptor`, tạo đối tượng phương thức gắn với `xs`, gọi nó, và nó mới gọi slot C. Còn `len(xs)` gọi thẳng slot. Chênh lệch trên máy tác giả lớn và ổn định qua nhiều lần đo, nên ví dụ chỉ in `True`/`False` thay vì một con số dễ dao động. Dòng thứ hai: `len(h)` với `h` là lớp Python cũng chậm hơn hẳn `len(xs)`, vì đi qua hàm trung gian `slot_sq_length` và một lời gọi hàm Python đầy đủ. Một phương thức dunder viết bằng Python *luôn* đắt hơn phiên bản C của kiểu có sẵn. Ở một vòng lặp 2,4 triệu lần, khác biệt đó cộng dồn thành giây.

**Dòng 5: trình thông dịch tự chuyên biệt hóa.** Từ Python 3.11 (PEP 659), CPython theo dõi kiểu thực tế đi qua mỗi chỉ thị và thay chỉ thị tổng quát bằng phiên bản chuyên biệt sau vài lần chạy. Sau 100 lần gọi `cong(1, 2)`, chỉ thị `BINARY_OP` đã thành `BINARY_OP_ADD_INT`: cộng thẳng hai số nguyên nhỏ, bỏ qua mọi bước tra slot. Hàm `cong_tien` với hai đối tượng `Tien` thì vẫn là `BINARY_OP` tổng quát, vì không có phiên bản chuyên biệt nào cho "gọi `__add__` viết bằng Python". Chương 18 sẽ đi sâu vào cơ chế này.

Ba hệ quả thực tế cho Sổ nhỏ:

- Kiểu giá trị như `TienVND` rất đáng giá ở *ranh giới* (đầu vào, đầu ra, API giữa các module), nơi tính đúng quan trọng hơn vài micro giây.
- Trong vòng lặp nóng xử lý 2,4 triệu dòng, cộng `int` trần nhanh hơn nhiều so với cộng `TienVND`. Cách làm hợp lý là cộng số nguyên bên trong rồi gói kết quả cuối cùng thành `TienVND`. Chương 21 sẽ đo điều này trên dữ liệu thật.
- Đừng gọi dunder trực tiếp (`x.__len__()`, `a.__add__(b)`) trong code thường: vừa chậm hơn, vừa bỏ qua logic `NotImplemented` và thứ tự phản chiếu mà toán tử thật xử lý cho bạn.

Một chi tiết cuối về hash số: CPython băm số nguyên và số thực theo modulo số nguyên tố Mersenne 2^61 − 1 trên máy 64 bit (`sys.hash_info.modulus`), được thiết kế sao cho `int`, `float`, `Fraction`, `Decimal` có giá trị bằng nhau thì cho cùng hash. Điều đó giải thích dòng 6 của ví dụ băm:

```pycon
>>> import sys
>>> sys.hash_info.modulus == 2**61 - 1
True
>>> hash(2**61 - 1), hash(2**61)
(0, 1)
```

## Lỗi thường gặp

**Định nghĩa `__eq__` mà quên `__hash__`.** Lớp thành không băm được; lỗi xuất hiện xa nơi định nghĩa, lúc ai đó cho đối tượng vào `set`. Nếu đối tượng là giá trị bất biến, dùng `@dataclass(frozen=True)`; nếu là thực thể có thể sửa, hãy chấp nhận nó không băm được.

**Hash dựa trên trường sửa được.** Phần tử "mất tích" trong `dict`/`set` mà không có lỗi nào. Hash chỉ dựa trên trường bất biến.

**Trả về `False` thay vì `NotImplemented`.** Chặn mất cơ hội của vế phải; với `<` còn biến lỗi `TypeError` có ích thành kết quả sai.

**Ném `TypeError` thay vì trả về `NotImplemented`.** Ngược lại với lỗi trên: phép toán phản chiếu của kiểu kia không bao giờ được thử.

**Nhầm `NotImplemented` với `NotImplementedError`.** Cái thứ nhất là giá trị trả về của phép toán nhị phân; cái thứ hai là ngoại lệ cho phương thức trừu tượng chưa cài đặt. `raise NotImplemented` là lỗi.

**`__repr__` trả về thứ không phải chuỗi, hoặc ném lỗi.** Debugger và log sẽ ngã ở đúng lúc bạn cần chúng nhất. Giữ `__repr__` đơn giản, không truy cập mạng hay cơ sở dữ liệu.

**Kế thừa `dict` hoặc `list` để tùy biến hành vi.** `dict.update()` và `dict(**kw)` không gọi `__setitem__` ghi đè của bạn. Dùng `collections.abc.MutableMapping` hoặc `collections.UserDict`.

**Gắn dunder vào đối tượng thay vì lớp.** `obj.__len__ = ...` không ảnh hưởng tới `len(obj)`.

**`__len__` trả về số âm hoặc không phải `int`.** `len()` ném `ValueError` hoặc `TypeError`; slot trung gian kiểm tra điều đó.

## Bài tập

1. Thêm vào `TienVND` các phương thức `__neg__`, `__sub__`, `__rsub__` và `__floordiv__` (chia đều một khoản tiền cho `n` cửa hàng, trả về `TienVND`). Đảm bảo `TienVND(10) - 3` ném `TypeError`.
2. Thêm `__format__` hỗ trợ đặc tả riêng: `f"{tien:k}"` in theo nghìn đồng (`45k`), `f"{tien:tr}"` in theo triệu (`1,25 tr`), còn lại ủy quyền cho định dạng chuỗi như cũ.
3. Viết lớp `TonKho(MutableMapping[str, int])` lưu số lượng tồn theo mã hàng, từ chối số âm trong `__setitem__`. Kiểm tra rằng `update()`, `setdefault()` (phương thức mixin) cũng bị chặn số âm. Thử lại với lớp kế thừa `dict` và giải thích khác biệt.
4. Viết lớp `BoTinhThue` có `__call__` và `__repr__`, cấu hình thuế suất lúc khởi tạo. Dùng nó làm đối số `key` hoặc trong `map()`.
5. Viết hai lớp `Vnd` và `Usd` với tỉ giá cố định, sao cho `Vnd(25000) == Usd(1)` là `True` theo cả hai chiều, và giữ đúng hợp đồng băm. Gợi ý: hash phải tính từ giá trị đã quy về một đơn vị chung.
6. **Thử thách.** Viết lớp `SoCaiLon` cài đặt giao thức `Sequence` trên một file CSV lớn mà *không* nạp hết vào bộ nhớ: lưu vị trí byte bắt đầu của mỗi dòng (một mảng `array('q')`), `__getitem__` dùng `seek` để đọc đúng một dòng. Đo `sys.getsizeof` của mảng vị trí so với list các đối tượng `GiaoDich` cho 100.000 dòng sinh ngẫu nhiên (seed cố định).

*Gợi ý:* bài 5: quy cả hai về đồng, `hash(self.so_dong)`; `__eq__` của mỗi lớp xử lý cả lớp kia. Bài 6: mở file ở chế độ nhị phân để `tell()` trả về vị trí byte chính xác.

## Tóm tắt

- Mô hình dữ liệu là hợp đồng giữa cú pháp và phương thức dunder: `len(x)` gọi `__len__`, `a + b` gọi `__add__`/`__radd__`, `x[i]` gọi `__getitem__`. Định nghĩa dunder, hiếm khi gọi trực tiếp.
- `__repr__` cho lập trình viên, `__str__` cho người dùng, `__format__` cho f-string.
- Phép toán và so sánh trả về `NotImplemented` khi không hỗ trợ kiểu kia, để Python thử phía bên kia; `functools.total_ordering` sinh phép so sánh còn thiếu.
- Hợp đồng băm: `a == b` thì `hash(a) == hash(b)`. Định nghĩa `__eq__` làm `__hash__` thành `None`; hash phải dựa trên dữ liệu bất biến. `@dataclass(frozen=True)` lo cả hai.
- `__radd__` là điều kiện để `sum()` chạy với kiểu tự viết.
- Container chỉ cần `__len__` và `__getitem__`; `__contains__` cho phép `in` nhanh; kế thừa `collections.abc` để có phương thức mixin, thay vì kế thừa `list`/`dict`.
- CPython tra dunder trên kiểu, qua các slot C của `PyTypeObject`; dunder viết bằng Python đi qua hàm trung gian và không được chuyên biệt hóa như kiểu có sẵn, nên đắt hơn trong vòng lặp nóng.

Lan sửa `GiaoDich` thành dataclass frozen, chạy lại: hơn ba nghìn dòng trùng bị loại, con số khớp với Hoa Mai. Báo cáo vẫn chạy 40 phút. Nhưng giờ nó chạy *đúng* 40 phút. Chương sau, cô bắt đầu đo xem 40 phút đó đi đâu, bằng một công cụ nhỏ mà cô sẽ dùng khắp nơi: decorator.
