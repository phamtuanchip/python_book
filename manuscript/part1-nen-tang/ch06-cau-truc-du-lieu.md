---
chapter: 6
title: "Cấu trúc dữ liệu: list, tuple, dict, set và frozendict"
part: 1
code: code/chapter-06
---

# Chương 6. Cấu trúc dữ liệu: list, tuple, dict, set và frozendict

## Mục tiêu

Lỗi đầu tiên Lan gặp trong cuốn sách này không phải lỗi cú pháp. Đó là một giao dịch bị cộng hai lần vì xuất hiện trong cả hai tệp CSV. Cộng tay trong Excel, cô không thấy. Trong chương này, chúng ta sửa lỗi đó cho tử tế, và trên đường đi học bốn cấu trúc dữ liệu mà mọi chương trình Python đều dựa vào.

Đọc xong chương, bạn sẽ:

- dùng list và tuple đúng vai: list là dãy khả biến, tuple là bản ghi bất biến; hiểu bí danh (*aliasing*), sao chép nông và sâu;
- dùng dict để tra cứu và cộng theo nhóm, set để khử trùng và làm phép toán tập hợp;
- biết `frozendict`, kiểu dict bất biến có sẵn trong builtins (từ Python 3.15, PEP 814), và khi nào nó hơn `MappingProxyType`;
- dùng module `collections` (`Counter`, `defaultdict`, `deque`, `namedtuple`) cùng `heapq` và `bisect`;
- hiểu cài đặt bên trong CPython: list cấp dư, dict "compact" với địa chỉ mở, set băm; tự đo bằng `sys.getsizeof` và `timeit`, và tự kiểm chứng công thức trong mã nguồn C.

## Câu chuyện: hai tệp, ba giao dịch, bốn dòng

Thứ Hai tuần thứ ba của tháng 3/2026. Lan nhận lại hai tệp CSV quen thuộc: một tệp chị Hà xuất từ máy Windows ở văn phòng, một tệp xuất lại từ chiếc MacBook của nhân viên cửa hàng. Trong đêm cộng sổ đầu tháng, cô đã cộng tay bằng Excel và ra con số sai vì vài trăm giao dịch có mặt trong cả hai tệp. Ở chương 4, cô đã xử lý chuyện tên mặt hàng NFC/NFD. Giờ là lúc làm cho cái script không bao giờ cộng trùng nữa.

— Em định thế này, — Lan nói với anh Quân. — Đọc hết các dòng vào một list. Với mỗi dòng mới, em duyệt list xem mã giao dịch đã có chưa.

— Được. Với ba dòng thì được. Với 2,4 triệu dòng thì sao?

Lan nhẩm. Mỗi dòng mới duyệt trung bình một nửa list. 2,4 triệu nhân 1,2 triệu...

— Gần ba nghìn tỉ phép so sánh, — anh Quân nói thay. — Đó là lý do Python có `set`. Hỏi "mã này đã gặp chưa" với set mất thời gian gần như không đổi, dù set có ba phần tử hay ba triệu. Hôm nay em học bốn cấu trúc, và cuối buổi anh cho em xem vì sao set làm được điều đó.

Anh vẽ lên bảng trắng ba ô: list cho những thứ cần đi theo thứ tự, dict cho tra cứu và cộng nhóm, set cho câu hỏi "có hay không".

![Chọn cấu trúc dữ liệu theo nhu cầu: list để duyệt theo thứ tự, dict để tra cứu và cộng nhóm, set để kiểm tra mã đã gặp](assets/images/collections.svg)

## Kiến thức

### 1. list và tuple: dãy khả biến và bản ghi bất biến

**list** là dãy có thứ tự, khả biến (*mutable*): thêm, xóa, sửa phần tử tại chỗ. **tuple** cũng là dãy có thứ tự nhưng bất biến (*immutable*): một khi tạo ra, không đổi được số phần tử hay phần tử nào. Về kỹ thuật cả hai đều chứa được mọi thứ; về quy ước, list thường chứa nhiều phần tử *cùng loại* (các dòng CSV, các mã hàng), còn tuple thường là một *bản ghi* gồm vài trường khác loại (mã, ngày, nhóm, tiền), giống một hàng trong bảng.

{{py:chapter-06/ctdl_list_tuple}}

{{out:chapter-06/ctdl_list_tuple}}

**Chỉ số và cắt lát.** Chỉ số bắt đầu từ 0; chỉ số âm đếm từ cuối (`-1` là phần tử cuối). Cắt lát `ds[bat_dau:ket_thuc:buoc]` trả về list *mới*, nửa mở (không gồm `ket_thuc`); `[::-1]` là thành ngữ đảo ngược. Gán cho lát cắt (`gio_hang[1:3] = ["bút chì"]`) có thể thay một đoạn bằng đoạn khác dài ngắn tùy ý.

**Phương thức khả biến trả về `None`.** `gio_hang.sort()` sắp xếp tại chỗ và trả về `None`, như output phần 2. Đây là quy ước cố ý của Python: một phương thức hoặc sửa đối tượng, hoặc trả về đối tượng mới, không làm cả hai, để bạn không nhầm. Lỗi kinh điển là `gio_hang = gio_hang.sort()`, sau dòng đó `gio_hang` là `None`. Khi cần bản sắp xếp mới, dùng hàm `sorted(gio_hang)`. Để ý thêm: `"SGK Toán 5"` đứng đầu vì chữ hoa có mã Unicode nhỏ hơn chữ thường; sắp xếp tiếng Việt đúng từ điển cần `key=` hoặc `locale`, chủ đề đã chạm tới ở chương 4.

**Bí danh.** Phần 3 là điều quan trọng nhất của mục này, và là di sản trực tiếp của chương 3: tên trong Python là nhãn dán lên đối tượng. `cua_tu = cua_lan` không sao chép gì cả; hai tên cùng dán lên *một* list, nên `append` qua tên này thì tên kia thấy. `cua_lan is cua_tu` là `True`.

**Bẫy `[[0] * 3] * 3`.** Phép `*` trên list nhân *tham chiếu*, không nhân đối tượng. `[[0] * 3] * 3` tạo một list ba phần tử đều trỏ tới *cùng* một list `[0, 0, 0]`; sửa một ô thì cả ba hàng đổi. Comprehension `[[0] * 3 for _ in range(3)]` chạy biểu thức `[0] * 3` ba lần, tạo ba list riêng. Ở tầng trong, `[0] * 3` an toàn vì `0` là số nguyên bất biến.

**Sao chép nông và sâu.** `copy.copy` (hoặc `ds.copy()`, `dict(d)`, `ds[:]`) tạo vỏ mới nhưng các phần tử vẫn là tham chiếu cũ: bản nông vẫn thấy chữ "thước" được thêm vào list bên trong. `copy.deepcopy` đệ quy sao chép mọi thứ. Deepcopy đắt và hiếm khi cần; nếu bạn thấy mình dùng nó thường xuyên, có lẽ cấu trúc dữ liệu nên bất biến ngay từ đầu.

**Tuple và mở gói.** `ma, ngay, *_, tien = giao_dich` mở gói tuple bốn phần tử, `*_` hứng phần giữa không cần. Gán phần tử cho tuple là `TypeError`. Nhưng tuple bất biến *nông*: tuple chứa một list thì list đó vẫn đổi được, và khi đó tuple không còn hashable. Lý do sẽ rõ ở mục dict.

### 2. dict và set: tra cứu theo khóa, khử trùng

**dict** ánh xạ khóa sang giá trị. **set** là tập các phần tử không trùng, không có giá trị đi kèm. Cả hai dùng *bảng băm* (*hash table*) nên tra cứu, thêm, xóa có độ phức tạp trung bình O(1). Đây là lời giải cho bài toán nhập trùng của Lan:

{{py:chapter-06/ctdl_gop_csv_dict_set}}

{{out:chapter-06/ctdl_gop_csv_dict_set}}

Ví dụ đọc `code/data/sales.csv` (ba giao dịch A001, A002, A003) và một tệp thứ hai giả lập từ máy Mac, có lại A002 và A003 cùng một giao dịch mới A004. Set `da_gap` nhớ mọi mã đã thấy; `if ma in da_gap` là phép thử O(1), và hai giao dịch trùng bị bỏ qua. Kết quả: bốn giao dịch duy nhất, tháng 12/2026 vẫn đúng 70.000 đồng như ở các chương trước.

**Cộng theo nhóm.** `tong_theo_nhom.get(nhom, Decimal(0)) + ...` là mẫu "lấy giá trị cũ hoặc mặc định, cộng thêm". Ở mục 4 chúng ta sẽ thấy `defaultdict` và `Counter` làm việc này gọn hơn. Tiền vẫn là `Decimal`, như chương 3 đã dạy.

**dict giữ thứ tự chèn.** Lặp trên `tong_theo_nhom.items()` cho "Sách" trước "Vở, bút" vì đó là thứ tự khóa được thêm vào. Đây là *đảm bảo* của ngôn ngữ từ Python 3.7; trước đó nó chỉ là chi tiết cài đặt của CPython 3.6. Góc chuyên sâu sẽ cho thấy thứ tự đó là hệ quả tự nhiên của cách dict được cài đặt. Set thì *không* giữ thứ tự, vì vậy ví dụ luôn `sorted(...)` trước khi in một set.

**Phép toán tập hợp.** `&` (giao: có ở cả hai tệp), `-` (hiệu), `|` (hợp), `^` (hiệu đối xứng: đúng một tệp). Với chị Hà, `ma_1 & ma_2` trả lời ngay câu "những giao dịch nào bị xuất hai lần?". Set comprehension `{d["txn_id"] for d in ...}` dựng set trong một dòng.

**Khóa phải hashable.** Dòng cuối output: dùng list làm khóa thì `TypeError: cannot use 'list' as a dict key (unhashable type: 'list')`, còn tuple thì được. Một đối tượng *hashable* có `__hash__` trả về số nguyên không đổi trong suốt đời nó, và `__eq__` nhất quán với hash (hai đối tượng bằng nhau phải có cùng hash). Đối tượng khả biến như list không thể hứa điều đó: nếu sửa list sau khi đã làm khóa, hash đổi và dict không bao giờ tìm lại được nó. Vì vậy `list`, `dict`, `set` không hashable; `int`, `str`, `tuple` (nếu mọi phần tử hashable), `frozenset` và `frozendict` thì có.

Vài phương thức dict cần thuộc: `d.get(k, mac_dinh)` không ném lỗi khi thiếu khóa; `d.setdefault(k, [])` trả về giá trị, chèn mặc định nếu thiếu; `d.pop(k, None)`; `d | d2` (từ Python 3.9, PEP 584) gộp hai dict thành dict mới, khóa trùng lấy giá trị bên phải; `d.items()`, `d.keys()`, `d.values()` trả về *view* động phản ánh thay đổi của dict, và `keys()`/`items()` hỗ trợ cả phép toán tập hợp: `d1.keys() & d2.keys()`.

### 3. frozendict: dict bất biến (Python 3.15)

Từ Python 3.15 (PEP 814), builtins có thêm `frozendict`. Trước đây, muốn một mapping bất biến bạn phải dùng `types.MappingProxyType` (một khung nhìn chỉ đọc), tự viết lớp, hoặc cài thư viện ngoài. Có `frozenset` từ lâu mà không có `frozendict` là một khoảng trống được bàn đi bàn lại hơn mười năm (PEP 416 năm 2012 từng đề xuất và bị từ chối).

{{py:chapter-06/ctdl_frozendict}}

{{out:chapter-06/ctdl_frozendict}}

Những gì output cho thấy, đã chạy thử trên 3.15.2:

- `frozendict` *không* phải lớp con của `dict` (`isinstance(BANG_GIA, dict)` là `False`), nhưng là một `collections.abc.Mapping`. Code nhận mapping nên kiểm tra `Mapping`, không kiểm tra `dict`.
- Gán phần tử ném `TypeError`. Các phương thức khả biến như `update`, `pop`, `setdefault` không tồn tại; chỉ còn `copy`, `fromkeys`, `get`, `items`, `keys`, `values`.
- Toán tử `|` trả về một `frozendict` *mới*, bản cũ giữ nguyên.
- Nó hashable (nếu mọi giá trị hashable), nên làm được khóa dict và phần tử set. So sánh bằng không phụ thuộc thứ tự khóa: `frozendict(cua_hang=17, thang=12) == frozendict(thang=12, cua_hang=17)`, nên tra cache bằng cách nào cũng trúng. Nó cũng bằng một dict thường có cùng nội dung.
- Bất biến *nông*, như tuple: list bên trong vẫn sửa được, và khi đó `hash()` ném `TypeError`.

So với `MappingProxyType`: proxy chỉ là cửa sổ chỉ đọc nhìn vào một dict khác. Ai giữ dict gốc vẫn sửa được, và proxy thấy thay đổi đó (output: `99000`). `frozendict` sao chép dữ liệu tại lúc tạo, nên là một bản chụp thật sự. Proxy cũng không hashable.

Dùng `frozendict` cho: cấu hình hằng ở cấp module (bảng giá, bảng thuế), khóa cache kết hợp nhiều tham số (thay cho tuple các cặp đã sắp xếp), giá trị mặc định của tham số hàm (sẽ thấy ở chương 7 vì sao dict mặc định là cái bẫy), và dữ liệu chia sẻ giữa các luồng mà không cần khóa (chương 19). Không dùng khi bạn cần sửa liên tục: mỗi "thay đổi" là một bản sao O(n).

> **Mới trong Python 3.15:** `frozendict` là builtin, không cần import. Nếu code của bạn còn phải chạy trên 3.14 trở xuống, hãy dùng `MappingProxyType(dict(...))` để có hành vi "chỉ đọc" gần tương đương (nhưng không hashable).

### 4. collections, heapq, bisect: công cụ cho những việc hay gặp

Bốn kiểu cốt lõi đủ cho phần lớn công việc. Nhưng có những mẫu lặp đi lặp lại đến mức thư viện chuẩn đã đóng gói sẵn:

{{py:chapter-06/ctdl_collections}}

{{out:chapter-06/ctdl_collections}}

**`Counter`** là dict đếm: dựng từ một iterable, `most_common(k)` trả về k phần tử nhiều nhất, khóa chưa có trả về 0 thay vì ném `KeyError` (output: `compas = 0`). Câu hỏi "mặt hàng nào bán chạy nhất" của chị Hà là một dòng.

**`defaultdict(list)`** tự tạo giá trị mặc định khi truy cập khóa chưa có, nên gom nhóm không cần `if khoa not in d`. Cẩn thận: chỉ *đọc* `d[k]` cũng chèn khóa `k`; dùng `k in d` hoặc `d.get(k)` khi chỉ muốn kiểm tra.

**`namedtuple`** tạo lớp tuple có tên trường: `gd.tien` dễ đọc hơn `gd[2]`, mà vẫn là tuple (mở gói được, hashable, nhẹ như tuple). Chương 9 sẽ giới thiệu `dataclass` và `typing.NamedTuple`, lựa chọn hiện đại hơn khi cần type hint.

**`deque`** (đọc là "deck") là hàng đợi hai đầu: `append`, `appendleft`, `pop`, `popleft` đều O(1). Với `maxlen`, nó thành cửa sổ trượt: thêm phần tử mới thì phần tử cũ nhất bị đẩy ra ở đầu bên kia. Để ý dòng cuối phần 3: `appendleft("A000")` khi đã đầy đẩy `A004` ra khỏi *đầu phải*.

**`heapq.nlargest(k, ...)`** lấy k phần tử lớn nhất trong O(n log k), nhanh hơn sắp xếp toàn bộ O(n log n) khi k nhỏ.

**`bisect`** tìm vị trí trong list *đã sắp xếp* bằng tìm kiếm nhị phân, O(log n). Bảng chiết khấu theo bậc là ứng dụng kinh điển: `bisect_right(NGUONG, tong)` cho biết `tong` đã vượt bao nhiêu ngưỡng. Đơn đúng 500.000 đồng được 2% vì `bisect_right` đặt giá trị bằng ngưỡng *sau* ngưỡng đó.

### 5. Bảng độ phức tạp cần nhớ

Độ phức tạp trung bình của các thao tác phổ biến trong CPython, theo trang [TimeComplexity](https://wiki.python.org/moin/TimeComplexity) của Python Wiki:

| Thao tác | list | deque | dict | set |
|---|---|---|---|---|
| Truy cập theo chỉ số / khóa | O(1) | O(n) | O(1) | (không có) |
| `x in c` | O(n) | O(n) | O(1) | O(1) |
| Thêm cuối / thêm khóa | O(1) khấu hao | O(1) | O(1) khấu hao | O(1) khấu hao |
| Thêm/xóa đầu | O(n) | O(1) | (không có) | (không có) |
| Xóa phần tử bất kỳ | O(n) | O(n) | O(1) | O(1) |
| Sắp xếp | O(n log n) | (không có) | (không có) | (không có) |

"Khấu hao" (*amortized*) nghĩa là thỉnh thoảng một thao tác đắt (cấp phát lại vùng nhớ), nhưng chia đều ra thì mỗi thao tác vẫn là hằng số. O(1) của dict và set là *trung bình*; trường hợp xấu nhất là O(n) khi băm va chạm, và Góc chuyên sâu sẽ dựng đúng trường hợp đó.

## Góc chuyên sâu: bên trong list, dict và set của CPython

"Em đã biết *dùng*," anh Quân nói. "Giờ mình xem *vì sao* set nhanh hơn list hàng nghìn lần, và vì sao dict giữ được thứ tự. Mọi con số dưới đây là của CPython 3.15 trên máy 64 bit; các phiên bản khác có thể lệch vài byte, nhưng cấu trúc thì giữ nguyên từ nhiều năm nay."

{{py:chapter-06/ctdl_bo_nho_ben_trong}}

{{out:chapter-06/ctdl_bo_nho_ben_trong}}

### list: mảng con trỏ cấp dư

Một list trong CPython là struct `PyListObject` gồm phần đầu đối tượng, `ob_size` (số phần tử), `ob_item` (con trỏ tới một mảng `PyObject*` trên heap) và `allocated` (số ô đã cấp). `sys.getsizeof([])` là 56 byte: phần struct cộng phần đầu dành cho bộ thu gom rác vòng (*cyclic GC*). Mỗi ô của mảng là một con trỏ 8 byte.

Nếu mỗi lần `append` đều cấp phát lại đúng một ô, thêm n phần tử sẽ tốn O(n²) vì mỗi lần cấp phát lại có thể phải sao chép toàn bộ mảng. CPython cấp dư (*over-allocate*). Output cho thấy các mốc: khi độ dài thành 1, list có 4 ô; thành 5 có 8 ô; 9 có 16; rồi 24, 32, 40, 52, 64, 76, 92. Công thức nằm trong hàm `list_resize` của `Objects/listobject.c`:

```c
new_allocated = ((size_t)newsize + (newsize >> 3) + 6) & ~(size_t)3;
```

Tức là cấp thêm khoảng 1/8 kích thước cộng 6, rồi làm tròn xuống bội số của 4. Ví dụ không tin lời: hàm `cong_thuc_list` cài lại công thức bằng Python và kiểm tra nó khớp mọi mốc đo được (`True`). Tỉ lệ tăng khoảng 1,125 lần là nhỏ so với hệ số 2 của `std::vector` trong nhiều thư viện C++ hay 1,5 lần của `ArrayList` trong Java; CPython chọn tiết kiệm bộ nhớ hơn, đổi lại cấp phát lại thường hơn một chút. Tổng chi phí vẫn là O(1) khấu hao cho mỗi `append`, vì phần cấp dư tỉ lệ với kích thước.

Khi biết trước độ dài, CPython cấp gần vừa khít: `list(range(17))` có 18 ô, không phải 24. Comprehension thì không biết trước độ dài cuối cùng (có thể có `if`), nên đi theo đường `append` và mang theo phần cấp dư.

Mục 2 của output nhắc một điều thường bị hiểu sai: `sys.getsizeof` chỉ đo *phần vỏ*. List ba con trỏ tới số `10**100` là 80 byte, mỗi số nguyên lớn kia tự nó 72 byte nữa. Muốn đo "tổng bộ nhớ thật sự" phải đi đệ quy, và cẩn thận với đối tượng dùng chung; chương 21 sẽ dùng `tracemalloc` cho việc đó.

### dict: bảng chỉ số thưa và mảng mục dày

Trước Python 3.6, dict của CPython là một mảng thưa các mục `(hash, khóa, giá trị)`, 24 byte mỗi ô, với khoảng một phần ba số ô bỏ trống. Tháng 12/2012, Raymond Hettinger đề xuất trên danh sách python-dev một cách bố trí gọn hơn, với tiêu đề "More compact dictionaries with faster iteration" ([thư gốc](https://mail.python.org/pipermail/python-dev/2012-December/123028.html)), và INADA Naoki cài đặt nó cho CPython 3.6. Ý tưởng: tách thành hai mảng.

```text
dict sau khi chèn "Sách", "Vở, bút", "Bút" (8 ô chỉ số, tối đa 5 mục)

indices (1 byte/ô):  [ -  | 1  | -  | 0  | -  | 2  | -  | - ]
                            │         │         │
entries (dày, theo thứ tự chèn):
   0: (hash("Sách"),    "Sách",    75000)
   1: (hash("Vở, bút"), "Vở, bút", 37000)
   2: (hash("Bút"),     "Bút",     12000)
```

Mảng *chỉ số* (`indices`) là bảng băm thật sự, mỗi ô chỉ chứa một số nguyên nhỏ: vị trí của mục trong mảng *mục* (`entries`), hoặc "trống". Khi số ô ≤ 128, mỗi chỉ số chỉ cần 1 byte; lớn hơn thì 2, 4, 8 byte. Mảng mục thì dày đặc, mục mới luôn được nối vào cuối. Hệ quả:

1. **Tiết kiệm bộ nhớ.** Phần thưa giờ chỉ là 1 byte mỗi ô thay vì 24.
2. **Thứ tự chèn miễn phí.** Lặp dict là duyệt mảng mục từ đầu tới cuối. Thứ tự chèn không phải một tính năng được thêm vào, nó rơi ra từ cách bố trí. Python 3.7 biến nó thành đảm bảo của ngôn ngữ.
3. **Lặp nhanh hơn**, vì duyệt mảng dày không phải nhảy qua các ô trống.

Ví dụ kiểm chứng điều này bằng số. Hàm `cong_thuc_dict` ước lượng `getsizeof` của dict có `o` ô chỉ số bằng: 64 byte vỏ dict (gồm phần đầu GC) + 32 byte phần đầu của đối tượng keys + `o` byte chỉ số (2 byte mỗi ô khi vượt 128 ô) + `2o/3` mục × 24 byte. Kết quả `[224, 352, 2264, 4688]` cho 8, 16, 128, 256 ô khớp chính xác các mốc đo được. Với dict mà mọi khóa đều là `str`, CPython dùng mục 16 byte vì hash của chuỗi đã được lưu sẵn trong chính đối tượng chuỗi; ước lượng 184 byte cho 5 khóa chuỗi cũng khớp. Đây là lý do dict có khóa chuỗi (mọi namespace, mọi thuộc tính của đối tượng) rẻ hơn dict khóa số.

**Hệ số tải 2/3 và tăng trưởng.** Một bảng `o` ô chỉ nhận tối đa `2o/3` mục; khi đầy, dict cấp lại với kích thước lũy thừa của 2 nhỏ nhất ≥ 3 lần số khóa đang dùng. Vì vậy các mốc nhảy là 6, 11, 22, 43, 86 khóa: lần lượt là lúc vượt 5, 10, 21, 42, 85 mục (2/3 của 8, 16, 32, 64, 128). Giữ bảng thưa ít nhất một phần ba là điều kiện để chuỗi dò ngắn.

**Địa chỉ mở và chuỗi dò.** Khi chèn khóa `k`, CPython tính `h = hash(k)`, bắt đầu ở ô `i = h & mask` (mask = số ô − 1). Nếu ô đó đã có khóa khác (va chạm), nó không tạo danh sách liên kết như `HashMap` của Java mà *dò* sang ô khác trong cùng bảng, gọi là địa chỉ mở (*open addressing*). Công thức dò trong `Objects/dictobject.c`:

```c
perturb >>= PERTURB_SHIFT;          /* PERTURB_SHIFT = 5 */
i = (i*5 + perturb + 1) & mask;
```

`perturb` khởi đầu bằng toàn bộ hash, nên các bit cao của hash dần được trộn vào; khi `perturb` về 0, phép `i*5 + 1` modulo lũy thừa 2 đảm bảo đi qua mọi ô. Tra cứu đi đúng chuỗi dò đó cho tới khi gặp khóa bằng (`==`, sau khi so hash trước cho nhanh) hoặc gặp ô trống.

**Set** dùng cùng ý tưởng bảng băm địa chỉ mở nhưng không có mảng mục dày tách riêng: mỗi ô là một cặp `(khóa, hash)` 16 byte nằm thẳng trong bảng. Set dò tuyến tính vài ô kề nhau trước (tận dụng cache CPU) rồi mới nhảy theo `perturb`. Set còn có sẵn một bảng nhỏ 8 ô nằm ngay trong đối tượng, nên set rỗng đã là 216 byte. Khi đầy khoảng 60%, set phình *gấp bốn* số phần tử (gấp đôi khi trên 50.000 phần tử): output cho thấy mốc 5 phần tử lên 32 ô (728 byte), 19 lên 128 ô, 77 lên 512 ô. Set chấp nhận tốn bộ nhớ để tra cứu nhanh, vì việc chính của set là trả lời `in`.

Mục 5 của output so sánh cùng 1.000 số nguyên: tuple 8.048 byte, list 8.056, set 32.984, dict 36.952 (chỉ tính vỏ). Set và dict tốn gấp bốn lần list. Đó là giá của O(1).

### Đo độ phức tạp bằng timeit

Lý thuyết đẹp, nhưng anh Quân muốn Lan *thấy* nó:

{{py:chapter-06/ctdl_do_phuc_tap}}

{{out:chapter-06/ctdl_do_phuc_tap}}

Số đo thời gian dao động theo máy và từng lần chạy, nên ví dụ chỉ in *bậc* của tỉ lệ (trên 3, 10, 100, 1000 lần), lấy giá trị nhỏ nhất của 5 lần đo. Trên máy tác giả:

1. Tìm mã cuối cùng trong 100.000 mã: set nhanh hơn list trên 1000 lần. List phải so sánh với cả 100.000 phần tử; set tính một hash, nhảy tới một ô, so một lần.
2. Chèn vào đầu 10.000 lần: `deque.appendleft` nhanh hơn `list.insert(0, x)` trên 10 lần. Mỗi `insert(0, ...)` phải dịch toàn bộ mảng con trỏ sang phải một ô, nên tổng là O(n²). `deque` là danh sách liên kết đôi của các khối 64 ô, nên thêm ở hai đầu là O(1).
3. **Băm tệ phá hủy dict.** Lớp `MaTe` có `__hash__` luôn trả về 42: mọi khóa cùng bắt đầu ở một ô và đi cùng một chuỗi dò. Mỗi lần chèn phải gọi `__eq__` với mọi khóa đã có, dựng dict n khóa tốn O(n²). Với 100 khóa đã chậm trên 10 lần; với 4.000 khóa, chậm trên 1000 lần. Tỉ lệ tăng theo n chính là dấu hiệu của độ phức tạp bậc hai.

Trường hợp 3 không chỉ là bài tập. Cuối tháng 12/2011, Alexander Klink và Julian Wälde công bố cách gửi tới máy chủ web hàng loạt tham số có hash va chạm, làm bảng băm của PHP, Java, Ruby, Python... suy biến và đẩy CPU lên 100% trong nhiều giờ chỉ với băng thông nhỏ, theo khuyến cáo [oCERT-2011-003](https://ocert.org/advisories/ocert-2011-003.html). Python phản ứng bằng *ngẫu nhiên hóa hash* của `str` và `bytes`: mỗi tiến trình dùng một khóa bí mật ngẫu nhiên. Các bản vá năm 2012 (2.6.8, 2.7.3, 3.1.5, 3.2.3) để tính năng này tắt mặc định, phải bật bằng cờ `-R`; từ Python 3.3 nó bật mặc định, và từ 3.4 dùng thuật toán SipHash (PEP 456). Đó là lý do `hash("a")` khác nhau giữa hai lần chạy (trừ khi đặt biến môi trường `PYTHONHASHSEED`, như công cụ verify của cuốn sách làm để output tất định), và lý do bạn không bao giờ được lưu `hash()` của chuỗi xuống đĩa.

Ba dòng cuối output là các chi tiết nhỏ nhưng có thật của hàm băm số:

- `hash(-1) == hash(-2)`: trong C API của CPython, hàm băm trả về `-1` để báo lỗi, nên hash của số `-1` bị đổi thành `-2`. Một va chạm cố ý, vô hại.
- `hash(1) == hash(1.0) == hash(True)`: Python đảm bảo các số *bằng nhau* có cùng hash, dù khác kiểu. Vì thế `{1: "a", 1.0: "b", True: "c"}` chỉ có *một* khóa: khóa giữ đối tượng chèn đầu tiên (`1`), giá trị là của lần gán cuối (`"c"`).

Lan nhìn lại bài toán ban đầu. Với 2,4 triệu dòng, phương án duyệt list cần cỡ nghìn tỉ phép so sánh; phương án set cần 2,4 triệu lần băm. Cô xóa ba dòng code cũ.

## Lỗi thường gặp

**`ds = ds.sort()`.** Phương thức khả biến trả về `None`. Dùng `ds.sort()` hoặc `ds = sorted(ds)`.

**Bí danh ngoài ý muốn.** `b = a` không sao chép. Cần bản sao thì `a.copy()`, `list(a)`, `a[:]`, hoặc `copy.deepcopy(a)` nếu có cấu trúc lồng nhau.

**`[[0] * n] * m`.** Tạo m tham chiếu tới cùng một hàng. Dùng comprehension.

**`x in list_lon` trong vòng lặp.** O(n) mỗi lần, O(n²) cả vòng. Đổi sang set một lần trước vòng lặp.

**Dựa vào thứ tự của set.** Set không có thứ tự; thứ tự in ra có thể khác giữa các lần chạy (với chuỗi, vì hash ngẫu nhiên). Cần thứ tự thì `sorted()` hoặc dùng `dict.fromkeys(ds)` để khử trùng mà giữ thứ tự xuất hiện.

**Dùng đối tượng khả biến làm khóa, hoặc sửa đối tượng sau khi đã làm khóa.** Lớp tự viết có `__eq__` mà quên `__hash__` sẽ thành unhashable (Python đặt `__hash__ = None`). Lớp có hash dựa trên trường khả biến thì sửa trường là "mất" khóa trong dict.

**`{}` là dict rỗng, không phải set rỗng.** Set rỗng viết là `set()`.

**Truy cập `defaultdict` để kiểm tra.** `if d[k]:` âm thầm chèn khóa `k`. Dùng `k in d`.

**Nghĩ `frozendict` đóng băng sâu.** Nó chỉ chặn thay đổi ánh xạ; giá trị khả biến bên trong vẫn sửa được.

## Bài tập

1. **Khử trùng giữ thứ tự.** Cho list mã giao dịch có trùng, viết hàm trả về list không trùng, giữ thứ tự xuất hiện đầu tiên. Làm hai cách: set + vòng lặp, và `dict.fromkeys`. Vì sao không dùng `list(set(ds))`?
2. **Báo cáo theo cửa hàng.** Mở rộng `ctdl_gop_csv_dict_set.py`: thêm cột `cua_hang`, dùng `defaultdict(Decimal)` cộng doanh thu theo cặp `(cua_hang, nhom)` làm khóa tuple, in ra theo thứ tự cửa hàng tăng dần.
3. **Cache bằng frozendict.** Viết hàm `bao_cao(bo_loc: frozendict) -> Decimal` và một dict cache bên ngoài lấy `bo_loc` làm khóa. Thử truyền một dict thường vào cache: lỗi gì xảy ra và vì sao?
4. **Top-k theo nhóm.** Với một list 10.000 giao dịch sinh ngẫu nhiên (seed cố định), dùng `heapq.nlargest` lấy 3 giao dịch lớn nhất mỗi nhóm hàng. So sánh với cách sắp xếp toàn bộ rồi cắt bằng `timeit`, in tỉ lệ.
5. **Đo dict khóa chuỗi và khóa số.** Dựng dict 100.000 khóa `str` và 100.000 khóa `int`, so sánh `sys.getsizeof`. Giải thích chênh lệch bằng cấu trúc mục 16 và 24 byte.
6. **Thử thách: tự cài bảng băm.** Viết lớp `BangBam` dùng một list Python làm mảng ô, địa chỉ mở với công thức dò `i = (i*5 + perturb + 1) & mask` và hệ số tải 2/3. Cài `__setitem__`, `__getitem__`, `__len__`. Đếm số lần dò trung bình khi chèn 10.000 khóa với `hash()` thật và với một hàm hash tệ chỉ dùng 4 bit cuối.

Gợi ý: bài 1, `list(set(ds))` mất thứ tự. Bài 3, `TypeError: cannot use 'dict' as a dict key`. Bài 6, khi một khóa bị xóa, ô của nó phải được đánh dấu "đã xóa" (*dummy*) thay vì "trống", nếu không chuỗi dò của các khóa khác sẽ đứt giữa chừng.

## Tóm tắt

- list là dãy khả biến (mảng con trỏ cấp dư, `append` O(1) khấu hao); tuple là bản ghi bất biến nông. Gán tên là tạo bí danh; sao chép phải tường minh.
- dict và set là bảng băm địa chỉ mở: tra cứu, thêm, xóa O(1) trung bình, O(n) khi băm va chạm. Khóa phải hashable. dict giữ thứ tự chèn (đảm bảo từ Python 3.7) nhờ cách bố trí compact: mảng chỉ số thưa + mảng mục dày.
- `frozendict` (từ Python 3.15, PEP 814) là mapping bất biến, hashable, không phải lớp con của `dict`; tốt cho cấu hình hằng và khóa cache.
- `collections` có `Counter`, `defaultdict`, `deque`, `namedtuple`; `heapq` cho top-k, `bisect` cho tra bậc trong list đã sắp xếp.
- `sys.getsizeof` chỉ đo vỏ; với nó và `timeit` ta kiểm chứng được công thức trong mã nguồn CPython. Set/dict tốn gấp vài lần bộ nhớ của list để đổi lấy O(1).
- Hash của `str` được ngẫu nhiên hóa mỗi tiến trình để chống tấn công va chạm (SipHash, PEP 456).

Script của Lan giờ đã không cộng trùng. Nhưng nó dài 120 dòng, một khối liền từ trên xuống dưới. Chương 7 sẽ chia nó thành các hàm.
