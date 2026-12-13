---
chapter: 12
title: "Tệp và dữ liệu"
part: 2
code: code/chapter-12
---

# Chương 12. Tệp và dữ liệu

## Mục tiêu

Mọi dữ liệu của Sổ nhỏ đi vào và đi ra qua tệp: CSV từ máy bán hàng, cấu hình TOML của công cụ, báo cáo JSON gửi cho chị Hà, và kho lưu trữ nén hàng tháng. Chương này dạy cách làm việc với tệp mà không làm hỏng một byte nào. Đọc xong chương, bạn sẽ:

- dùng `pathlib` thay cho nối chuỗi đường dẫn, tìm tệp bằng `glob`, ghi tệp "nguyên tử";
- hiểu encoding ở mức byte: UTF-8, BOM của Excel, UTF-16, mojibake, `errors=`, và tham số `newline`;
- đọc ghi CSV đúng chuẩn, kiểm tra tiêu đề, xử lý dấu phẩy trong ngoặc kép và dấu chấm phẩy;
- dùng `json` với tiếng Việt, `Decimal`, ngày tháng; đọc cấu hình bằng `tomllib`;
- nén và giải nén theo luồng bằng `compression.zstd` (từ Python 3.14, PEP 784), xử lý file lớn hơn bộ nhớ;
- hiểu ba tầng đối tượng nằm sau mỗi lời gọi `open()`, và bộ đệm thực sự tiết kiệm bao nhiêu lời gọi hệ điều hành.

## Câu chuyện: cột "txn_id" có đó mà không có đó

Cuối tháng 6/2026, bộ phận IT của Hoa Mai bắt đầu gửi dữ liệu theo quy trình mới: mỗi tối, một file nén `.csv.zst` cho cả chuỗi; riêng vài cửa hàng còn dùng máy bán hàng cũ thì nhân viên mở dữ liệu bằng Excel, sửa tay, rồi "Save As" CSV gửi qua email.

Sáng thứ Hai, công cụ của Lan từ chối file của cửa hàng số 5:

```text
ValueError: cửa_hang_05.csv: thiếu cột: ['txn_id']
```

Lan mở file bằng Notepad. Dòng đầu tiên ghi rõ ràng `txn_id,sold_on,category,amount_vnd`. Cô so từng ký tự với file mẫu. Giống hệt.

— Em in `repr` của tên cột đầu tiên xem, — anh Quân gợi ý mà không ngẩng lên khỏi màn hình.

```python
'﻿txn_id'
```

Một ký tự vô hình, `U+FEFF`, đứng trước chữ "t". Excel đã thêm nó khi lưu "CSV UTF-8".

— Đó là BOM, *byte order mark*, — anh Quân giải thích. — Ba byte `EF BB BF` ở đầu file. Notepad thấy nó thì giấu đi, Excel thấy nó thì biết file là UTF-8. Python thì đọc đúng những gì có trong file. Em bảo Python đọc UTF-8 thì nó trả về đúng UTF-8, kể cả BOM.

— Vậy em phải xóa BOM bằng tay ạ?

— Không. Em phải hiểu tệp là gì: một dãy byte, cộng một thỏa thuận về cách biến byte thành chữ. Hiểu rồi thì một tham số là đủ.

Trong khi đó, anh Bảo gửi vào nhóm một câu hỏi khác: "File nén mỗi tối của Hoa Mai là zstd. Python có đọc được không, hay phải cài thêm thư viện? Anh không muốn thêm phụ thuộc lạ vào server."

## Kiến thức

### 1. pathlib: đường dẫn là đối tượng

Code cũ của Lan ghép đường dẫn bằng chuỗi: `thu_muc + "\\" + ten`. Nó chạy trên laptop Windows của cô và hỏng ngay khi anh Bảo chạy trên server Linux. `pathlib` (từ Python 3.4, PEP 428) biểu diễn đường dẫn bằng đối tượng `Path`, ghép bằng toán tử `/`, và tự biết dấu phân cách của hệ điều hành.

{{py:chapter-12/tep_pathlib_duong_dan}}

{{out:chapter-12/tep_pathlib_duong_dan}}

Dòng đầu tiên là cách mọi ví dụ trong sách tìm tệp dữ liệu: `Path(__file__).resolve().parent.parent / "data" / "sales.csv"`. `__file__` là đường dẫn của chính file đang chạy; `resolve()` biến nó thành đường dẫn tuyệt đối; hai lần `.parent` đi lên hai cấp. Cách này không phụ thuộc thư mục hiện hành, nên script chạy đúng dù bạn gọi nó từ đâu.

Các thuộc tính `name`, `stem`, `suffix`, `parent` thay cho những phép cắt chuỗi dễ sai. `relative_to` cho đường dẫn tương đối, và `as_posix()` luôn dùng `/`, hợp để in ra log hay so sánh trong test. `PurePosixPath` và `PureWindowsPath` là đường dẫn "thuần", chỉ thao tác trên chuỗi mà không chạm vào hệ thống tệp; chúng hữu ích khi bạn cần dựng đường dẫn cho một hệ điều hành khác với máy đang chạy.

Trong thư mục tạm, ví dụ tạo cây `hoa_mai/2026-11/` và `hoa_mai/2026-12/`. `mkdir(parents=True, exist_ok=True)` tương đương `mkdir -p`: tạo cả các thư mục cha, không lỗi nếu đã có. `rglob("*.csv")` tìm đệ quy; `glob("2026-12/*.csv")` tìm theo mẫu. Kết quả glob *không có thứ tự đảm bảo*, nên ví dụ luôn `sorted()` trước khi in; đừng bao giờ để logic nghiệp vụ phụ thuộc vào thứ tự glob. `full_match` (từ Python 3.13) kiểm tra một đường dẫn có khớp mẫu có `**` hay không.

**Ghi nguyên tử.** Báo cáo của chị Hà được một hệ thống khác đọc định kỳ. Nếu chúng ta ghi đè trực tiếp và chương trình chết giữa chừng (mất điện, hết đĩa), người đọc sẽ thấy một file dở dang. Cách làm đúng: ghi toàn bộ vào file tạm *cùng thư mục*, rồi `replace()` (bọc `os.replace`). Trên cùng một ổ đĩa, đổi tên là thao tác nguyên tử: người đọc chỉ thấy file cũ hoặc file mới hoàn chỉnh. "Cùng thư mục" quan trọng vì đổi tên giữa hai ổ đĩa khác nhau không còn nguyên tử, thậm chí không làm được.

Một chi tiết nhỏ nhưng đã cắn tác giả khi chạy ví dụ trên Windows: `write_text` ở chế độ văn bản sẽ dịch `\n` thành `\r\n` trên Windows, làm file 25 ký tự thành 27 byte. Tham số `newline="\n"` (có cho `write_text` từ Python 3.10) giữ nguyên `\n` trên mọi hệ điều hành, nên output trong sách là 25 byte ở mọi máy.

> **Lưu ý:** `Path` dùng được ở mọi chỗ nhận đường dẫn trong thư viện chuẩn (`open`, `shutil`, `csv` qua `open`...) nhờ giao thức `os.PathLike`. `os.fspath(p)` trả về `str` khi bạn cần đưa cho một thư viện cũ chỉ nhận chuỗi.

### 2. Encoding: tệp là byte, chữ là thỏa thuận

Chương 4 đã nói về `str` và `bytes` trong bộ nhớ. Ở tầng tệp, mọi thứ là byte, và `encoding` là thỏa thuận giữa người ghi và người đọc về cách biến byte thành chữ. Khi hai bên không cùng thỏa thuận, chúng ta có lỗi, hoặc tệ hơn, có chữ rác mà không lỗi.

{{py:chapter-12/tep_encoding_bom}}

{{out:chapter-12/tep_encoding_bom}}

"Vở, bút" có 7 ký tự nhưng 10 byte UTF-8: chữ "ở" (U+1EDF) cần 3 byte, chữ "ú" cần 2. Vì vậy đừng bao giờ dùng độ dài chuỗi để đoán kích thước tệp, hay cắt byte ở vị trí tùy ý.

Ba tệp có cùng nội dung nhưng bốn byte đầu khác nhau:

- `utf8.csv`: UTF-8 thuần, bắt đầu ngay bằng `cate`.
- `excel_bom.csv`: UTF-8 có BOM `EF BB BF`, kiểu Excel lưu "CSV UTF-8".
- `unicode_text.txt`: UTF-16 little-endian có BOM `FF FE`, kiểu Excel lưu "Unicode Text". Mỗi ký tự ASCII chiếm 2 byte (`c\x00`).

Đọc tệp BOM bằng `encoding="utf-8"` cho đúng tình huống của Lan: tên cột thành `'﻿category'`, khác `'category'`. Lời giải là `encoding="utf-8-sig"`: nó bỏ BOM nếu có, và đọc bình thường nếu không có (dòng "utf-8-sig đọc cả file không BOM"). Vì vậy với tệp CSV đến từ con người và Excel, **`utf-8-sig` là lựa chọn mặc định an toàn khi đọc**. Khi *ghi* tệp cho máy khác đọc, dùng `utf-8` không BOM; chỉ dùng `utf-8-sig` khi người nhận mở bằng Excel và cần Excel nhận đúng tiếng Việt.

Hai cách đọc sai minh họa hai loại thất bại. Đọc UTF-8 bằng `ascii` ném `UnicodeDecodeError` tại byte số 10, byte đầu tiên lớn hơn 127. Đây là thất bại *tốt*: ồn ào, chỉ đúng chỗ. Đọc UTF-8 bằng `cp1252` (encoding mặc định cũ của Windows tiếng Anh) *không lỗi gì cả*, và cho ra "Vá»Ÿ, bÃºt". Đó là **mojibake**: mỗi byte của ký tự nhiều byte bị hiểu thành một ký tự Latin riêng. Mojibake nguy hiểm vì nó lọt qua kiểm tra, vào cơ sở dữ liệu, và chỉ bị phát hiện khi khách hàng phàn nàn. `errors="replace"` thay byte không giải mã được bằng `�`: hữu ích để *xem* một tệp hỏng, nhưng không bao giờ nên dùng để nhập dữ liệu, vì nó âm thầm làm mất thông tin.

**UTF-8 là mặc định từ Python 3.15** (PEP 686). Dòng "encoding mặc định: utf-8" khi gọi `open()` không ghi `encoding`. Trước 3.15, Python dùng encoding của locale hệ điều hành; trên máy Windows của tác giả, đó là `cp1252` (`locale.getencoding()`), nghĩa là cùng một script đọc tiếng Việt đúng trên Linux và sai trên Windows. Dù vậy, sách này vẫn luôn ghi `encoding=` tường minh: code của bạn có thể được chạy bằng Python cũ hơn, và người đọc code không phải nhớ phiên bản nào có mặc định nào.

**Xuống dòng.** Ở chế độ văn bản, Python mặc định (`newline=None`) dịch mọi kiểu xuống dòng (`\r\n` của Windows, `\r` của Mac cũ) thành `\n` khi đọc, và dịch `\n` thành kiểu của hệ điều hành khi ghi. `newline=""` tắt việc dịch: `\r\n` giữ nguyên. Module `csv` *yêu cầu* `newline=""` khi mở tệp, vì nó tự xử lý xuống dòng, kể cả xuống dòng nằm *bên trong* một ô có ngoặc kép (một ghi chú nhiều dòng chẳng hạn). Mở CSV mà quên `newline=""`, trên Windows bạn sẽ thấy dòng trống xen giữa mỗi dòng khi ghi.

### 3. CSV: đừng bao giờ `split(",")`

Bài tập đầu tiên Lan tự đặt cho mình hồi tháng 3 là cộng doanh thu bằng `line.split(",")`. Nó chạy đúng với hai file đầu, và sai ở file thứ ba.

{{py:chapter-12/tep_csv_doanh_thu}}

{{out:chapter-12/tep_csv_doanh_thu}}

Dòng A002 trong `sales.csv` có nhóm hàng `"Vở, bút"`: dấu phẩy nằm trong ngoặc kép, là một phần của dữ liệu. `split(",")` cắt nó thành 5 mảnh, với `'"Vở'` và `' bút"'` vô nghĩa. `csv.reader` hiểu quy tắc trích dẫn của định dạng CSV (RFC 4180) và cho đúng 4 cột.

Hàm `tong_theo_thang` có ba điểm đáng học. Thứ nhất, nó **kiểm tra tiêu đề trước** bằng `reader.fieldnames`, nên một tệp sai cấu trúc bị từ chối *một lần* với thông điệp rõ ràng ("thiếu cột: [...]"), thay vì ném `KeyError` ở dòng đầu tiên với thông điệp khó hiểu. Đây là lời giải cho bài tập 2 của Chương 10. Thứ hai, `strict=True` làm `csv` ném `csv.Error` khi gặp CSV sai cú pháp (ngoặc kép không đóng) thay vì cố đoán. Thứ ba, hàm nhận một đối tượng tệp đã mở, không nhận đường dẫn. Nhờ vậy test có thể đưa vào `io.StringIO`, như file `test_tep_csv_doanh_thu.py` đi kèm chương (Chương 13 sẽ nói kỹ về pytest).

Kết quả: tháng 12/2026 tổng 70.000 đồng (A001 45.000 + A002 25.000), tháng 1/2027 là 30.000 đồng, khớp với con số cố định của sách.

Khi ghi, `csv.writer` tự đặt ngoặc kép cho ô có dấu phẩy (`"Vở, bút"`) và nhân đôi dấu ngoặc kép bên trong (`"khách nói ""rẻ"""`). Chúng ta đặt `lineterminator="\n"` vì mặc định của `csv.writer` là `\r\n` theo RFC 4180; cả hai đều hợp lệ, hãy chọn một và thống nhất.

Một số bản Excel cài đặt theo vùng (nơi dấu phẩy là dấu thập phân) xuất CSV bằng dấu chấm phẩy. `delimiter=";"` xử lý được, và quy tắc ngoặc kép vẫn áp dụng: `"Sách; truyện"` là một ô. Nếu không biết trước, `csv.Sniffer().sniff(mau)` có thể đoán từ vài dòng đầu, nhưng với dữ liệu nghiệp vụ, hãy thỏa thuận định dạng với bên gửi thay vì đoán.

> **Góc AI (Tú):** đừng để AI sinh code CSV bằng `split(",")` lọt qua review. Đây là một trong những lỗi phổ biến nhất trong code sinh tự động, vì nó chạy đúng với dữ liệu mẫu đơn giản.

### 4. JSON cho trao đổi, TOML cho cấu hình

Chị Hà muốn báo cáo tháng ở dạng JSON để đẩy lên bảng điều khiển nội bộ. Còn công cụ nhập cần một tệp cấu hình mà anh Bảo sửa được trên server mà không phải đụng vào code.

{{py:chapter-12/tep_json_tomllib}}

{{out:chapter-12/tep_json_tomllib}}

**JSON** chỉ có sáu kiểu: object, array, string, number, `true`/`false`, `null`. `Decimal` và `date` không thuộc số đó, nên `json.dumps` từ chối với `TypeError`. Tham số `default=` nhận một hàm được gọi cho mọi đối tượng mà `json` không tự biết ghi. Chúng ta ghi `Decimal` thành *chuỗi* (`"70000.50"`) thay vì số, vì nhiều hệ thống đọc JSON (kể cả JavaScript) sẽ chuyển số thành float và có thể mất chính xác. Ngày ghi theo ISO 8601.

Mặc định `ensure_ascii=True` thoát mọi ký tự ngoài ASCII thành `\uXXXX`: "Vở" thành `Vở`. Kết quả vẫn là JSON hợp lệ, nhưng khó đọc và dài hơn (95 byte so với 88). Dùng `ensure_ascii=False` và ghi tệp bằng UTF-8. `sort_keys=True` cho thứ tự khóa ổn định, quan trọng khi so sánh output trong test hoặc lưu vào git.

Khi đọc, `parse_float=Decimal` biến mọi số thực trong JSON thành `Decimal` ngay từ đầu. Dòng "float: 0.30000000000000004 | Decimal: 0.3" nhắc lại bài học tiền bạc của Chương 3, lần này ở biên vào của dữ liệu.

**TOML** (*Tom's Obvious Minimal Language*) là định dạng cấu hình mà `pyproject.toml` dùng. `tomllib` (từ Python 3.11, PEP 680) đọc được TOML, và có ba điều cần nhớ:

- Phải mở tệp ở chế độ **nhị phân** (`"rb"`). TOML quy định tệp là UTF-8, nên `tomllib` tự giải mã; mở văn bản sẽ bị từ chối.
- TOML có kiểu thật: số nguyên, số thực, boolean, *ngày giờ* (`bat_dau` thành `datetime.date(2026, 3, 1)` mà không cần phân tích), mảng, bảng (`[nhap]`), mảng bảng (`[[cua_hang]]`). Chuỗi nháy đơn là chuỗi "thô", không xử lý `\`, rất hợp cho đường dẫn Windows.
- Khóa trùng là lỗi (`TOMLDecodeError: Cannot overwrite a value`), không phải "giá trị sau thắng" như JSON trong Python. Với tệp cấu hình do con người sửa, đây là tính năng.

Thư viện chuẩn chỉ *đọc* TOML (`hasattr(tomllib, "dump")` là `False`). Quyết định này có chủ ý: cấu hình do người viết, chương trình chỉ đọc. Nếu cần ghi TOML, dùng thư viện ngoài như `tomli-w`.

**Chọn định dạng nào?** CSV cho dữ liệu dạng bảng phẳng, trao đổi với Excel và con người. JSON cho dữ liệu có cấu trúc lồng nhau trao đổi giữa các chương trình. TOML cho cấu hình con người viết. Đừng dùng `pickle` cho bất kỳ dữ liệu nào đến từ bên ngoài: giải `pickle` có thể chạy code tùy ý, và anh Bảo sẽ có lý do chính đáng để nổi giận. Chương 28 quay lại chủ đề này khi nói về sandbox.

### 5. File lớn, nén, và xử lý theo luồng

Câu hỏi của anh Bảo có câu trả lời ngắn: **có**, Python 3.14 thêm `compression.zstd` vào thư viện chuẩn (PEP 784), cùng với namespace `compression` gom các module nén cũ (`compression.gzip`, `compression.bz2`, `compression.lzma`, `compression.zlib`). Zstandard là thuật toán nén do Meta phát triển, nén nhanh hơn nhiều so với gzip ở mức nén tương đương. Không cần thêm phụ thuộc nào.

Câu trả lời dài hơn kết hợp bài học Chương 11: đọc *theo luồng*, giải nén từng khối, không bao giờ giữ cả tệp trong bộ nhớ.

{{py:chapter-12/tep_zstd_theo_luong}}

{{out:chapter-12/tep_zstd_theo_luong}}

Ví dụ sinh 300.000 dòng giao dịch hư cấu tháng 9/2026 bằng một generator, và ghi *đồng thời* vào ba tệp: CSV thô, `.csv.zst`, `.csv.gz`. `zstd.open(p, "wt", encoding=...)` trả về một đối tượng tệp văn bản giống hệt `open()`, nên `csv.writer` dùng được trực tiếp. Mỗi dòng sinh ra được nén ngay và ghi đi; chương trình không bao giờ giữ cả 300.000 dòng. Câu lệnh `with (... as fz, ... as fg, ... as fc):` có ngoặc để xuống dòng là cú pháp chính thức từ Python 3.10.

Trên máy tác giả, tệp CSV 11,6 MiB nén xuống 2,2 MiB với zstd và 1,9 MiB với gzip. Gzip nhỏ hơn một chút vì `gzip.open` mặc định dùng mức nén cao nhất (9) trong khi zstd mặc định mức 3; nhưng ở hai mức mặc định đó, zstd nén nhanh hơn gzip ít nhất 2 lần (dòng cuối output). Đó là lý do nhiều hệ thống chọn zstd cho kho lưu trữ hằng ngày. Muốn tệp nhỏ hơn, tăng `level=` (zstd hỗ trợ tới 22) và trả bằng thời gian nén.

Dòng "khung zstd ghi kích thước gốc? None" là một chi tiết hay: khi nén theo luồng, bộ nén không biết trước tổng kích thước, nên khung (*frame*) zstd không ghi nó. `zstd.get_frame_info` đọc được điều này chỉ từ vài byte đầu tệp. Khi nén cả khối bằng `zstd.compress(du_lieu)`, kích thước gốc được ghi vào khung, cho phép bên giải nén cấp phát đúng một lần.

Phần đo bộ nhớ là bài học chính. `tong_theo_luong` mở tệp nén bằng `zstd.open(p, "rt")` và duyệt bằng `csv.DictReader`: đỉnh bộ nhớ dưới 1 MiB. `tong_doc_het` giải nén cả tệp vào một `bytes`, giải mã thành `str`, tách dòng, dựng list dict: đỉnh khoảng 180 MiB, gấp hơn 100 lần, cho một tệp nén chỉ 2,2 MiB. Hai cách cho cùng kết quả: 300.000 dòng, tổng 45.575.195.000 đồng. Với 2,4 triệu dòng của mùa tựu trường ở Phần 3, cách thứ hai sẽ cần hơn một gigabyte; cách thứ nhất vẫn dưới 1 MiB.

**Khi nào không cần theo luồng.** Tệp cấu hình, tệp vài trăm KB, hoặc khi thuật toán cần truy cập ngẫu nhiên (sắp xếp toàn bộ, nối hai bảng): đọc hết vào bộ nhớ đơn giản hơn và nhanh hơn. Theo luồng là công cụ cho dữ liệu lớn hơn bộ nhớ hoặc lớn không giới hạn, không phải tôn giáo.

## Góc chuyên sâu: `open()` trả về ba tầng đối tượng

Sau khi thấy đỉnh bộ nhớ dưới 1 MiB, Lan hỏi: "Nhưng nếu đọc từng dòng, có phải Python gọi hệ điều hành ba trăm nghìn lần không ạ? Em nghe nói gọi hệ điều hành đắt lắm."

Anh Quân gật: "Câu hỏi đúng. Câu trả lời nằm ở chỗ `open()` không trả về một đối tượng, mà ba."

{{py:chapter-12/tep_tang_io}}

{{out:chapter-12/tep_tang_io}}

**Ba tầng.** Module `io` (viết bằng C trong `Modules/_io/`, theo thiết kế của PEP 3116) xếp chồng ba lớp:

```text
  TextIOWrapper   str  <->  bytes   giải mã UTF-8, dịch xuống dòng, đọc theo khối _CHUNK_SIZE
        │ .buffer
  BufferedReader  bộ đệm bytes      gom nhiều lần đọc nhỏ thành một lần đọc lớn
        │ .raw
  FileIO          lời gọi HĐH       read()/write() trên file descriptor
```

`open(p, encoding=...)` trả về cả ba, lồng nhau. `open(p, "rb")` dừng ở `BufferedReader`. `open(p, "rb", buffering=0)` trả thẳng `FileIO`, không đệm. Output xác nhận đúng ba kiểu đó. Các đối tượng `zstd.open`, `gzip.open` cũng tuân theo cùng giao diện: chúng chèn một tầng giải nén vào giữa, và `TextIOWrapper` bọc bên ngoài.

**Đếm lời gọi hệ điều hành.** Để thấy bộ đệm làm gì, ví dụ thay `FileIO` bằng `RawDem`, một lớp raw tự viết đếm số lần `readinto()` được gọi. Mỗi lần gọi tương ứng một lời gọi `read()` tới hệ điều hành trong `FileIO` thật. Với 50.000 dòng (khoảng 1,8 MB):

- **Không đệm, đọc từng byte**: 1.838.627 lần gọi, mỗi byte một lần cộng một lần cuối nhận về rỗng. Đây là chi phí của code "ngây thơ" đọc không đệm.
- **Nhị phân, đệm 64 byte**: 28.730 lần, vẫn tệ vì mỗi dòng dài hơn bộ đệm.
- **Nhị phân, đệm 8 KiB**: 226 lần, hơn 200 dòng mỗi lần gọi.
- **Nhị phân, đệm 128 KiB**: chỉ 16 lần, hơn 3.000 dòng mỗi lần gọi.

`io.DEFAULT_BUFFER_SIZE` trên Python 3.15.2 là 131.072 byte (128 KiB), và trên tệp thật, Python còn hỏi hệ điều hành kích thước khối ưa thích của tệp để chọn bộ đệm.

**Bất ngờ ở tầng văn bản.** Hai dòng "văn bản" đều cho 226 lần gọi, *bất kể* bộ đệm 64 byte hay 128 KiB. Lý do: `TextIOWrapper` không đọc từng dòng từ tầng dưới; nó đọc theo khối cố định `_CHUNK_SIZE` (8.192 byte trên 3.15.2) bằng `read1()`, giải mã cả khối, rồi cắt dòng từ chuỗi đã giải mã. Và `BufferedReader.read1(n)` khi bộ đệm đang rỗng thì chuyển thẳng yêu cầu `n` byte xuống tầng raw, không lấp đầy bộ đệm lớn của nó. Kết quả là ở chế độ văn bản, số lời gọi hệ điều hành do khối 8 KiB của tầng trên quyết định. Với 300.000 dòng của ví dụ zstd, đó là vài trăm lời gọi, không phải 300.000. Lan có thể ngủ yên.

Đây cũng là lý do chế độ văn bản chậm hơn nhị phân một chút: thêm một tầng giải mã và cắt dòng. Với dữ liệu thật sự lớn mà chỉ cần ASCII (mã giao dịch, số), đọc nhị phân rồi tách bằng `bytes.split` có thể nhanh hơn đáng kể. Chương 21 sẽ đo điều này.

**`tell()` ở tầng văn bản là "cookie".** Dòng cuối output: sau khi đọc "Vở\n" (3 ký tự), `tell()` trả về 5, không phải 3. Ở đây nó trùng với số byte (V 1 byte, ở 3 byte, xuống dòng 1 byte), nhưng tài liệu chỉ hứa đây là một giá trị mờ (*opaque cookie*) mà bạn chỉ được đưa lại cho `seek()`. Khi bộ giải mã đang ở giữa một trạng thái (UTF-16 với BOM, hoặc encoding có trạng thái), cookie mã hóa cả vị trí byte lẫn trạng thái bộ giải mã. Đừng làm phép tính số học trên nó.

Mã nguồn để đọc tiếp trong https://github.com/python/cpython: `Modules/_io/textio.c` (`TextIOWrapper`, `_CHUNK_SIZE`), `Modules/_io/bufferedio.c` (`_bufferedreader_read_generic`, `read1`), và bản thuần Python tương đương trong `Lib/_pyio.py`, dễ đọc hơn nhiều.

## Lỗi thường gặp

**Không ghi `encoding=`.** Python 3.15 mặc định UTF-8, nhưng code của bạn có thể chạy trên bản cũ hơn hoặc gặp tệp từ Excel. Luôn ghi rõ; đọc tệp do người tạo bằng `utf-8-sig`.

**Mở CSV không có `newline=""`.** Trên Windows, ghi ra sẽ có dòng trống xen kẽ; đọc ô có xuống dòng bên trong có thể sai.

**Nối đường dẫn bằng chuỗi, hoặc dựa vào thư mục hiện hành.** `open("data/sales.csv")` chạy được khi bạn đứng đúng thư mục, và hỏng khi cron chạy script từ thư mục khác. Dùng `Path(__file__)...` hoặc nhận đường dẫn từ cấu hình.

**Ghi đè trực tiếp tệp người khác đang đọc.** Dùng tệp tạm cùng thư mục + `replace()`.

**`json.dumps` số tiền thành float.** Ghi `Decimal` thành chuỗi, hoặc thành số nguyên đơn vị đồng. Đọc bằng `parse_float=Decimal`.

**`errors="ignore"` hoặc `"replace"` để "cho chạy được".** Dữ liệu bị mất âm thầm. Hãy để lỗi nổ, tìm encoding đúng, hoặc từ chối tệp với thông điệp rõ ràng.

**Đọc cả tệp lớn vào bộ nhớ "vì tiện".** `f.read()`, `f.readlines()`, `list(reader)` trên tệp không giới hạn kích thước là quả bom hẹn giờ. Duyệt trực tiếp đối tượng tệp hoặc reader.

**Dùng `pickle` cho dữ liệu nhận từ bên ngoài.** Giải pickle có thể chạy code tùy ý. Dùng JSON, CSV, hoặc định dạng không thực thi.

## Bài tập

1. Viết hàm `tim_tep_moi(thu_muc, tu_ngay)` trả về các tệp `.csv` và `.csv.zst` trong cây thư mục có thời gian sửa đổi sau `tu_ngay`, sắp theo tên. Dùng `rglob` và `stat().st_mtime`.
2. Viết hàm `doc_csv_an_toan(p)` tự nhận diện UTF-8 có/không BOM và UTF-16 (dựa vào byte đầu), từ chối mọi encoding khác với thông điệp rõ ràng. Test với ba tệp của ví dụ `tep_encoding_bom.py`.
3. Mở rộng `tong_theo_thang` để gộp theo `(thang, category)` và ghi báo cáo ra CSV bằng `csv.DictWriter`, ghi nguyên tử. Kiểm tra lại "Vở, bút" được đặt ngoặc kép.
4. Viết `ma_hoa_them` thành một lớp con của `json.JSONEncoder`, và hàm `object_hook` đọc ngược lại: chuỗi dạng `YYYY-MM-DD` trong khóa `lap_ngay` thành `date`. Kiểm tra vòng `dumps` → `loads` cho kết quả bằng nhau.
5. Viết công cụ chuyển một tệp `.csv.gz` thành `.csv.zst` theo luồng (không bao giờ giữ cả tệp trong bộ nhớ), dùng `shutil.copyfileobj` giữa hai đối tượng tệp nhị phân. Đo đỉnh bộ nhớ bằng `tracemalloc`.
6. **Thử thách.** Dùng lớp `RawDem` của Góc chuyên sâu, đo số lời gọi khi đọc văn bản với `f._CHUNK_SIZE` được đặt thành 128 KiB sau khi mở. Sau đó so sánh thời gian đọc 300.000 dòng ở chế độ văn bản với chế độ nhị phân + `bytes.split(b",")`, in tỉ lệ làm tròn. Khi nào cách nhị phân không còn an toàn với dữ liệu tiếng Việt?

Gợi ý: (2) `p.read_bytes()[:4]` rồi so với `codecs.BOM_UTF8`, `codecs.BOM_UTF16_LE`. (5) mở cả hai bằng chế độ `"rb"`/`"wb"`; `copyfileobj` sao chép theo khối. (6) tách theo byte an toàn với dấu phẩy ASCII vì UTF-8 không bao giờ dùng byte nhỏ hơn 128 bên trong một ký tự nhiều byte; nhưng mọi xử lý trên *nội dung* tiếng Việt (so sánh, chuẩn hóa NFC) phải làm trên `str`.

## Tóm tắt

- `pathlib.Path`: ghép bằng `/`, `name`/`stem`/`suffix`/`parent`, `glob`/`rglob` (luôn sắp xếp kết quả), `mkdir(parents=True, exist_ok=True)`, ghi nguyên tử bằng tệp tạm + `replace()`.
- Tệp là byte; encoding là thỏa thuận. Đọc tệp từ Excel bằng `utf-8-sig`; mojibake nguy hiểm hơn lỗi; UTF-8 là mặc định từ Python 3.15 (PEP 686) nhưng vẫn nên ghi rõ.
- CSV: không `split(",")`; mở với `newline=""`; kiểm tra `fieldnames` trước; hàm nhận đối tượng tệp để dễ test.
- JSON: `default=` cho `Decimal`/`date`, `ensure_ascii=False`, `parse_float=Decimal`. TOML: `tomllib` (3.11) chỉ đọc, mở `"rb"`, có kiểu ngày thật, khóa trùng là lỗi.
- `compression.zstd` (3.14, PEP 784) nén/giải nén theo luồng với giao diện tệp quen thuộc. Trên máy tác giả, đọc theo luồng tệp 300.000 dòng có đỉnh dưới 1 MiB so với khoảng 180 MiB khi đọc hết.
- `open()` = `TextIOWrapper` → `BufferedReader` → `FileIO`. Bộ đệm gom hàng trăm dòng vào một lời gọi hệ điều hành; ở chế độ văn bản, khối 8 KiB của `TextIOWrapper` quyết định số lần gọi. `tell()` văn bản là cookie mờ.

Cuối tháng 6, công cụ của Lan đọc được tệp nén của cả chuỗi, tệp Excel có BOM của cửa hàng số 5, và cấu hình TOML anh Bảo sửa trên server. Nhưng mỗi lần sửa một chỗ, cô lại phải chạy tay cả chục trường hợp để chắc rằng mình không làm hỏng chỗ khác. Ba hàm test nhỏ trong chương này chỉ là bắt đầu. Chương 13 biến chúng thành một bộ kiểm thử thật sự.
