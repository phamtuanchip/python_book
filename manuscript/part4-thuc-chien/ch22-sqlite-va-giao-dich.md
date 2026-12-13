---
chapter: 22
title: "SQLite và giao dịch"
part: 4
code: code/chapter-22
---

# Chương 22. SQLite và giao dịch

## Mục tiêu

Từ đầu sách tới giờ, dữ liệu của Sổ nhỏ sống trong file CSV. Mỗi lần cần báo cáo, chương trình đọc lại toàn bộ file, cộng lại từ đầu, rồi vứt kết quả đi. Cách đó đủ tốt khi chỉ có một người chạy, một lần, trên một thư mục. Nó sụp đổ ngay khi 38 cửa hàng cùng gửi file mỗi tối, có cửa hàng gửi lại, có file hỏng giữa chừng, và có người muốn xem báo cáo đúng lúc dữ liệu đang được ghi vào.

Đọc xong chương này, bạn sẽ:

- dùng module `sqlite3` của thư viện chuẩn để tạo bảng, ghi và đọc dữ liệu, và biết vì sao SQLite là lựa chọn mặc định hợp lý cho ứng dụng nhỏ và vừa;
- viết truy vấn **tham số hóa** và giải thích chính xác vì sao ghép chuỗi vào SQL mở cửa cho SQL injection;
- hiểu **transaction**: commit, rollback, savepoint, và thuộc tính `autocommit` (từ Python 3.12);
- thiết kế một lượt nhập **idempotent** (chạy lại bao nhiêu lần cũng như chạy một lần) bằng khóa duy nhất và `INSERT ... ON CONFLICT DO NOTHING ... RETURNING`;
- đọc kế hoạch truy vấn bằng `EXPLAIN QUERY PLAN`, biết khi nào chỉ mục giúp và khi nào nó vô dụng;
- bật chế độ **WAL** để người đọc không chặn người ghi;
- và trong Góc chuyên sâu, đo được tiền thật sự tiêu ở đâu khi Python ghi vào SQLite: fsync, vòng lặp Python, hay lớp vỏ đối tượng.

## Câu chuyện: tháng 12 của cửa hàng số 17 tăng gấp đôi

Ngày làm việc thứ hai của Minh bắt đầu bằng một tin nhắn của chị Hà, gửi lúc 7 giờ 40 sáng:

> Doanh thu tháng 12 của Hoa Mai Hà Đông (cửa hàng 17) trên báo cáo gấp đôi tháng 11. Họ không tin. Chị cũng không tin.

Lan mở thư mục dữ liệu. Trong đó có hai file của cửa hàng 17 cho tháng 12: `hm17_2026-12.csv` và `hm17_2026-12_sua.csv`. Cửa hàng phát hiện một hóa đơn nhập sai ngày, sửa lại, và gửi *cả file*. Script nhập của Sổ nhỏ, thứ được viết hồi Phần 2 để cộng dồn mọi file trong thư mục, đã ngoan ngoãn cộng cả hai.

Lan bật cười, không phải vì vui. Mười tháng trước, cô đã cộng sai doanh thu bằng Excel vì đúng lỗi này: một file bị nhập hai lần.

— Lỗi giống hệt hồi chị mới vào, — cô nói với Minh. — Chỉ khác là lần này máy làm sai chứ không phải người.

Minh đề xuất ngay:

— Mình lưu tên file đã nhập, file nào nhập rồi thì bỏ qua?

— File sửa có tên khác. Và nếu cửa hàng đặt trùng tên cho hai file khác nhau thì sao?

Minh nghĩ một lúc:

— Vậy so mã giao dịch. Mã nào có rồi thì bỏ qua.

— Gần đúng rồi. Nhưng còn một câu nữa: nếu mã đã có, mà số tiền trong file mới *khác* số tiền đã lưu thì sao? Bỏ qua, ghi đè, hay báo lỗi?

Anh Quân đi ngang, nghe được nửa sau câu chuyện, dừng lại:

— Câu hỏi đúng đấy. Và trước khi trả lời, hai em nghĩ thêm cái này: nếu máy mất điện ở dòng thứ 4.000 của một file 9.000 dòng thì dữ liệu nằm ở trạng thái nào? CSV không trả lời được câu đó. Cơ sở dữ liệu thì có.

Buổi chiều, Minh viết bản thử đầu tiên: một ô tìm kiếm cửa hàng theo tên, câu SQL được dựng bằng f-string. Anh Bảo, người chưa bao giờ đọc code của ai mà không tìm lỗ hổng, đọc đúng ba dòng rồi gõ vào ô tìm kiếm một chuỗi có dấu nháy đơn. Màn hình hiện ra ghi chú nội bộ của *mọi* cửa hàng, kể cả mật khẩu wifi.

— Đây là lý do tôi viết dòng bút đỏ trên bảng, — anh nói, rồi đi pha cà phê.

Chương này đi qua đúng ba câu hỏi của buổi sáng hôm đó: làm sao chặn chuỗi độc hại, làm sao không bao giờ ghi nửa chừng, và làm sao nhập lại một file mà không nhân đôi doanh thu.

## Kiến thức

### 1. Vì sao là SQLite

SQLite là một cơ sở dữ liệu quan hệ nằm gọn trong *một thư viện C* và *một file trên đĩa*. Không có tiến trình máy chủ, không có cổng mạng, không có tài khoản đăng nhập. Chương trình mở file, chạy câu SQL, đóng file. Module `sqlite3` có sẵn trong thư viện chuẩn của CPython, nên không cần cài gì thêm. Trên máy tác giả, `sqlite3.sqlite_version` cho biết thư viện SQLite đi kèm Python 3.15.2 là bản 3.54.1; con số này phụ thuộc cách Python được build, nên trên Linux có thể khác.

Điều quan trọng hơn sự tiện lợi: SQLite là cơ sở dữ liệu **ACID** đầy đủ. Atomicity (nguyên tử): một transaction hoặc xảy ra trọn vẹn hoặc không xảy ra. Consistency (nhất quán): ràng buộc như khóa chính, `CHECK`, `NOT NULL` luôn đúng sau mỗi transaction. Isolation (cô lập): người đọc không thấy thay đổi dở dang của người ghi. Durability (bền vững): đã commit thì mất điện vẫn còn. Đó chính là thứ mà anh Quân nói CSV không có.

SQLite *không* hợp khi nhiều máy cùng ghi vào một cơ sở dữ liệu qua mạng, hoặc khi cần hàng trăm tiến trình ghi đồng thời liên tục. SQLite chỉ cho phép **một người ghi tại một thời điểm** trên mỗi file. Với Sổ nhỏ, nơi một tiến trình nhập file mỗi tối và vài người đọc báo cáo ban ngày, giới hạn đó không đáng kể. Khi Sổ nhỏ lớn tới mức cần PostgreSQL, gần như mọi thứ trong chương này (tham số hóa, transaction, khóa duy nhất, `ON CONFLICT`, chỉ mục, `EXPLAIN`) vẫn giữ nguyên ý nghĩa; chỉ cú pháp chi tiết thay đổi.

Cách dùng tối thiểu gồm bốn bước. `sqlite3.connect(path)` mở (hoặc tạo) file và trả về một `Connection`. `conn.execute(sql, params)` chạy một câu lệnh và trả về `Cursor`. `cursor.fetchone()`, `fetchall()` hoặc lặp trực tiếp trên cursor để lấy các dòng, mỗi dòng mặc định là một `tuple`. Cuối cùng `conn.close()`. Đặt `":memory:"` thay cho đường dẫn sẽ tạo một cơ sở dữ liệu chỉ sống trong RAM, rất tiện cho ví dụ và test.

### 2. Tham số hóa: dữ liệu không bao giờ được trở thành câu lệnh

Hãy xem lại đúng thứ anh Bảo đã làm với ô tìm kiếm của Minh:

{{py:chapter-22/sqlite_tham_so_hoa}}

{{out:chapter-22/sqlite_tham_so_hoa}}

Dòng đầu của output là câu SQL *sau khi* f-string đã ghép xong. Chuỗi người dùng gõ vào là `x' OR '1'='1`. Dấu nháy đơn đầu tiên trong đó đóng chuỗi `'x'`, phần `OR '1'='1'` trở thành một điều kiện SQL luôn đúng, và câu truy vấn trả về mọi dòng của bảng. Trình phân tích SQL của SQLite không có cách nào biết phần nào do lập trình viên viết, phần nào do người dùng gõ: nó chỉ nhìn thấy một chuỗi. Đó là toàn bộ bản chất của **SQL injection**: dữ liệu được phép thay đổi *cấu trúc* của câu lệnh.

Cách chữa không phải là "lọc dấu nháy" hay "escape cẩn thận". Cách chữa là không bao giờ để dữ liệu đi chung đường với câu lệnh. Khi viết `conn.execute("... WHERE name = ?", (user_input,))`, Python gửi câu SQL có dấu `?` cho SQLite *biên dịch trước* thành một chương trình nội bộ (prepared statement), rồi mới **gắn** (bind) giá trị vào vị trí `?`. Lúc gắn, câu lệnh đã được phân tích xong; giá trị chỉ còn là giá trị, dù nó chứa dấu nháy, dấu chấm phẩy hay chữ `DROP TABLE`. Output dòng thứ ba cho thấy truy vấn tham số hóa trả về danh sách rỗng: không có cửa hàng nào tên là `x' OR '1'='1`, đúng như ta muốn.

Module `sqlite3` hỗ trợ hai kiểu tham số. Kiểu `?` (qmark) nhận một tuple hoặc list theo thứ tự. Kiểu `:ten` (named) nhận một dict, dễ đọc hơn khi câu lệnh có nhiều tham số. Đừng trộn hai kiểu trong một câu.

Tham số hóa có một giới hạn quan trọng mà output cũng chỉ ra: nó chỉ thay được **giá trị**, không thay được tên bảng, tên cột, từ khóa `ASC`/`DESC`. `SELECT * FROM ?` là lỗi cú pháp. Khi thật sự cần một phần cấu trúc động, chẳng hạn cột sắp xếp do người dùng chọn, hãy so với một **danh sách trắng** (allowlist) các giá trị hợp lệ rồi mới ghép, như đoạn cuối ví dụ. Không bao giờ ghép thẳng thứ người dùng gửi lên.

> **Lưu ý:** Quy tắc này không riêng gì SQLite. Mọi driver cơ sở dữ liệu Python theo chuẩn DB-API 2.0 (PEP 249) đều có tham số hóa; chỉ ký hiệu khác nhau (`?`, `%s`, `:name`). `%s` của psycopg trông giống định dạng chuỗi kiểu C nhưng *không phải*: driver vẫn gắn giá trị riêng. Nếu thấy ai viết `"... %s" % value` trước khi gọi `execute`, đó là lỗi bảo mật.

### 3. Transaction: hoặc tất cả, hoặc không gì cả

Câu hỏi thứ hai của anh Quân, "mất điện ở dòng 4.000 thì sao?", có câu trả lời là **transaction**. Mọi thay đổi giữa `BEGIN` và `COMMIT` được SQLite ghi vào nhật ký trước; chỉ khi `COMMIT` thành công, chúng mới trở thành dữ liệu thật. Nếu chương trình chết, ngoại lệ bay ra, hoặc ta chủ động `ROLLBACK`, mọi thay đổi trong transaction biến mất như chưa từng có.

Module `sqlite3` có một lịch sử hơi rối quanh chuyện này. Từ trước tới Python 3.11, nó tự chèn `BEGIN` ngầm trước các câu `INSERT`/`UPDATE`/`DELETE` theo một quy tắc riêng, điều khiển bằng thuộc tính `isolation_level`. Hành vi ấy không khớp với chuẩn PEP 249 và gây không ít bất ngờ. Python 3.12 thêm tham số và thuộc tính **`autocommit`** để làm rõ chuyện này. Giá trị mặc định là `sqlite3.LEGACY_TRANSACTION_CONTROL` (bằng `-1`), tức là giữ hành vi cũ để không làm hỏng code hiện có. Code mới nên chọn tường minh:

- `autocommit=False`: luôn có một transaction đang mở. `conn.commit()` kết thúc nó *và mở ngay transaction mới*; `conn.rollback()` cũng vậy. Đây là cách hành xử chuẩn PEP 249.
- `autocommit=True`: SQLite tự commit sau mỗi câu lệnh, trừ khi chính ta viết `BEGIN` ... `COMMIT`. Đây là chế độ "tôi tự quản lý transaction bằng SQL", và là chế độ gói `so_nho` dùng ở Chương 26.

Ví dụ sau dùng `autocommit=False` cùng câu lệnh `with conn:`:

{{py:chapter-22/sqlite_giao_dich_rollback}}

{{out:chapter-22/sqlite_giao_dich_rollback}}

Dòng đầu output cho thấy một chi tiết dễ gây ngạc nhiên: ngay sau khi khối `with` của lượt 1 commit, `in_transaction` vẫn là `True`. Đó chính là hành vi của `autocommit=False` vừa nói: commit xong là một transaction mới mở luôn.

Lượt 2 là trọng tâm. Dòng `A003` hợp lệ được ghi trước; output "Giữa lượt 2, kết nối này thấy: 3 dòng" chứng minh nó đã nằm trong cơ sở dữ liệu, *từ góc nhìn của chính kết nối đang ghi*. Rồi dòng `A004` có số tiền âm vi phạm ràng buộc `CHECK (amount_vnd > 0)`, SQLite ném `IntegrityError`, khối `with conn:` bắt được ngoại lệ, gọi `rollback()` rồi ném tiếp. Kết quả: còn đúng 2 dòng. `A003` biến mất cùng `A004`. Đây chính là tính nguyên tử: một lượt nhập file là một đơn vị, không có "nhập được nửa file".

Cần nhớ rõ: `with conn:` **không đóng kết nối**. Nó chỉ commit khi khối kết thúc êm và rollback khi có ngoại lệ. Muốn đóng, gọi `conn.close()` hoặc bọc bằng `contextlib.closing(conn)`. Đây là một trong những hiểu lầm phổ biến nhất về module `sqlite3`.

Phần cuối ví dụ giới thiệu **savepoint**: một điểm đánh dấu bên trong transaction mà ta có thể quay lui về (`ROLLBACK TO`) mà không hủy cả transaction. Ở đây dòng trùng khóa `A001` bị hủy riêng, còn `A005` được giữ. Nhưng với dữ liệu tiền, bỏ qua dòng lỗi một cách lặng lẽ thường tệ hơn hủy cả file và báo cho người gửi sửa.

### 4. Khóa duy nhất và nhập idempotent

Giờ tới câu hỏi chính của buổi sáng. Một thao tác là **idempotent** nếu làm nó một lần hay nhiều lần cho cùng kết quả. Nhấn nút thang máy là idempotent; rút tiền ATM thì không. Ta muốn việc nhập một file bán hàng là idempotent: cửa hàng gửi lại file, cron chạy lại sau sự cố, Minh lỡ tay chạy hai lần, doanh thu vẫn không đổi.

Câu trả lời của Minh, "so mã giao dịch", là nửa đầu. Nửa sau là để **cơ sở dữ liệu** làm việc so đó, không phải Python. Lý do: nếu Python tự `SELECT` để kiểm tra rồi mới `INSERT`, giữa hai câu lệnh đó một tiến trình khác có thể chen vào ghi cùng mã. Ràng buộc `UNIQUE` trong schema thì không bao giờ có khe hở như vậy: SQLite kiểm tra nó bên trong cùng thao tác ghi.

Khóa phải chọn đúng. Mã giao dịch `A001` do máy bán hàng của từng cửa hàng sinh ra; cửa hàng 1 và cửa hàng 17 hoàn toàn có thể cùng có `A001`. Vậy khóa duy nhất là cặp **`(store_id, txn_id)`**, không phải `txn_id` một mình. Chọn sai khóa ở đây là một loại lỗi rất khó phát hiện: test với dữ liệu một cửa hàng luôn xanh, và lỗi chỉ lộ ra khi có cửa hàng thứ hai.

SQLite từ bản 3.24 hỗ trợ cú pháp UPSERT `INSERT ... ON CONFLICT (cột) DO NOTHING` hoặc `DO UPDATE SET ...`, và từ bản 3.35 hỗ trợ `RETURNING`. Ghép hai thứ lại, một câu lệnh vừa thử chèn, vừa cho biết *có chèn hay không*:

{{py:chapter-22/sqlite_nhap_idempotent}}

{{out:chapter-22/sqlite_nhap_idempotent}}

Đọc output theo thứ tự. Lần 1, ba dòng của HM01 được chèn. Lần 2, cùng file đó cho `inserted: 0, duplicates: 3`: không có gì thay đổi, đúng định nghĩa idempotent. File của HM17 có mã `A001` trùng với HM01 nhưng vẫn được chèn, vì khóa gồm cả mã cửa hàng.

Rồi tới tình huống thứ ba mà Lan hỏi Minh: file "sửa tay" có một dòng mới `A004` và một dòng `A002` cùng khóa nhưng số tiền 52.000 thay vì 25.000. Hàm `import_rows` phân biệt ba trường hợp. `RETURNING` trả về một dòng nghĩa là chèn mới. Không trả về gì nghĩa là đã có bản cùng khóa; lúc đó ta đọc bản cũ và so *toàn bộ nội dung*. Giống hệt thì là bản trùng vô hại. Khác thì là **xung đột**: ai đó đang nói hai điều khác nhau về cùng một giao dịch, và máy không có quyền đoán ai đúng. Hàm ném `ConflictError`, khối `with conn:` rollback, và dòng cuối output xác nhận `A004` không hề được ghi dở. Tổng tháng 12 là 190.000 VND: 70.000 của HM01 (đúng con số mẫu của sách) cộng 120.000 của HM17.

Có ba cách "chống trùng" ngắn hơn mà bạn sẽ gặp trên mạng, và cả ba đều sai với dữ liệu tiền:

- `INSERT OR IGNORE`: bỏ qua mọi vi phạm ràng buộc, kể cả xung đột nội dung. File sửa số tiền sẽ bị lờ đi trong im lặng.
- `INSERT OR REPLACE`: khi trùng khóa, SQLite **xóa** dòng cũ rồi chèn dòng mới. Bản ghi cũ biến mất không dấu vết, kèm theo mọi thứ tham chiếu tới nó.
- `ON CONFLICT DO UPDATE` vô điều kiện: "bản sau thắng". Hợp lý cho dữ liệu cấu hình, nguy hiểm cho sổ sách, vì lịch sử bị ghi đè mà không ai được hỏi.

Ở Sổ nhỏ, chính sách là: trùng y hệt thì đếm, khác nội dung thì dừng cả lượt và báo lỗi kèm khóa cụ thể. Sửa dữ liệu đã nhập là một thao tác riêng, có chủ đích, có người chịu trách nhiệm.

Chương 9 dùng dataclass `frozen=True` làm phần tử `set` để chống trùng. Cách đó vẫn hữu ích *bên trong một file*; còn chống trùng *giữa các lần chạy* phải nằm trong schema.

### 5. Chỉ mục và EXPLAIN QUERY PLAN

Báo cáo của chị Hà hầu như luôn có dạng "doanh thu của cửa hàng X trong tháng Y". Không có chỉ mục, SQLite phải đọc **mọi dòng** của bảng để trả lời. Với vài nghìn dòng thì không ai để ý; với vài triệu dòng của một năm thì có.

Trước khi đo nhanh chậm, hãy hỏi SQLite *định làm gì*. `EXPLAIN QUERY PLAN` đặt trước một câu `SELECT` trả về kế hoạch truy vấn mà không chạy nó:

{{py:chapter-22/sqlite_chi_muc_query_plan}}

{{out:chapter-22/sqlite_chi_muc_query_plan}}

Không có chỉ mục, kế hoạch là `SCAN sales`: duyệt toàn bảng 200.000 dòng. Sau khi tạo chỉ mục `(store_id, sold_on)`, kế hoạch thành `SEARCH sales USING INDEX ...`: SQLite nhảy thẳng tới vùng của HM17 trong chỉ mục (một cây B-tree được sắp theo `store_id` rồi `sold_on`), đi dọc theo khoảng ngày, và với mỗi mục tìm được thì quay lại bảng để lấy `amount_vnd`.

Thứ tự cột trong chỉ mục quan trọng. Chỉ mục `(store_id, sold_on)` phục vụ được điều kiện "bằng trên `store_id`, khoảng trên `sold_on`". Đảo thành `(sold_on, store_id)` thì SQLite chỉ dùng được phần khoảng ngày rồi lọc cửa hàng sau. Quy tắc thực hành: cột so sánh bằng đứng trước, cột so sánh khoảng đứng sau.

Bước thứ ba là **chỉ mục phủ** (covering index): thêm luôn `amount_vnd` vào chỉ mục. Kế hoạch đổi thành `USING COVERING INDEX`: mọi cột câu truy vấn cần đều có sẵn trong chỉ mục, không phải quay lại bảng nữa. Đổi lại, chỉ mục to hơn và mỗi lần ghi phải cập nhật thêm dữ liệu.

Dòng "Bọc cột bằng substr" là bài học quan trọng nhất của mục này. Điều kiện `substr(sold_on, 1, 7) = '2026-12'` cho cùng kết quả logic với khoảng `sold_on >= '2026-12-01' AND sold_on < '2027-01-01'`, nhưng kế hoạch cho thấy SQLite chỉ dùng được phần `store_id=?` của chỉ mục: nó không thể tra B-tree theo *kết quả của một hàm* áp lên cột. Mọi cơ sở dữ liệu đều vậy. Viết điều kiện trên chính giá trị cột, dưới dạng khoảng nửa mở `[đầu tháng, đầu tháng sau)`. Ngày được lưu dạng ISO `YYYY-MM-DD` nên thứ tự chuỗi trùng thứ tự thời gian, và so sánh chuỗi là đủ.

Hai dòng cuối là thời gian, in dưới dạng ngưỡng vì con số tuyệt đối phụ thuộc máy. Trên máy tác giả, có chỉ mục nhanh hơn quét toàn bảng ít nhất 10 lần. Chỉ mục phủ thường nhanh hơn chỉ mục thường thêm một chút, nhưng với truy vấn trả về ít dòng như thế này, chênh lệch nhỏ tới mức bị nhiễu đo che mất, nên ví dụ chỉ khẳng định nó không chậm hơn đáng kể.

 Chỉ mục không miễn phí: mỗi chỉ mục là một B-tree nữa phải cập nhật ở mỗi lần `INSERT`. Tạo nó cho một truy vấn cụ thể, xác nhận bằng `EXPLAIN QUERY PLAN`, đo lại.

### 6. WAL: người đọc không chặn người ghi

Chế độ nhật ký mặc định của SQLite là `DELETE` (rollback journal): trước khi sửa một trang dữ liệu, SQLite chép bản gốc của trang ra file `-journal`, rồi sửa trực tiếp file chính. Trong lúc ghi, người đọc phải đợi. Với Sổ nhỏ, điều đó có nghĩa là trong lúc lượt nhập buổi tối chạy, trang báo cáo của ban giám đốc đứng hình.

Chế độ **WAL** (write-ahead log, có từ SQLite 3.7.0) làm ngược lại: thay đổi được *ghi nối* vào file `-wal`, file chính giữ nguyên. Người đọc đọc file chính cộng với phần WAL đã commit tính tới thời điểm họ bắt đầu, nên họ thấy một **bản chụp nhất quán** và không bao giờ phải đợi người ghi. Định kỳ, SQLite chép các trang từ WAL về file chính (checkpoint).

{{py:chapter-22/sqlite_wal_hai_ket_noi}}

{{out:chapter-22/sqlite_wal_hai_ket_noi}}

Kết nối "báo cáo" mở một transaction đọc và thấy tổng 70.000. Trong lúc nó chưa kết thúc, kết nối "nhập" ghi thêm `A003` và commit ngay, không phải đợi. Người ghi thấy tổng mới 100.000, nhưng báo cáo *vẫn* thấy 70.000: nó đang đọc trên bản chụp của mình. Chỉ khi báo cáo kết thúc transaction và đọc lại, nó mới thấy 100.000. Đây là mức cô lập **snapshot isolation**, và là lý do một báo cáo dài không bao giờ trộn nửa dữ liệu cũ với nửa dữ liệu mới.

Dòng "File cạnh database" cho thấy hai file phụ `-wal` và `-shm` (bộ nhớ chia sẻ dùng làm chỉ mục cho WAL). Khi kết nối cuối cùng đóng, SQLite checkpoint và dọn chúng đi. Chế độ WAL được lưu vĩnh viễn trong file cơ sở dữ liệu, nên chỉ cần bật một lần.

Ví dụ cũng đặt `PRAGMA synchronous=NORMAL`. Trong chế độ WAL, mức này không thể làm hỏng cơ sở dữ liệu khi mất điện; điều có thể xảy ra là vài transaction vừa commit ngay trước lúc mất điện bị mất. Mức mặc định `FULL` gọi fsync ở mỗi commit để tránh cả điều đó, với giá là chậm hơn. Với Sổ nhỏ, nơi lượt nhập có thể chạy lại một cách idempotent, `NORMAL` là đánh đổi hợp lý. Với hệ thống thanh toán, có lẽ không.

WAL có giới hạn: mọi tiến trình phải ở trên cùng một máy (vì `-shm` là bộ nhớ chia sẻ), nên đừng đặt file SQLite chế độ WAL trên ổ mạng. Và vẫn chỉ có *một* người ghi tại một thời điểm. Hai tiến trình cùng muốn ghi thì một bên phải đợi; tham số `timeout` của `connect` (mặc định 5 giây) quy định đợi bao lâu trước khi ném `OperationalError: database is locked`. Gói `so_nho` ở Chương 26 mở transaction ghi bằng `BEGIN IMMEDIATE` để giành khóa ghi ngay từ đầu, thay vì phát hiện ra xung đột khóa ở giữa transaction.

## Góc chuyên sâu: tiền ở đâu khi Python ghi vào SQLite?

Khi Minh viết vòng lặp nhập đầu tiên, anh dùng chế độ mặc định, gọi `execute` cho từng dòng, và mỗi dòng tự commit. File 9.000 dòng của cửa hàng 17 mất gần một phút. Minh đoán thủ phạm là "Python chậm". Lan đưa cậu đo, đúng như anh Quân dạy cô ở Chương 21.

Một lời gọi `conn.execute(sql, params)` đi qua các tầng sau. Đầu tiên, module `_sqlite3` (viết bằng C) tra **bộ đệm câu lệnh** của kết nối: một bộ đệm LRU, mặc định giữ 128 câu lệnh đã biên dịch (tham số `cached_statements` của `connect`). Gặp lại đúng chuỗi SQL cũ thì dùng lại prepared statement, bỏ qua bước phân tích cú pháp. Đây là thêm một lý do để tham số hóa: `f"... VALUES ({x})"` sinh ra một chuỗi SQL mới ở mỗi dòng, nên bộ đệm vô dụng và SQLite phải biên dịch lại từ đầu mỗi lần. Tiếp theo, mỗi tham số Python được chuyển sang kiểu SQLite (`int` thành `INTEGER` 64 bit, `str` thành `TEXT` UTF-8...) và gắn vào statement bằng các hàm `sqlite3_bind_*`. Rồi `sqlite3_step` chạy chương trình bytecode của SQLite (đúng vậy, SQLite cũng có một máy ảo bytecode riêng, gọi là VDBE). Nếu không có transaction nào đang mở, SQLite tự mở rồi tự commit quanh câu lệnh đó, và commit trong chế độ `synchronous=FULL` có nghĩa là gọi **fsync**: bắt hệ điều hành đẩy dữ liệu xuống đĩa vật lý và đợi đĩa xác nhận.

Ví dụ sau tách các chi phí đó ra:

{{py:chapter-22/sqlite_do_chi_phi_commit}}

{{out:chapter-22/sqlite_do_chi_phi_commit}}

Thí nghiệm 1 so 1.000 lần commit riêng lẻ với một transaction duy nhất dùng `executemany`, trên file thật. Output chỉ khẳng định ngưỡng "ít nhất 20 lần" vì con số thay đổi rất mạnh theo ổ đĩa. Trên máy tác giả (Windows, SSD), chênh lệch đo được là vài trăm lần. Gần như toàn bộ thời gian của cách commit từng dòng nằm ở fsync, không phải ở Python hay SQLite. Bài học: **đơn vị commit phải là một lượt nghiệp vụ** (một file, một lô), không phải một dòng. Đó vừa là lựa chọn đúng về tính nguyên tử ở Mục 3, vừa là lựa chọn đúng về hiệu năng. Hai mục tiêu hiếm khi trùng nhau đẹp như vậy. Nếu một file quá lớn để giữ trong một transaction, `itertools.batched` (Chương 11) cắt nó thành lô, mỗi lô một transaction; nhưng khi đó bạn phải tự trả lời câu hỏi "lô 3 lỗi thì lô 1 và 2 tính sao?".

Thí nghiệm 2 làm trong bộ nhớ để loại fsync ra khỏi phép đo, và so vòng lặp `for row in rows: conn.execute(...)` với `conn.executemany(sql, rows)`. Cả hai đều dùng lại prepared statement nhờ bộ đệm; khác biệt là `executemany` chạy vòng lặp bên trong C: không phải tạo đối tượng `Cursor` mới, không phải tra bộ đệm câu lệnh, không phải thực thi bytecode Python của thân vòng lặp ở mỗi dòng. Trên máy tác giả, `executemany` nhanh hơn khoảng 1,3 tới 1,5 lần. Đó là khoản tiết kiệm thật nhưng nhỏ, so với vài trăm lần của fsync. Minh đã đoán sai thủ phạm theo đúng tỉ lệ đó.

Phần cuối soi bộ nhớ. Mặc định mỗi dòng kết quả là một `tuple`; đặt `conn.row_factory = sqlite3.Row` thì mỗi dòng là một đối tượng `Row`, truy cập được bằng tên cột (`row["amount_vnd"]`) lẫn chỉ số. `sys.getsizeof` cho thấy `Row` *nhỏ hơn* tuple (48 so với 64 byte trên máy 64 bit). Đừng vội kết luận. `sys.getsizeof` chỉ đo lớp vỏ của đối tượng, không đo những gì nó tham chiếu tới. Một `Row` trong CPython là một struct C chứa hai con trỏ: một tới tuple dữ liệu, một tới mô tả cột của cursor. Tức là mỗi `Row` *giữ thêm* một tuple bên trong; tổng chi phí thật lớn hơn tuple thuần. Dòng cuối output kiểm tra điều đó. Với hàng triệu dòng, hãy để SQLite tổng hợp bằng `SUM`/`GROUP BY` và chỉ trả về vài dòng.

## Lỗi thường gặp

**Ghép chuỗi vào SQL.** f-string, `%`, `.format()`, `+` đều sai như nhau khi phần ghép vào đến từ bên ngoài chương trình. Dùng `?` hoặc `:ten`. Khi cần tên cột động, dùng danh sách trắng.

**Nghĩ rằng `with conn:` đóng kết nối.** Nó chỉ commit/rollback. Kết nối vẫn mở; trên Windows, file cơ sở dữ liệu còn bị khóa và thư mục tạm không xóa được. Đóng bằng `conn.close()` hoặc `contextlib.closing`.

**Quên commit.** Ở chế độ mặc định cũ và ở `autocommit=False`, thoát chương trình mà không `commit()` thì mọi thay đổi bị rollback. Test chạy trên cùng một kết nối vẫn thấy dữ liệu (như ví dụ ở Mục 3), nên lỗi chỉ lộ ra khi một tiến trình khác đọc. Test nên mở *kết nối mới* để kiểm dữ liệu đã thật sự được lưu.

**Chọn khóa duy nhất quá hẹp hoặc quá rộng.** `txn_id` một mình là quá hẹp khi mã chỉ duy nhất trong một cửa hàng. Ngược lại, đưa cả `amount_vnd` vào khóa thì một bản sửa số tiền trở thành "giao dịch mới", và doanh thu lại tăng gấp đôi.

**Dùng `INSERT OR REPLACE` cho dữ liệu tiền.** Nó xóa rồi chèn, nuốt mất xung đột. Dùng `ON CONFLICT DO NOTHING` và tự xử lý trường hợp khác nội dung.

**Bọc cột trong hàm ở mệnh đề `WHERE`.** `substr(sold_on, ...)`, `date(sold_on)`, `lower(name)` làm chỉ mục trên cột đó vô dụng. Viết điều kiện dạng khoảng trên chính cột, hoặc tạo chỉ mục trên biểu thức nếu thật cần.

**Lưu tiền bằng `REAL`.** Lưu số nguyên đồng trong cột `INTEGER` (Chương 3 đã nói vì sao `float` không dành cho tiền).

## Bài tập

1. **(Dễ)** Viết hàm `find_store(conn, name_prefix)` trả về các cửa hàng có tên bắt đầu bằng `name_prefix`, dùng `LIKE ?` với tham số `name_prefix + "%"`. Thử với chuỗi chứa `%` và `_`. Chúng có ý nghĩa đặc biệt trong `LIKE`; dùng `ESCAPE` để xử lý.
2. **(Dễ)** Sửa `sqlite_giao_dich_rollback.py` để dùng `autocommit=True` và tự viết `BEGIN`/`COMMIT`/`ROLLBACK`. So sánh độ dài và độ rõ ràng của hai phiên bản.
3. **(Trung bình)** Thêm cột `category` vào ví dụ nhập idempotent. Viết test cho trường hợp hai cửa hàng gửi cùng `txn_id`, và trường hợp cùng cửa hàng gửi cùng `txn_id` nhưng khác hạng mục. Trường hợp nào là xung đột?
4. **(Trung bình)** Trong `sqlite_chi_muc_query_plan.py`, viết truy vấn "tổng doanh thu theo cửa hàng của tháng 12" có `GROUP BY store_id`. Đọc `EXPLAIN QUERY PLAN` với chỉ mục `(store_id, sold_on)` và với `(sold_on, store_id)`. Chỉ mục nào giúp, và vì sao có dòng `USE TEMP B-TREE`?
5. **(Khó)** Mở hai *tiến trình* (dùng `multiprocessing`) cùng nhập vào một file SQLite. Một bên dùng `BEGIN` thường, một bên dùng `BEGIN IMMEDIATE`. Tìm cách tái hiện lỗi `database is locked` và giải thích vì sao `BEGIN IMMEDIATE` tránh được loại deadlock "cả hai cùng đọc, rồi cùng muốn nâng lên ghi".
6. **(Thử thách)** Thiết kế cơ chế "sửa giao dịch có kiểm soát": thay vì báo xung đột, cho phép một lệnh nhập đặc biệt ghi đè, nhưng lưu bản cũ vào bảng `sales_history` cùng lý do và người sửa, tất cả trong *một* transaction. Viết test chứng minh rằng nếu ghi lịch sử thất bại thì bản ghi chính cũng không bị đổi.

Gợi ý: bài 4, với `GROUP BY store_id`, chỉ mục bắt đầu bằng `store_id` cho phép duyệt theo thứ tự nhóm sẵn có; chỉ mục bắt đầu bằng `sold_on` lọc nhanh tháng nhưng phải sắp lại theo cửa hàng. Bài 6, dùng `INSERT INTO sales_history SELECT ... FROM sales WHERE ...` rồi `UPDATE`, cả hai trong cùng một `with conn:`.

## Tóm tắt

- SQLite là cơ sở dữ liệu ACID trong một file, có sẵn qua module `sqlite3`. Một người ghi tại một thời điểm; đủ cho rất nhiều ứng dụng.
- Không bao giờ ghép dữ liệu vào chuỗi SQL. Tham số hóa (`?`, `:ten`) gửi câu lệnh và giá trị theo hai đường riêng; phần cấu trúc động thì đi qua danh sách trắng.
- Transaction biến một lượt nhập thành một đơn vị nguyên tử. Dùng `autocommit` (từ Python 3.12) để chọn tường minh; `with conn:` commit hoặc rollback nhưng không đóng kết nối.
- Nhập idempotent = khóa duy nhất đúng phạm vi + `INSERT ... ON CONFLICT DO NOTHING RETURNING` + so nội dung khi trùng. Trùng y hệt thì đếm; khác nội dung thì hủy cả lượt và báo lỗi.
- `EXPLAIN QUERY PLAN` cho biết SQLite định quét hay tra chỉ mục. Đặt cột so sánh bằng trước cột khoảng; đừng bọc cột trong hàm.
- WAL cho người đọc một bản chụp nhất quán và không chặn người ghi.
- Chi phí lớn nhất khi ghi là commit (fsync), không phải Python. Commit theo lượt nghiệp vụ; `executemany` tiết kiệm thêm phần vòng lặp.

Ở Chương 23, Lan và Minh sẽ đặt bộ nhập này sau một câu lệnh `so-nho nhap` mà kế toán Hoa Mai tự chạy được, và đóng gói nó thành thứ cài được bằng một file.
