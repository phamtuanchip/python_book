---
chapter: 9
title: "Lớp và đối tượng"
part: 2
code: code/chapter-09
---

# Chương 9. Lớp và đối tượng

## Mục tiêu

Tới chương trước, công cụ của Lan đã được tách thành module và package. Nhưng bên trong mỗi module, dữ liệu vẫn đi lại dưới dạng `dict` rời rạc: một giao dịch là `{"txn_id": ..., "amount_vnd": ...}`, một báo cáo là một `dict` khác lồng bên trong. Chương này dạy cách gói dữ liệu và hành vi đi kèm nó vào một **lớp** (class). Đọc xong chương, bạn sẽ:

- viết được class với `__init__`, phương thức, `__repr__`; phân biệt thuộc tính lớp và thuộc tính đối tượng, và biết chúng thật sự nằm ở đâu;
- dùng kế thừa và mixin đúng chỗ, hiểu `super()` đi theo **MRO** chứ không phải "gọi lớp cha";
- giữ bất biến của dữ liệu bằng `property`, viết hàm tạo thay thế bằng `classmethod`;
- dùng `dataclass` và `enum` để viết ít code hơn mà an toàn hơn;
- đo được một đối tượng tốn bao nhiêu byte, vì sao `__slots__` tiết kiệm, và chuyện gì xảy ra bên dưới mỗi lần bạn viết `a.x`.

Người đến từ Java hay C# sẽ thấy nhiều thứ quen, nhưng cũng sẽ thấy Python làm khác ở những chỗ cốt lõi: không có `private`, phương thức chỉ là hàm, và thuộc tính được tra cứu lúc chạy qua một chuỗi quy tắc mà chúng ta sẽ mổ xẻ ở Góc chuyên sâu.

## Câu chuyện: chữ "amout" giá 45.000 đồng

Giữa tháng 4/2026, chị Hà nhắn vào nhóm chung: "Báo cáo tuần này của Hoa Mai thiếu đúng một khoản 45.000 đồng ở cửa hàng số 3. Ai xem giúp chị?"

Lan mở script. Sau ba tuần, `tong_doanh_thu.py` đã thành một package nhỏ với bốn module, và mỗi module đều nhận, sửa rồi trả về những `dict` giao dịch. Cô lần theo dòng chảy dữ liệu gần một tiếng trước khi thấy dòng này trong hàm gộp khuyến mãi mà chính cô viết hôm thứ Hai:

```python
tien = gd.get("amout_vnd", 0)
```

Thiếu một chữ "n". `dict.get` không báo lỗi, chỉ lặng lẽ trả về giá trị mặc định 0. Một giao dịch 45.000 đồng biến thành 0 đồng, và báo cáo vẫn chạy xanh.

Anh Quân đứng sau lưng Lan từ lúc nào, cầm cốc trà.

— Lỗi này không phải do em cẩu thả đâu, — anh nói. — Nó do cách biểu diễn dữ liệu. Một cái `dict` thì cái gì cũng chứa được, nên nó không bao giờ phản đối. Em cần một thứ biết mình là gì: có những trường nào, trường nào kiểu gì, giá trị nào là vô lý.

— Một cái class ạ?

— Một cái class. Nhưng đừng viết class kiểu Java, ba trang getter setter. Python có cách gọn hơn. Và lúc nào rảnh, anh sẽ cho em xem một đối tượng Python thật ra là gì ở bên dưới. Nó không bí ẩn như em nghĩ.

## Kiến thức

### 1. Class đầu tiên: dữ liệu và hành vi đi cùng nhau

Một class là bản thiết kế; mỗi đối tượng (object, hay *instance*) là một vật được làm từ bản thiết kế đó. Trong Python, định nghĩa class rất ngắn:

{{py:chapter-09/lop_giao_dich_co_ban}}

{{out:chapter-09/lop_giao_dich_co_ban}}

Hãy đọc kỹ từng phần.

`__init__` là phương thức khởi tạo. Khi chúng ta viết `GiaoDich("A001", ...)`, Python tạo một đối tượng rỗng rồi gọi `__init__` với đối tượng đó làm tham số đầu tiên. Theo quy ước, tham số đầu tiên tên là `self`. Đó không phải từ khóa; chỉ là quy ước mạnh tới mức không ai dám phá. Người quen Java hãy để ý: không có `this` ngầm định. Mọi lần truy cập thuộc tính đều phải viết rõ `self.ma`, và chính sự tường minh này làm code Python dễ đọc hơn khi lớp lớn lên.

`__repr__` quyết định đối tượng hiện ra thế nào khi in hoặc khi xem trong debugger. Thiếu nó, chúng ta chỉ thấy `<__main__.GiaoDich object at 0x...>`, một dòng vô dụng khi đọc log lúc hai giờ sáng. Một `__repr__` tốt nên cho đủ thông tin để nhận ra đối tượng, và lý tưởng là trông giống biểu thức tạo ra nó.

Dòng "gọi qua lớp" cho thấy một sự thật nền tảng: **phương thức chỉ là hàm được định nghĩa bên trong lớp**. `GiaoDich.thang` là một `function` bình thường, nhận `self` như mọi tham số khác. Khi chúng ta lấy `a1.thang`, Python trả về một đối tượng `method` đã "gắn" sẵn `a1` vào vị trí `self`. Vì thế `a1.thang()` và `GiaoDich.thang(a1)` cho cùng kết quả. Cơ chế gắn này là một **descriptor**, và nó sẽ quay lại ở Góc chuyên sâu.

**Thuộc tính lớp và thuộc tính đối tượng.** `don_vi_tien = "VND"` khai báo ngay trong thân lớp là thuộc tính lớp: nó nằm trong `GiaoDich.__dict__`, dùng chung cho mọi đối tượng. Còn `self.ma = ma` trong `__init__` tạo thuộc tính đối tượng, nằm trong `vars(a1)`, tức `a1.__dict__`. Khi đọc `a1.don_vi_tien`, Python tìm trong đối tượng trước, không thấy thì tìm lên lớp. Khi *gán* `a2.don_vi_tien = "USD"`, Python không sửa lớp mà tạo một thuộc tính mới trong `a2`, che khuất thuộc tính lớp. Output cho thấy `a1` và lớp vẫn là `VND`.

Quy tắc này có một cái bẫy kinh điển: đừng dùng thuộc tính lớp kiểu có thể thay đổi (list, dict) làm "giá trị mặc định" cho từng đối tượng. `class Gio: hang = []` rồi `self.hang.append(...)` sẽ làm mọi giỏ hàng dùng chung một list, vì `append` sửa đối tượng chứ không gán. Mục Lỗi thường gặp có ví dụ.

Cuối cùng, dòng `AttributeError` trả lời câu chuyện của Lan. Đọc một thuộc tính gõ sai trên đối tượng thì Python báo lỗi ngay tại dòng sai, thay vì trả về 0 âm thầm như `dict.get`. Đây là lợi ích đầu tiên, và rẻ nhất, của việc chuyển từ dict sang class. Khi traceback được in đầy đủ, Python từ 3.10 còn gợi ý "Did you mean: 'so_tien'?". Chương 14 sẽ đi xa hơn: với type hint, công cụ như mypy bắt lỗi gõ sai này *trước khi chạy*.

> **Lưu ý:** Python không có `private`. Quy ước là tiền tố một gạch dưới `_ten` nghĩa là "nội bộ, đừng đụng vào". Hai gạch dưới `__ten` kích hoạt *name mangling* (đổi tên thành `_Lop__ten`) để tránh đụng tên giữa lớp cha và lớp con, không phải để giấu. Người Python nói "chúng ta đều là người lớn cả".

### 2. Kế thừa, mixin và MRO

Sau khi chuyển sang class, Lan có hai bộ nhập: một cho CSV của Hoa Mai, một cho file Excel xuất ra CSV của một nhà sách nhỏ. Phần lớn logic giống nhau, chỉ khác bước đọc thô. Đây là chỗ kế thừa phát huy tác dụng: lớp cơ sở định nghĩa khung các bước, lớp con chỉ ghi đè bước khác biệt.

{{py:chapter-09/lop_ke_thua_mro}}

{{out:chapter-09/lop_ke_thua_mro}}

`BoNhap.nhap` gọi `self.doc_tho` và `self.chuan_hoa`. Vì `self` là đối tượng của lớp con, Python tìm `doc_tho` từ lớp con trở lên, nên `BoNhapCsv.doc_tho` được dùng. Khuôn mẫu này có tên là *template method*: lớp cha nắm quy trình, lớp con điền chi tiết.

Phần đáng chú ý hơn là hai **mixin**. `GhiVetMixin` và `BoLocAmMixin` không phải bộ nhập; một mình chúng vô nghĩa. Chúng chỉ thêm một lớp hành vi bọc quanh `chuan_hoa`. Lớp `BoNhapHoaMai` ghép cả ba lại mà thân lớp trống trơn.

Hãy nhìn dòng MRO trong output: `BoNhapHoaMai -> GhiVetMixin -> BoLocAmMixin -> BoNhapCsv -> BoNhap -> object`. MRO (*method resolution order*) là thứ tự Python tìm phương thức và thuộc tính. Python tính nó bằng thuật toán **C3 linearization**, đảm bảo hai điều: lớp con luôn đứng trước lớp cha, và thứ tự các lớp cha trong khai báo được giữ nguyên.

Bây giờ đọc lại các dòng ghi vết. Trong `GhiVetMixin`, `super().chuan_hoa(dong)` **không** gọi lớp cha của `GhiVetMixin` (lớp cha của nó là `object`, vốn không có `chuan_hoa`). Nó gọi lớp *kế tiếp trong MRO của đối tượng đang chạy*, tức `BoLocAmMixin`. Tới lượt `BoLocAmMixin`, `super()` lại trỏ tới `BoNhapCsv`, rồi tới `BoNhap`. Đây là khác biệt lớn nhất so với Java: `super()` là "người tiếp theo trong hàng", và hàng đó phụ thuộc vào lớp cụ thể của `self`. Nhờ vậy các mixin xếp chồng lên nhau được mà không cần biết về nhau, miễn mỗi lớp đều gọi `super()`.

Dòng cuối output là C3 từ chối một thứ tự mâu thuẫn. `class Z(X, Y)` yêu cầu X đứng trước Y, nhưng Y là lớp con của X nên Y phải đứng trước X. Không có thứ tự nào thỏa cả hai, nên Python báo `TypeError` ngay lúc định nghĩa lớp, không đợi tới lúc gọi phương thức.

**Khi nào không nên kế thừa.** Kế thừa tạo ràng buộc chặt nhất có thể giữa hai lớp: lớp con phụ thuộc vào chi tiết nội bộ của lớp cha. Nếu bạn kế thừa chỉ để "dùng lại vài hàm", hãy cân nhắc *composition*: cho đối tượng giữ một đối tượng khác và gọi nó. Một `BaoCao` không nên kế thừa `BoNhapCsv` chỉ vì cần đọc CSV; nó nên nhận một bộ nhập qua tham số. Anh Quân có câu cửa miệng: "Kế thừa khi có quan hệ *là một*, composition khi có quan hệ *có một*. Khi phân vân, chọn composition." Chương 14 giới thiệu `Protocol`, cách Python mô tả "thứ gì có phương thức `nhap`" mà không cần kế thừa chung một lớp cha.

### 3. property, classmethod, staticmethod: giữ bất biến

Class đầu tiên của Lan vẫn có lỗ hổng: không gì ngăn ai đó viết `gd.so_tien = -5` hoặc `gd.so_tien = 45000.0`. Chương 3 đã kể vì sao tiền không được là `float`. Lập trình viên Java sẽ phản xạ viết `get_so_tien()` và `set_so_tien()`. Trong Python, chúng ta bắt đầu bằng thuộc tính công khai đơn giản, và chỉ khi cần kiểm tra mới đổi nó thành `property`, **mà không phải sửa code gọi**.

{{py:chapter-09/lop_property_classmethod}}

{{out:chapter-09/lop_property_classmethod}}

`@property` biến phương thức `so_tien` thành một thuộc tính "ảo": đọc `g.so_tien` thì gọi getter, gán `g.so_tien = x` thì gọi setter. Giá trị thật cất trong `self._so_tien`. Điểm tinh tế: trong `__init__`, dòng `self.so_tien = so_tien` cũng đi qua setter, nên đối tượng được kiểm tra ngay từ lúc sinh ra. Ba lần gán sai trong output đều bị chặn, kể cả `True`, vì trong Python `bool` là lớp con của `int` (`True == 1`), một cái bẫy mà setter phải xử lý riêng.

`@classmethod` nhận lớp (`cls`) thay vì đối tượng làm tham số đầu. Công dụng phổ biến nhất là **hàm tạo thay thế**: `GiaoDich.from_row(row)` đọc một dòng CSV và trả về đối tượng. Thư viện chuẩn dùng khuôn này khắp nơi: `date.fromisoformat`, `dict.fromkeys`, `datetime.now`. Vì `cls` là lớp thực tế được gọi, `GiaoDichHoaMai.from_row(...)` trả về đúng một `GiaoDichHoaMai`, như output xác nhận. Nếu viết cứng `GiaoDich(...)` bên trong, lớp con sẽ nhận về sai kiểu.

`@staticmethod` không nhận cả `self` lẫn `cls`. Nó chỉ là một hàm bình thường được đặt trong lớp vì về mặt ý nghĩa nó thuộc về đó. `doc_so_tien` chuyển "45.000" thành 45000; nó cũng có thể là hàm cấp module. Nhiều người Python thích hàm cấp module hơn. Cả hai đều ổn.

`@cached_property` (trong `functools`) tính giá trị một lần, lần đầu được đọc, rồi cất thẳng vào `__dict__` của đối tượng. Output in "(tính khoa_bao_cao...)" đúng một lần. Lần đọc thứ hai không gọi hàm nữa vì Python tìm thấy giá trị trong `__dict__` trước. Lý do tại sao "tìm thấy trước" sẽ rõ ở Góc chuyên sâu. Dòng cuối cho thấy `property` thật ra là một đối tượng kiểu `property` nằm trong `GiaoDich.__dict__`. Nó là descriptor, cùng họ với function và `cached_property`.

> **Lưu ý:** đừng biến mọi thuộc tính thành property "cho chắc". Property không có logic chỉ làm code dài hơn và chậm hơn một chút. Bắt đầu bằng thuộc tính thường; Python cho phép đổi sang property sau mà không làm vỡ ai.

### 4. dataclass và enum: viết ít, sai ít

Viết tay `__init__`, `__repr__`, `__eq__` cho mỗi lớp dữ liệu là việc lặp lại và dễ sai: thêm một trường mà quên cập nhật `__eq__` là lỗi kinh điển. Module `dataclasses` (từ Python 3.7, PEP 557) sinh các phương thức đó từ khai báo trường có type hint. `enum` cho chúng ta tập giá trị đóng, như danh sách nhóm hàng.

{{py:chapter-09/lop_dataclass_enum}}

{{out:chapter-09/lop_dataclass_enum}}

Từng tham số của `@dataclass` có ý nghĩa riêng:

- `frozen=True` cấm gán lại trường sau khi tạo. Output cho thấy `FrozenInstanceError`. Muốn "sửa", dùng `dataclasses.replace`, nó tạo bản mới và để bản gốc nguyên vẹn. Dữ liệu bất biến dễ suy luận hơn hẳn: một giao dịch đã nhập thì không ai lén đổi số tiền giữa chừng. Đối tượng frozen còn hash được, nên làm khóa dict hoặc phần tử set được, rất tiện để chống nhập trùng ở Chương 22.
- `slots=True` (từ Python 3.10) sinh `__slots__`, bỏ `__dict__` của từng đối tượng. Dòng cuối output xác nhận `có __dict__? False`. Mục 5 đo xem nó tiết kiệm bao nhiêu.
- `order=True` sinh `<`, `<=`, `>`, `>=` so sánh theo thứ tự trường. Chúng ta đặt `ngay` trước `ma` và gắn `compare=False` cho hai trường còn lại, nên `sorted(ds)` sắp theo ngày rồi theo mã.

`__post_init__` chạy ngay sau `__init__` được sinh ra. Đây là chỗ đặt kiểm tra bất biến. Với frozen dataclass, `__post_init__` chỉ nên kiểm tra; muốn gán trường thì phải dùng `object.__setattr__`, một dấu hiệu bạn nên cân nhắc lại thiết kế.

`field(default_factory=list)` giải quyết cái bẫy kinh điển nhất của Python: giá trị mặc định kiểu có thể thay đổi. Nếu viết `giao_dich: list = []`, `dataclass` sẽ từ chối ngay (`ValueError: mutable default`) để bảo vệ chúng ta. `default_factory` gọi `list()` cho mỗi đối tượng mới, nên output in `False` cho câu hỏi "hai báo cáo rỗng dùng chung list?".

`StrEnum` (từ Python 3.11) là enum mà mỗi thành viên cũng là `str`. Vì thế `NhomHang.SACH == "Sách"` là `True`, tiện khi ghi ra CSV hay JSON. `NhomHang("Sách")` tra ngược từ giá trị ra thành viên, và trả về *đúng* đối tượng singleton `NhomHang.SACH` (phép `is` cho `True`). Quan trọng hơn: `NhomHang("Sach")` thiếu dấu bị từ chối bằng `ValueError`. Lỗi NFC/NFD và gõ thiếu dấu ở Chương 4 giờ bị chặn ở biên, thay vì sinh ra một nhóm hàng "Sach" ma trong báo cáo.

Cuối cùng, `dataclass` tự sinh `__match_args__`, nên câu lệnh `match` của Chương 5 hoạt động trực tiếp với pattern lớp: `case GiaoDich(nhom=NhomHang.SACH, so_tien=t) if t >= 40_000`. Chúng ta vừa kiểm tra kiểu, vừa so một trường với hằng enum, vừa trích một trường ra biến, trong một dòng.

**Khi nào không dùng dataclass.** Khi lớp chủ yếu là *hành vi* (một dịch vụ, một kết nối) chứ không phải *dữ liệu*, dataclass không giúp gì. Khi cần kiểm tra và chuyển đổi dữ liệu đầu vào phức tạp từ JSON của người ngoài, các thư viện như Pydantic hay attrs mạnh hơn; sách này chỉ dùng thư viện chuẩn nên không đi sâu, nhưng bạn nên biết chúng tồn tại. Và khi chỉ cần một bộ giá trị nhỏ không tên trường, `tuple` hoặc `typing.NamedTuple` là đủ.

### 5. Đối tượng tốn bao nhiêu bộ nhớ?

Chị Hà hỏi một câu tưởng như thừa: "Nếu Hoa Mai gửi cả năm, vài triệu giao dịch, cái class của em có làm sập máy không?" Lan không biết trả lời. Anh Quân bảo: đo đi.

{{py:chapter-09/lop_slots_bo_nho}}

{{out:chapter-09/lop_slots_bo_nho}}

Ví dụ tạo 200.000 bản ghi theo năm cách, dùng chung một chuỗi và một số nguyên cho mọi bản ghi để chỉ đo phần "vỏ" đối tượng, rồi đo bằng `tracemalloc`. Con số "byte/bản ghi" đã gồm 8 byte con trỏ trong list chứa chúng, và được làm tròn tới hàng chục. Trên máy tác giả, với Python 3.15.2:

- `dict` tốn nhiều nhất, khoảng 3 lần so với `__slots__`. Mỗi dict có bảng băm riêng, chừa chỗ trống để chèn thêm khóa.
- `class` thường tốn khoảng 1,6 lần. Lạ là nó rẻ hơn dict nhiều dù mỗi đối tượng "có `__dict__`". Góc chuyên sâu sẽ giải thích: CPython hiện đại không thật sự tạo dict cho đối tượng trừ khi bị ép.
- `__slots__` và `dataclass(slots=True)` bằng nhau: thực chất là cùng một cơ chế.
- `tuple` tốn hơn slots một chút vì mỗi tuple cũng mang header đối tượng cộng độ dài.

Hai dòng `getsizeof` nhắc chúng ta cẩn thận với `sys.getsizeof`: nó chỉ đo chính đối tượng, không đo những gì đối tượng trỏ tới. `Thuong` báo 48 byte, ít hơn `CoSlots` (56 byte), nhưng tổng thực tế lại nhiều hơn, vì phần giá trị thuộc tính của `Thuong` nằm ở một vùng nhớ đi kèm mà `getsizeof` không tính. Bài học: muốn biết chương trình tốn bao nhiêu bộ nhớ, đo bằng `tracemalloc` trên số lượng lớn, đừng cộng `getsizeof`.

`__slots__` có giá: đối tượng không nhận thêm thuộc tính ngoài danh sách (dòng `AttributeError` trong output), không có `__dict__` nên `vars()` không dùng được, và kế thừa nhiều lớp cùng có slots không rỗng sẽ xung đột. Hãy dùng nó cho lớp dữ liệu số lượng lớn, đã ổn định trường; đừng rắc nó lên mọi lớp.

## Góc chuyên sâu: `a.x` thật sự làm gì?

Một tối thứ Sáu, khi văn phòng đã vắng, Lan hỏi anh Quân câu mà cô ấp ủ cả tuần: "Python tìm `a.x` như thế nào ạ? Em thấy lúc thì từ `__dict__`, lúc thì từ lớp, lúc thì property chen vào."

Anh Quân mở một file trống và viết ví dụ dưới đây.

{{py:chapter-09/lop_tra_cuu_thuoc_tinh}}

{{out:chapter-09/lop_tra_cuu_thuoc_tinh}}

**Thứ tự tra cứu.** Khi bạn viết `a.x`, Python gọi `type(a).__getattribute__(a, "x")`. Bản mặc định trong `object`, viết bằng C (`PyObject_GenericGetAttr` trong `Objects/object.c`), làm đúng ba bước:

1. Đi dọc MRO của `type(a)` tìm `x` trong `__dict__` của từng lớp. Nếu tìm thấy một **data descriptor** (đối tượng có `__get__` *và* `__set__` hoặc `__delete__`), gọi `__get__` của nó và trả về ngay.
2. Nếu không, tìm trong `a.__dict__`. Thấy thì trả về.
3. Nếu không, quay lại thứ đã tìm thấy ở bước 1: nếu là **non-data descriptor** (chỉ có `__get__`), gọi `__get__`; nếu là giá trị thường, trả về nó. Không có gì thì gọi `__getattr__` nếu lớp định nghĩa, cuối cùng ném `AttributeError`.

Output khớp từng bước. `m.a` trả về "từ data descriptor" dù `m.__dict__` có khóa `a`: data descriptor thắng. `m.b` và `m.c` trả về "từ __dict__": đối tượng thắng non-data descriptor và thuộc tính lớp.

Bây giờ mọi thứ ở các mục trên đã có lời giải thích chung:

- `property` có cả `__get__` và `__set__` (setter chưa định nghĩa thì `__set__` ném lỗi), nên nó là data descriptor. Không thể "che" property bằng cách nhét giá trị vào `__dict__`.
- `function` chỉ có `__get__`, nên là non-data descriptor. `__get__` của nó chính là thứ tạo ra bound `method` gắn sẵn `self`. Vì nó thua `__dict__` đối tượng, bạn có thể gán `a.thang = lambda: ...` để che một phương thức trên riêng đối tượng đó (đừng làm vậy trong code thật).
- `cached_property` chỉ có `__get__`. Lần đầu nó tính và ghi vào `__dict__`; từ lần hai, bước 2 tìm thấy trong `__dict__` trước, descriptor không bao giờ được gọi lại. Đó là lý do nó nhanh, và cũng là lý do nó *không dùng được* với `__slots__` không có `__dict__`.
- Mỗi tên trong `__slots__` trở thành một `member_descriptor` (output ví dụ trước: `CoSlots.ma là: member_descriptor`), một data descriptor đọc ghi thẳng vào một ô có offset cố định trong đối tượng C. Không có bảng băm nào cả.

Chương 17 sẽ dùng chính cơ chế này để tự viết descriptor kiểm tra dữ liệu, thay cho hàng chục property lặp lại.

**Vậy mà vẫn nhanh.** Ba bước tra cứu trên nghe tốn kém: mỗi `a.x` có thể đi qua vài `__dict__`. Từ Python 3.11, interpreter **chuyên biệt hóa thích ứng** (*specializing adaptive interpreter*, PEP 659) quan sát từng lệnh bytecode lúc chạy. Sau vài lần thấy `o.x` luôn rơi vào cùng một kiểu, nó thay lệnh `LOAD_ATTR` chung bằng một biến thể chuyên biệt, kèm phép kiểm tra nhanh "kiểu và phiên bản kiểu vẫn như cũ chứ?". Output cho thấy hai biến thể khác nhau:

- Với `Thuong`: `LOAD_ATTR_INSTANCE_VALUE`, đọc thẳng từ mảng giá trị gắn trong đối tượng theo chỉ số đã ghi nhớ.
- Với `CoSlots`: `LOAD_ATTR_SLOT`, đọc ở offset cố định của slot.

Trước khi hàm được chạy nóng, bytecode chỉ có `LOAD_ATTR` chung chung. Nếu kiểu thay đổi (ví dụ ai đó gán thêm thuộc tính vào lớp), phép kiểm tra phiên bản thất bại và lệnh quay về dạng chung, rồi có thể chuyên biệt hóa lại. Chương 18 đào sâu cơ chế này cùng với JIT.

**Còn `__dict__` "ảo" thì sao?** Tên `LOAD_ATTR_INSTANCE_VALUE` hé lộ bí mật của mục 5. Từ Python 3.3, PEP 412 cho các đối tượng cùng lớp **chia sẻ chung bảng khóa** (*key-sharing dictionary*): khóa "ma", "ngay", "so_tien" chỉ lưu một lần ở lớp, mỗi đối tượng chỉ giữ mảng giá trị. Các bản CPython về sau đi thêm một bước: mảng giá trị được đặt *liền ngay trước* đối tượng (inline values), và dict thật chỉ được tạo khi có ai đó hỏi tới `__dict__` hoặc khi đối tượng có quá nhiều thuộc tính khác thường. Dòng cuối của ví dụ bộ nhớ, "dict thuộc tính khi bị hỏi tới: 96 byte", là lúc `vars(t)` ép CPython vật chất hóa dict đó. Vì vậy class thường chỉ tốn khoảng 1,6 lần slots chứ không phải 3 lần như dict. Mẹo nhỏ rút ra: hãy gán *mọi* thuộc tính trong `__init__`, theo cùng một thứ tự. Đối tượng nào được gán thêm thuộc tính lạ ở ngoài `__init__` có thể làm hỏng việc chia sẻ khóa và mất tối ưu.

Cách đọc mã nguồn để kiểm chứng: `Objects/object.c` (hàm `_PyObject_GenericGetAttrWithDict`), `Objects/descrobject.c` (property, member descriptor), `Python/specialize.c` (các biến thể `LOAD_ATTR_*`), trong kho https://github.com/python/cpython.

Lan ngồi im một lúc. "Vậy `self.x` trong một vòng lặp nóng, thực tế CPython chỉ làm một phép so sánh phiên bản rồi đọc một ô nhớ?"

— Khi mọi thứ ổn định thì đúng vậy, — anh Quân gật. — Python chậm ở chỗ khác, không phải ở chỗ người ta hay đổ lỗi. Đo rồi mới kết luận.

## Lỗi thường gặp

**Thuộc tính lớp kiểu có thể thay đổi.** Lỗi phổ biến nhất của người mới viết class:

```python
class GioHang:
    hang = []                 # SAI: một list cho mọi giỏ
    def them(self, x):
        self.hang.append(x)   # sửa list của lớp, không gán
```

Hai giỏ hàng sẽ thấy hàng của nhau. Khởi tạo trong `__init__` (`self.hang = []`) hoặc dùng `field(default_factory=list)` trong dataclass.

**Quên gọi `super().__init__()`.** Lớp con định nghĩa `__init__` riêng thì `__init__` của lớp cha *không* tự chạy. Thuộc tính lớp cha gán trong `__init__` sẽ không tồn tại, và lỗi chỉ lộ ra khi có ai đó đọc tới. Với mixin, mỗi lớp trong chuỗi đều phải gọi `super()`, nếu không chuỗi MRO bị cắt đứt giữa chừng.

**`__eq__` mà không có `__hash__`.** Khi bạn tự định nghĩa `__eq__`, Python đặt `__hash__ = None`, làm đối tượng không thể bỏ vào set hay làm khóa dict. Dataclass xử lý việc này theo tham số `eq` và `frozen`; viết tay thì phải tự lo. Chương 15 bàn kỹ hợp đồng giữa `__eq__` và `__hash__`.

**Biến mọi thứ thành class.** Một class chỉ có `__init__` và một phương thức thường nên là một hàm. Một class không có hành vi gì nên là dataclass hoặc NamedTuple. Lớp `Manager`, `Helper`, `Util` rỗng ruột là dấu hiệu đang viết Java bằng cú pháp Python.

**Dùng `__slots__` rồi ngạc nhiên vì `cached_property` hay `vars()` hỏng.** Cả hai cần `__dict__`. Cân nhắc trước khi thêm slots, và thêm `"__dict__"` vào slots nếu thật sự cần cả hai (lúc đó tiết kiệm cũng mất phần lớn).

**Đặt tên trường dataclass có mặc định trước trường không mặc định.** `@dataclass class A: x: int = 0; y: int` báo `TypeError: non-default argument 'y' follows default argument 'x'`, vì `__init__` sinh ra sẽ có tham số không mặc định đứng sau tham số có mặc định. Dùng `kw_only=True` (từ Python 3.10) nếu muốn tự do thứ tự.

## Bài tập

1. Viết class `CuaHang` có `ma` (số nguyên 1–38), `ten`, `thanh_pho`, với `__repr__` dễ đọc. Thử tạo cửa hàng số 39 và để `__init__` ném `ValueError`.
2. Chuyển `CuaHang` sang `@dataclass(frozen=True, slots=True)`, giữ kiểm tra trong `__post_init__`. Bỏ các cửa hàng vào một `set` và giải thích vì sao làm được.
3. Thêm `ThanhPho(StrEnum)` với ba giá trị "Hà Nội", "Hải Phòng", "Quảng Ninh". Viết hàm dùng `match` trả về vùng giao hàng của một `CuaHang`.
4. Viết mixin `ToDictMixin` có phương thức `to_dict()` trả về dict các thuộc tính, chạy được cho cả class thường lẫn class có `__slots__` (gợi ý: duyệt MRO và đọc `__slots__` của từng lớp). In MRO của lớp ghép để kiểm tra.
5. Đo lại ví dụ `lop_slots_bo_nho.py` nhưng gán thêm một thuộc tính `ghi_chu` cho mỗi đối tượng `Thuong` *sau* `__init__`, chỉ ở một nửa số đối tượng. Bộ nhớ thay đổi thế nào? Giải thích bằng key-sharing dictionary.
6. **Thử thách.** Viết descriptor `SoTienVND` dùng được như `so_tien = SoTienVND()` trong thân lớp, kiểm tra int không âm và không phải bool, lưu giá trị bằng `__set_name__` (xem trước Chương 17). Dùng `dis.get_instructions(..., adaptive=True)` để xem phép đọc thuộc tính qua descriptor của bạn được chuyên biệt hóa thành lệnh gì.

Gợi ý: (1) kiểm tra `1 <= ma <= 38` trong `__init__`. (2) frozen dataclass tự sinh `__hash__` từ các trường. (4) `getattr(type(self), "__slots__", ())` cho từng lớp trong `type(self).__mro__`, cộng thêm `vars(self)` nếu có. (5) đối tượng lệch "hình dạng" có thể mất inline values; đo rồi so. (6) descriptor tự viết bằng Python thường được chuyên biệt hóa thành một biến thể gọi `__get__` bằng Python; tên cụ thể đọc từ output của bạn.

## Tóm tắt

- Class gói dữ liệu và hành vi; phương thức chỉ là hàm trong lớp, `self` được gắn bởi cơ chế descriptor. Đọc thuộc tính sai tên thì lỗi ngay, khác với `dict.get` lặng lẽ.
- Thuộc tính lớp dùng chung, thuộc tính đối tượng riêng; gán qua đối tượng tạo bản che. Cẩn thận với thuộc tính lớp kiểu có thể thay đổi.
- `super()` đi theo MRO (C3) của đối tượng đang chạy, giúp mixin xếp chồng. Ưu tiên composition khi phân vân.
- `property` giữ bất biến mà không đổi giao diện; `classmethod` làm hàm tạo thay thế; `cached_property` tính một lần.
- `dataclass` (frozen, slots, order, `default_factory`, `__post_init__`) và `StrEnum` cho lớp dữ liệu ngắn, an toàn, dùng được với `match`.
- Trên Python 3.15.2 (máy tác giả): dict tốn khoảng 3 lần, class thường khoảng 1,6 lần so với `__slots__`. Đo bằng `tracemalloc`, không cộng `getsizeof`.
- Thứ tự tra cứu: data descriptor → `__dict__` đối tượng → non-data descriptor/thuộc tính lớp → `__getattr__`. Interpreter chuyên biệt hóa (PEP 659) biến `LOAD_ATTR` thành `LOAD_ATTR_INSTANCE_VALUE`, `LOAD_ATTR_SLOT`... khi kiểu ổn định.

Chương 10 quay lại với chị Hà và một file dữ liệu có ngày 31 tháng 2. Những class chúng ta vừa viết sẽ bắt đầu ném ngoại lệ, và chúng ta cần học cách để chúng ném *đúng* ngoại lệ, với đủ thông tin.
