---
chapter: 14
title: "Type hint: bắt lỗi trước khi chạy"
part: 2
code: code/chapter-14
---

# Chương 14. Type hint: bắt lỗi trước khi chạy

## Mục tiêu

Chương 13 cho chúng ta lưới an toàn bằng test: chạy code, so kết quả. Nhưng test chỉ bắt được lỗi ở những đường đi mà ai đó đã nghĩ tới để viết test. Chương này thêm một lưới thứ hai, giăng sớm hơn: **type hint** (chú thích kiểu) và **bộ kiểm tra kiểu tĩnh** (static type checker), công cụ đọc mã nguồn và báo lỗi mà không cần chạy chương trình. Đọc xong chương, bạn sẽ:

- hiểu type hint là gì và *không* là gì: CPython không kiểm tra chúng lúc chạy;
- viết được chú thích cho hàm, biến, collection; dùng `X | None`, `Callable`, `Iterable`;
- dùng cú pháp generic mới `class Kho[T]`, `def f[T]`, `type X = ...` (từ Python 3.12, PEP 695);
- dùng `Protocol` cho kiểu theo cấu trúc, `TypedDict` cho dữ liệu dạng dict, `Literal`, `overload` và `TypeIs`;
- biết ba bộ kiểm tra phổ biến là mypy, pyright và ty khác nhau thế nào;
- hiểu **annotation trì hoãn** (từ Python 3.14, PEP 649 và PEP 749): annotation được lưu và tính ra sao bên trong CPython, và dùng module `annotationlib` để đọc chúng an toàn.

Người đến từ Java, C# hay TypeScript sẽ thấy cú pháp quen. Điều khác biệt cốt lõi là ở Python, kiểu là một lớp thông tin *tùy chọn* đặt lên trên một ngôn ngữ động. Hiểu ranh giới đó là chìa khóa để dùng type hint có ích mà không bị nó làm phiền.

## Câu chuyện: ba gạch đỏ trước giờ ăn trưa

Giữa tháng 6/2026, Lan viết lại phần đọc dữ liệu của Sổ nhỏ để chuẩn bị nối với API của cửa hàng. Sau sự cố chữ "amout" ở Chương 9, cô muốn mỗi dòng dữ liệu có hình dạng rõ ràng.

Anh Quân đi ngang, nhìn màn hình rồi hỏi:

— Em có bật kiểm tra kiểu trong editor chưa?

— Em có viết type hint đầy đủ mà anh. Nhưng chạy thì Python có kiểm tra đâu.

— Python không kiểm. Nhưng có công cụ kiểm. Bật lên thử xem.

Anh cài pyright cho editor của Lan. Ba dòng lập tức gạch đỏ. Dòng thứ nhất: hàm `doc` hứa trả về danh sách dòng có `amount_vnd` kiểu `int`, nhưng giá trị lấy thẳng từ `csv.DictReader` là `str`. Dòng thứ hai: cô cộng một số với chuỗi `" đồng"` khi in. Dòng thứ ba: cô gọi `bao_cao("zalo")` trong khi hàm chỉ nhận hai kênh bán `"cua_hang"` và `"online"`.

— Cái thứ nhất mà lọt qua, — anh Quân nói, — thì em sẽ có một cái tổng doanh thu kiểu `"4500025000"`. Không lỗi gì cả. Chỉ sai.

Lan nhìn ba dòng gạch đỏ. Chưa chạy một lần nào, chưa viết một test nào.

— Thế sao không ai bắt Python kiểm tra luôn lúc chạy cho xong ạ?

— Vì như thế thì chậm, và vì Python ra đời không có kiểu. Type hint là thứ được thêm vào sau gần 25 năm, theo cách không làm vỡ code của ai. Để anh chỉ em nó nằm ở đâu.

## Kiến thức

### 1. Type hint là siêu dữ liệu, không phải ràng buộc

Type hint được chuẩn hóa từ Python 3.5 (PEP 484), cú pháp chú thích biến từ 3.6 (PEP 526). Về mặt ngôn ngữ, chúng là **annotation**: biểu thức đặt sau dấu `:` của tham số, sau `->` của hàm, hoặc sau tên biến. CPython lưu chúng lại, nhưng **không dùng chúng để kiểm tra gì cả** khi chạy.

{{py:chapter-14/type_hint_khong_kiem_luc_chay}}

{{out:chapter-14/type_hint_khong_kiem_luc_chay}}

Dòng 1 là lỗi mà anh Quân nhắc: `noi_nham` được chú thích nhận `list[str]` và trả về `str`, hoàn toàn nhất quán, và nó nối `"45000"` với `"25000"` thành `"4500025000"`. Kiểu không sai, *ý định* mới sai. Còn `cong_doanh_thu` chú thích nhận `list[int]`; gọi với `list[str]` vẫn được phép, và chỉ vỡ ở bên trong `sum()` với thông báo không nhắc gì tới type hint.

Dòng 2 cho thấy annotation nằm ở đâu: đọc được lúc chạy qua `typing.get_type_hints()` (hoặc `annotationlib.get_annotations()`, xem Góc chuyên sâu). Thư viện như `dataclasses`, FastAPI, Pydantic dựa vào đúng thông tin này để sinh code hay kiểm tra dữ liệu.

Dòng 3 là một bộ kiểm tra lúc chạy tối giản: decorator `kiem_kieu` đọc type hint rồi `isinstance` từng đối số. Nó chỉ hiểu kiểu "trơn" như `int`, `str`; với `list[int]` nó phải duyệt từng phần tử, với `Callable[[int], str]` thì gần như bất khả. Và mỗi lời gọi hàm giờ tốn thêm chi phí kiểm tra. Đó là lý do CPython không làm việc này, và lý do hệ sinh thái chọn hướng khác: **kiểm tra tĩnh**, một lần, trên mã nguồn, trước khi chạy.

### 2. Cú pháp cơ bản

Phần lớn type hint hằng ngày chỉ cần vài mẫu:

```python
def tong(cac_dong: list[int], thue: float = 0.0) -> int: ...
ten: str = "Hoa Mai"
cua_hang: dict[int, str] = {}
ngay_ban: date | None = None            # X | None, từ Python 3.10 (PEP 604)
xu_ly: Callable[[str], int] = parse_so_tien
```

Collection có sẵn viết thẳng `list[int]`, `dict[str, int]`, `tuple[int, str]`, `tuple[int, ...]` (từ Python 3.9, không cần `typing.List`). `X | None` nghĩa là "X hoặc None", thứ mà sách cũ viết là `Optional[X]`.

Một nguyên tắc thiết kế quan trọng: **nhận rộng, trả hẹp**. Tham số nên dùng kiểu trừu tượng nhất đủ dùng, như `Iterable[int]` nếu hàm chỉ duyệt một lần, `Sequence[int]` nếu cần `len` và chỉ số, `Mapping[str, int]` nếu chỉ đọc dict. Giá trị trả về nên dùng kiểu cụ thể như `list[int]`, để người gọi biết chính xác mình được gì. Hàm `tong(cac_dong: Iterable[int])` nhận được cả list, tuple, set, generator; hàm `tong(cac_dong: list[int])` bắt người gọi phải tạo list.

Hai kiểu đặc biệt hay bị nhầm. `Any` là "tắt kiểm tra": mọi thao tác trên giá trị `Any` đều hợp lệ, và `Any` lây lan sang mọi thứ nó chạm vào. `object` là "kiểu bất kỳ, nhưng chỉ được làm những gì mọi đối tượng đều làm được": muốn gọi `.upper()` trên một `object` thì phải thu hẹp bằng `isinstance` trước. Khi không biết kiểu, `object` an toàn hơn `Any`.

### 3. Bộ kiểm tra tĩnh: mypy, pyright, ty

Một bộ kiểm tra kiểu tĩnh đọc mã nguồn, suy luận kiểu của mọi biểu thức, rồi so với chú thích. Không chạy code, nên không cần dữ liệu, mạng, cơ sở dữ liệu. Đây là file có ba lỗi trong câu chuyện:

{{code:chapter-14/_kiem_tinh_ch14.py}}

Trên máy tác giả, pyright 1.1.414 (cài ngoài môi trường `uv` của sách) báo:

```text
_kiem_tinh_ch14.py:17:16 - error: Type "list[dict[str, str | Any]]" is not assignable to return type "list[DongCSV]" (reportReturnType)
_kiem_tinh_ch14.py:25:7 - error: Operator "+" not supported for types "int" and "Literal[' đồng']" (reportOperatorIssue)
_kiem_tinh_ch14.py:26:9 - error: Argument of type "Literal['zalo']" cannot be assigned to parameter "kenh" of type "Literal['cua_hang', 'online']" in function "bao_cao"
    Type "Literal['zalo']" is not assignable to type "Literal['cua_hang', 'online']"
      "Literal['zalo']" is not assignable to type "Literal['cua_hang']"
      "Literal['zalo']" is not assignable to type "Literal['online']" (reportArgumentType)
3 errors, 0 warnings, 0 informations
```

Ba lỗi, đúng ba dòng gạch đỏ của Lan. Lỗi thứ nhất đáng chú ý nhất: pyright biết `csv.DictReader` sinh ra `dict[str, str | Any]` nhờ **file stub** của thư viện chuẩn, và biết `DongCSV` yêu cầu `amount_vnd: int`. Không test nào của Chương 13 bắt được lỗi này nếu không có dữ liệu thử đi qua đúng hàm `doc`.

Ba công cụ phổ biến hiện nay:

| Công cụ | Ai làm, viết bằng gì | Điểm mạnh | Ghi chú |
|---|---|---|---|
| **mypy** | Dự án cộng đồng do Jukka Lehtosalo khởi xướng; viết bằng Python, biên dịch bằng mypyc | Lâu đời nhất, gần như là bản tham chiếu cho PEP về typing; hệ plugin (Django, Pydantic) | `mypy --strict src/` ([mypy-lang.org](https://mypy-lang.org/)) |
| **pyright** | Microsoft; viết bằng TypeScript, chạy trên Node.js | Nhanh, suy luận kiểu mạnh, là lõi của Pylance trong VS Code | `pyright src/` ([github.com/microsoft/pyright](https://github.com/microsoft/pyright)) |
| **ty** | Astral (công ty làm ra uv và ruff); viết bằng Rust | Rất nhanh, tích hợp với hệ công cụ Astral; còn mới, chưa đủ mọi tính năng | `uvx ty check` ([github.com/astral-sh/ty](https://github.com/astral-sh/ty)) |

Môi trường code của sách chỉ cài numpy và pytest, nên không có ví dụ nào trong sách chạy mypy hay ty. Ba công cụ đều đọc cùng một chuẩn (các PEP về typing và đặc tả tại [typing.python.org](https://typing.python.org/)), nhưng khác nhau ở mức độ suy luận và ở các trường hợp biên: cùng một đoạn code có thể bị công cụ này báo lỗi, công cụ kia bỏ qua. Một dự án nên chọn **một** công cụ làm chuẩn cho CI. Chương 29 sẽ đưa bộ kiểm tra kiểu vào quy trình CI của Sổ nhỏ.

### 4. Generic với cú pháp PEP 695

Hàm `dau_tien(xs)` trả về phần tử đầu của một dãy. Nếu `xs` là `list[int]` thì kết quả là `int`; nếu là `list[str]` thì là `str`. Viết `-> object` thì mất thông tin, viết `-> Any` thì tắt kiểm tra. Cái cần là một **biến kiểu** (type variable): "kiểu T nào đó, và kết quả cũng là T ấy".

Từ Python 3.12 (PEP 695), biến kiểu được khai báo ngay trong ngoặc vuông sau tên hàm hoặc tên lớp:

{{py:chapter-14/generic_pep695_kho}}

{{out:chapter-14/generic_pep695_kho}}

`class Kho[T]` khai báo một lớp generic: `Kho[int]` là kho chứa số nguyên, `Kho[GiaoDich]` là kho chứa giao dịch. Bên trong lớp, `T` dùng như một kiểu bình thường. `def dau_tien[T](xs: Iterable[T], mac_dinh: T) -> T` nói với bộ kiểm tra rằng kiểu trả về khớp với kiểu phần tử.

`def tong_tien[N: (int, Decimal)]` là biến kiểu **có ràng buộc** (constrained): `N` chỉ có thể là đúng `int` hoặc đúng `Decimal`. Nhờ vậy bộ kiểm tra cấm gọi `tong_tien` với `float`, đúng tinh thần "không dùng float cho tiền" của Chương 3. Viết `[N: SoThuc]` với một kiểu duy nhất sau dấu hai chấm là **cận trên** (bound): `N` là `SoThuc` hoặc bất kỳ lớp con nào của nó.

`type MaCuaHang = int` là **bí danh kiểu** (type alias) theo cú pháp mới. `type TheoCuaHang[V] = dict[MaCuaHang, list[V]]` là bí danh có tham số.

Phần "Bên trong" của output cho thấy cú pháp mới không phải phép màu. `Kho.__type_params__` chứa một đối tượng `TypeVar` mà CPython tự tạo. Lớp `Kho` được ngầm cho kế thừa `typing.Generic`, nên `Kho[int]` hoạt động và trả về một "alias" có `__origin__` trỏ về `Kho`. Ràng buộc của `N` lưu ở `__constraints__`. `T.__infer_variance__` bằng `True`: với cú pháp mới, bộ kiểm tra tự suy ra **phương sai** (variance) của `T` từ cách nó được dùng trong lớp, thay vì bắt người viết khai báo `covariant=True` như cách cũ.

Chi tiết thú vị nhất là dòng cuối. `type ChuaDinhNghia = LopSeDinhNghiaSau` tham chiếu một lớp *chưa tồn tại*, vậy mà dòng đó không lỗi. Giá trị của bí danh chỉ được tính **lười** khi có người đọc `__value__`. Đọc trước khi lớp được định nghĩa thì `NameError`; đọc sau thì được. Cơ chế này giống hệt annotation trì hoãn ở Góc chuyên sâu.

> **Lưu ý:** code cũ viết `T = TypeVar("T")` ở cấp module rồi `class Kho(Generic[T])`. Cách đó vẫn chạy, và bạn sẽ gặp nó rất nhiều. Code mới cho Python 3.12 trở lên nên dùng cú pháp PEP 695: ngắn hơn, phạm vi của `T` rõ ràng (chỉ trong lớp/hàm), và không còn cảnh hai hàm vô tình dùng chung một `T` toàn cục.

### 5. Protocol: kiểu theo cấu trúc

Sổ cái của Sổ nhỏ cộng tiền từ nhiều loại chứng từ: hóa đơn, phiếu trả hàng, phiếu thu. Chúng không có chung lớp cha, và Lan không muốn ép chúng vào một cây kế thừa chỉ để hàm `tong_so_cai` chấp nhận. Điều duy nhất hàm cần là: mỗi chứng từ có phương thức `tong_tien()` trả về `int`.

Đó là **duck typing** ("nếu nó kêu như vịt...") mà Python vẫn làm từ đầu. `typing.Protocol` (từ Python 3.8, PEP 544) cho phép *mô tả* con vịt đó để bộ kiểm tra tĩnh hiểu:

{{py:chapter-14/protocol_co_tong_tien}}

{{out:chapter-14/protocol_co_tong_tien}}

`HoaDon` và `PhieuTraHang` không kế thừa `CoTongTien` (dòng 2), nhưng bộ kiểm tra coi chúng thỏa mãn `CoTongTien` vì có đúng phương thức với đúng chữ ký. Đây là **kiểu theo cấu trúc** (structural typing), giống interface của Go hay TypeScript, khác với **kiểu theo danh nghĩa** (nominal typing) của Java, nơi lớp phải khai báo `implements`.

Decorator `@runtime_checkable` cho phép dùng protocol với `isinstance` lúc chạy. Nhưng hãy nhìn dòng 4 và 7: `GiaMao` có một *thuộc tính* tên `tong_tien` là chuỗi, và `isinstance(GiaMao(), CoTongTien)` vẫn trả về `True`. Kiểm tra lúc chạy chỉ xem tên có tồn tại không, không kiểm chữ ký, kiểu trả về, thậm chí không kiểm có gọi được không. Bộ kiểm tra tĩnh thì sẽ từ chối `GiaMao` ngay. Kết luận: dùng `Protocol` chủ yếu cho kiểm tra tĩnh; nếu dùng `isinstance` với protocol, hãy nhớ nó lỏng hơn nhiều so với tên gọi.

Thư viện chuẩn đầy protocol ngầm: `Iterable` là "có `__iter__`", `Sized` là "có `__len__`", `SupportsInt`, `SupportsAbs`... Phần 3 của sách, bắt đầu từ Chương 15, sẽ cho thấy cả ngôn ngữ Python được xây trên những giao thức như vậy.

### 6. TypedDict, Literal, overload và TypeIs

Dữ liệu từ CSV, JSON, API đến dưới dạng `dict`. Chuyển ngay sang `dataclass` là lý tưởng (Chương 9), nhưng nhiều khi ta phải làm việc với dict một lúc: truyền thẳng sang `json.dumps`, nhận từ thư viện khác. `TypedDict` (từ Python 3.8, PEP 589) mô tả một dict với các khóa cố định và kiểu cho từng khóa:

{{py:chapter-14/typeddict_literal_overload}}

{{out:chapter-14/typeddict_literal_overload}}

Mục 1 cho thấy sự thật lúc chạy: một giá trị `DongCSV` *chỉ là* `dict`. Không có lớp mới, không có kiểm tra; dict sai kiểu `{"amount_vnd": "25.000"}` vẫn tạo được bình thường. Mọi giá trị của `TypedDict` nằm ở bộ kiểm tra tĩnh, nơi lỗi "amout" của Chương 9 sẽ bị bắt ngay: `dong["amout_vnd"]` là khóa không tồn tại trong `DongCSV`. Các đánh dấu `NotRequired` (từ Python 3.11, PEP 655) và `ReadOnly` (từ Python 3.13, PEP 705) được lưu lại thành `__optional_keys__`, `__readonly_keys__` để công cụ đọc.

`Literal["cua_hang", "online"]` (từ Python 3.8, PEP 586) là kiểu chỉ gồm đúng những giá trị liệt kê. Nó thay cho "chuỗi ma thuật" hoặc là phương án nhẹ hơn `enum` khi giá trị đến từ JSON.

`@overload` mô tả một hàm có nhiều chữ ký: `doc_tien(str)` trả về `int`, `doc_tien(None)` trả về `None`. Không có overload, kiểu trả về phải là `int | None` cho mọi lời gọi, và người gọi `doc_tien("45.000")` phải kiểm `None` dù biết chắc không thể là `None`. Các hàm `@overload` chỉ là khai báo cho bộ kiểm tra; CPython ghi nhận chúng (từ Python 3.11, `typing.get_overloads()` đọc lại được) rồi để hàm cuối cùng, hàm không có decorator, làm việc thật.

`TypeIs` (từ Python 3.13, PEP 742) dành cho hàm kiểm tra tự viết. `def la_kenh(x: str) -> TypeIs[KenhBan]` nói với bộ kiểm tra: "nếu hàm trả về `True`, hãy coi `x` là `KenhBan` trong nhánh `if`". Lúc chạy, nó chỉ là một hàm trả về `bool` bình thường.

### 7. Gõ kiểu từng bước

Python cho phép **gõ kiểu từng bước** (gradual typing): code không có chú thích vẫn hợp lệ, và bộ kiểm tra coi phần chưa chú thích là `Any`. Một dự án lớn không cần thêm type hint cho mọi thứ trong một ngày. Nhóm Sổ nhỏ làm theo thứ tự: chú thích các hàm công khai của module lõi (đọc dữ liệu, tính tiền) trước; bật chế độ nghiêm ngặt từng module một; code mới bắt buộc có type hint.

Vài lối thoát khi bộ kiểm tra sai hoặc khi bạn biết điều nó không biết:

- `typing.cast(int, x)` nói "tin tôi, `x` là `int`". Lúc chạy nó không làm gì, chỉ trả về `x`.
- `# type: ignore[ma-loi]` tắt một lỗi trên một dòng. Luôn ghi mã lỗi cụ thể để không vô tình tắt cả những lỗi khác.
- File **stub** `.pyi` chứa chữ ký không có thân hàm, dành cho thư viện viết bằng C hoặc chưa có type hint. Thư viện chuẩn có stub trong dự án typeshed. Một package tuyên bố có type hint bằng cách đặt file rỗng `py.typed` cạnh mã nguồn (PEP 561).

Type hint cũng có giới hạn. Chúng không thay test: hàm `noi_nham` ở mục 1 đúng kiểu mà sai nghĩa. Chúng không bắt lỗi dữ liệu lúc chạy: CSV vẫn có thể chứa ngày 31/02. Và code động thật sự, như `getattr` với tên tính lúc chạy, metaclass sinh thuộc tính (Chương 17), thường vượt quá khả năng mô tả của hệ kiểu.

## Góc chuyên sâu: annotation trì hoãn và `annotationlib`

Câu hỏi của anh Quân với Lan lần này: "Khi em viết `def tong(a: int) -> int`, dòng `int` đó được tính lúc nào, và kết quả nằm ở đâu?"

Câu trả lời đã thay đổi ba lần trong lịch sử Python.

**Đến Python 3.13**: annotation được tính **ngay lúc `def` chạy**, và kết quả lưu vào dict `__annotations__` của hàm. Hệ quả: tham chiếu tới lớp chưa định nghĩa (rất hay gặp, ví dụ phương thức của `CuaHang` trả về `CuaHang`) gây `NameError`, nên người ta phải viết annotation thành chuỗi `"CuaHang"`. Và mọi annotation đều tốn chi phí lúc import, kể cả khi không ai đọc.

**PEP 563** (Python 3.7) đưa ra `from __future__ import annotations`: trình biên dịch không tính annotation mà lưu *nguyên văn mã nguồn* dưới dạng chuỗi. Giải quyết được chuyện tham chiếu trước, nhưng làm khổ các thư viện cần kiểu thật lúc chạy (dataclasses, Pydantic, FastAPI): chúng phải `eval` lại chuỗi, trong đúng namespace, và thường sai khi annotation tham chiếu biến cục bộ. PEP 563 chưa bao giờ được bật mặc định.

**PEP 649 và PEP 749** (từ Python 3.14) chọn đường thứ ba: **đánh giá trì hoãn** (deferred evaluation). Trình biên dịch gói toàn bộ annotation của một hàm, lớp hay module vào một *hàm ẩn* tên `__annotate__`. Chỉ khi có người hỏi tới annotation, hàm đó mới được gọi.

{{py:chapter-14/annotationlib_tri_hoan}}

{{out:chapter-14/annotationlib_tri_hoan}}

Đi qua từng dòng.

**Dòng 1.** Hàm `tong` có ba annotation, hai trong số đó gọi `kieu_dat_tien()` có tác dụng phụ là tăng biến đếm. Sau `def`, biến đếm vẫn là 0: không annotation nào được tính. Và `b: CuaHang` tham chiếu một lớp chưa tồn tại mà không lỗi, không cần dấu nháy.

**Dòng 2–4.** Module `annotationlib` (mới trong 3.14) đọc annotation theo ba **định dạng**. `Format.STRING` trả về mã nguồn dạng chuỗi, như PEP 563. `Format.FORWARDREF` trả về giá trị thật cho tên đã tồn tại và đối tượng `ForwardRef("CuaHang")` cho tên chưa tồn tại; đây là định dạng các thư viện như dataclasses dùng để không bị vỡ. `Format.VALUE`, mặc định, tính thật và ném `NameError` nếu tên chưa có.

Để ý biến đếm. Sau khi đọc dạng `STRING`, `dem` đã là 1; sau `FORWARDREF` là 4. Hàm `__annotate__` do trình biên dịch sinh ra chỉ thực sự hỗ trợ định dạng `VALUE`. Để có `STRING` và `FORWARDREF`, `annotationlib` *chạy lại* chính code object của `__annotate__` trong một môi trường giả: một dict globals đặc biệt mà mỗi lần tra tên trả về một đối tượng "ghi lại biểu thức" (`_Stringifier`), hỗ trợ mọi toán tử dunder để dựng lại chuỗi mã nguồn. Trước đó, nó còn thử gọi với globals thật để kiểm xem hàm có hỗ trợ chế độ này không; chính những lần thử ấy đã gọi `kieu_dat_tien` thật. Bài học: **không đặt tác dụng phụ trong annotation**. Số lần một biểu thức annotation được tính là chi tiết cài đặt, có thể đổi giữa các phiên bản.

**Dòng 5.** Sau khi `CuaHang` được định nghĩa, `Format.VALUE` chạy được, và biến đếm tăng từ 4 lên 7: lần thử `VALUE` thất bại ở bước 4 đã kịp tính `kieu_dat_tien("a")` trước khi vấp `CuaHang`, và lần thành công tính lại cả hai annotation có tác dụng phụ. Kết quả thành công được lưu đệm vào `__annotations__` của hàm, nên hỏi thêm lần nữa thì biến đếm đứng yên. Lần thất bại thì không được lưu: `__annotate__` sẽ chạy lại từ đầu ở lần hỏi sau.

**Dòng 6.** `tong.__annotate__` là một hàm Python bình thường. Lớp `CuaHang` cũng có `__annotate__` riêng; `__annotations__` của lớp được tính lười từ nó.

**Dòng 7.** Bytecode tạo hàm `f(a: int) -> str`: có *hai* lệnh `MAKE_FUNCTION`. Lệnh thứ nhất tạo hàm `__annotate__` từ một code object riêng; lệnh thứ hai tạo `f`; rồi `SET_FUNCTION_ATTRIBUTE annotate` gắn cái thứ nhất vào cái thứ hai. Không có lệnh `LOAD_GLOBAL int` nào chạy lúc `def`. Nếu disassemble code object của `__annotate__`, ta sẽ thấy nó kiểm tra tham số `format`: lớn hơn 2 (tức `FORWARDREF` hoặc `STRING`) thì ném `NotImplementedError`, để `annotationlib` chuyển sang cơ chế môi trường giả ở trên; còn lại thì `LOAD_GLOBAL int`, `LOAD_GLOBAL str`, `BUILD_MAP` và trả về dict.

**Dòng 8.** `from __future__ import annotations` vẫn hoạt động trong 3.14 và 3.15, và vẫn biến annotation thành chuỗi. Theo PEP 749, nó sẽ bị đánh dấu lỗi thời (deprecated) trong tương lai. Code mới cho Python 3.14 trở lên không cần dòng này nữa.

Về chi phí: với đánh giá trì hoãn, một module có hàng nghìn hàm chú thích kiểu không còn tốn thời gian tính annotation lúc import, chỉ tốn thêm một hàm `__annotate__` nhỏ cho mỗi đối tượng có annotation. Đổi lại, lần đầu đọc annotation (ví dụ khi `@dataclass` xử lý một lớp) mới trả giá. Với phần lớn chương trình, kể cả Sổ nhỏ, đó là một sự trao đổi có lợi, vì gần như không ai đọc annotation của mọi hàm.

Lời khuyên thực tế cho code đọc annotation lúc chạy: dùng `annotationlib.get_annotations(obj, format=Format.FORWARDREF)` khi cần an toàn với tham chiếu trước, `typing.get_type_hints()` khi cần kiểu đã giải đầy đủ. Đừng đọc trực tiếp `obj.__annotations__` của lớp. Thuộc tính đó trên lớp có quy tắc kế thừa và tính lười phức tạp, và hai hàm trên đã xử lý đúng những quy tắc ấy.

## Lỗi thường gặp

**Tưởng type hint được kiểm tra lúc chạy.** `def f(x: int)` không ngăn ai gọi `f("abc")`. Muốn kiểm tra dữ liệu từ bên ngoài (CSV, JSON, API), phải tự kiểm hoặc dùng thư viện xác thực dữ liệu; type hint chỉ giúp bộ kiểm tra tĩnh.

**Lạm dụng `Any`.** Một `Any` ở hàm đọc dữ liệu lan khắp chương trình và tắt kiểm tra ở mọi nơi dữ liệu đó đi qua. Dùng `object` khi chưa biết kiểu, rồi thu hẹp bằng `isinstance`.

**Tham số mặc định `None` mà không ghi `| None`.** `def f(ngay: date = None)` bị các bộ kiểm tra hiện đại báo lỗi. Viết `ngay: date | None = None`.

**Dùng `list[int]` cho tham số chỉ để đọc.** Người gọi có tuple hay generator phải chuyển thành list. Dùng `Iterable` hoặc `Sequence`. Ngoài ra `list` là bất biến về kiểu (invariant): `list[bool]` không dùng được ở chỗ cần `list[int]`, dù `bool` là lớp con của `int`, vì hàm có thể `append` một `int` vào list của bạn. `Sequence[int]` chỉ đọc nên chấp nhận `list[bool]`.

**Tin `isinstance` với Protocol.** Như ví dụ `GiaMao`: chỉ kiểm tên, không kiểm chữ ký.

**Đặt tác dụng phụ hoặc tính toán nặng trong annotation.** Với đánh giá trì hoãn, nó có thể chạy không lần nào hoặc nhiều lần.

**Rải `# type: ignore` không có mã lỗi.** Vài tháng sau không ai biết dòng đó che giấu lỗi gì. Luôn ghi mã cụ thể, và bật tùy chọn báo `ignore` thừa (mypy có `--warn-unused-ignores`).

**Chạy hai bộ kiểm tra khác nhau trên CI.** Chúng bất đồng ở các trường hợp biên, và nhóm sẽ phải chiều cả hai. Chọn một.

## Bài tập

1. Thêm type hint đầy đủ cho module `_bao_cao_ch13.py` của Chương 13, đặc biệt tham số `client` của `tong_cac_cua_hang`: định nghĩa một `Protocol` tên `ClientCuaHang` có phương thức `get_json(url: str) -> dict[str, int]`.
2. Viết `class KetQua[T, E: Exception]` mô tả "hoặc giá trị T, hoặc lỗi E" với hai phương thức `ok()` và `loi()`. In `KetQua.__type_params__` và `__bound__` của tham số thứ hai.
3. Viết `TypedDict` cho một dòng JSON trả về từ API cửa hàng: `{"ma": int, "ten": str, "doanh_thu": int, "ghi_chu"?: str}`. Viết hàm `kiem_tra(d: dict[str, object]) -> TypeIs[DongAPI]` kiểm tra lúc chạy đủ khóa bắt buộc và đúng kiểu, dựa trên `__required_keys__` và `get_type_hints`.
4. Dùng `@overload` viết hàm `lay(ma: int) -> CuaHang` và `lay(ma: list[int]) -> list[CuaHang]`. Kiểm tra `get_overloads` trả về đúng hai chữ ký.
5. Viết một lớp `CuaHang` có phương thức `gop(self, khac: CuaHang) -> CuaHang` (không dấu nháy, không `from __future__`). In `annotationlib.get_annotations(CuaHang.gop, format=Format.STRING)` và giải thích vì sao trên Python 3.13 đoạn code này sẽ ném `NameError`.
6. **Thử thách.** Mở rộng decorator `kiem_kieu` ở mục 1 để kiểm tra được `list[X]`, `dict[K, V]`, `X | Y` và `Literal[...]`, dùng `typing.get_origin()` và `typing.get_args()`. Đo chi phí: gọi một hàm có decorator một triệu lần, so với không có decorator, và in tỉ lệ. Kết quả đó giải thích gì về lựa chọn kiểm tra tĩnh của cộng đồng Python?

*Gợi ý:* bài 6: `get_origin(list[int]) is list`, `get_args(list[int]) == (int,)`; `get_origin(int | str)` là `types.UnionType`; với `Literal` thì so `in get_args(...)`.

## Tóm tắt

- Type hint là annotation: CPython lưu lại nhưng không kiểm tra lúc chạy. Giá trị của chúng nằm ở bộ kiểm tra tĩnh (mypy, pyright, ty), ở editor, và ở thư viện đọc kiểu lúc chạy.
- Nhận rộng (`Iterable`, `Sequence`, `Mapping`), trả hẹp (`list`, `dict`); ưu tiên `object` hơn `Any`; `X | None` thay `Optional[X]`.
- Generic theo cú pháp PEP 695 (từ 3.12): `class Kho[T]`, `def f[T]`, `[N: (int, Decimal)]`, `type X = ...`; CPython tự tạo `TypeVar`, bí danh được tính lười.
- `Protocol` cho kiểu theo cấu trúc; `isinstance` với protocol chỉ kiểm tên. `TypedDict` lúc chạy chỉ là `dict`. `Literal`, `@overload`, `TypeIs` mô tả chính xác hơn những gì code làm.
- Từ Python 3.14 (PEP 649/749), annotation được gói vào hàm `__annotate__` và chỉ tính khi được hỏi; `annotationlib` đọc chúng theo ba định dạng `VALUE`, `FORWARDREF`, `STRING`. Không cần dấu nháy cho tham chiếu trước, không cần `from __future__ import annotations`.
- Type hint không thay test, và test không thay type hint: hai lưới bắt hai loại lỗi khác nhau.

Phần 2 khép lại ở đây. Lan đã có một công cụ có cấu trúc, có test, có kiểu. Mùa tựu trường sắp tới sẽ đặt nó trước một thử thách khác hẳn: không phải đúng hay sai, mà là nhanh hay chậm.
