---
chapter: 30
title: "Một năm sau và lộ trình"
part: 6
code: code/chapter-30
---

# Chương 30. Một năm sau và lộ trình

## Mục tiêu

Chương cuối không dạy thêm tính năng mới. Nó có ba việc: khép lại câu chuyện của Lan, giúp bạn nhìn lại cả cuốn sách như một tấm bản đồ, và chỉ đường đi tiếp. Đọc xong chương, bạn sẽ:

- tự làm "bài kiểm tra tốt nghiệp" mà Lan giao cho Minh: một file dữ liệu bẩn đòi dùng lại bài học của cả sách (Unicode, `Decimal`, nhập idempotent, test);
- có một **cheat sheet Python 3.15** dạng bảng, gom các tính năng mới từ 3.10 tới 3.15 đã dùng trong sách, kèm số PEP và một file chạy được để kiểm tra trên máy mình;
- chọn được **lộ trình học tiếp** theo hướng mình muốn đi (web, dữ liệu, AI, hệ thống/hiệu năng, công cụ/mã nguồn mở), với tài liệu đọc tiếp có link;
- biết cách tự theo kịp một ngôn ngữ ra bản mới mỗi năm: đọc "What's New", đọc PEP, đọc mã nguồn CPython, và biết bắt đầu từ đâu.

## Câu chuyện: bài kiểm tra cuối cùng

Chiều thứ Sáu cuối tháng 3/2028, văn phòng Sổ nhỏ ở Hà Nội vẫn mười hai người, nhưng bảng trắng thì đã khác. Góc trái còn sơ đồ ba lớp phòng thủ của trợ lý số liệu mà anh Bảo vẽ từ tháng 6 năm ngoái và không cho ai xóa. Góc phải là danh sách việc của tuần, trong đó có một dòng chữ của anh Quân: *"Minh: review cuối — Lan phụ trách."*

Minh đã làm thực tập sinh được hơn một năm. Tuần sau cậu chính thức thành kỹ sư. Theo lệ của nhóm, người hướng dẫn giao một bài kiểm tra cuối. Không phải để đánh trượt ai, mà để người mới tự thấy mình đã đi được bao xa.

Lan gửi cho Minh một file CSV và một tin nhắn ngắn:

> Đây là file doanh thu tháng 12/2026 của Hoa Mai, chỉ khác là có người nhập trùng hai dòng, và một dòng gõ trên máy Mac. Viết script tính tổng theo tháng. Yêu cầu: tháng 12/2026 phải ra đúng 70.000 đồng, chạy lại bao nhiêu lần cũng vậy. Có test. Không dùng thư viện ngoài.

Minh đọc tin nhắn ba lần rồi bật cười. Cậu đã nghe kể chuyện này ít nhất năm lần, trong mấy bữa trưa: hai năm trước, cũng vào tháng Ba, một cô kế toán tên Lan ngồi cộng Excel tới nửa đêm vì một dòng nhập trùng, và chữ "Sách" gõ trên Mac không khớp chữ "Sách" gõ trên Windows.

— Chị giao đúng bài của chị ngày xưa à?

— Đúng bài của chị ngày xưa — Lan nói. — Hồi đó chị mất ba ngày. Em thử xem mất bao lâu.

Minh mất bốn mươi phút, gồm cả test. Lan đọc pull request, để lại hai bình luận. Một bình luận về tên biến. Bình luận còn lại hỏi: *"Nếu file có 2,4 triệu dòng thì sao?"* Minh trả lời bằng một đoạn ngắn về generator, `csv.DictReader` đọc từng dòng, và dict để chống trùng có độ phức tạp O(1) mỗi lần tra. Lan bấm Approve.

Anh Quân đi ngang, liếc màn hình, rồi hỏi câu quen thuộc với cả hai người:

— Thế bên dưới `setdefault` nó làm gì?

Minh và Lan nhìn nhau, rồi cùng trả lời, gần như một lượt: một lần băm khóa, một lần dò bảng băm. Có rồi thì trả về giá trị cũ, chưa có thì chèn vào đúng ô vừa tìm, không cần dò lại. Anh Quân gật đầu, đi tiếp, và có vẻ hài lòng hơn mức anh để lộ ra.

## Kiến thức

### 1. Bài kiểm tra tốt nghiệp: một file, cả cuốn sách

Đây là phiên bản trong sách của bài Minh đã làm. Dữ liệu gốc là `code/data/sales.csv` với ba giao dịch quen thuộc: A001 45.000, A002 25.000, A003 30.000. Ta cố tình làm bẩn nó bằng hai dòng nhập trùng, trong đó một dòng ở dạng Unicode NFD như khi gõ trên macOS:

{{py:chapter-30/tong_ket_so_nho_mot_nam}}
{{out:chapter-30/tong_ket_so_nho_mot_nam}}

Mỗi dòng output ứng với một chương:

- **"Dòng thô: 5, giao dịch duy nhất: 3"**: chống nhập trùng bằng khóa tự nhiên `txn_id`, ý tưởng của nhập idempotent ở Chương 22. Ở đây dùng dict, còn trong Sổ nhỏ là ràng buộc `PRIMARY KEY` của SQLite.
- **"Danh mục chưa chuẩn hóa: 3"**: chữ "Sách" dạng NFD và dạng NFC trông giống hệt nhau nhưng khác byte, nên tập hợp có ba phần tử thay vì hai. Sau `unicodedata.normalize("NFC", ...)` còn đúng hai danh mục. Đây là bài học đầu tiên của Chương 4.
- **"2026-12: 70.000 đồng"**: tổng bằng `Decimal`, khớp con số mà cả sách đã dùng từ Chương 1.
- **"Idempotent: True"**: nhập cả file thêm một lần nữa, kết quả không đổi.
- **"Bài học float còn nguyên: False | True"**: `0.1 + 0.2 == 0.3` vẫn sai với float, vẫn đúng với `Decimal`. Chương 3 vẫn đúng tới trang cuối.

Script này chỉ dài khoảng bốn mươi dòng, nhưng mỗi dòng đứng trên một quyết định mà cuốn sách đã giải thích. Dùng `csv.DictReader` thay vì tự `split(",")`, vì tên danh mục "Vở, bút" có dấu phẩy nằm trong ngoặc kép. Dùng `setdefault` để giữ bản ghi *đầu tiên*, một quyết định nghiệp vụ cần ghi rõ. Dùng `defaultdict(Decimal)` vì `Decimal()` bằng 0. Type hint `dict[str, dict[str, str]]` để mypy (Chương 14 và 29) bắt lỗi khi ai đó lỡ truyền list vào. Kỹ năng quan trọng nhất mà Lan học được trong hai năm không phải một API nào. Đó là thói quen hỏi *vì sao* cho mỗi dòng code mình viết.

Phần Bài tập cuối chương đề nghị bạn biến script này thành module có test pytest, chạy với 2,4 triệu dòng sinh ngẫu nhiên, và đo bộ nhớ. Đó là lặp lại Phần 3 trong một buổi chiều.

### 2. Nhìn lại tấm bản đồ

Cuốn sách đi theo một đường cong khá rõ: từ "làm cho chạy" tới "làm cho đúng", rồi "làm cho nhanh", rồi "làm cho người khác dùng được", và cuối cùng "làm cho an toàn". Bảng dưới gom mỗi phần thành một câu hỏi mà người đọc nên tự trả lời được:

| Phần | Câu hỏi bạn nên trả lời được | Nếu chưa, đọc lại |
|---|---|---|
| 1. Nền tảng | Vì sao `0.1 + 0.2 != 0.3`? Vì sao hai chuỗi trông giống nhau lại khác nhau? `dict` tra khóa tốn bao nhiêu? | Chương 3, 4, 6 |
| 2. Trung cấp | Một `import` thực sự làm gì? Khi nào dùng ngoại lệ, khi nào trả về giá trị? Type hint bắt được lỗi nào? | Chương 8, 10, 14 |
| 3. Chuyên sâu | Bytecode của một vòng lặp trông thế nào? Vì sao thread không làm code CPU-bound nhanh hơn trên bản có GIL? Khi nào asyncio thắng? | Chương 18, 19, 20, 21 |
| 4. Thực chiến | Làm sao để nhập dữ liệu hai lần mà không trùng? Đóng gói một CLI để người khác cài bằng một lệnh? | Chương 22, 23, 26 |
| 5. Python và AI | Vì sao AI "nói tiếng Python"? Vì sao kiểm tra AST không phải sandbox? `uv.lock` bảo vệ bạn khỏi điều gì? | Chương 27, 28, 29 |

Nếu bạn trả lời được phần lớn bảng này mà không cần mở lại sách, bạn đã ở mức mà nhiều nhóm sẽ gọi là "kỹ sư Python vững". Bước tiếp theo không phải đọc thêm một cuốn sách nhập môn khác. Bước tiếp theo là chọn một hướng và đi sâu.

### 3. Cheat sheet Python 3.15

Bảng sau gom các tính năng từ Python 3.10 tới 3.15 đã dùng trong sách. Mọi dòng đều đã chạy thử trên Python 3.15.2 của máy tác giả. Danh sách đầy đủ của bản mới nhất nằm ở trang [What's New in Python 3.15](https://docs.python.org/3.15/whatsnew/3.15.html).

| Tính năng | Cú pháp / API | Từ | PEP | Chương |
|---|---|---|---|---|
| Lazy import | `lazy import json` | 3.15 | [810](https://peps.python.org/pep-0810/) | 8 |
| `frozendict` built-in | `frozendict(a=1)`; bất biến, hash được | 3.15 | [814](https://peps.python.org/pep-0814/) | 6 |
| `sentinel` built-in | `MISSING = sentinel("MISSING")` | 3.15 | [661](https://peps.python.org/pep-0661/) | 3 |
| Unpack trong comprehension | `[*xs for xs in nhom]` | 3.15 | [798](https://peps.python.org/pep-0798/) | 11 |
| UTF-8 mặc định | `open()` không cần `encoding=` để ra UTF-8 | 3.15 | [686](https://peps.python.org/pep-0686/) | 4, 12 |
| Gói `profiling` | `profiling.sampling` (Tachyon), `profiling.tracing` | 3.15 | [799](https://peps.python.org/pep-0799/) | 21 |
| Frame pointer mặc định | Profiler hệ thống đọc được stack Python | 3.15 | [831](https://peps.python.org/pep-0831/) | 21 |
| t-string | `t"Xin chào {ten}"` → `string.templatelib.Template` | 3.14 | [750](https://peps.python.org/pep-0750/) | 4 |
| Annotation trì hoãn | `annotationlib`; annotation không đánh giá lúc định nghĩa | 3.14 | [649](https://peps.python.org/pep-0649/), [749](https://peps.python.org/pep-0749/) | 14 |
| `except` không ngoặc | `except ValueError, TypeError:` | 3.14 | [758](https://peps.python.org/pep-0758/) | 10 |
| Zstandard | `compression.zstd` | 3.14 | [784](https://peps.python.org/pep-0784/) | 12 |
| Nhiều interpreter | `concurrent.interpreters`, `InterpreterPoolExecutor` | 3.14 | [734](https://peps.python.org/pep-0734/) | 19 |
| Free-threading chính thức | bản `python3.15t` | 3.14 | [779](https://peps.python.org/pep-0779/) | 19 |
| JIT thử nghiệm | kiểm tra bằng `sys._jit.is_available()` | 3.13 | [744](https://peps.python.org/pep-0744/) | 18 |
| Generic gọn, `type` alias | `class Hop[T]: ...`, `type Tien = int` | 3.12 | [695](https://peps.python.org/pep-0695/) | 14 |
| f-string linh hoạt | lồng nháy cùng loại, biểu thức nhiều dòng | 3.12 | [701](https://peps.python.org/pep-0701/) | 4 |
| `sys.monitoring` | API theo dõi chi phí thấp cho debugger/coverage | 3.12 | [669](https://peps.python.org/pep-0669/) | 29 |
| `TaskGroup`, `ExceptionGroup`, `except*` | đồng thời có cấu trúc, gom lỗi | 3.11 | [654](https://peps.python.org/pep-0654/) | 10, 20 |
| `tomllib` | đọc TOML trong thư viện chuẩn | 3.11 | [680](https://peps.python.org/pep-0680/) | 12, 29 |
| `match` | khớp mẫu cấu trúc | 3.10 | [634](https://peps.python.org/pep-0634/) | 5 |

Thay vì tin bảng, hãy chạy nó. File dưới gom phần lớn các dòng trên vào một chương trình. Nếu nó chạy được trên máy bạn, môi trường của bạn đã đúng phiên bản:

{{py:chapter-30/tong_ket_python_315}}
{{out:chapter-30/tong_ket_python_315}}

Ba dòng cuối của output đáng đọc kỹ. `lazy import json` nằm ở *đầu* file, nhưng tới gần cuối, `"json" in sys.modules` vẫn là `False`. Module chỉ thật sự được nạp ở lần đầu tiên dùng tên `json`, và ngay sau đó kiểm tra lại cho `True`. Với một CLI như Sổ nhỏ, nơi mỗi lệnh con chỉ dùng vài module, lazy import cắt được thời gian khởi động mà không phải dời `import` vào trong hàm (Chương 8).

Dòng `except ValueError, TypeError:` cũng đáng một lời nhắc. Trên Python 2, cú pháp này có nghĩa *hoàn toàn khác*: bắt `ValueError` rồi gán nó vào tên `TypeError`. Đó là lý do Python 3.0 cấm cú pháp này, và phải tới 3.14, khi Python 2 đã hết hỗ trợ đủ lâu, [PEP 758](https://peps.python.org/pep-0758/) mới cho phép lại với nghĩa mới, và chỉ khi không có `as`. Nếu bạn đọc code cũ, đừng nhầm hai nghĩa.

### 4. Lộ trình học tiếp

Không ai giỏi mọi hướng của Python. Hãy chọn một hướng, đi sâu khoảng sáu tháng, rồi mới mở rộng. Bảng dưới gợi ý điểm xuất phát cho từng hướng, đều là tài liệu chính thức hoặc nguồn mở đọc miễn phí được:

| Hướng | Bước tiếp theo sau sách | Đọc tiếp |
|---|---|---|
| Dịch vụ web | Viết lại API ở Chương 24 bằng một framework; thêm xác thực, migration cơ sở dữ liệu, test tích hợp | [FastAPI](https://fastapi.tiangolo.com/), [Django](https://docs.djangoproject.com/), [asyncio](https://docs.python.org/3/library/asyncio.html) |
| Dữ liệu | Thay vòng lặp ở Chương 25 bằng thao tác cột; học SQL nghiêm túc | [Tài liệu numpy](https://numpy.org/doc/stable/), [Scientific Python Lectures](https://lectures.scientific-python.org/), [pandas](https://pandas.pydata.org/docs/), [Polars](https://docs.pola.rs/) |
| AI / học máy | Viết lại mạng nơ-ron ở Chương 27 bằng PyTorch; học đánh giá mô hình trước khi học kiến trúc mới | [PyTorch Tutorials](https://docs.pytorch.org/tutorials/), [Dive into Deep Learning](https://d2l.ai/), [scikit-learn User Guide](https://scikit-learn.org/stable/user_guide.html) |
| Hệ thống / hiệu năng | Đọc mã nguồn CPython phần interpreter; viết một extension nhỏ bằng Rust (PyO3) | [CPython InternalDocs](https://github.com/python/cpython/tree/main/InternalDocs), [Python Developer's Guide](https://devguide.python.org/), [PyO3 guide](https://pyo3.rs/) |
| Công cụ / mã nguồn mở | Đóng gói và phát hành một thư viện nhỏ với Trusted Publishing; đóng góp sửa tài liệu cho một dự án bạn dùng | [Python Packaging User Guide](https://packaging.python.org/), [typing documentation](https://typing.python.org/), [uv docs](https://docs.astral.sh/uv/) |

Ngoài tài liệu trực tuyến, có một cuốn sách mà gần như mọi lập trình viên Python nghiêm túc đều đọc: *Fluent Python* của Luciano Ramalho (O'Reilly, ấn bản 2). Cuốn đó đi sâu vào data model, iterator, đồng thời và metaprogramming theo cách bổ sung rất tốt cho Phần 3 của sách này.

Với hướng AI, một lời khuyên từ kinh nghiệm của nhóm Sổ nhỏ: học *đánh giá* trước khi học *xây dựng*. Biết đo một mô hình hay một trợ lý sai ở đâu, sai bao nhiêu, và an toàn tới mức nào (Chương 28), là kỹ năng hiếm hơn và bền hơn kỹ năng gọi API của framework đang thịnh hành năm nay.

### 5. Theo kịp một ngôn ngữ đổi mỗi năm

Theo [PEP 602](https://peps.python.org/pep-0602/), CPython ra một bản tính năng mỗi năm, thường vào tháng Mười. Python 3.15.0 ra ngày 09/10/2026, và cuốn sách này viết trên 3.15.2. Khi bạn đọc những dòng này, có thể đã có 3.16. Kiến thức của sách vẫn đúng ở tầng sâu: data model, import, bytecode, GIL và free-threading, asyncio. Những tầng đó thay đổi chậm. Nhưng sẽ có cú pháp mới, module mới, và thỉnh thoảng một thứ bị xóa.

Quy trình mà Lan dùng mỗi năm, và giờ dạy lại cho Minh, có bốn bước:

1. **Đọc "What's New"** của bản mới, tối thiểu phần tóm tắt và phần "Removed/Deprecated". Đây là tài liệu chính xác nhất về những gì đã đổi.
2. **Đọc PEP gốc** của tính năng bạn định dùng. Phần "Rationale" và "Rejected Ideas" thường dạy nhiều hơn phần đặc tả: chúng giải thích *vì sao* thiết kế lại như vậy.
3. **Chạy thử trong môi trường riêng.** `uv python install 3.16` rồi `uv run --python 3.16 pytest`, *trước khi* đổi `.python-version` của cả nhóm. CI có ma trận phiên bản (Chương 29) thì bước này gần như tự động.
4. **Đọc mã nguồn khi tài liệu chưa đủ.** CPython là một dự án C và Python đọc được. Thư mục [InternalDocs](https://github.com/python/cpython/tree/main/InternalDocs) mô tả interpreter, bộ thu gom rác, trình biên dịch, frame. Bản thân README của thư mục đó cũng cảnh báo rằng chi tiết cài đặt có thể đổi giữa hai phiên bản bất kỳ.

### 6. Từ người được hướng dẫn thành người hướng dẫn

Hai năm trước, anh Quân hỏi Lan "bên dưới nó làm gì?" và cô không trả lời được. Năm nay, Lan hỏi Minh đúng câu đó. Câu chuyện kết thúc ở đây, nhưng vòng lặp ấy thì không. Vài điều Lan rút ra khi lần đầu hướng dẫn người khác, có lẽ hữu ích cho bạn khi tới lượt mình:

**Review bằng câu hỏi, không bằng mệnh lệnh.** "Nếu file có 2,4 triệu dòng thì sao?" dạy được nhiều hơn "đổi sang generator đi". Người được hỏi phải tự tìm ra, và sẽ nhớ.

**Để máy nói phần của máy.** Từ khi có dây chuyền ở Chương 29, Lan không còn phải bình luận về import thừa hay dấu nháy. Mọi bình luận của cô đều về thiết kế và ý nghĩa, phần mà máy chưa làm được.

**Giao bài mà mình từng vấp.** Bài kiểm tra cuối của Minh chính là đêm tháng 3/2026 của Lan. Lỗi mình từng mắc là tài liệu dạy tốt nhất, vì mình biết rõ nó đau ở đâu.

**Thừa nhận khi không biết.** Có lần Minh hỏi vì sao `frozendict` không kế thừa `dict`. Lan không biết, và hai người cùng đọc PEP 814. Đó là buổi hướng dẫn tốt nhất trong năm.

## Góc chuyên sâu: hai tính năng 3.15 nhìn từ bên dưới

Chương cuối vẫn giữ thói quen của anh Quân. Ta nhìn hai tính năng mới nhất trong cheat sheet ở tầng bytecode và đối tượng. Mọi kết quả dưới đây chạy trên Python 3.15.2 của máy tác giả. Chi tiết bytecode có thể đổi ở bản sau, như chính InternalDocs cảnh báo.

**`lazy import` không cần opcode mới.** Disassemble một module có hai dòng `lazy import json` và `import csv`:

```pycon
>>> import dis
>>> dis.dis(compile("lazy import json\nimport csv\n", "<m>", "exec"))
  1           LOAD_SMALL_INT           0
              LOAD_COMMON_CONSTANT     7 (None)
              IMPORT_NAME              1 (json + lazy)
              STORE_NAME               0 (json)
  2           ...
              IMPORT_NAME              4 (csv)
```

Cả hai dòng dùng chung lệnh `IMPORT_NAME`. Khác biệt duy nhất nằm ở *đối số* của lệnh: `dis` hiển thị `json + lazy`, nghĩa là một bit cờ được mã hóa cùng chỉ số tên. Với cờ đó, `IMPORT_NAME` không chạy cơ chế import (tìm finder, nạp file, thực thi module như Chương 8 mô tả). Nó chỉ tạo một đối tượng đại diện và `STORE_NAME` gán đối tượng đó vào tên `json`. Ví dụ `tong_ket_python_315.py` cho thấy hậu quả quan sát được: `"json" in sys.modules` là `False` cho tới lần đầu dùng. Lần dùng đầu tiên kích hoạt import thật, và tên được thay bằng module thật. Từ đó trở đi, truy cập `json` không còn tốn gì thêm. Thiết kế tái dùng opcode cũ giúp các công cụ phân tích bytecode hiện có ít bị phá vỡ nhất. Muốn biết vì sao PEP 810 chọn cú pháp tường minh thay vì bật lazy cho mọi import, hãy đọc phần "Rejected Ideas" của nó. Đó là một ví dụ hay về việc một tính năng "hiển nhiên có lợi" lại có thể phá vỡ code dựa vào tác dụng phụ lúc import.

**`frozendict` không phải `dict`.** Vài dòng REPL cho thấy những lựa chọn thiết kế:

```pycon
>>> frozendict.__mro__
(<class 'frozendict'>, <class 'object'>)
>>> d = {"a": 1}; f = frozendict(d)
>>> f == d, isinstance(f, dict)
(True, False)
>>> import sys; sys.getsizeof(f), sys.getsizeof(d)
(192, 184)
```

`frozendict` kế thừa thẳng `object`, *không* kế thừa `dict`. Đây là quyết định có chủ đích: nếu nó là lớp con của `dict`, mọi hàm kiểm tra `isinstance(x, dict)` rồi gọi `x[k] = v` sẽ bị phá. Nguyên lý thay thế Liskov không cho phép một lớp con bất biến của một kiểu khả biến. Dù vậy, `f == d` vẫn là `True`, vì phép so sánh dựa trên nội dung, giống như `frozenset({1}) == {1}`. Kích thước trên máy tác giả là 192 byte so với 184 byte của dict một phần tử: bố cục bên trong gần như dùng lại bảng băm của dict, cộng thêm vài trường riêng (Bài tập 5 gợi ý cách tự đọc mã nguồn để biết đó là trường gì). Vì bất biến nên `frozendict` hash được, làm khóa của dict khác hay phần tử của set được, điều mà `dict` không bao giờ làm được. Đây cũng là lý do bảng giá ship `GIA_SHIP` trong ví dụ nên là `frozendict`: một hằng số cấu hình không nên bị ai đó vô tình sửa lúc chạy, và giờ thì ngôn ngữ bảo đảm điều đó.

Hai ví dụ này có chung một bài học, cũng là bài học xuyên suốt cuốn sách: một tính năng mới không phải phép màu. Nó là một lựa chọn thiết kế, có lý do, có cái giá, và có thể đọc được, trong PEP, trong `dis`, trong `sys.getsizeof`, trong mã nguồn. Khi bạn quen tự đi xuống tầng dưới để nhìn, không phiên bản Python nào còn làm bạn bất ngờ lâu.

## Lỗi thường gặp

**Nâng phiên bản Python của cả nhóm ngay ngày bản mới ra.** Thư viện C (numpy, driver cơ sở dữ liệu) cần thời gian phát hành wheel cho phiên bản mới. Thử trong môi trường riêng và trong ma trận CI trước, rồi mới đổi `.python-version`.

**Dùng tính năng mới trong thư viện cần chạy trên phiên bản cũ.** Một thư viện khai báo `requires-python = ">=3.12"` mà dùng `frozendict` sẽ vỡ ngay lúc import trên 3.12–3.14. Ứng dụng thì được tự do hơn thư viện.

**Học theo danh sách framework thay vì theo vấn đề.** "Học FastAPI, rồi Django, rồi Flask" ít giá trị hơn "xây một API cho dữ liệu thật của mình, rồi chọn công cụ phù hợp". Sổ nhỏ dạy được nhiều vì nó có khách hàng thật (dù hư cấu), có câu hỏi thật của chị Hà.

**Nhầm `except A, B:` của Python 2 với của Python 3.14.** Trên Python 2 nó có nghĩa là `except A as B:`. Khi đọc code rất cũ, để ý ngữ cảnh. Khi viết code mới cần chạy trên phiên bản dưới 3.14, dùng ngoặc `except (A, B):`.

**Ngừng đọc mã nguồn vì "nó là C".** Phần lớn thư viện chuẩn viết bằng Python. Phần C của CPython có tài liệu nội bộ trong InternalDocs. Đọc một hàm `listobject.c` sau khi đã học Chương 6 dễ hơn bạn nghĩ.

## Bài tập

1. **Biến bài kiểm tra thành module.** Tách `tong_ket_so_nho_mot_nam.py` thành module `so_nho_mini.py` với hai hàm công khai, viết test pytest cho: dữ liệu rỗng, dòng thiếu cột, số tiền âm, ngày sai định dạng (nhớ dòng 4.812 của cửa hàng số 17).
2. **2,4 triệu dòng.** Sinh file CSV 2,4 triệu dòng (seed cố định, có khoảng 1% dòng trùng và một phần tên ở dạng NFD). Đo thời gian và bộ nhớ đỉnh (`tracemalloc`) của script. Sửa để đọc theo luồng và báo cáo bộ nhớ trước/sau dưới dạng tỉ lệ.
3. **Cheat sheet của riêng bạn.** Chọn ba dòng trong bảng cheat sheet mà bạn ít dùng nhất. Với mỗi dòng, đọc phần "Rationale" của PEP tương ứng và viết một ví dụ 10–15 dòng cho thấy *vì sao* tính năng đó tồn tại, tức trước đó người ta phải viết vòng vèo thế nào.
4. **Đọc một PEP bị từ chối.** Tìm trên [peps.python.org](https://peps.python.org/) một PEP có trạng thái "Rejected" liên quan tới chủ đề bạn quan tâm. Tóm tắt trong năm câu: đề xuất là gì, vì sao bị từ chối, và bạn đồng ý hay không.
5. **Thử thách: lần theo `IMPORT_NAME`.** Trong mã nguồn CPython (thư mục `Python/`), tìm nơi định nghĩa lệnh `IMPORT_NAME`, xác định cách bit "lazy" được tách khỏi đối số. Viết một đoạn ngắn mô tả đường đi từ `lazy import json` tới lúc module thật được nạp. Ghi rõ commit hoặc phiên bản CPython bạn đọc, vì chi tiết có thể đổi.

**Gợi ý.** (1) Ném ngoại lệ có thông điệp chứa số dòng (Chương 10), test bằng `pytest.raises(..., match=...)`. (2) Sinh dữ liệu bằng `random.Random(seed)`. Khi đọc theo luồng, bộ nhớ đỉnh tỉ lệ với số giao dịch *duy nhất* trong dict chống trùng, không với kích thước file. (3) Ví dụ với `sentinel`: trước 3.15 người ta tạo `object()` và mất `repr` dễ đọc, hoặc dùng `None` và không phân biệt được "không truyền" với "truyền None". (4) Bất kỳ PEP nào có mục "Rejected Ideas" dài đều là lựa chọn tốt. (5) Bắt đầu từ `Python/bytecodes.c`, nơi các lệnh được định nghĩa bằng DSL rồi sinh ra `generated_cases.c.h`.

## Tóm tắt

- Câu chuyện khép lại tháng 3/2028: Lan, người từng cộng Excel tới nửa đêm, giờ hướng dẫn Minh. Bài kiểm tra cuối dùng lại bài học của cả sách: NFC, `Decimal`, nhập idempotent, test. Tháng 12/2026 vẫn đúng 70.000 đồng.
- Cuốn sách đi từ "làm cho chạy" tới "làm cho đúng", "làm cho nhanh", "làm cho người khác dùng được", và "làm cho an toàn". Bảng ở mục 2 là danh sách tự kiểm tra.
- Cheat sheet 3.10–3.15 có số PEP và ví dụ chạy được: lazy import, `frozendict`, `sentinel`, unpack trong comprehension, t-string, `except A, B:`, generic PEP 695, `sys.monitoring`, `TaskGroup`, `match`...
- Lộ trình: chọn một hướng (web, dữ liệu, AI, hệ thống, công cụ), đi sâu sáu tháng với tài liệu chính thức. Với AI, học đánh giá trước khi học xây dựng.
- Theo kịp Python mỗi năm: đọc What's New, đọc PEP gốc (nhất là Rationale và Rejected Ideas), thử trong môi trường riêng, đọc mã nguồn và InternalDocs khi cần.
- Tính năng mới không phải phép màu. `lazy import` chỉ là một bit cờ trên `IMPORT_NAME`. `frozendict` không kế thừa `dict` vì nguyên lý thay thế. Hãy luôn hỏi "bên dưới nó làm gì?", rồi tới lượt bạn hỏi người khác câu đó.
