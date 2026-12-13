---
chapter: 4
title: "Chuỗi, Unicode và bytes"
part: 1
code: code/chapter-04
---

# Chương 4. Chuỗi, Unicode và bytes

## Mục tiêu

Với người viết phần mềm cho người Việt, chuỗi không phải chủ đề "cơ bản" để lướt qua. Tiếng Việt có dấu thanh chồng lên dấu mũ, có hai cách mã hóa trông giống hệt nhau, có những file cũ dùng bảng mã từ thời Windows 98. Phần lớn lỗi "dữ liệu kỳ lạ" mà Sổ nhỏ gặp trong năm đầu đều nằm ở đây. Đọc xong chương này, bạn sẽ:

- thao tác thành thạo với `str`: cắt lát, tìm kiếm, tách, ghép, và hiểu vì sao chuỗi là bất biến;
- hiểu Unicode: điểm mã (code point), dạng dựng sẵn và dạng tổ hợp, chuẩn hóa NFC/NFD, và vì sao "Sách" có thể khác "Sách";
- phân biệt `str` (văn bản) với `bytes` (dữ liệu thô), dùng `encode`/`decode` đúng cách, xử lý BOM và bảng mã cũ;
- biết UTF-8 trở thành mặc định từ Python 3.15 (PEP 686) có nghĩa là gì với code của bạn;
- định dạng chuỗi bằng f-string, và dùng t-string (từ Python 3.14, PEP 750) để xử lý giá trị trước khi ghép;
- ở Góc chuyên sâu, hiểu CPython lưu một chuỗi tiếng Việt trong bộ nhớ thế nào (PEP 393), và vì sao một chữ "ạ" làm cả chuỗi tốn gấp đôi bộ nhớ.

## Câu chuyện: hai chữ "Sách"

Thứ Năm, lỗi một đồng đã được sửa. Lan in bảng tổng theo mặt hàng cho tháng 2 và gửi chị Hà. Mười phút sau chị nhắn lại một ảnh chụp màn hình, khoanh đỏ hai dòng:

```text
Sách      1.245.000.000
Sách        318.500.000
```

"Hai dòng này khác gì nhau em?"

Lan copy hai chữ "Sách" vào REPL và so sánh bằng `==`. Kết quả: `False`. Cô gõ `len()` cho từng chữ: một chữ dài 4, một chữ dài 5. Cùng bốn chữ cái nhìn thấy, nhưng một chữ có năm "ký tự".

Cô mang máy sang bàn anh Quân. Anh không nhìn mã nguồn mà hỏi:

— File thứ hai em nhận từ đâu?

— Từ chị kế toán ngoại thành ạ. Chị ấy dùng MacBook.

— Vậy là đúng rồi. — Anh gõ vài dòng in ra tên của từng ký tự. Chữ thứ hai hiện ra "LATIN SMALL LETTER A" rồi "COMBINING ACUTE ACCENT". — Máy của chị ấy lưu chữ "á" thành hai mảnh: chữ "a", và một dấu sắc đứng riêng, ghép lên chữ đứng trước. Máy em lưu "á" thành một ký tự liền. Màn hình vẽ ra giống hệt nhau, nhưng với máy tính đó là hai chuỗi khác nhau.

— Sao lại có hai cách viết cho cùng một chữ ạ?

— Vì Unicode phải chiều theo mọi hệ thống có trước nó. Ngồi xuống đi, chuyện này dài, nhưng em chỉ cần hiểu nó một lần.

Chiều hôm đó, Lan còn gặp thêm hai lỗi từ cùng một gốc. File xuất từ Excel báo `KeyError: 'txn_id'` dù cột `txn_id` nằm ngay dòng đầu. Còn file của cửa hàng số 31, dùng máy bán hàng cũ, mở ra thành một dãy ký tự lạ kiểu "SÃ¡ch".

## Kiến thức

### 1. `str`: dãy điểm mã bất biến

Trong Python 3, kiểu `str` biểu diễn **văn bản**: một dãy các **điểm mã Unicode** (code point). Mỗi điểm mã là một con số gán cho một ký tự trong bảng Unicode. Chữ "A" là U+0041, chữ "á" là U+00E1, chữ "ạ" là U+1EA1. Hàm `ord()` cho số của một ký tự, `chr()` làm ngược lại. `len()` của một chuỗi đếm số điểm mã, không phải số byte, cũng không hẳn là số "chữ" mà mắt bạn thấy (mục 3 sẽ giải thích).

Chuỗi viết trong nháy đơn `'...'` hoặc nháy kép `"..."`, hai cách như nhau. Nháy ba `"""..."""` cho chuỗi nhiều dòng, dùng cho docstring. Dấu `\` bắt đầu ký tự thoát: `\n` xuống dòng, `\t` tab, `\u1ea1` là điểm mã U+1EA1. Tiền tố `r` tạo **chuỗi thô** (raw string), trong đó `\` không có nghĩa đặc biệt. Rất cần cho đường dẫn Windows và biểu thức chính quy. `"C:\new"` chứa một ký tự xuống dòng, còn `r"C:\new"` thì đúng là sáu ký tự bạn thấy.

{{py:chapter-04/chuoi_co_ban}}

{{out:chapter-04/chuoi_co_ban}}

Ví dụ xử lý một dòng xuất từ máy bán hàng. `strip()` bỏ khoảng trắng hai đầu. Chỉ số bắt đầu từ 0, chỉ số âm đếm từ cuối (`clean[-1]` là ký tự cuối). **Cắt lát** (slicing) `s[a:b]` lấy từ vị trí `a` tới trước `b`; `s[::-1]` đảo ngược. `split(";")` tách thành danh sách, `" | ".join(...)` ghép ngược lại. Toán tử `in` kiểm tra chuỗi con. `isdecimal()` kiểm tra chuỗi chỉ gồm chữ số trước khi `int()`. `removeprefix()` (từ Python 3.9) bỏ tiền tố nếu có, và `zfill(3)` thêm số 0 đằng trước: "17" thành "017".

Dòng cuối là điều quan trọng nhất: **chuỗi là bất biến**. Không có cách nào sửa một ký tự của chuỗi có sẵn. Mọi phương thức như `upper()`, `replace()`, `strip()` đều trả về chuỗi *mới*, chuỗi gốc giữ nguyên. Người mới hay viết `name.strip()` rồi thắc mắc vì sao `name` vẫn còn khoảng trắng. Phải viết `name = name.strip()`.

Vì sao chuỗi bất biến? Vì nhờ đó chuỗi dùng được làm khóa của `dict` (chương 6): giá trị băm (hash) của chuỗi tính một lần, không bao giờ đổi. Nhờ đó nhiều tên có thể gắn vào cùng một chuỗi mà không sợ bị sửa ngầm, khác hẳn lỗi `list` ở chương 3.

### 2. Unicode và tiếng Việt: dựng sẵn, tổ hợp, chuẩn hóa

Unicode muốn chứa được mọi văn bản đã từng tồn tại trên máy tính, nên nó thừa hưởng cả những cách mã hóa có trước. Kết quả là nhiều chữ có hai cách biểu diễn:

- **Dạng dựng sẵn** (precomposed): một điểm mã cho cả chữ. "á" là U+00E1 LATIN SMALL LETTER A WITH ACUTE.
- **Dạng tổ hợp** (decomposed): chữ cơ sở cộng một hay nhiều **dấu kết hợp** (combining mark). "á" là U+0061 "a" và U+0301 COMBINING ACUTE ACCENT. Chữ "ệ" có hai dấu nên thành ba điểm mã: "e", dấu nặng, dấu mũ.

Unicode định nghĩa hai dạng này là **tương đương chuẩn** (canonically equivalent): phải hiển thị và được hiểu như nhau. Nhưng `==` của Python so sánh từng điểm mã, nên hai dạng không bằng nhau. Để so sánh đúng, phải **chuẩn hóa** (normalize) về cùng một dạng. Unicode có bốn dạng chuẩn hóa. Hai dạng quan trọng nhất là **NFC** (Normalization Form Composed, gộp tối đa về dựng sẵn) và **NFD** (tách hết thành tổ hợp). Windows và web thường dùng NFC. macOS (hệ thống file cũ HFS+ lưu tên file dạng NFD) và một số bộ gõ tạo ra NFD.

{{py:chapter-04/chuan_hoa_unicode_tieng_viet}}

{{out:chapter-04/chuan_hoa_unicode_tieng_viet}}

Đây là lời giải cho hai chữ "Sách" của Lan. Chữ từ Windows dài 4 điểm mã, chữ từ Mac dài 5. `unicodedata.name()` cho thấy rõ năm mảnh của chữ thứ hai. Khi dùng làm khóa từ điển thô, ba cách viết ("Sách" NFC, "Sách" NFD, "  SÁCH ") thành ba mặt hàng. Qua hàm `normalize_item_name`, cả ba gộp làm một với tổng 85.000 đồng.

Hàm đó làm ba việc, theo đúng thứ tự: `unicodedata.normalize("NFC", ...)` đưa về dạng dựng sẵn; `" ".join(name.split())` gom mọi chuỗi khoảng trắng liên tiếp (kể cả tab, xuống dòng) thành một dấu cách và bỏ hai đầu; `casefold()` đưa về dạng so sánh không phân biệt hoa thường. `casefold()` mạnh hơn `lower()`: nó xử lý cả những trường hợp như chữ "ß" của tiếng Đức thành "ss". Với tiếng Việt, `lower()` và `casefold()` cho cùng kết quả, nhưng `casefold()` nói rõ ý định "chuẩn hóa để so sánh". Hàm này có test đi kèm trong `test_chuan_hoa_unicode_tieng_viet.py`, chạy bằng `uv run --project code pytest code/chapter-04`.

Dòng cuối ví dụ cho thấy "Hiệu sách" có 9 điểm mã ở NFC nhưng 12 ở NFD. Hãy nhớ điều này khi giới hạn độ dài trường dữ liệu: cột "tên tối đa 50 ký tự" trong cơ sở dữ liệu có thể chứa một tên NFC nhưng từ chối chính tên đó ở dạng NFD.

Quy tắc của Sổ nhỏ, áp dụng từ hôm đó: **chuẩn hóa NFC ở biên**, ngay khi đọc dữ liệu từ file, form, API, cùng lúc với việc chuyển kiểu ở chương 3. Bên trong chương trình chỉ có chuỗi NFC. Khi cần so sánh không phân biệt hoa thường, dùng `casefold()` trên chuỗi đã NFC.

> **Lưu ý:** `sorted()` sắp xếp chuỗi theo số điểm mã, không theo bảng chữ cái tiếng Việt. `sorted(["Bút", "Đèn", "Vở", "An", "Zen", "bút"])` cho `['An', 'Bút', 'Vở', 'Zen', 'bút', 'Đèn']`: chữ thường đứng sau mọi chữ hoa, còn "Đ" (U+0110) đứng sau cả "z". Sắp xếp đúng tiếng Việt cần một khóa sắp xếp riêng hoặc thư viện ICU; ta sẽ quay lại ở chương 7 khi học tham số `key`.

### 3. `bytes`: dữ liệu thô, và cây cầu encode/decode

Máy tính không lưu "chữ", nó lưu byte. Mỗi khi văn bản rời khỏi chương trình (ghi file, gửi qua mạng) hay đi vào (đọc file, nhận request), nó phải được chuyển giữa điểm mã và byte theo một **bảng mã** (encoding). Python 3 tách hai thế giới bằng hai kiểu: `str` cho văn bản, `bytes` cho dữ liệu thô. `str.encode(encoding)` đi từ văn bản sang byte; `bytes.decode(encoding)` đi ngược lại. Python không bao giờ tự đổi ngầm giữa hai kiểu: `"a" + b"a"` là `TypeError`. Đây chính là thay đổi lớn của Python 3 mà chương 1 nhắc tới.

**UTF-8** là bảng mã thống trị hiện nay: mã hóa mỗi điểm mã thành 1 đến 4 byte. Ký tự ASCII (chữ Latin không dấu, chữ số) tốn 1 byte, giống hệt ASCII, nên file tiếng Anh UTF-8 cũng là file ASCII hợp lệ. Chữ Latin có dấu như "á", "ú" tốn 2 byte. Phần lớn chữ tiếng Việt có dấu thanh như "ở", "ạ", "ệ" nằm trong khối Latin Extended Additional, tốn 3 byte. Emoji tốn 4 byte.

{{py:chapter-04/bytes_va_ma_hoa}}

{{out:chapter-04/bytes_va_ma_hoa}}

"Vở, bút" có 7 ký tự nhưng 10 byte: "ở" tốn 3 byte (`e1 bb 9f`), "ú" tốn 2 (`c3 ba`), còn lại mỗi ký tự 1 byte. Ví dụ tái hiện ba sự cố của Lan:

**Mojibake** (chữ rác). Giải mã byte UTF-8 bằng bảng mã sai, ở đây là latin-1, cho ra "Vá», bÃºt". Latin-1 coi mỗi byte là một ký tự, nên ba byte của "ở" thành ba ký tự vô nghĩa. Đó chính là "SÃ¡ch" của cửa hàng 31: dữ liệu UTF-8 bị một phần mềm đọc bằng bảng mã khác. Khi thấy "Ã" theo sau là một ký tự lạ, nghĩ ngay tới UTF-8 bị đọc sai.

**Cắt giữa ký tự.** Lấy 3 byte đầu cắt đôi chữ "ở", và `decode` báo `UnicodeDecodeError`. Lỗi này hay gặp khi đọc file theo khối byte cố định, hay khi một hệ thống cũ cắt trường dữ liệu theo số byte. `errors="replace"` thay byte hỏng bằng ký tự � thay vì báo lỗi. Chỉ dùng khi bạn chấp nhận mất dữ liệu, và nên ghi log khi điều đó xảy ra.

**BOM của Excel.** Khi lưu "CSV UTF-8", Excel trên Windows thêm 3 byte `ef bb bf` vào đầu file, gọi là BOM (Byte Order Mark), giải mã ra ký tự vô hình U+FEFF. Đọc bằng `utf-8`, ký tự đó dính vào tên cột đầu tiên: header là `"\ufefftxn_id"` chứ không phải `"txn_id"`, nên `row["txn_id"]` báo `KeyError`. Đó là lỗi thứ hai của Lan. Cách sửa: đọc bằng `encoding="utf-8-sig"`, bảng mã này bỏ BOM nếu có, và đọc bình thường nếu không có. Với file CSV có thể đến từ Excel, luôn dùng `utf-8-sig`.

Còn bảng mã cũ? Trước UTF-8, tiếng Việt có nhiều bảng mã riêng: TCVN3 (ABC), VNI, VISCII, và **Windows-1258** (`cp1258` trong Python). Ví dụ cho thấy "Sách" ở cp1258 chỉ tốn 4 byte. Nhưng cp1258 có một đặc điểm khó chịu: nó chỉ có sẵn một phần chữ có dấu, phần còn lại phải viết bằng dấu tổ hợp. Codec `cp1258` của Python không tự tách, nên phải NFD trước:

```pycon
>>> "ạ".encode("cp1258")
Traceback (most recent call last):
  ...
UnicodeEncodeError: 'charmap' codec can't encode character '\u1ea1' in position 0: character maps to <undefined>
>>> import unicodedata
>>> unicodedata.normalize("NFD", "ạ").encode("cp1258")
b'a\xf2'
```

Và khi đọc file cp1258, nhớ chuẩn hóa NFC sau khi `decode`. Nguyên tắc chung: **không bao giờ đoán bảng mã**. Hỏi nguồn gửi dữ liệu, hoặc kiểm tra với một mẫu có chữ có dấu, rồi ghi tường minh trong code.

### 4. UTF-8 là mặc định từ Python 3.15

Khi bạn gọi `open("sales.csv")` mà không có tham số `encoding`, Python phải chọn một bảng mã. Tới Python 3.14, lựa chọn đó phụ thuộc vào **locale** của hệ điều hành: trên Linux và macOS thường là UTF-8, nhưng trên Windows tiếng Anh là `cp1252`. Cùng một script chạy đúng trên Mac của anh Quân và hỏng trên Windows của Lan.

> **Mới trong Python 3.15:** theo [PEP 686](https://peps.python.org/pep-0686/), **chế độ UTF-8** được bật mặc định. `open()` không có `encoding` sẽ dùng UTF-8 bất kể hệ điều hành. Có thể tắt bằng biến môi trường `PYTHONUTF8=0` hoặc cờ `-X utf8=0`.

Ba dòng cuối của ví dụ bytes cho thấy điều này trên máy Windows của tác giả: `sys.flags.utf8_mode` là 1, locale của hệ điều hành vẫn là `cp1252`, nhưng bảng mã mặc định của `open()` là `utf-8`. (Công cụ chạy ví dụ của sách bật UTF-8 tường minh cho mọi phiên bản; tác giả đã kiểm tra riêng là không có biến môi trường đó, Python 3.15.2 vẫn cho `utf8_mode` bằng 1, còn khi chạy với `-X utf8=0`, bảng mã mặc định quay về `cp1252`.)

Vậy từ 3.15 có thể bỏ `encoding="utf-8"` không? Lời khuyên của sách là **không**. Code của bạn có thể chạy trên Python cũ hơn, hoặc trong môi trường có `PYTHONUTF8=0`. Quan trọng hơn, ghi `encoding=` là ghi lại một quyết định: file này dùng bảng mã gì. Đúng tinh thần "tường minh tốt hơn ngầm định". Mọi ví dụ đọc file trong sách đều ghi rõ `encoding`.

### 5. Định dạng chuỗi với f-string

Có ba cách định dạng chuỗi trong Python, theo thứ tự lịch sử: toán tử `%` (kiểu C, `"%d VND" % total`), phương thức `str.format()` (`"{} VND".format(total)`), và **f-string** (từ Python 3.6). Code mới nên dùng f-string: một chữ `f` trước chuỗi, rồi đặt biểu thức Python trong ngoặc nhọn.

{{py:chapter-04/fstring_va_tstring}}

{{out:chapter-04/fstring_va_tstring}}

Phần đầu output minh họa **ngôn ngữ định dạng** (format spec) sau dấu hai chấm. `{total:,}` thêm dấu phẩy phân cách nghìn. `{total:>12,}` căn phải trong 12 ô, `<` căn trái, `^` căn giữa. `_` dùng gạch dưới thay dấu phẩy. `{rate:.1%}` nhân 100 và thêm dấu %. `.3f` lấy 3 chữ số thập phân. `e` cho dạng khoa học. `{'tháng ' + str(12):*^20}` cho thấy trong ngoặc nhọn có thể là biểu thức bất kỳ, và ký tự lấp đầy (`*`) đặt trước kiểu căn lề.

Có một chi tiết đáng chú ý: `{rate:.1%}` với `rate = 0.0825` in ra `8.2%`, không phải `8.3%`. Lý do là chương 3: 0.0825 dạng `float` thực ra hơi nhỏ hơn 0,0825, nên làm tròn xuống. Định dạng không sửa được sai số của `float`.

Dấu `=` sau biểu thức (từ Python 3.8) in cả biểu thức lẫn giá trị: `{total=}` thành `total=70000`. Rất tiện khi gỡ lỗi. `!r` dùng `repr()` thay cho `str()`, in chuỗi kèm dấu nháy, giúp thấy rõ khoảng trắng thừa hay ký tự lạ. Khi gỡ lỗi chuỗi, luôn in bằng `!r`.

Dòng `items["Sách"]` dùng cùng loại nháy kép bên trong f-string nháy kép. Trước Python 3.12, đây là lỗi cú pháp. Từ 3.12 ([PEP 701](https://peps.python.org/pep-0701/)), f-string được đưa vào bộ phân tích cú pháp chính thức, nên lồng nháy thoải mái, viết được biểu thức nhiều dòng và cả chú thích bên trong.

Ngôn ngữ định dạng không có sẵn kiểu tiền Việt Nam (dấu chấm phân cách nghìn). Hàm `vnd()` nhỏ trong ví dụ làm việc đó tường minh: định dạng với dấu phẩy rồi thay bằng dấu chấm. Bạn có thể dùng module `locale`, nhưng nó phụ thuộc cấu hình hệ điều hành và không an toàn khi nhiều luồng cùng đổi locale. Với báo cáo, hàm tự viết rõ ràng và dễ kiểm thử hơn.

### 6. t-string: khi giá trị cần được xử lý trước khi ghép

f-string có một điểm yếu nguy hiểm: nó ghép giá trị vào chuỗi *ngay lập tức*, không cho ai cơ hội xem xét giá trị đó. Khi chuỗi là câu lệnh SQL hay đoạn HTML, và giá trị đến từ người dùng, đó là cửa ngõ cho tấn công **SQL injection** và **XSS** (cross-site scripting). Ghi chú của cửa hàng chứa `<script>...` được ghép thẳng vào trang báo cáo sẽ chạy như mã JavaScript trên trình duyệt của chị Hà.

> **Mới trong Python 3.14:** **t-string** ([PEP 750](https://peps.python.org/pep-0750/)) viết như f-string nhưng với tiền tố `t`. Nó không trả về `str` mà trả về một đối tượng `string.templatelib.Template`, giữ riêng phần chữ cố định và phần giá trị chèn vào, để một hàm xử lý quyết định cách ghép.

Nửa sau của ví dụ trên tạo `template = t"<p>Ghi chú của {store}: {note}</p>"`. Output cho thấy đó là `Template`, với `strings` là ba mảnh chữ cố định. Duyệt qua một `Template` cho ra xen kẽ các mảnh `str` và các đối tượng `Interpolation`. Mỗi `Interpolation` mang giá trị (`value`), mã nguồn của biểu thức (`expression`), phép chuyển đổi (`conversion`, như `!r`) và định dạng (`format_spec`). Hàm `render_html` escape mọi giá trị bằng `html.escape` nhưng giữ nguyên phần chữ do lập trình viên viết. Kết quả: thẻ `<script>` thành `&lt;script&gt;`, vô hại. Phần chữ cố định do lập trình viên viết thì được tin cậy. Giá trị từ bên ngoài thì luôn qua xử lý.

t-string không tự làm gì an toàn hơn. An toàn đến từ hàm xử lý. Giá trị của nó là *buộc* code phải đi qua một hàm xử lý: gọi `str()` trên một `Template` chỉ cho ra dạng mô tả kiểu `Template(strings=..., interpolations=...)`, không phải chuỗi đã ghép. Các thư viện cơ sở dữ liệu và template HTML có thể nhận thẳng `Template` và tự tham số hóa. Với SQL, ở chương 22 ta vẫn sẽ dùng tham số `?` của `sqlite3`, cách đã được kiểm chứng hàng chục năm.

## Góc chuyên sâu: CPython lưu một chuỗi tiếng Việt thế nào?

Python cho phép `s[i]` lấy ký tự thứ `i` trong thời gian hằng số, O(1), và `len(s)` cũng O(1). Điều này không hiển nhiên. Trong Go hay Rust, chuỗi lưu dạng UTF-8, mỗi ký tự dài 1 đến 4 byte, nên muốn lấy ký tự thứ 1000 phải duyệt qua 999 ký tự trước đó. Python làm được O(1) vì nó **không** lưu chuỗi dạng UTF-8 trong bộ nhớ.

Từ Python 3.3, theo [PEP 393](https://peps.python.org/pep-0393/) ("Flexible String Representation"), mỗi chuỗi được lưu dưới dạng mảng có **độ rộng cố định**, và độ rộng được chọn theo điểm mã lớn nhất trong chuỗi:

| Điểm mã lớn nhất | Độ rộng mỗi ký tự | Ví dụ |
|---|---|---|
| dưới 128 (ASCII) | 1 byte | "Hoa Mai" |
| dưới 256 (Latin-1) | 1 byte | "café" |
| dưới 65536 (BMP) | 2 byte | mọi văn bản tiếng Việt có dấu thanh |
| từ 65536 trở lên | 4 byte | emoji, một số chữ Hán hiếm |

Vì độ rộng cố định, ký tự thứ `i` nằm ở địa chỉ `đầu_mảng + i × độ_rộng`, truy cập O(1). Ví dụ sau đo chi phí thực tế:

{{py:chapter-04/bieu_dien_chuoi_pep393}}

{{out:chapter-04/bieu_dien_chuoi_pep393}}

Cột "byte/ký tự" đo chi phí biên: tạo chuỗi dài gấp đôi rồi xem kích thước tăng bao nhiêu cho mỗi ký tự thêm vào, để loại phần đầu cố định. "Hoa Mai" và "café" tốn 1 byte mỗi ký tự. Chữ "à" trong "Hà" (U+00E0) vẫn thuộc Latin-1 nên chưa làm gì thay đổi. Nhưng "ộ" trong "Nội" (U+1ED9) hay "ạ" (U+1EA1) có điểm mã trên 255, và chỉ một chữ như thế làm **cả chuỗi** nhảy lên 2 byte mỗi ký tự. Một emoji đẩy cả chuỗi lên 4 byte mỗi ký tự. Hệ quả thực tế: một file log tiếng Việt 1 GB, đọc vào bộ nhớ thành `str`, có thể tốn gần gấp đôi so với file tiếng Anh cùng số ký tự. Nếu chỉ cần chuyển tiếp dữ liệu mà không xử lý văn bản, giữ nó ở dạng `bytes`.

Cột `getsizeof` cho thấy phần đầu cố định cũng khác nhau. Chuỗi rỗng tốn 41 byte. Chuỗi ASCII dùng cấu trúc gọn nhất (`PyASCIIObject`): 40 byte phần đầu, cộng 1 byte kết thúc. Chuỗi không phải ASCII dùng cấu trúc lớn hơn (`PyCompactUnicodeObject`) với thêm vài trường, trong đó có chỗ để lưu đệm bản UTF-8 của chuỗi. Bản UTF-8 này được tạo khi cần, ví dụ lúc chuỗi được truyền qua C API hay ghi ra, và giữ lại để lần sau không phải mã hóa lại.

**Interning.** Hai chuỗi `"so_nho"` ghép lúc chạy là hai đối tượng riêng (`a is b` là `False`), dù giá trị bằng nhau. `sys.intern()` đưa chuỗi vào một bảng chung và trả về bản duy nhất, nên sau đó `is` cho `True`. CPython tự intern tên biến, tên thuộc tính, khóa của `__dict__` và các hằng chuỗi trông giống định danh trong mã nguồn. Nhờ đó tra cứu thuộc tính chỉ cần so sánh con trỏ trước khi phải so từng ký tự. Bạn hiếm khi cần gọi `sys.intern` tự tay, trừ khi xử lý hàng triệu chuỗi lặp lại (mã cửa hàng, mã sản phẩm) và muốn tiết kiệm bộ nhớ. Và cũng như với số ở chương 3: đừng dùng `is` để so sánh chuỗi.

**Ghép chuỗi: `+=` hay `join`?** Vì chuỗi bất biến, `out += w` về lý thuyết phải tạo chuỗi mới và sao chép toàn bộ nội dung cũ mỗi lần, tổng chi phí O(n²). CPython có một tối ưu đặc biệt: nếu bộ đếm tham chiếu của `out` là 1 (không ai khác giữ nó), nó thử mở rộng chuỗi tại chỗ. Nhưng tối ưu này mong manh: chỉ cần một tham chiếu khác tới chuỗi, hoặc bộ cấp phát không mở rộng được vùng nhớ tại chỗ, là quay về sao chép. Nó cũng không có trong PyPy hay các bản hiện thực khác. Trên máy tác giả, với 20.000 từ, `"".join(words)` nhanh hơn vòng `+=` cỡ hai chục lần (con số của lần chạy in trong sách nằm ở dòng cuối khung kết quả trên). `join` tính tổng độ dài trước, cấp phát một lần, sao chép một lần: O(n) được bảo đảm. Quy tắc: ghép vài chuỗi thì dùng `+` hay f-string; ghép trong vòng lặp thì gom vào `list` rồi `join`.

## Lỗi thường gặp

**So sánh chuỗi tiếng Việt chưa chuẩn hóa.** Dữ liệu từ nhiều nguồn (Mac, Windows, web, bộ gõ khác nhau) phải chuẩn hóa NFC trước khi so sánh, dùng làm khóa, hay lưu vào cơ sở dữ liệu.

**Mở file không ghi `encoding`.** Dù 3.15 đã mặc định UTF-8, hãy ghi rõ. Với CSV có thể đến từ Excel, dùng `encoding="utf-8-sig"`.

**Gặp lỗi giải mã thì thêm `errors="ignore"`.** Làm vậy là vứt bỏ dữ liệu một cách im lặng. Hãy tìm đúng bảng mã. Nếu buộc phải chấp nhận dữ liệu hỏng, dùng `errors="replace"` và ghi log số dòng bị ảnh hưởng.

**Quên rằng phương thức chuỗi trả về chuỗi mới.** `name.strip()` một mình không làm gì cả. Phải gán lại: `name = name.strip()`.

**Ghép SQL hay HTML bằng f-string với dữ liệu người dùng.** Dùng tham số của thư viện cơ sở dữ liệu, thư viện template có escape tự động, hoặc t-string với hàm xử lý phù hợp.

**Nhầm `len()` với số byte.** `len("Vở, bút")` là 7, nhưng nó tốn 10 byte trong UTF-8. Giới hạn kích thước trường dữ liệu, gói tin, tên file thường tính bằng byte: dùng `len(s.encode("utf-8"))`.

**Đường dẫn Windows trong chuỗi thường.** `"C:\new\data"` chứa ký tự xuống dòng. Dùng chuỗi thô `r"C:\new\data"`, dấu `/`, hoặc tốt nhất là `pathlib.Path` (chương 12).

## Bài tập

1. Viết hàm `parse_vnd(text: str) -> int` nhận chuỗi tiền kiểu Việt Nam như `"45.000"`, `"1.245.000 đ"`, `" 70.000₫ "` và trả về số nguyên đồng. Hàm phải báo `ValueError` với `"45,5"` và `"abc"`. Dùng `strip`, `removesuffix`, `replace`, `isdecimal`.
2. Viết hàm `vnd(amount: int) -> str` ngược với bài 1, xử lý cả số âm: `vnd(-1245000)` là `"-1.245.000 ₫"`. Viết vài dòng `assert` kiểm tra rằng `parse_vnd(vnd(x)) == x` với nhiều giá trị `x`.
3. Cho danh sách tên mặt hàng lấy từ nhiều nguồn: `["Sách", "Sa\u0301ch", "SÁCH ", "Vở  ô li", "vở ô li", "Bút bi"]`. Đếm số mặt hàng khác nhau trước và sau khi chuẩn hóa bằng `normalize_item_name`. Rồi viết hàm tìm *những nhóm* tên bị gộp làm một, để báo lại cho người nhập liệu.
4. Tạo một file CSV nhỏ có BOM bằng cách ghi với `encoding="utf-8-sig"`, rồi đọc lại bằng `csv.DictReader` với `encoding="utf-8"` và với `"utf-8-sig"`. In ra tên các cột trong hai trường hợp bằng `!r`.
5. Viết hàm `render_sql(tpl: Template) -> tuple[str, list]` biến t-string `t"SELECT * FROM sales WHERE store = {store} AND amount > {amount}"` thành cặp `("SELECT * FROM sales WHERE store = ? AND amount > ?", [store, amount])`, định dạng mà `sqlite3` chấp nhận. Thử với `store = "17'; DROP TABLE sales; --"`.
6. **Thử thách.** Dùng `sys.getsizeof` và `tracemalloc` để đo bộ nhớ khi đọc 100.000 dòng tên mặt hàng tiếng Việt (tự sinh, seed cố định) theo ba cách: giữ dạng `bytes`, giải mã thành `str` NFC, và giải mã thành `str` NFD. Giải thích kết quả bằng PEP 393. Thêm một emoji vào *một* dòng duy nhất: bộ nhớ thay đổi thế nào, và vì sao chỉ dòng đó bị ảnh hưởng chứ không phải cả danh sách?

## Tóm tắt

- `str` là dãy điểm mã Unicode bất biến. Mọi phương thức trả về chuỗi mới. `len()` đếm điểm mã, không đếm byte.
- Chữ tiếng Việt có dạng dựng sẵn (NFC) và dạng tổ hợp (NFD), trông giống nhau nhưng `==` khác nhau. Chuẩn hóa NFC ở biên; dùng `casefold()` khi so sánh không phân biệt hoa thường.
- `bytes` là dữ liệu thô. `encode` đi từ văn bản ra byte, `decode` đi ngược lại, luôn với bảng mã tường minh. UTF-8 mã hóa chữ tiếng Việt có dấu thanh bằng 3 byte.
- Ba sự cố kinh điển: mojibake (giải mã sai bảng mã), BOM của Excel (dùng `utf-8-sig`), bảng mã cũ như cp1258 (cần NFD trước khi mã hóa, NFC sau khi giải mã).
- Từ Python 3.15 (PEP 686), UTF-8 là mặc định của `open()`, nhưng vẫn nên ghi `encoding` tường minh.
- f-string với ngôn ngữ định dạng cho hiển thị; `=` và `!r` để gỡ lỗi; lồng nháy tự do từ 3.12 (PEP 701). t-string (từ 3.14, PEP 750) giữ riêng chữ và giá trị để hàm xử lý escape trước khi ghép.
- CPython lưu chuỗi với độ rộng cố định 1, 2 hoặc 4 byte mỗi ký tự theo điểm mã lớn nhất (PEP 393), nên truy cập theo chỉ số là O(1), nhưng một ký tự "lớn" làm cả chuỗi tốn thêm bộ nhớ. Ghép chuỗi trong vòng lặp thì dùng `join`.

Sáng thứ Sáu, bảng tổng của Lan chỉ còn một dòng "Sách". Chị Hà không nhắn gì cả, và với Lan, đó là lời khen tốt nhất. Chương tiếp theo, script của cô bắt đầu phải ra quyết định: bỏ qua dòng nào, cảnh báo dòng nào, dừng lại khi nào.
