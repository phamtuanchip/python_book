---
chapter: 17
title: "Descriptor, __init_subclass__ và metaclass"
part: 3
code: code/chapter-17
---

# Chương 17. Descriptor, `__init_subclass__` và metaclass

## Mục tiêu

Ở Chương 9 chúng ta dùng `property` như một món quà có sẵn: viết `@property` lên trên một hàm, và `obj.ten` tự động gọi hàm đó. Ở Chương 15 chúng ta biết Python tra cứu `a + b` qua `__add__`, tra cứu `len(x)` qua `__len__`. Chương này trả lời câu hỏi còn treo lại: **cái gì xảy ra khi bạn viết `obj.ten`?** Câu trả lời dẫn tới ba công cụ mà các thư viện lớn (Django ORM, SQLAlchemy, dataclasses, enum, pydantic) dùng hằng ngày, còn người dùng thường chỉ thấy kết quả.

Đọc xong chương, bạn sẽ:

- hiểu **giao thức descriptor** (`__get__`, `__set__`, `__delete__`) và thứ tự tra cứu thuộc tính: data descriptor, `__dict__` của instance, non-data descriptor;
- thấy rằng `property`, method, `classmethod`, `staticmethod`, `__slots__` đều chỉ là descriptor;
- viết descriptor kiểm tra dữ liệu dùng lại được, nhờ `__set_name__`;
- dùng `__init_subclass__` để lớp con tự đăng ký, tự kiểm tra;
- hiểu metaclass: lớp của lớp, các bước `__prepare__` → thân lớp → `__new__` → `__set_name__` → `__init_subclass__` → `__init__`;
- và quan trọng nhất: biết **khi nào không dùng metaclass**, vì gần như luôn có cách nhẹ hơn.

## Câu chuyện: một trăm hai mươi dòng property

Đầu tháng 9 năm 2026, chuỗi Văn phòng phẩm Hoa Mai gửi sang file giao dịch mùa tựu trường: 2,4 triệu dòng từ 38 cửa hàng. Trước khi lo chuyện nhanh hay chậm (đó là việc của các chương sau), Lan lo chuyện đúng hay sai. Kinh nghiệm từ "dòng 4.812 của cửa hàng số 17" ở Chương 10 dạy cô rằng dữ liệu từ cửa hàng không bao giờ sạch.

Cô mở lớp `GiaoDich` và thêm kiểm tra. Mã giao dịch không được rỗng. Đơn giá phải là số nguyên không âm, không được là `float` — bài học 0,1 + 0,2 ở Chương 3 vẫn còn nóng. Số lượng phải là `int` từ 1 trở lên. Mỗi trường một `@property` và một `@x.setter`. Rồi lớp `MatHang` cũng có đơn giá. Lớp `PhieuNhap` cũng có số lượng. Đến chiều, file `mo_hinh.py` đã có một trăm hai mươi dòng property gần giống hệt nhau.

Anh Quân đi ngang qua, liếc màn hình.

— Cái setter `so_luong` của `PhieuNhap` em quên `raise` kìa. Nó kiểm tra rồi… bỏ qua.

Lan nhìn lại. Đúng thật. Copy-paste đến lần thứ chín thì mắt người không còn đọc nữa.

— Em biết `property` thật ra là gì không? — anh hỏi.

— Là… decorator ạ?

— Decorator là cách em *gắn* nó vào lớp. Còn bản thân nó là một **descriptor**: một đối tượng nằm trên lớp, biết cách trả lời khi ai đó đọc hay ghi thuộc tính trên instance. Em có thể tự viết một cái. Viết một lần, dùng cho cả ba lớp. Và em sẽ không bao giờ quên `raise` lần thứ mười nữa.

Tối đó, Lan còn hỏi thêm một câu mà anh Quân chờ từ lâu: "Em đọc thấy Django dùng metaclass. Mình có nên viết metaclass để các lớp xuất báo cáo tự đăng ký không ạ?" Anh cười: "Câu trả lời ngắn là không. Câu trả lời dài là cả chương này."

## Kiến thức

### 1. Giao thức descriptor

Một **descriptor** là bất kỳ đối tượng nào có ít nhất một trong ba method `__get__`, `__set__`, `__delete__`, và được đặt làm **thuộc tính của lớp** (không phải của instance). Khi Python tra cứu `obj.ten` và thấy trên lớp của `obj` một descriptor tên `ten`, nó không trả về descriptor đó mà gọi method tương ứng:

```python
type(obj).__dict__["ten"].__get__(obj, type(obj))    # đọc obj.ten
type(obj).__dict__["ten"].__set__(obj, gia_tri)      # ghi obj.ten = gia_tri
type(obj).__dict__["ten"].__delete__(obj)            # xóa del obj.ten
```

Có hai loại, và sự khác biệt này quyết định mọi thứ phía sau:

- **Data descriptor**: có `__set__` hoặc `__delete__`. Ví dụ: `property`, các slot của `__slots__`.
- **Non-data descriptor**: chỉ có `__get__`. Ví dụ: hàm thường (nên mới có bound method), `classmethod`, `staticmethod`, `functools.cached_property`.

Tham số `objtype` của `__get__` tồn tại để descriptor biết nó được đọc qua lớp nào. Khi đọc qua lớp (`GiaoDich.don_gia`), `obj` là `None`; quy ước chung là trả về chính descriptor, để người dùng còn xem được nó.

### 2. Descriptor kiểm tra dữ liệu với `__set_name__`

Một descriptor kiểm tra dữ liệu cần biết hai điều: nó tên là gì (để báo lỗi "don_gia: ..." chứ không phải "trường nào đó: ...") và cất giá trị thật ở đâu. Trước Python 3.6 bạn phải truyền tên bằng tay: `don_gia = SoTienVND("don_gia")`, lặp lại đúng điều chúng ta muốn tránh. Từ Python 3.6 (PEP 487), Python gọi `__set_name__(owner, name)` trên mọi thuộc tính của lớp ngay lúc lớp được tạo, nên descriptor tự biết tên mình.

Đây là module dùng chung mà Lan viết, thay cho một trăm hai mươi dòng property:

{{code:chapter-17/_truong_du_lieu.py}}

Lớp cơ sở `Truong` lo phần cơ chế (`__set_name__`, `__get__`, `__set__`); lớp con chỉ cần ghi đè `kiem_tra`. Đây là mẫu "template method" kinh điển, áp vào tầng thuộc tính. Giá trị thật được cất trong `obj.__dict__["_ten"]`: mỗi instance có dữ liệu riêng, còn descriptor chỉ có một bản dùng chung trên lớp. Lỗi mới bắt đầu dùng descriptor hay gặp nhất là cất giá trị lên `self` (chính descriptor), khiến mọi instance dùng chung một giá trị — xem mục Lỗi thường gặp.

Lớp `GiaoDich` giờ đọc như một bản khai báo:

{{py:chapter-17/descriptor_kiem_tra_giao_dich}}

{{out:chapter-17/descriptor_kiem_tra_giao_dich}}

Vài điều đáng để ý trong output. Thứ nhất, `" A001 "` đã được làm sạch thành `'A001'` ngay lúc gán: descriptor có thể chuẩn hóa, không chỉ từ chối. Thứ hai, `"15000"` (chuỗi đọc từ CSV) được biến thành `Decimal('15000')`, nên `thanh_tien` ra `45000` đúng kiểu tiền. Thứ ba, kiểm tra chạy cả khi gán **sau** khi tạo đối tượng (`gd.so_luong = 0` bị chặn), điều mà kiểm tra trong `__init__` không làm được. Cuối cùng, dòng "ghi lén": chúng ta ghi thẳng `gd.__dict__["so_luong"] = 99`, vậy mà `gd.so_luong` vẫn là 3. Lý do nằm ở mục tiếp theo.

### 3. Thứ tự tra cứu thuộc tính

Khi bạn viết `obj.ten`, CPython gọi `type(obj).__getattribute__(obj, "ten")`. Với lớp thông thường, đó là `object.__getattribute__`, viết bằng C. Thuật toán của nó, rút gọn:

```text
1. Tìm "ten" trên type(obj) theo MRO  ->  được thuộc tính lớp `attr` (hoặc không có)
2. Nếu `attr` là DATA descriptor           ->  return attr.__get__(obj, type(obj))
3. Nếu "ten" có trong obj.__dict__         ->  return obj.__dict__["ten"]
4. Nếu `attr` là NON-DATA descriptor       ->  return attr.__get__(obj, type(obj))
5. Nếu `attr` tồn tại (thuộc tính lớp thường) -> return attr
6. Nếu lớp có __getattr__                  ->  return type(obj).__getattr__(obj, "ten")
7. raise AttributeError
```

Ví dụ sau kiểm chứng từng bước, đồng thời bóc lớp vỏ của `property` và method:

{{py:chapter-17/descriptor_thu_tu_tra_cuu}}

{{out:chapter-17/descriptor_thu_tu_tra_cuu}}

`a` là non-data descriptor nên thua `__dict__` (bước 3 trước bước 4). `b` là data descriptor nên thắng (bước 2). `property` luôn có `__set__`, kể cả khi bạn không viết setter; `__set__` mặc định của nó ném `AttributeError` với thông báo "has no setter". Đó chính là lý do property không setter vẫn là data descriptor, và không thể bị che bởi `__dict__`.

Hàm thì ngược lại. Một hàm định nghĩa trong lớp là non-data descriptor: `__get__` của nó trả về một **bound method** gói hàm cùng `__self__ = ch`. Đó là toàn bộ "phép màu" của `self`: không có từ khóa đặc biệt nào, chỉ là `function.__get__`. Vì là non-data, method có thể bị che bởi `__dict__` của instance, như dòng `ch.chao()` cuối cho thấy. `functools.cached_property` khai thác đúng chỗ này: lần đọc đầu, nó tính giá trị rồi ghi vào `obj.__dict__` dưới **cùng tên**; từ lần thứ hai, bước 3 thắng, descriptor không còn được gọi nữa, nên đọc nhanh như thuộc tính thường.

Một bảng tóm tắt các descriptor có sẵn:

| Đối tượng | `__get__` | `__set__` | Loại | Hệ quả |
|---|---|---|---|---|
| hàm (method) | có | không | non-data | tạo bound method; bị `__dict__` che được |
| `classmethod` | có | không | non-data | gắn lớp thay vì instance |
| `staticmethod` | có | không | non-data | trả về hàm gốc |
| `functools.cached_property` | có | không | non-data | tính một lần, cất vào `__dict__` |
| `property` | có | có | data | luôn thắng `__dict__` |
| slot của `__slots__` (`member_descriptor`) | có | có | data | đọc/ghi ô nhớ cố định trong đối tượng |

### 4. `__init_subclass__`: móc vào lúc tạo lớp con

Câu hỏi thứ hai của Lan là về tự đăng ký. Sổ nhỏ cần xuất báo cáo ra CSV, Markdown, sau này có thể thêm Excel. Cách ngây thơ là giữ một dict `{"csv": XuatCSV, "md": XuatMarkdown}` ở đâu đó, và mỗi lần thêm định dạng mới phải nhớ sửa dict. Nhớ là thứ con người làm kém nhất.

Từ Python 3.6 (PEP 487), lớp cha có thể định nghĩa `__init_subclass__(cls, **kwargs)`. Python gọi nó **mỗi khi một lớp con được tạo**, với `cls` là lớp con mới, và với các tham số từ khóa viết trong dòng `class`:

{{py:chapter-17/init_subclass_dang_ky_xuat}}

{{out:chapter-17/init_subclass_dang_ky_xuat}}

`class XuatCSV(BoXuat, duoi="csv")` truyền `duoi="csv"` vào `__init_subclass__`. Lớp con tự ghi tên vào `registry`, và nếu đuôi bị trùng thì lỗi xảy ra **ngay lúc định nghĩa lớp**, tức là lúc import module, trước khi bất kỳ báo cáo nào chạy. Lỗi càng sớm càng rẻ. `XuatCSV2` không vào registry vì exception bay ra giữa chừng, và câu lệnh `class` không hoàn tất.

`__init_subclass__` tự động là classmethod (bạn không cần viết `@classmethod`). Hãy luôn gọi `super().__init_subclass__(**kwargs)` để lớp hợp tác tốt với đa kế thừa, như với `__init__`.

### 5. Metaclass: lớp của lớp

Trong Python mọi thứ là đối tượng, kể cả lớp. Mà đối tượng nào cũng có kiểu. Kiểu của `3` là `int`; kiểu của `int` là `type`. `type` là **metaclass** mặc định: lớp mà các instance của nó là lớp. Câu lệnh

```python
class Dong:
    ma = "A001"
```

về bản chất tương đương với `Dong = type("Dong", (), {"ma": "A001"})`. Một metaclass tùy biến là lớp con của `type`, ghi đè một hoặc nhiều bước trong quy trình tạo lớp. Để thấy các bước đó, ví dụ dưới in ra mỗi khi một móc được gọi:

{{py:chapter-17/metaclass_vong_doi_lop}}

{{out:chapter-17/metaclass_vong_doi_lop}}

Thứ tự là cố định và đáng thuộc:

1. **Xác định metaclass**: từ `metaclass=` hoặc metaclass của các lớp cha (lấy cái "dẫn xuất nhất").
2. **`__prepare__`** tạo namespace, thường là dict rỗng. Có thể trả về một mapping tùy biến (PEP 3115), ví dụ `enum` dùng mapping riêng để phát hiện tên trùng.
3. **Thân lớp chạy** như một hàm, ghi tên vào namespace. Đó là lý do lệnh `print("2. ...")` đặt trong thân lớp được thực thi.
4. **`Meta.__new__(mcls, name, bases, ns)`** tạo đối tượng lớp. Bên trong `type.__new__`, Python gọi `__set_name__` cho mọi thuộc tính, rồi gọi `__init_subclass__` của lớp cha.
5. **`Meta.__init__`** khởi tạo thêm, nếu cần.

Khi tạo **instance** (`BaoCao()`), lời gọi đi qua `Meta.__call__`, chính hàm này mới gọi `__new__` và `__init__` của lớp. Ghi đè `__call__` ở metaclass là cách thay đổi việc tạo instance cho cả một họ lớp (ví dụ singleton), nhưng thường có cách đơn giản hơn.

Với lớp `Goc`, bước 4 và 5 không in gì: `Goc` không có thuộc tính descriptor nào và `__init_subclass__` chỉ gọi cho lớp **con**, không gọi cho chính lớp định nghĩa nó.

Dòng cuối cho thấy `type(...)` ba tham số tạo lớp động. Bạn sẽ gặp kỹ thuật này trong code sinh lớp từ schema cơ sở dữ liệu hoặc từ file cấu hình.

### 6. Class decorator, `__init_subclass__`, metaclass: chọn cái nào

Có ba cách can thiệp vào một lớp, xếp từ nhẹ tới nặng:

- **Class decorator** (Chương 16): một hàm nhận lớp đã tạo xong, sửa, rồi trả về. `@dataclass` là class decorator, không phải metaclass. Chỉ ảnh hưởng lớp được trang trí, **không** lan sang lớp con.
- **`__init_subclass__`**: chạy cho mọi lớp con của một lớp gốc. Lan theo kế thừa, nhưng không đổi kiểu của lớp.
- **Metaclass**: đổi chính kiểu của lớp. Mạnh nhất: can thiệp được namespace trước khi thân lớp chạy (`__prepare__`), việc tạo instance (`__call__`), và cả các phép toán trên lớp (`__getitem__` trên lớp, `__iter__` trên lớp — như `for mau in MauSac` của enum, `__instancecheck__` như của `ABCMeta`).

Ví dụ sau làm cùng một việc (ghi danh sách trường vào `TRUONG`) theo cả ba cách, rồi cho thấy cái giá của metaclass:

{{py:chapter-17/class_decorator_thay_metaclass}}

{{out:chapter-17/class_decorator_thay_metaclass}}

Ba cách cho cùng kết quả. Nhưng khi `NguonDuLieu` muốn kế thừa cả `GiaoDich` (metaclass `MetaBanGhi`) lẫn `abc.ABC` (metaclass `ABCMeta`), Python không biết chọn metaclass nào và báo "metaclass conflict". Cách sửa là tạo metaclass kết hợp `MetaKetHop(MetaBanGhi, abc.ABCMeta)`. Với hai metaclass thì còn chịu được; với thư viện của bạn cộng thư viện của người khác (Django model, Protocol của typing dùng `_ProtocolMeta`, enum dùng `EnumType`) thì xung đột metaclass là cơn đau đầu thật. Class decorator và `__init_subclass__` không bao giờ gây xung đột kiểu này.

Một lưu ý nhỏ: từ Python 3.14 (PEP 649/749), annotation được đánh giá trì hoãn (Chương 14). Đọc `cls.__annotations__` sau khi lớp tạo xong vẫn hoạt động như ví dụ trên; nhưng trong `__prepare__` hay giữa thân lớp, annotation chưa sẵn sàng. Thư viện mới nên dùng `annotationlib.get_annotations(cls)` thay vì đọc thẳng `__annotations__`.

> **Lưu ý:** Quy tắc thực dụng của nhóm Sổ nhỏ: thử class decorator trước; cần lan sang lớp con thì `__init_subclass__`; chỉ dùng metaclass khi cần `__prepare__`, cần phép toán trên chính lớp, hoặc cần đổi cách tạo instance cho cả họ lớp — và khi đó hãy đọc mã nguồn `enum` của thư viện chuẩn trước.

## Góc chuyên sâu: CPython tra cứu thuộc tính nhanh tới đâu

Thuật toán bảy bước ở mục 3 nghe tốn kém: mỗi lần đọc `obj.x` phải đi qua MRO, kiểm tra descriptor, rồi tra `__dict__`. Nếu CPython làm đúng như vậy mỗi lần, mọi chương trình Python sẽ chậm hơn nhiều. Thực tế có ba tầng tối ưu.

**Tầng 1: cache thuộc tính của kiểu.** Bước 1 (tìm trên MRO) đi qua hàm C `_PyType_Lookup`. Mỗi kiểu có một **version tag**, một số nguyên thay đổi mỗi khi lớp (hoặc lớp cha) bị sửa. CPython giữ một bảng băm toàn cục gồm cặp (version tag, tên) → kết quả. Lớp không bị sửa thì tra MRO chỉ còn một lần tra bảng. Đây là lý do gán thuộc tính lên lớp lúc chạy (monkey-patching) không chỉ khó đọc mà còn làm mất cache.

**Tầng 2: chuyên biệt hóa lệnh `LOAD_ATTR`** (từ Python 3.11, PEP 659, sẽ học kỹ ở Chương 18). Sau vài lần chạy, lệnh `LOAD_ATTR` chung được thay bằng một lệnh chuyên biệt tùy theo **loại** thuộc tính đã gặp, kèm điều kiện bảo vệ (guard) kiểm tra version tag. Nếu guard đúng, lệnh chuyên biệt bỏ qua toàn bộ thuật toán và đọc thẳng vị trí đã biết. Ví dụ sau dùng `dis(adaptive=True)` để xem lệnh nào được chọn, và so thời gian đọc:

{{py:chapter-17/descriptor_chi_phi_truy_cap}}

{{out:chapter-17/descriptor_chi_phi_truy_cap}}

`LOAD_ATTR_INSTANCE_VALUE`: thuộc tính nằm trong mảng giá trị nội tuyến của instance (CPython 3.11+ không còn tạo dict thật cho instance trừ khi bạn hỏi `__dict__`; các instance cùng lớp chia sẻ bảng khóa, xem PEP 412 về key-sharing dict). `LOAD_ATTR_SLOT`: đọc ô nhớ ở độ lệch cố định, đúng là một phép đọc con trỏ. `LOAD_ATTR_PROPERTY`: CPython nhận ra `property` và gọi thẳng hàm getter như một lời gọi hàm Python, tránh đi qua `property.__get__`. Còn descriptor tự viết thì rơi về `LOAD_ATTR` chung: không có lệnh chuyên biệt nào cho "một lớp Python bất kỳ có `__get__`", nên mỗi lần đọc đều chạy cả thuật toán và một lời gọi method Python.

Trên máy tác giả, tính cả chi phí lời gọi hàm bọc ngoài trong vòng lặp `timeit`, đọc qua descriptor Python mất khoảng 2,5 lần thời gian đọc thuộc tính thường; property chỉ khoảng 1,2 lần; `__slots__` nhanh hơn thuộc tính thường một chút. Con số tuyệt đối chỉ vài chục nano giây, nhưng nhân với 2,4 triệu dòng và năm trường mỗi dòng thì là 12 triệu lần gọi — đáng để đo, như Chương 21 sẽ làm.

**Tầng 3: descriptor viết bằng C.** `property`, `member_descriptor` của `__slots__`, `getset_descriptor` (ví dụ `__dict__` của lớp) đều là kiểu C. Đó là lý do `property` nhanh hơn descriptor tự viết dù về logic chúng giống nhau.

Hệ quả thực tế cho Sổ nhỏ: descriptor kiểm tra rất hợp cho **biên** hệ thống (đối tượng tạo từ dữ liệu ngoài, ít truy cập lại). Trong vòng lặp nóng xử lý 2,4 triệu dòng, Lan sẽ kiểm tra một lần lúc nhập, rồi chuyển sang tuple hoặc mảng numpy để tính. Kiểm tra mọi lần đọc là trả tiền cho sự an toàn bạn đã có rồi.

Có một chi tiết nữa về `__set__`: ghi `obj.x = v` đi qua `object.__setattr__`, thuật toán ngắn hơn: nếu thuộc tính lớp là data descriptor thì gọi `__set__`, ngược lại ghi vào `__dict__`. Non-data descriptor không bao giờ được hỏi khi ghi. Lệnh `STORE_ATTR` cũng được chuyên biệt hóa (`STORE_ATTR_INSTANCE_VALUE`, `STORE_ATTR_SLOT`), nhưng không có bản chuyên biệt cho property có setter hay descriptor tự viết.

## Lỗi thường gặp

**Cất giá trị trên descriptor thay vì trên instance.** Viết `self.gia_tri = value` trong `__set__` (với `self` là descriptor) khiến mọi instance của lớp dùng chung một giá trị: gán cho giao dịch thứ hai làm đổi luôn giao dịch thứ nhất. Hãy cất vào `obj.__dict__` (như `Truong`), hoặc vào một `weakref.WeakKeyDictionary` nếu đối tượng không có `__dict__`.

**Cất vào `__dict__` cùng tên với một data descriptor rồi thắc mắc vì sao "không ăn".** Data descriptor luôn thắng `__dict__`. Với `Truong`, chúng ta cố ý dùng tên khác (`_don_gia`) để dễ đọc khi in `__dict__`; dùng cùng tên cũng được, miễn hiểu rằng giá trị trong `__dict__` chỉ đọc được qua `__get__` của bạn.

**Quên trường hợp `obj is None` trong `__get__`.** Khi đọc qua lớp (`GiaoDich.don_gia`), hoặc khi công cụ như `help()`, `inspect`, Sphinx duyệt lớp, `obj` là `None`. Không xử lý thì nhận `AttributeError: 'NoneType' object has no attribute '__dict__'` ở chỗ không ai ngờ.

**Đặt descriptor lên instance.** `self.don_gia = SoTienVND()` trong `__init__` không kích hoạt giao thức descriptor; descriptor chỉ có tác dụng khi là thuộc tính của **lớp**.

**Quên `super().__init_subclass__(**kwargs)`.** Khi hai lớp cha cùng định nghĩa `__init_subclass__`, lớp quên gọi `super()` sẽ cắt đứt chuỗi, và lớp cha kia không bao giờ được biết có lớp con mới.

**Dùng metaclass cho việc mà class decorator làm được.** Triệu chứng: "metaclass conflict" khi người khác kế thừa lớp của bạn cùng với `ABC`, `Protocol`, Django model. Cái giá này người dùng thư viện của bạn trả, không phải bạn.

**Viết `__getattr__` khi ý định là `__getattribute__` (và ngược lại).** `__getattr__` chỉ được gọi khi tra cứu thông thường **thất bại** (bước 6). `__getattribute__` chạy cho **mọi** lần đọc, kể cả `self.__dict__` bên trong nó; viết sai là đệ quy vô hạn. Nó cũng làm mất các đường tắt `LOAD_ATTR_INSTANCE_VALUE`, `LOAD_ATTR_SLOT`: trên 3.15.2 lệnh đọc chỉ còn được chuyên biệt thành `LOAD_ATTR_GETATTRIBUTE_OVERRIDDEN`, nghĩa là mỗi lần đọc là một lời gọi hàm Python của bạn.

## Bài tập

1. Viết descriptor `TrongKhoang(thap, cao)` cho số nguyên nằm trong một khoảng (ví dụ phần trăm chiết khấu 0–50). Báo lỗi phải có tên trường nhờ `__set_name__`.
2. Viết lại `GiaoDich` bằng `@dataclass` nhưng vẫn dùng các descriptor `Truong`. Thử xem: giá trị mặc định của trường dataclass tương tác với descriptor thế nào? (Gợi ý: dataclass gọi `__get__(None, cls)` để lấy giá trị mặc định.)
3. Viết non-data descriptor `TinhMotLan` có chức năng giống `functools.cached_property` trong khoảng 15 dòng. Kiểm chứng bằng một bộ đếm rằng hàm chỉ chạy một lần, và `del obj.ten` làm nó tính lại.
4. Thêm vào `BoXuat` kiểm tra: lớp con nào không ghi đè `xuat` thì lỗi ngay lúc định nghĩa lớp (không đợi lúc gọi). Làm bằng `__init_subclass__`, không dùng `abc`.
5. Viết class decorator `@bat_bien` khiến mọi phép gán thuộc tính sau `__init__` ném `AttributeError`. So sánh với `@dataclass(frozen=True)`: dataclass làm điều đó bằng cách nào?
6. **Thử thách:** viết metaclass có `__prepare__` trả về một dict phát hiện tên bị định nghĩa hai lần trong thân lớp (ví dụ hai method `xuat` vì copy-paste) và báo lỗi. Vì sao việc này **không** làm được bằng class decorator hay `__init_subclass__`?

**Gợi ý lời giải.** (1) Kế thừa `Truong`, nhận `thap`, `cao` trong `__init__`, ghi đè `kiem_tra`. (2) Dataclass đọc `GiaoDich.don_gia` để tìm giá trị mặc định; `__get__` trả về descriptor khi `obj is None`, nên dataclass coi đó là mặc định — hãy trả về giá trị mặc định thật nếu muốn trường có mặc định. (3) Chỉ cần `__set_name__` và `__get__`; trong `__get__`, tính giá trị rồi ghi `obj.__dict__[self.ten] = gia_tri`. (4) Trong `__init_subclass__`, kiểm tra `"xuat" in cls.__dict__`. (5) Ghi đè `__setattr__` trên lớp, cho phép gán khi một cờ "đang khởi tạo" bật; dataclass frozen sinh `__setattr__`/`__delattr__` ném `FrozenInstanceError` và dùng `object.__setattr__` trong `__init__`. (6) `__prepare__` trả về lớp con của `dict` ghi đè `__setitem__`; lúc decorator hay `__init_subclass__` chạy, thân lớp đã chạy xong và định nghĩa thứ nhất đã bị ghi đè mất dấu vết.

## Tóm tắt

- Descriptor là đối tượng trên lớp có `__get__`/`__set__`/`__delete__`. Data descriptor (có `__set__` hoặc `__delete__`) thắng `__dict__` của instance; non-data descriptor thua.
- `property`, method, `classmethod`, `staticmethod`, `cached_property`, `__slots__` đều là descriptor. `self` chỉ là kết quả của `function.__get__`.
- `__set_name__` (Python 3.6, PEP 487) cho descriptor biết tên mình; dùng để viết kiểm tra dữ liệu một lần, dùng cho mọi lớp.
- `__init_subclass__` (Python 3.6, PEP 487) chạy khi lớp con được tạo: đăng ký plugin, kiểm tra lớp con, nhận tham số từ dòng `class`.
- Metaclass là lớp của lớp; quy trình tạo lớp: `__prepare__` → thân lớp → `__new__` (gọi `__set_name__`, `__init_subclass__`) → `__init__`. Tạo instance đi qua `Meta.__call__`.
- Thứ tự chọn: class decorator → `__init_subclass__` → metaclass. Metaclass lan sang mọi lớp con và gây xung đột khi đa kế thừa.
- Bên dưới, CPython chuyên biệt hóa `LOAD_ATTR` cho thuộc tính thường, slot, property; descriptor tự viết không có đường tắt và chậm hơn rõ rệt. Đặt kiểm tra ở biên, không ở vòng lặp nóng.

Chương 18 sẽ đi xuống tầng mà chúng ta vừa chạm vào: bytecode, interpreter chuyên biệt hóa, đếm tham chiếu và bộ thu gom rác — những thứ quyết định vì sao báo cáo của chị Hà chạy 40 phút.
