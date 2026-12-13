---
chapter: 3
title: "Tên, đối tượng và các kiểu cơ bản"
part: 1
code: code/chapter-03
---

# Chương 3. Tên, đối tượng và các kiểu cơ bản

## Mục tiêu

Chương này dạy những thứ nhỏ nhất của Python: một con số, một giá trị đúng/sai, một "không có gì". Nhưng nhỏ không có nghĩa là đơn giản. Hai lỗi đắt giá nhất trong phần mềm tài chính, tiền lệch vì số thực và dữ liệu bị sửa ngầm qua một cái tên khác, đều bắt nguồn từ đây. Đọc xong chương, bạn sẽ:

- hiểu mô hình "tên gắn vào đối tượng" của Python, phân biệt `is` với `==`, đối tượng thay đổi được (mutable) với bất biến (immutable);
- biết vì sao Python là ngôn ngữ kiểu động nhưng **kiểu mạnh**, và chuyển đổi kiểu ở đâu cho đúng;
- dùng thành thạo `int` (không bao giờ tràn), hiểu `float` theo IEEE 754 và vì sao `0.1 + 0.2 != 0.3`;
- tính tiền đúng bằng `Decimal`, chọn được quy tắc làm tròn theo nghiệp vụ;
- dùng `None`, giá trị "truthy/falsy", và `sentinel` (từ Python 3.15, PEP 661) khi `None` cũng là dữ liệu hợp lệ;
- ở Góc chuyên sâu, biết một số nguyên tốn bao nhiêu byte trong CPython, bộ đếm tham chiếu hoạt động thế nào, và "đối tượng bất tử" là gì.

## Câu chuyện: lệch một đồng

Thứ Tư tuần thứ hai, Lan nộp bản báo cáo thuế đầu tiên do script của cô tính. Hoa Mai gửi giá theo nghìn đồng, có phần lẻ: "12.5" nghĩa là 12.500 đồng. Cô đọc mỗi ô bằng `float()`, cộng lại, nhân với thuế suất, và in ra. Chị Hà đối chiếu với tổng trên hóa đơn điện tử của cửa hàng số 17: lệch đúng một đồng.

— Một đồng thì có sao đâu chị, — Lan nói.

— Một đồng trên một hóa đơn. Ba mươi tám cửa hàng, mỗi ngày vài trăm hóa đơn. Và kiểm toán không hỏi "lệch bao nhiêu", họ hỏi "vì sao lệch". — Chị Hà đặt tờ giấy xuống bàn. — Em tìm ra vì sao trước thứ Sáu nhé.

Lan mở REPL, thử từng phép tính. Cô gõ `0.1 + 0.2` và nhìn kết quả rất lâu: `0.30000000000000004`.

Cùng buổi chiều, cô phát hiện lỗi thứ hai. Để làm báo cáo riêng cho cửa hàng 17, cô viết `report = store_17` rồi thêm vài dòng điều chỉnh vào `report`. Danh sách giao dịch gốc của cửa hàng 17 cũng có thêm những dòng đó.

Anh Quân nghe kể, gật gù:

— Hai lỗi đó cùng một gốc: em đang nghĩ biến là cái hộp chứa giá trị. Trong Python, biến không phải cái hộp. Nó là cái nhãn dán lên một đối tượng. Còn `0.1` thì chưa bao giờ thực sự là không phẩy một.

## Kiến thức

### 1. Tên gắn vào đối tượng, không phải cái hộp

Trong C hay Java (với kiểu nguyên thủy), `int x = 5;` nghĩa là "dành một ô nhớ tên x, bỏ số 5 vào". Gán `y = x` là sao chép số 5 sang ô khác. Python làm khác. Mọi giá trị trong Python là một **đối tượng** (object) nằm đâu đó trong bộ nhớ. Một **tên** (name, thường gọi là biến) chỉ là cái nhãn gắn vào đối tượng. Câu lệnh `x = 5` nghĩa là "gắn nhãn `x` vào đối tượng số nguyên 5". Câu lệnh `y = x` nghĩa là "gắn thêm nhãn `y` vào **cùng đối tượng** mà `x` đang gắn". Không có gì được sao chép.

![Hai tên cùng gắn vào một list: sửa qua tên này, tên kia cũng thấy](assets/images/names.svg)

Mỗi đối tượng có ba thứ: **danh tính** (identity, không đổi suốt đời đối tượng, xem bằng `id()`), **kiểu** (type, quyết định đối tượng làm được gì), và **giá trị**. Toán tử `is` so danh tính: hai tên có gắn vào cùng một đối tượng không. Toán tử `==` so giá trị: hai đối tượng có "bằng nhau" không.

{{py:chapter-03/ten_gan_vao_doi_tuong}}

{{out:chapter-03/ten_gan_vao_doi_tuong}}

Đây chính là lỗi thứ hai của Lan. `report = store_17` không tạo danh sách mới; `report.append(30_000)` sửa đúng danh sách mà `store_17` đang gắn vào. Muốn bản sao độc lập, phải yêu cầu rõ: `store_17.copy()` (hoặc `list(store_17)`, hoặc `store_17[:]`). Sau đó `backup == store_17` là `False` vì giá trị đã khác, và `backup is store_17` cũng `False` vì là hai đối tượng.

Vì sao `total += 30_000` lại không ảnh hưởng tới `alias`? Vì `int` là kiểu **bất biến** (immutable): không có cách nào sửa giá trị của đối tượng số 70000. Phép `+=` trên số nguyên tạo đối tượng mới 100000 rồi gắn lại nhãn `total` vào đó. `alias` vẫn gắn vào 70000 cũ. Ngược lại, `list` là kiểu **thay đổi được** (mutable): `append` sửa chính đối tượng, mọi tên gắn vào nó đều thấy.

| Bất biến (immutable) | Thay đổi được (mutable) |
|---|---|
| `int`, `float`, `bool`, `Decimal`, `str`, `bytes`, `tuple`, `frozenset`, `frozendict` (từ 3.15), `None` | `list`, `dict`, `set`, `bytearray`, hầu hết đối tượng do bạn tự định nghĩa |

Quy tắc thực hành: lỗi "sửa ngầm qua tên khác" chỉ xảy ra với đối tượng thay đổi được. Khi truyền một `list` hay `dict` vào hàm, hàm nhận được *cùng đối tượng*, không phải bản sao (chương 7 sẽ quay lại). Dòng cuối của ví dụ còn cho thấy một điều nữa: cùng một tên `thing` lần lượt gắn vào `int`, `str`, rồi `None`. Kiểu thuộc về đối tượng, không thuộc về tên.

> **Lưu ý:** với người đến từ Java, mô hình này gần với biến tham chiếu (reference) của Java hơn là kiểu nguyên thủy, chỉ khác là *mọi thứ* trong Python đều là tham chiếu, kể cả số nguyên. Với người đến từ JavaScript, nó giống hệt cách `const a = []; const b = a;` hoạt động.

### 2. Kiểu động nhưng kiểu mạnh

Python là ngôn ngữ **kiểu động** (dynamically typed): tên không có kiểu, việc kiểm tra kiểu diễn ra lúc chạy. Nhưng Python cũng là ngôn ngữ **kiểu mạnh** (strongly typed): nó không tự ý đổi kiểu để phép tính "chạy được".

```pycon
>>> "45" + 5
Traceback (most recent call last):
  ...
TypeError: can only concatenate str (not "int") to str
>>> int("45") + 5
50
>>> "45" + str(5)
'455'
```

JavaScript sẽ trả `"455"` cho `"45" + 5` mà không nói gì. Python từ chối, đúng tinh thần "Errors should never pass silently" ở chương 1. Bạn phải chuyển kiểu tường minh bằng `int()`, `float()`, `str()`, `Decimal()`.

Quy tắc quan trọng nhất cho Sổ nhỏ: **chuyển kiểu ở biên**. Dữ liệu từ CSV, form web, API luôn đến dưới dạng chuỗi. Hãy chuyển sang đúng kiểu ngay khi đọc vào, kiểm tra hợp lệ tại đó, và để phần tính toán bên trong chỉ làm việc với kiểu đúng. Đừng rải `int(...)` khắp chương trình.

`int()` khá khắt khe, và đó là điều tốt. `int("45000")` được, `int("  45000\n")` cũng được (khoảng trắng hai đầu bị bỏ), `int("45_000")` được (dấu gạch dưới như trong mã nguồn). Nhưng `int("45.000")`, cách viết số kiểu Việt Nam, báo `ValueError`. Hãy để nó báo lỗi thay vì tự đoán dấu chấm là phân cách nghìn hay phần thập phân. Chương 4 sẽ xử lý định dạng số kiểu Việt Nam một cách tường minh.

Để hỏi kiểu của một đối tượng, dùng `type(x)`. Để kiểm tra trong code, dùng `isinstance(x, int)`, vì nó cũng chấp nhận lớp con. Một chi tiết bất ngờ: `bool` là lớp con của `int`, nên `isinstance(True, int)` là `True` và `True + True` bằng `2`. Đây là di sản lịch sử; đừng dựa vào nó trong code mới.

### 3. `int`: số nguyên không bao giờ tràn

Số nguyên trong Python có **độ chính xác tùy ý**: nó lớn tới đâu tùy bộ nhớ, không có chuyện tràn số như `int` 32 bit của Java hay C.

{{py:chapter-03/so_nguyen_va_so_thuc}}

{{out:chapter-03/so_nguyen_va_so_thuc}}

Nửa đầu output là về `int`. `2**100` in ra đủ 31 chữ số. Có ba phép chia: `/` luôn trả về `float` (7 / 2 = 3.5), `//` là chia lấy phần nguyên **làm tròn xuống** (về phía âm vô cực, nên `-7 // 2` là `-4` chứ không phải `-3` như C hay Java), và `%` lấy phần dư theo cùng quy ước. Dấu gạch dưới trong `2_400_000` chỉ để dễ đọc, Python bỏ qua nó.

Với tiền Việt Nam, `int` thường là lựa chọn tốt nhất: đồng không có đơn vị nhỏ hơn, nên lưu số tiền bằng số nguyên đồng (`amount_vnd = 45_000`) là chính xác tuyệt đối, cộng trừ bao nhiêu lần cũng không lệch. Vấn đề chỉ đến khi có phép nhân với tỉ lệ (thuế, chiết khấu) hoặc dữ liệu đầu vào có phần lẻ như giá theo nghìn đồng của Hoa Mai.

### 4. `float`: nhanh, gần đúng, và không dành cho tiền

Nửa sau của output là về `float`. `float` trong Python là số thực dấu phẩy động 64 bit theo chuẩn **IEEE 754**, giống `double` trong C và Java. Nó lưu số dưới dạng nhị phân: dấu, số mũ, và 52 bit phần định trị. Vấn đề: giống như 1/3 không viết được chính xác bằng số thập phân hữu hạn (0,3333...), 1/10 không viết được chính xác bằng số nhị phân hữu hạn. `0.1` trong máy thực chất là số nhị phân gần nhất với 0,1, và nó lớn hơn 0,1 một chút: `0.1000000000000000055511151...`. Cộng hai số "hơi lớn hơn" lại, kết quả là `0.30000000000000004`, không bằng `0.3` (vốn được lưu là một số "hơi nhỏ hơn").

`as_integer_ratio()` cho thấy sự thật: `0.1` là phân số 3602879701896397 / 36028797018963968, mẫu số là 2 mũ 55. Đây không phải lỗi của Python. Mọi ngôn ngữ dùng IEEE 754 đều cho kết quả này; thử `0.1 + 0.2` trong console JavaScript của trình duyệt mà xem.

Hai hệ quả thực tế. Thứ nhất, **đừng so sánh `float` bằng `==`**. Dùng `math.isclose(a, b)`, so với một sai số cho phép. Thứ hai, **`round()` có thể làm bạn bất ngờ**. `round(2.675, 2)` cho `2.67` vì 2,675 thực ra được lưu là 2,67499999.... Còn `round(0.5)`, `round(1.5)`, `round(2.5)` cho `0 2 2`: Python làm tròn "nửa về số chẵn" (banker's rounding, chuẩn mặc định của IEEE 754), không phải "nửa lên" như ở trường.

Dòng cuối output cho thấy giới hạn của độ chính xác: `float` chỉ tin cậy khoảng 15 chữ số thập phân. Từ 2 mũ 53 trở lên, `float` không phân biệt được hai số nguyên liền nhau. `int(1e23)` không bằng `10**23` vì chính `1e23` đã không lưu chính xác được.

Vậy dùng `float` khi nào? Cho đo lường vật lý, thống kê, khoa học, học máy, những nơi dữ liệu vốn đã có sai số và tốc độ quan trọng. numpy và mọi thư viện AI đều dựa trên `float`. Không dùng cho tiền.

### 5. `Decimal`: tiền phải đúng tới từng đồng

Module `decimal` của thư viện chuẩn cung cấp số thập phân với độ chính xác do bạn kiểm soát. `Decimal("0.1")` *đúng là* không phẩy một, vì nó lưu các chữ số thập phân chứ không phải nhị phân.

{{py:chapter-03/tien_bang_decimal}}

{{out:chapter-03/tien_bang_decimal}}

Ba bài học từ output. Thứ nhất, cộng `0.1` mười lần bằng `float` cho `0.9999999999999999`; bằng `Decimal` cho đúng `1.0`. Thứ hai, và đây là cái bẫy lớn nhất: **luôn tạo `Decimal` từ chuỗi**, không từ `float`. `Decimal(0.1)` trung thực chép lại toàn bộ sai số nhị phân của `float` 0.1, ra một số có 55 chữ số thập phân. Với dữ liệu từ CSV, việc này tự nhiên: ô dữ liệu vốn là chuỗi, cứ đưa thẳng chuỗi vào `Decimal`.

Thứ ba, `quantize()` làm tròn về số chữ số mong muốn với **quy tắc do bạn chọn**. Hàm `vat()` làm tròn tới đồng (`Decimal("1")`). Với thuế 10% trên 31.245 đồng, kết quả đúng là 3.124,5 đồng: `ROUND_HALF_UP` (nửa lên, như ở trường) cho 3125, `ROUND_HALF_EVEN` (nửa về chẵn) cho 3124. Với 31.255 thì cả hai cho 3126, vì 3126 vừa là "lên" vừa là số chẵn. Chọn quy tắc nào là **quyết định nghiệp vụ**, phải hỏi kế toán hoặc đọc quy định thuế, không phải lựa chọn kỹ thuật. Cách làm tròn (từng dòng rồi cộng, hay cộng rồi mới làm tròn) cũng là quyết định nghiệp vụ, và chính nó gây ra "lệch một đồng" giữa script của Lan và hóa đơn điện tử.

`Decimal` có **ngữ cảnh** (context) quy định độ chính xác (số chữ số có nghĩa, mặc định 28) và quy tắc làm tròn mặc định. `localcontext()` cho phép đổi tạm trong một khối `with` (chương 16 giải thích `with`). Ví dụ trên đặt độ chính xác 6 chữ số nên `1/7` ra `0.142857`.

Một số quy tắc khi làm việc với `Decimal`: không trộn với `float` (`Decimal("0.1") + 0.1` báo `TypeError`, may thay); trộn với `int` thì được; `Decimal("1.10") + Decimal("2.20")` cho `Decimal('3.30')`, giữ số chữ số thập phân, tiện cho hiển thị tiền tệ. Cái giá là tốc độ: `Decimal` chậm hơn `float` nhiều lần (module được viết bằng C, dựa trên thư viện libmpdec, nhưng vẫn không thể nhanh bằng phép tính phần cứng). Với báo cáo tài chính, đúng quan trọng hơn nhanh.

Quy tắc của nhóm Sổ nhỏ, rút ra từ chiều thứ Tư đó: số tiền VND lưu bằng `int` đồng; dữ liệu có phần lẻ hoặc phép nhân tỉ lệ thì dùng `Decimal` tạo từ chuỗi, làm tròn bằng `quantize` với quy tắc ghi rõ trong code; không bao giờ dùng `float` cho tiền. Chương có kèm file kiểm thử `test_tien_bang_decimal.py` khóa lại các quy tắc này; chương 13 sẽ giải thích cách viết test.

Thư viện chuẩn còn có `fractions.Fraction` cho phân số chính xác: `Fraction(1, 3) * 3` bằng đúng `Fraction(1, 1)`. Hữu ích cho toán học, hiếm khi cần cho tiền.

### 6. `bool`, `None`, truthiness và `sentinel`

`bool` có hai giá trị `True` và `False`. Các phép so sánh trả về `bool`, và Python cho phép nối chuỗi so sánh: `0 < amount <= 100_000` nghĩa là `0 < amount and amount <= 100_000`.

`None` là giá trị duy nhất của kiểu `NoneType`, nghĩa là "không có giá trị": hàm không `return` gì thì trả về `None`, ô dữ liệu bị bỏ trống có thể được biểu diễn bằng `None`. Vì chỉ có một đối tượng `None` duy nhất trong cả chương trình, cách kiểm tra đúng là `x is None`, không phải `x == None`.

Mọi đối tượng trong Python đều có "giá trị chân lý" khi đặt trong `if`. Các giá trị **falsy** (được coi là sai) gồm `False`, `None`, số không (`0`, `0.0`, `Decimal(0)`), và mọi tập hợp rỗng (`""`, `[]`, `{}`, `set()`). Mọi thứ khác là **truthy**. Điều này cho phép viết gọn `if items:` thay cho `if len(items) > 0:`. Nhưng nó cũng là bẫy: `if not discount:` đúng cả khi `discount` là `None` (chưa biết) lẫn khi là `0` (biết chắc không giảm giá). Với tiền, hai trường hợp đó khác hẳn nhau. Phần cuối ví dụ dưới đây cho thấy: cả bốn giá trị `0`, `""`, `[]`, `None` đều falsy, nhưng chỉ `None` là `None`.

Một bẫy nữa: `bool("False")` là `True`, vì đó là một chuỗi không rỗng. Khi đọc giá trị đúng/sai từ file cấu hình hay CSV, hãy so sánh chuỗi tường minh.

Đôi khi chính `None` là dữ liệu hợp lệ. Trong Sổ nhỏ, `discounts["A002"] = None` nghĩa là "đã hỏi cửa hàng, giao dịch này không áp dụng giảm giá", khác với việc A003 không có trong từ điển. Hàm tra cứu cần phân biệt "không có khóa" với "khóa có giá trị `None`", và cũng cần phân biệt "người gọi không truyền `default`" với "người gọi truyền `default=None`". Giải pháp kinh điển là một **sentinel**: một đối tượng đặc biệt, duy nhất, chỉ dùng để đánh dấu. Trước đây người ta viết `MISSING = object()`, nhưng đối tượng đó in ra rất xấu (`<object object at 0x...>`) và không dùng được trong type hint.

> **Mới trong Python 3.15:** built-in `sentinel` ([PEP 661](https://peps.python.org/pep-0661/)) tạo sentinel có tên dễ đọc, giữ nguyên danh tính khi sao chép, dùng được với toán tử `|` trong type hint, và pickle được nếu import được theo tên module.

{{py:chapter-03/none_va_sentinel}}

{{out:chapter-03/none_va_sentinel}}

`discount_for("A002")` trả `None` vì đó là dữ liệu thật. `discount_for("A003", 0)` trả giá trị mặc định 0 mà người gọi truyền vào. `discount_for("A003")` không có mặc định thì báo `KeyError`, thay vì im lặng trả `None`. Chữ ký hàm `default: int | None | MISSING = MISSING` cho công cụ kiểm tra kiểu biết chính xác những gì được phép. `repr(MISSING)` in ra `MISSING`, dễ đọc trong log và trong thông báo lỗi. `sentinel` không cho kế thừa, và mỗi lần gọi `sentinel("MISSING")` tạo một đối tượng mới, nên hãy tạo một lần ở cấp module rồi dùng chung.

## Góc chuyên sâu: một con số trong CPython nặng bao nhiêu?

Anh Quân hỏi Lan: "Danh sách một triệu số nguyên tốn bao nhiêu bộ nhớ?" Cô đoán 4 MB, mỗi số 4 byte như `int` của C. Câu trả lời thật lớn hơn nhiều, và để hiểu vì sao, ta cần nhìn vào cách CPython biểu diễn đối tượng.

Trong CPython, mọi đối tượng là một cấu trúc C bắt đầu bằng phần đầu chung `PyObject`, gồm hai trường: **bộ đếm tham chiếu** (`ob_refcnt`, bao nhiêu chỗ đang trỏ tới đối tượng này) và **con trỏ tới kiểu** (`ob_type`). Trên máy 64 bit, riêng phần đầu này đã 16 byte. Số nguyên (`PyLongObject`) thêm một trường thông tin (dấu và số "chữ số") và một mảng các "chữ số" 30 bit. Mỗi chữ số chiếm 4 byte, lưu được 30 bit giá trị. Số càng lớn, càng nhiều chữ số. Đó là bí mật của "không bao giờ tràn": phép cộng hai `int` lớn là phép cộng trên mảng chữ số, giống cách bạn cộng tay từng cột.

{{py:chapter-03/kich_thuoc_va_dem_tham_chieu}}

{{out:chapter-03/kich_thuoc_va_dem_tham_chieu}}

Bảng kích thước khớp đúng mô hình trên. Từ 0 tới 2 mũ 30 trừ 1, số nguyên tốn 28 byte: 24 byte phần đầu và thông tin, cộng một chữ số 4 byte. Đúng tại 2 mũ 30, cần chữ số thứ hai, kích thước nhảy lên 32. Cứ thêm 30 bit thì thêm 4 byte: 2 mũ 60 tốn 36, 2 mũ 90 tốn 40. `float` cố định 24 byte (16 byte phần đầu cộng 8 byte số thực). `True` là một `int` nên cũng 28 byte. Vậy câu trả lời cho anh Quân: một triệu số nguyên khác nhau (đủ lớn để không thuộc bộ đệm số nhỏ nói ở dưới) trong `list` tốn khoảng 28 MB cho các đối tượng số, cộng 8 MB cho mảng con trỏ của chính `list`. Gấp chín lần dự đoán của Lan. Một mảng numpy `int64` cùng kích thước chỉ tốn 8 MB, vì nó lưu số trần, liền nhau, không có phần đầu đối tượng. Đây là lý do thứ hai, sau tốc độ, khiến dữ liệu lớn luôn được đưa vào numpy (chương 21 và 25).

**Bộ đệm số nguyên nhỏ.** Vì số nhỏ được dùng ở khắp nơi (chỉ số vòng lặp, độ dài, bộ đếm), CPython tạo sẵn một dải số nguyên nhỏ lúc khởi động và dùng chung chúng: mọi phép tính cho ra số 5 đều trả về cùng một đối tượng 5. Sách cũ và nhiều bài viết ghi dải này là -5 tới 256. Ví dụ trên không tin vào sách cũ mà tự dò biên, và trên CPython 3.15.2 của máy tác giả, dải đó là -5 tới 1024. Đây là **chi tiết cài đặt**, đã thay đổi và có thể còn thay đổi. Bài học: đừng bao giờ dùng `is` để so sánh số. `a is b` có thể đúng với 1000 và sai với 1025, tùy phiên bản. CPython còn cảnh báo bạn lúc biên dịch: viết `x is 1000` sẽ nhận `SyntaxWarning: "is" with 'int' literal. Did you mean "=="?`. Ví dụ dùng `int(str(n))` thay vì viết thẳng số là có lý do: hai hằng số giống nhau trong cùng một đoạn code thường được trình biên dịch gộp làm một đối tượng, làm sai kết quả đo.

**Bộ đếm tham chiếu.** CPython giải phóng bộ nhớ chủ yếu bằng đếm tham chiếu: mỗi khi một tên, một phần tử của list, một tham số hàm trỏ tới đối tượng, `ob_refcnt` tăng 1; khi tham chiếu biến mất, giảm 1; về 0 thì đối tượng bị giải phóng ngay lập tức. `sys.getrefcount(x)` cho xem con số này. Kết quả luôn lớn hơn bạn nghĩ 1 đơn vị, vì chính việc truyền `x` vào hàm `getrefcount` tạo thêm một tham chiếu tạm. Ví dụ cho thấy gắn thêm tên `alias` làm bộ đếm tăng đúng 1, và `del alias` (xóa *tên*, không xóa đối tượng) đưa nó về như cũ. Chương 18 sẽ nói về bộ thu gom rác cho vòng tham chiếu, trường hợp mà đếm tham chiếu không xử lý được.

**Đối tượng bất tử.** Hãy thử `sys.getrefcount(None)` trong REPL: bạn sẽ nhận một con số khổng lồ, trên máy tác giả là 3221225472. Từ Python 3.12, theo [PEP 683](https://peps.python.org/pep-0683/), một số đối tượng như `None`, `True`, `False`, các số nguyên nhỏ được đánh dấu **bất tử** (immortal): bộ đếm tham chiếu của chúng được đặt ở một giá trị đặc biệt và không bao giờ thay đổi nữa. Lợi ích không nằm ở chỗ tiết kiệm phép cộng trừ, mà ở chỗ đối tượng bất tử không bao giờ bị ghi vào bộ nhớ chỉ để tăng giảm bộ đếm. Nhờ đó, nhiều luồng (trong bản free-threaded) hay nhiều interpreter có thể dùng chung chúng mà không tranh chấp, và các trang bộ nhớ chứa chúng không bị sao chép sau `fork()`. `sys._is_immortal()` (dấu gạch dưới đầu tên nghĩa là API nội bộ, chỉ để quan sát) xác nhận: `None` bất tử, còn 1025, nằm ngoài bộ đệm, thì không.

Một chi tiết về bytecode để kết thúc: `a is b` và `a == b` biên dịch thành hai lệnh khác nhau. `is` là `IS_OP`, chỉ so sánh hai địa chỉ con trỏ, cực nhanh và không bao giờ gọi code của người dùng. `==` là `COMPARE_OP`, phải gọi phương thức `__eq__` của đối tượng, có thể chạy bất kỳ logic nào (chương 15). Đó là lý do `x is None` vừa đúng nghĩa hơn vừa nhanh hơn `x == None`. Bạn có thể tự kiểm tra bằng `dis.dis("a is b")` và `dis.dis("a == b")`.

## Lỗi thường gặp

**Dùng `float` cho tiền.** Lỗi kinh điển, và chính là lỗi của Lan. Dùng `int` đồng cho VND; dùng `Decimal` tạo từ chuỗi khi có phần lẻ hoặc phép nhân tỉ lệ.

**`Decimal(0.1)` thay vì `Decimal("0.1")`.** Tạo `Decimal` từ `float` mang theo toàn bộ sai số nhị phân. Luôn tạo từ chuỗi hoặc `int`.

**Nghĩ rằng gán là sao chép.** `b = a` với `a` là list, dict, set: hai tên, một đối tượng. Muốn bản sao, gọi `.copy()`. Với cấu trúc lồng nhau (list chứa list), `.copy()` chỉ sao chép lớp ngoài; cần `copy.deepcopy()`.

**Dùng `is` để so sánh giá trị.** `is` chỉ dành cho `None`, sentinel, và khi bạn thực sự muốn hỏi "có phải cùng một đối tượng không". Với số, chuỗi, dùng `==`.

**`if not x:` khi `0` là giá trị hợp lệ.** Số tiền 0 đồng, số lượng 0, chuỗi rỗng đều falsy. Nếu ý bạn là "chưa có giá trị", viết `if x is None:`.

**So sánh `float` bằng `==`.** Dùng `math.isclose()`, hoặc tốt hơn: tự hỏi vì sao dữ liệu đó lại là `float`.

**Tin vào `round()` cho tiền.** `round()` làm tròn nửa về chẵn, và nhận `float` đã sai sẵn. Dùng `Decimal.quantize()` với quy tắc làm tròn ghi tường minh.

## Bài tập

1. Dự đoán kết quả rồi kiểm tra trong REPL: `a = [1, 2]; b = a; a = a + [3]; print(b)`. Giờ làm lại với `a += [3]` thay cho `a = a + [3]`. Vì sao khác nhau? (Gợi ý: `+=` trên list sửa tại chỗ.)
2. Viết hàm `parse_amount(text: str) -> int` nhận chuỗi số tiền từ CSV (có thể có khoảng trắng hai đầu) và trả về `int`. Nó phải báo `ValueError` với `"45.000"`, `"abc"`, `""`, và với số âm. Tự kiểm tra với ít nhất 6 đầu vào.
3. Tính tổng `[Decimal("12.5"), Decimal("7.25"), Decimal("0.1")]` (nghìn đồng), đổi ra đồng, rồi tính VAT 8% làm tròn tới đồng theo `ROUND_HALF_UP`. Làm lại bằng `float` và so sánh. Trường hợp này hai cách có lệch nhau không? Tìm một bộ số làm chúng lệch.
4. Với `amounts = [31_245, 31_255, 12_345]`, tính VAT 10% theo hai cách: làm tròn từng dòng rồi cộng, và cộng rồi mới làm tròn. Dùng cả `ROUND_HALF_UP` và `ROUND_HALF_EVEN`. Có bao nhiêu kết quả khác nhau? Đây chính là nguồn gốc "lệch một đồng".
5. Viết hàm `get_price(prices: dict[str, int | None], sku: str, default=...)` dùng `sentinel` để phân biệt ba trường hợp: mã không có trong từ điển, mã có giá `None`, và người gọi không truyền `default`.
6. **Thử thách.** Dùng `sys.getsizeof` để ước lượng bộ nhớ của `list(range(1_000_000))`, tính cả các đối tượng số nguyên bên trong (nhớ rằng số nhỏ thuộc bộ đệm thì không tốn thêm). So với `numpy.arange(1_000_000)` (dùng thuộc tính `.nbytes`). Rồi dùng `tracemalloc` (`tracemalloc.start()`, `tracemalloc.get_traced_memory()`) đo thực tế khi tạo list đó. Ba con số có khớp nhau không, và vì sao?

## Tóm tắt

- Tên trong Python là nhãn gắn vào đối tượng. Gán không sao chép. `is` so danh tính, `==` so giá trị.
- Đối tượng bất biến (`int`, `float`, `str`, `tuple`, `Decimal`...) không sửa được; đối tượng thay đổi được (`list`, `dict`, `set`) có thể bị sửa qua bất kỳ tên nào gắn vào nó.
- Python kiểu động nhưng kiểu mạnh: không tự đổi kiểu. Chuyển kiểu tường minh, ở biên chương trình.
- `int` không bao giờ tràn. `//` và `%` làm tròn về phía âm vô cực.
- `float` là số nhị phân IEEE 754 gần đúng: `0.1 + 0.2 != 0.3`, `round()` làm tròn nửa về chẵn. Không dùng cho tiền.
- Tiền: `int` đồng cho VND; `Decimal` tạo từ chuỗi khi có phần lẻ; làm tròn bằng `quantize` với quy tắc nghiệp vụ ghi rõ.
- Dùng `is None` để kiểm tra `None`. Cẩn thận với giá trị falsy. Dùng `sentinel` (từ 3.15, PEP 661) khi `None` cũng là dữ liệu hợp lệ.
- Trong CPython, mọi đối tượng có phần đầu chứa bộ đếm tham chiếu và con trỏ kiểu. Số nguyên nhỏ tốn 28 byte và được dùng chung; `None` và số nhỏ là đối tượng bất tử (PEP 683).

Lan sửa xong lỗi một đồng trước thứ Năm. Nhưng trong bảng tổng theo mặt hàng, "Sách" vẫn xuất hiện hai lần. Chương sau, cô đi tìm thủ phạm trong thế giới của chuỗi và Unicode.
