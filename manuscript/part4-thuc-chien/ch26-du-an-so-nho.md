---
chapter: 26
title: "Dự án Sổ nhỏ"
part: 4
code: code/chapter-26
---

# Chương 26. Dự án Sổ nhỏ

## Mục tiêu

Bốn chương trước giải bốn bài toán riêng. Chương này ghép chúng thành một sản phẩm: gói `so_nho` 1.0, khoảng 470 dòng code và 250 dòng test, không phụ thuộc thư viện ngoài nào, cài bằng một file wheel 11 KB. Không có cú pháp mới. Thứ để học ở đây là *cách ghép*: đặt ranh giới ở đâu, module nào được biết về module nào, và từ chối thêm vào những gì.

Đọc xong chương này, bạn sẽ:

- chia một chương trình thành các tầng, và viết một phép kiểm tự động để giữ cho các tầng không trộn vào nhau;
- viết bộ đọc CSV theo nguyên tắc "hoặc cả file, hoặc không gì cả", với lỗi chỉ đúng số dòng;
- thiết kế schema SQLite có phiên bản, và một lượt nhập nguyên tử, idempotent;
- dùng chung một lõi nghiệp vụ cho cả CLI lẫn API mà không lặp lại quy tắc nào;
- đọc một bộ test như đọc bản đặc tả của sản phẩm;
- và trong Góc chuyên sâu, kiểm tra xem bản 1.0 chịu tải tới đâu, rồi tự phê bình những chỗ còn yếu.

## Câu chuyện: một chữ "xong"

Giữa tháng 4/2027, bảng trắng vẫn còn bốn yêu cầu và dòng bút đỏ của anh Bảo. Cả bốn đều có dấu tích. Minh đề nghị xóa bảng.

— Khoan, — Lan nói. — Giờ chị là kế toán Hoa Mai. Chị nhận một file CSV của Hà Đông, chị muốn có số tháng 12. Em chỉ chị làm đi.

Minh mở máy. Bộ nhập ở thư mục `chapter-22`. Lệnh cộng doanh thu ở một gói khác, và nó đọc thẳng CSV chứ không đọc database. API có danh sách giao dịch riêng trong bộ nhớ. Bộ phát hiện bất thường cần numpy. Cậu dừng lại ở bước thứ ba.

— Nó... xong từng phần ạ.

— Bốn cái bánh xe không phải là một cái xe, — anh Quân nói, kéo ghế lại.

Lan lấy bút, vẽ một hình chữ nhật dài ở dưới cùng bảng.

— Hôm nay mình không viết tính năng nào cả. Mình quyết định cái gì nằm trên cái gì.

Buổi chiều đó họ cãi nhau nhiều hơn viết code. Tú muốn giữ numpy, Lan hỏi chị Thủy có cần một ma trận không. Minh muốn API ghi được dữ liệu, anh Bảo hỏi ai sẽ trực khi có người ghi sai lúc nửa đêm. Anh Quân chỉ nói đúng hai lần, và cả hai lần đều là một câu hỏi: "Nếu bỏ nó đi thì ai khổ?"

Tới sáu giờ, danh sách *những thứ không làm* trong bản 1.0 dài hơn danh sách những thứ làm. Anh Bảo đọc nó, gật đầu:

— Đây là bản thiết kế đầu tiên của nhóm mà tôi thấy yên tâm.

## Kiến thức

### 1. Bản đồ của gói

![Kiến trúc gói so_nho: CLI và API ở trên, nghiệp vụ ở giữa, kho SQLite và mô hình dữ liệu ở dưới](assets/images/so-nho-kien-truc.svg)

Hình trên là thứ Lan vẽ lên bảng. Có hai lối vào, một để người gõ lệnh, một để máy gọi. Cả hai chỉ làm việc *dịch*: từ đối số hoặc URL thành lời gọi hàm, rồi từ kết quả thành chữ hoặc JSON. Ở giữa là nghiệp vụ: đọc và kiểm tra CSV, tính báo cáo. Bên phải là nơi duy nhất biết SQL. Dưới cùng là `mo_hinh`, những khái niệm mà mọi tầng cùng nói tới.

Mũi tên ghi dữ liệu chỉ có một: từ CLI, qua bộ kiểm tra, vào kho. API chỉ đọc. Đó là một quyết định về con người chứ không phải về kỹ thuật: lệnh nhập do một người có trách nhiệm chạy, còn trang web thì ai trong ban giám đốc cũng mở.

Nhưng hình vẽ không ngăn được ai. Sáu tháng nữa, một người vội sẽ import `cli` từ trong `kho` để mượn một hàm định dạng, và các tầng bắt đầu dính vào nhau. Vì vậy quy tắc phải được *kiểm bằng code*:

{{py:chapter-26/so_nho_cau_truc_goi}}

{{out:chapter-26/so_nho_cau_truc_goi}}

Ví dụ đọc mã nguồn bằng `ast` mà không chạy nó, rút ra module nào import module nào, rồi đưa đồ thị cho `graphlib.TopologicalSorter`. Nếu có vòng, hàm ném `CycleError` kèm đường đi của vòng. Nếu không, ta nhận được một thứ tự từ thấp lên cao, đúng với hình vẽ. Dòng `assert` cuối biến câu "mô hình không được phụ thuộc vào ai" từ lời nhắc trong tài liệu thành một phép kiểm làm đỏ CI.

Lưu ý là `so_nho/__init__.py` chỉ import `mo_hinh`. File đó chạy *mỗi khi* bất kỳ phần nào của gói được import, nên phải nhẹ và không được kéo theo tầng trên.

### 2. Tầng thấp nhất: gọi tên mọi thứ

{{code:chapter-26/so_nho/src/so_nho/mo_hinh.py}}

Hai mươi tám dòng, và gần như mọi quyết định quan trọng đã nằm ở đây.

`Sale` là dataclass `frozen=True, slots=True` (Chương 9). Giao dịch là một sự kiện đã xảy ra, nó không nên đổi sau khi được tạo. `sold_on` là `date` chứ không phải chuỗi: một khi `Sale` tồn tại, ngày của nó chắc chắn có thật, và không hàm nào phía sau phải kiểm tra lại. `amount_vnd` mang đơn vị trong tên, cách rẻ nhất để không ai cộng nhầm nghìn đồng với đồng.

Hai ngoại lệ có quan hệ cha con. `InputError` nghĩa là "dữ liệu đưa vào có vấn đề, người dùng sửa được". `ConflictError` là một trường hợp riêng: mã đã có nhưng nội dung khác. Tầng trên chỉ cần bắt `InputError` là đủ cho cả hai. Còn `KeyError` hay `TypeError` thì không ai bắt, vì chúng là lỗi của *chúng ta*. Đường ranh giới này quyết định người dùng thấy một câu tiếng Việt hay một traceback.

### 3. Cửa vào: `nhap_csv`

{{code:chapter-26/so_nho/src/so_nho/nhap_csv.py}}

File này là bảo tàng các sự cố của cả cuốn sách. Dấu BOM mà Excel chèn vào đầu file (Chương 12) được `utf-8-sig` xử lý. Chữ "Sách" gõ trên máy Mac (Chương 4) được chuẩn hóa NFC. Ngày 31/02 ở cửa hàng số 17 (Chương 10) bị `date.fromisoformat` từ chối. Số tiền `45.000` với dấu chấm nghìn (Chương 23) không qua nổi regex.

Nguyên tắc chung là hàm `parse_csv` trả về **toàn bộ** danh sách hợp lệ, hoặc ném lỗi. Nó không bao giờ trả về "những dòng đọc được". Một hàm trả về nửa file kèm một danh sách cảnh báo nghe có vẻ thân thiện, cho tới khi có người quên đọc cảnh báo.

Có ba chi tiết đáng dừng lại.

Biểu thức ngày kiểm tra *hình dạng* trước khi `fromisoformat` kiểm tra *sự tồn tại*. Từ Python 3.11, `date.fromisoformat` chấp nhận nhiều dạng ISO 8601 hơn, kể cả `20261201` không có gạch. Với dữ liệu từ 38 cửa hàng, ta muốn đúng một cách viết, nên test có riêng một ca cho chuỗi đó.

Kích thước file bị chặn ở 2 triệu byte, bằng cách đọc `MAX_BYTES + 1` byte rồi so độ dài, chứ không hỏi kích thước trước rồi mới đọc. Giữa lúc hỏi và lúc đọc, file có thể thay đổi.

`reader.line_num` đếm dòng *vật lý* trong file, không đếm bản ghi. Một ô có xuống dòng bên trong dấu ngoặc kép chiếm hai dòng. Số báo ra phải là số mà kế toán thấy khi mở file bằng trình soạn thảo.

### 4. Kho: nơi duy nhất biết SQL

{{code:chapter-26/so_nho/src/so_nho/kho.py}}

Phần lớn file này là Chương 22 được dọn gọn. Hãy xem những thứ *mới* so với chương đó.

**Bảng `STRICT`.** Mặc định SQLite rất dễ dãi: cột `INTEGER` vẫn nhận chuỗi `"nhiều"`. Từ khóa `STRICT` (từ SQLite 3.37) bắt nó kiểm tra kiểu thật. Ta đã kiểm tra ở `nhap_csv`, nhưng kho không tin cửa vào. Một ngày nào đó sẽ có người viết một script khác ghi thẳng vào bảng.

**Schema có phiên bản.** SQLite dành sẵn trong đầu file một số nguyên tên `user_version` để ứng dụng tùy nghi sử dụng. `connect` đọc số đó. Nếu nhỏ hơn bản hiện tại, nó tạo hoặc nâng schema trong một transaction. Nếu *lớn hơn*, nó từ chối mở: máy chị Thủy còn bản cũ, file do bản mới tạo, và đoán mò là cách nhanh nhất để làm hỏng dữ liệu. Bản 1.0 chỉ có một schema, nhưng cánh cửa cho bản 2 phải được chừa từ ngày đầu.

**Chú thích về `executescript`.** Hàm đó tự `COMMIT` transaction đang mở trước khi chạy, nên sẽ âm thầm phá tính nguyên tử ta vừa dựng. Vì vậy script được tách theo dấu chấm phẩy và chạy từng câu. Cách tách thô này chỉ đúng vì schema của ta không có dấu `;` bên trong chuỗi hay trigger. Nó đủ dùng ở đây và sẽ hỏng ở nơi khác, và chú thích trong code nên nói ra điều đó cho người đến sau.

**`except BaseException`.** Thường thì đây là dấu hiệu code xấu. Ở đây nó đúng: kể cả khi người dùng bấm Ctrl+C giữa chừng (`KeyboardInterrupt` không thuộc `Exception`), transaction vẫn phải được hủy, rồi ngoại lệ được ném tiếp nguyên vẹn.

**Bảng `imports`.** Mỗi lượt nhập để lại một dòng: cửa hàng nào, hash sha256 của file, bao nhiêu dòng mới, bao nhiêu dòng trùng. Nó không tham gia vào việc chống trùng. Nó trả lời câu hỏi của người vận hành: "file này đã từng được nhập chưa?"

Chỉ mục cũng khác Chương 22. Ở đó chỉ mục là `(store_id, sold_on)` cho câu hỏi về một cửa hàng. Báo cáo chính của Sổ nhỏ lại quét *cả chuỗi* theo tháng, nên chỉ mục là `(sold_on, store_id)`. Chỉ mục phục vụ câu truy vấn, không phục vụ cái bảng.

### 5. Nghiệp vụ: `bao_cao`

{{code:chapter-26/so_nho/src/so_nho/bao_cao.py}}

Module này không biết terminal là gì, cũng không biết HTTP là gì. Nó nhận một kết nối, trả về `dict` và `list`. Vì vậy cả hai lối vào dùng chung được nó, và test gọi thẳng vào nó.

`month_bounds` trả về khoảng nửa mở: từ đầu tháng, tới *trước* đầu tháng sau. Cách này tránh được câu hỏi tháng có 30 hay 31 ngày, và cho phép so trực tiếp trên cột `sold_on` để dùng chỉ mục.

`unusual_days` là phương pháp tỉ trọng và MAD của Chương 25, viết lại bằng `statistics` thay cho numpy. Đây là câu trả lời cho cuộc tranh luận của Tú và Lan. Với 38 cửa hàng và 31 ngày, dữ liệu có hơn một nghìn ô, tốc độ không phải vấn đề. Bỏ numpy thì file cài vẫn là 11 KB và chạy trên mọi nền tảng. Hai dòng `continue` là những bài học nhỏ: dưới 7 ngày dữ liệu thì chưa đủ để nói thế nào là bình thường, và MAD bằng 0 (mọi ngày y hệt nhau) thì phép chia không có nghĩa.

### 6. Hai lối vào, một lõi

Lối vào thứ nhất, cho người:

{{code:chapter-26/so_nho/src/so_nho/cli.py}}

Bốn câu `lazy import` là bài học cuối Chương 23 được áp dụng: `so-nho --help` không phải nạp `statistics`, `csv`, `hashlib` hay phần API. (`sqlite3` vẫn được nạp ngay, vì `main` cần tên `sqlite3.Error` để bắt lỗi.) Nhánh `nhap` kiểm tra rằng file CSV và database không phải cùng một file. Nghe buồn cười, cho tới khi ai đó bấm phím mũi tên lên, sửa nhầm chỗ, và chương trình mở file CSV của họ bằng SQLite.

Lối vào thứ hai, cho máy:

{{code:chapter-26/so_nho/src/so_nho/api.py}}

So với Chương 24, API này ngắn hơn vì nó *không được phép ghi*. `make_app(db_path)` là một closure (Chương 7): cấu hình được truyền vào lúc tạo, không phải đọc từ biến toàn cục, nên mỗi test có ứng dụng riêng với database riêng. Mỗi request mở và đóng kết nối của mình. Với SQLite thì việc đó rẻ, và không bao giờ phải nghĩ tới chuyện chia sẻ kết nối giữa các thread.

Hãy để ý ba ngoại lệ được dịch thành gì. `InputError` thành 400: người gọi sửa được. `sqlite3.Error` thành 503: lỗi ở phía ta, thử lại sau. Cùng `InputError` đó, ở CLI thành mã thoát 1. Một sự kiện nghiệp vụ, hai ngôn ngữ, và mỗi bản dịch nằm đúng ở tầng ngoài cùng.

### 7. Chạy trọn vòng đời

Giờ là lúc trả lời câu đố của Lan ở đầu chương. Ví dụ sau đi đúng đường mà kế toán Hoa Mai sẽ đi:

{{py:chapter-26/chay_so_nho_end_to_end}}

{{out:chapter-26/chay_so_nho_end_to_end}}

Đọc output như đọc một câu chuyện. Hỏi báo cáo khi chưa có gì: chương trình nói rõ phải làm gì trước, và *không* tạo ra một file database rỗng. Nhập HM01: 3 dòng mới. Nhập lại cùng file: 0 mới, 3 trùng. Đây là sự cố nhân đôi doanh thu ở đầu Chương 22, nay không thể xảy ra nữa. File sửa tay đổi `A002` từ 25.000 thành 52.000: chương trình in cả hai phiên bản cạnh nhau rồi hủy cả lượt, nên dòng `A004` hợp lệ đứng trước nó cũng không được ghi. File có ngày 31/02: báo đúng dòng 2.

Con số cuối là phép kiểm tra chéo. Tổng tháng 12 là 255.000 đồng: 70.000 của HM01 cộng 185.000 của HM17. Nếu `A004` bị ghi dở, tổng đã là 270.000.

### 8. Test là bản đặc tả

Bộ test của gói có 41 ca, chạy trong chưa tới một giây trên máy tác giả. Đây là phần kiểm kho và báo cáo:

{{code:chapter-26/so_nho/tests/test_so_nho_kho_bao_cao.py}}

Hãy chỉ đọc tên hàm: nhập hai lần không nhân đôi, cùng mã khác cửa hàng là hai giao dịch, xung đột hủy cả lượt, báo cáo khi chưa có database không tạo file. Đó là tài liệu yêu cầu của sản phẩm, viết ở dạng máy kiểm tra được. Khi chị Hà hỏi "nếu cửa hàng gửi lại file thì sao?", Minh mở file này ra trả lời.

Test cuối cùng tự cài một lỗi thừa số 0 vào dữ liệu rồi đòi hàm phải tìm ra, đúng cách Chương 25 chấm điểm các phương pháp. Và mỗi test dùng database riêng trong thư mục tạm của pytest, nên chạy theo thứ tự nào cũng được.

### 9. Giao hàng

```bash
uv run pytest
uv build
uv tool install dist/so_nho-1.0.0-py3-none-any.whl
so-nho --version
```

Bốn lệnh từ mã nguồn tới sản phẩm. Trên máy chị Thủy chỉ còn lệnh thứ ba và thứ tư. Máy chủ của anh Bảo thì có thêm một dòng trong bộ lập lịch, và lần này dòng đó đọc mã thoát.

Còn đây là danh sách *không làm* mà nhóm chốt trên bảng, quan trọng không kém phần đã làm:

- **Không ghi dữ liệu qua API**, vì chưa có đăng nhập và nhật ký thao tác.
- **Không mở ra ngoài `127.0.0.1`.** Lệnh `phuc-vu` không có tùy chọn đổi địa chỉ. Ban giám đốc truy cập qua reverse proxy do anh Bảo quản lý, nơi có TLS và đăng nhập. API 1.0 chưa phân quyền theo cửa hàng, nên chỉ nhóm được xem *toàn chuỗi* mới được cấp quyền. Dòng bút đỏ được giữ bằng cách không mở cửa, chứ chưa phải bằng khóa.
- **Không sửa giao dịch đã nhập.** Cần thì làm bằng tay, có hai người, cho tới khi có lệnh sửa kèm lịch sử.
- **Không có trang web đẹp.** Có JSON, và có một đồng nghiệp viết được trang.

## Góc chuyên sâu: 1.0 chịu tải tới đâu, và yếu ở đâu

Trước khi ký tên vào số 1.0, anh Quân hỏi hai câu: nó chậm khi nào, và nó sai khi nào. Câu thứ nhất thì đo được.

{{py:chapter-26/so_nho_do_hieu_nang_nhap}}

{{out:chapter-26/so_nho_do_hieu_nang_nhap}}

Nhập 60.000 giao dịch dưới mười giây, và nhập lại cùng số đó cũng trong cỡ thời gian ấy. Lần hai không ghi dòng nào, nhưng mỗi dòng trùng tốn thêm một câu `SELECT` để so nội dung. Cái giá của câu hỏi "trùng hay xung đột?" là một lần tra khóa chính, và nó đáng.

Kế hoạch truy vấn xác nhận chỉ mục `idx_sales_day` được dùng cho điều kiện khoảng ngày. Dòng thứ hai, `USE TEMP B-TREE FOR LAST TERM OF ORDER BY`, nói một điều tinh tế hơn: chỉ mục đã sắp theo `sold_on, store_id`, chỉ còn cột thứ ba `txn_id` phải sắp thêm trong từng nhóm nhỏ. Rẻ, nhưng không miễn phí. Mà thật ra báo cáo chỉ cộng dồn, có cần thứ tự đâu? Đó là một chi phí ta trả vì hàm `rows_between` hứa trả về thứ tự ổn định.

`Sale` với `slots=True` chiếm 72 byte, còn một `dict` cùng nội dung chiếm 184 byte (chỉ tính lớp vỏ, như Chương 22 đã cảnh báo). Với 60.000 dòng trong bộ nhớ, khác biệt là vài megabyte. Lý do chính để dùng dataclass vẫn là gõ sai tên trường thì nhận lỗi ngay, không phải vì tiết kiệm RAM.

Câu thứ hai khó hơn vì không có công cụ nào trả lời hộ. Nhóm ngồi đọc lại code và tự tìm chỗ yếu. Đây là ba chỗ, được để lại trong bản 1.0 một cách có ý thức.

**Báo cáo cộng bằng Python thay vì bằng SQL.** Chương 22 khuyên để database tổng hợp, còn `monthly_report` kéo mọi dòng của tháng về rồi cộng trong vòng lặp. Với 15.431 giao dịch một tháng thì dưới một giây. Với mùa tựu trường 2,4 triệu dòng thì không ổn. Đổi sang `GROUP BY` là sửa một hàm trong `kho`, và test giữ nguyên. Đó là lợi ích của ranh giới: chỗ chậm đã được khoanh lại ở một nơi.

**File được đọc hai lần.** Trong nhánh `nhap`, `parse_csv` đọc file để phân tích, rồi `read_bytes()` đọc lại để tính hash. Nếu ai đó lưu đè file đúng giữa hai lần đọc, hash trong bảng `imports` sẽ thuộc về một nội dung khác với nội dung đã nhập. Xác suất nhỏ và dữ liệu tiền không sai, chỉ nhật ký sai. Cách sửa đúng là đọc một lần rồi truyền `bytes` đi. Loại lỗi "kiểm tra một đằng, dùng một nẻo" này có tên riêng, TOCTOU (time of check to time of use), và trong ngữ cảnh bảo mật nó nghiêm trọng hơn nhiều.

**Bất thường chỉ so trong một tháng.** Một cửa hàng gõ thừa số 0 *cả tháng* sẽ trông hoàn toàn ổn định. Thống kê bền vững chịu được một ít điểm sai, không chịu được khi sai là đa số. Muốn bắt loại này phải so với các tháng trước.

Viết ra những chỗ yếu không làm sản phẩm kém đi. Chúng vốn ở đó rồi. Viết ra thì người tiếp theo, có thể là chính bạn sau sáu tháng, không phải tìm lại từ đầu.

## Lỗi thường gặp

**Chia module theo loại thay vì theo việc.** Các file `utils.py`, `helpers.py`, `models.py` lớn mãi và ai cũng import ai. Tên module nên trả lời được "nó lo việc gì".

**Để tầng dưới in ra màn hình.** Một câu `print` trong `kho.py` sẽ chen vào giữa JSON của lệnh `--json`, và vô nghĩa khi API gọi tới. Tầng dưới trả về giá trị hoặc ném ngoại lệ. Chỉ lối vào mới nói chuyện với người.

**Lặp lại quy tắc ở hai lối vào.** CLI kiểm tra mã cửa hàng một kiểu, API kiểm tra kiểu khác, và chúng lệch nhau sau lần sửa đầu tiên. Cả hai phải gọi cùng `check_store`.

**Schema không có phiên bản.** Bản 1.1 thêm một cột, và mọi database cũ chết với câu "no such column". Ghi `user_version` từ ngày đầu tiên.

**Viết test sau khi "xong".** Test viết sau thường chỉ chép lại những gì code đang làm, kể cả phần đang làm sai. Hãy viết tên các test trước, như một danh sách yêu cầu.

**Đưa lên 1.0 mà không có danh sách "không làm".** Người dùng sẽ tự suy ra lời hứa từ sự im lặng.

## Bài tập

1. **(Dễ)** Thêm lệnh `so-nho cua-hang` liệt kê các mã cửa hàng có trong database kèm số giao dịch và ngày gần nhất. SQL nằm ở module nào, định dạng nằm ở module nào?
2. **(Dễ)** Sửa lỗi đọc file hai lần: cho `parse_csv` nhận `bytes`, hoặc trả về cả dữ liệu lẫn hash. Giữ cho toàn bộ test cũ vẫn xanh.
3. **(Trung bình)** Viết hàm `monthly_totals` trong `kho` dùng `GROUP BY store_id, category`, và cho `monthly_report` dùng nó. Viết test so kết quả mới với kết quả của cách cộng cũ trên dữ liệu ngẫu nhiên có seed.
4. **(Trung bình)** Biến phép kiểm đồ thị import ở Mục 1 thành một test pytest với danh sách luật: `mo_hinh` không import ai, `kho` và `nhap_csv` không import `cli` hay `api`. Thử vi phạm một luật để xem thông báo lỗi có đủ rõ không.
5. **(Khó)** Nâng schema lên phiên bản 2: thêm cột `nhap_luc` (thời điểm nhập) vào bảng `imports`. Viết migration từ 1 lên 2 trong một transaction, và test rằng một database bản 1 có dữ liệu sẽ được nâng mà không mất dòng nào.
6. **(Thử thách)** Viết lệnh `so-nho sua --cua-hang HM17 --ma A002 --so-tien 52000 --ly-do "..."`. Bản ghi cũ phải được lưu vào `sales_history` trong cùng transaction, lý do là bắt buộc, và nhập lại *file gốc* sau khi sửa phải báo điều gì đó hợp lý. Quyết định "hợp lý" là gì, rồi viết test cho quyết định đó.

**Gợi ý.** (1) Câu truy vấn thuộc `kho`, chuỗi in ra thuộc `cli`. (3) Tổng theo hạng mục và theo cửa hàng đều suy ra được từ cùng một kết quả nhóm. (5) Chuỗi `if version < 1: ...`, `if version < 2: ...` là đủ; nhớ tăng `user_version` trong cùng transaction. `ALTER TABLE ... ADD COLUMN` với cột `NOT NULL` đòi một giá trị mặc định. (6) Có ít nhất hai đáp án bảo vệ được: báo xung đột như bình thường, hoặc nhận ra nội dung trùng với bản *trong lịch sử* và đếm là bản trùng.

## Tóm tắt

- Một sản phẩm là các phần ghép lại theo ranh giới rõ ràng. Lối vào chỉ dịch, nghiệp vụ không biết ai gọi nó, kho là nơi duy nhất biết SQL, mô hình không phụ thuộc ai.
- Quy tắc kiến trúc sống lâu khi được kiểm bằng code: đọc import bằng `ast`, sắp bằng `graphlib`.
- Kiểm tra dữ liệu ở cửa vào, và để kho kiểm tra lại lần nữa. Một lượt nhập hoặc trọn vẹn hoặc không có gì.
- Ngoại lệ nghiệp vụ được dịch ở tầng ngoài cùng: mã thoát cho CLI, mã trạng thái cho API.
- Đánh phiên bản cho schema từ ngày đầu, và từ chối mở file mới hơn mình.
- Tên test là bản đặc tả. Danh sách "không làm" và danh sách chỗ yếu là một phần của bản phát hành.

Phần 4 khép lại ở đây. Lan ghi `1.0.0` lên góc bảng trắng, và lần này cả nhóm để Minh cầm khăn xóa. Một tháng sau, Tú sẽ kéo ghế sang với một đề nghị khiến anh Bảo phải ngẩng đầu khỏi màn hình: để *máy* viết code trả lời câu hỏi của chị Hà. Đó là Phần 5.
