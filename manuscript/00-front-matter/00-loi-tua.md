---
title: "Lời tựa"
---

# Lời tựa

Có một kiểu lập trình viên Python mà ai làm nghề lâu cũng từng gặp. Họ viết được script trong mười phút, dùng thành thạo vài thư viện, và gần như chưa bao giờ phải hỏi "bên dưới nó làm gì". Rồi một ngày báo cáo chạy bốn mươi phút thay vì bốn giây. Tiền lệch một đồng sau khi cộng một triệu dòng. Hai mặt hàng "Sách" và "Sách" không chịu gộp làm một. Dịch vụ chậm dần mỗi khi có thêm người dùng. Lúc đó, kiến thức "dùng được" không còn đủ, và người ta bắt đầu đọc mã nguồn CPython, đọc PEP, đo đạc, thử từng giả thuyết.

Cuốn sách này muốn đưa bạn tới điểm đó sớm hơn, và có người đi cùng.

Python năm 2026 không còn là "ngôn ngữ script dễ học" như nhiều người vẫn nghĩ. Nó là ngôn ngữ mà các nhà nghiên cứu AI dùng để huấn luyện mô hình, các đội dữ liệu dùng để xử lý hàng tỉ dòng, các công ty dùng để vận hành dịch vụ web. Riêng trong ba năm qua, CPython có REPL mới, bản build không có GIL được hỗ trợ chính thức, trình biên dịch JIT thử nghiệm, nhiều interpreter trong một tiến trình, t-string, `lazy import`, `frozendict`. Học Python bây giờ là học một ngôn ngữ đang thay đổi nhanh. Vì vậy sách cần nói rõ cái gì mới, mới từ phiên bản nào, và vì sao nó xuất hiện.

## Sách dành cho ai

Sách viết cho hai nhóm người đọc, và tôi cố để mỗi chương có giá trị với cả hai.

**Nhóm thứ nhất là người mới.** Bạn chưa từng lập trình, hoặc mới viết vài dòng theo hướng dẫn trên mạng. Phần 1 không giả định bạn biết gì về lập trình: chúng ta bắt đầu từ việc cài Python, gõ lệnh đầu tiên, hiểu một cái tên gắn vào một giá trị nghĩa là gì. Nhưng tôi sẽ không dừng ở mức "làm theo là chạy". Ngay từ chương 3, bạn sẽ thấy vì sao `0.1 + 0.2` không bằng `0.3`, và vì sao điều đó quan trọng khi tiền của người khác nằm trong chương trình của bạn.

**Nhóm thứ hai là lập trình viên đã biết một ngôn ngữ khác**, Java, JavaScript, C#, Go hay Rust, và muốn lên mức chuyên gia Python. Bạn không cần ai giải thích vòng lặp `for` là gì. Bạn cần biết Python khác ở đâu: mô hình "tên và đối tượng" thay cho "biến và ô nhớ", cách CPython đếm tham chiếu, GIL thực sự khóa cái gì, vì sao `asyncio` không làm code CPU chạy nhanh hơn, khi nào nên viết phần nóng bằng Rust hay C. Những điều đó nằm ở các mục **Góc chuyên sâu** cuối mỗi chương và ở Phần 3 đến Phần 5.

## Cách đọc cuốn sách này

Sách có 30 chương chia thành sáu phần. Mỗi chương có cùng một khung: **Mục tiêu**, **Câu chuyện**, **Kiến thức** (các mục đánh số, xen ví dụ chạy được), **Góc chuyên sâu**, **Lỗi thường gặp**, **Bài tập**, **Tóm tắt**.

**Đường cho người mới.** Đọc tuần tự từ chương 1. Gõ lại từng ví dụ thay vì chỉ đọc, sửa một con số rồi đoán kết quả trước khi chạy. Lần đọc đầu, bạn có thể lướt qua Góc chuyên sâu nếu thấy quá tải. Hãy quay lại khi đã xong Phần 2: lúc đó những đoạn `dis` và `sys.getsizeof` sẽ trở nên dễ hiểu. Làm ít nhất ba bài tập đầu của mỗi chương. Bài "thử thách" có thể để dành.

**Đường cho người đã biết ngôn ngữ khác.** Đọc nhanh Phần 1, nhưng đừng bỏ qua chương 3 (tên và đối tượng) và chương 4 (Unicode, bytes): hai chương này chứa những khác biệt làm người từ Java hay JavaScript vấp nhiều nhất. Với các chương còn lại của Phần 1 và 2, hãy đọc thẳng Góc chuyên sâu và Lỗi thường gặp, rồi quay lên phần Kiến thức khi gặp điều lạ. Từ Phần 3 trở đi, đọc kỹ theo thứ tự. Đó là nơi cuốn sách khác tài liệu tra cứu trên mạng.

Dù đi đường nào, bạn nên đọc phần Câu chuyện. Nó không chỉ để giải trí: mỗi cảnh đặt ra một vấn đề thật mà phần Kiến thức sẽ giải quyết, và mạch truyện nối các chương thành một dự án liền mạch.

## Nhân vật và lời tuyên bố hư cấu

Chúng ta sẽ đi cùng nhóm kỹ sư của **Sổ nhỏ**, một startup 12 người ở Hà Nội làm phần mềm bán hàng và sổ sách cho chuỗi cửa hàng văn phòng phẩm và nhà sách nhỏ. Khách hàng lớn nhất của họ là chuỗi **Văn phòng phẩm Hoa Mai** với 38 cửa hàng.

- **Lan**, 24 tuổi, nhân vật chính. Cô chuyển từ kế toán sang lập trình sau một đêm cộng doanh thu bằng Excel tới gần sáng. Sách theo cô từ script đầu tiên tới lúc trở thành kỹ sư Python chính của sản phẩm.
- **Anh Quân**, 38 tuổi, kỹ sư trưởng, mười lăm năm viết Python. Câu cửa miệng của anh là "bên dưới nó làm gì?". Phần lớn Góc chuyên sâu bắt đầu từ câu hỏi đó.
- **Chị Hà**, 35 tuổi, giám đốc vận hành và sản phẩm. Chị hỏi những câu kinh doanh rất đơn giản, kiểu "tháng này bán được bao nhiêu?", mà trả lời đúng lại không đơn giản chút nào.
- **Tú**, 27 tuổi, kỹ sư dữ liệu và AI, mê numpy và các mô hình ngôn ngữ lớn.
- **Anh Bảo**, 42 tuổi, phụ trách hạ tầng. Anh hoài nghi mọi thứ, và luôn hỏi về bảo mật, triển khai, chi phí.
- **Minh**, 22 tuổi, thực tập sinh, xuất hiện từ Phần 4.

**Toàn bộ công ty, nhân vật, cửa hàng, dữ liệu bán hàng và đối thoại trong sách là hư cấu.** Mọi sự trùng hợp với người thật, doanh nghiệp thật đều là ngẫu nhiên. Ngược lại, những gì thuộc về thế giới thật, như lịch sử Python, các PEP, số liệu khảo sát, tên dự án mã nguồn mở, đều được dẫn nguồn để bạn tự kiểm tra. Không nhân vật hư cấu nào "phát biểu" thay cho người thật.

## Phiên bản và công cụ

Sách viết cho **Python 3.15.2**. Python 3.15.0 ra mắt tháng 10/2026, theo [lịch phát hành trong PEP 790](https://peps.python.org/pep-0790/). Mọi ví dụ đã được chạy trên bản CPython 3.15.2 cho Windows 64 bit trên máy tác giả. Bản này bật GIL và không có JIT, giống bản cài mặc định mà phần lớn bạn đọc sẽ dùng.

Khi một tính năng mới xuất hiện, sách ghi rõ nó có từ phiên bản nào và PEP nào, ví dụ "`sentinel` (từ Python 3.15, PEP 661)". Nếu bạn buộc phải dùng bản cũ hơn, những ghi chú đó cho biết đoạn nào sẽ không chạy.

Chúng ta quản lý Python và thư viện bằng **uv** (bản 0.13), một công cụ viết bằng Rust do Astral phát triển. uv cài được chính Python, tạo môi trường ảo, khóa phiên bản thư viện và chạy chương trình chỉ với một lệnh. Chương 2 giải thích kỹ vì sao chọn uv, và cách làm tương đương với `venv` và `pip` truyền thống. Ngoài thư viện chuẩn, code mẫu chỉ dùng hai thư viện bên ngoài là **numpy** và **pytest**.

## Cách chạy code mẫu

Toàn bộ code mẫu nằm trong thư mục `code/` của kho mã nguồn sách, mỗi chương một thư mục `code/chapter-NN/`. Phiên bản Python và thư viện được khóa trong `code/.python-version` và `code/uv.lock`, nên máy bạn sẽ dùng đúng những gì máy tác giả đã dùng.

Sau khi cài uv (xem chương 2), đứng ở thư mục gốc của kho và chạy:

```bash
uv run --project code python code/chapter-01/tong_doanh_thu_dau_tien.py
```

Lần đầu, uv sẽ tự tải Python 3.15 nếu máy bạn chưa có, tạo môi trường ảo trong `code/.venv` và cài numpy, pytest. Những lần sau, lệnh chạy gần như tức thì. Để chạy kiểm thử của một chương:

```bash
uv run --project code pytest code/chapter-03
```

Trong sách, mỗi ví dụ được in kèm **kết quả chạy thật**. Kết quả đó không được gõ tay: công cụ `tools/verify.py` chạy lại mọi ví dụ và ghi output vào `code/chapter-NN/out/`, rồi bản HTML và PDF chèn chính file đó vào trang sách. Nếu bạn chạy và thấy kết quả khác, hoặc bạn dùng phiên bản khác, hoặc sách có lỗi. Cả hai trường hợp đều đáng để báo lại.

Riêng các ví dụ đo hiệu năng, con số phụ thuộc vào máy. Sách chỉ in tỉ lệ đã làm tròn, ví dụ "chậm hơn khoảng 9 lần", và đó là số đo trên máy tác giả. Máy bạn có thể cho tỉ lệ khác, nhưng thứ tự nhanh chậm thường giữ nguyên.

## Quy ước trình bày

Code trong khung có nhãn tên file là ví dụ chạy được, lấy nguyên từ thư mục `code/`. Đoạn code ngắn không có nhãn là minh họa cú pháp. Dòng bắt đầu bằng `>>>` là phiên làm việc trong REPL, trình thông dịch tương tác của Python:

```pycon
>>> 45_000 + 25_000
70000
```

Lệnh terminal được ghi trong khung `bash` (macOS, Linux, Git Bash) hoặc `powershell` (Windows). Khi hai hệ điều hành khác nhau, sách ghi cả hai.

Thuật ngữ tiếng Anh như *closure*, *decorator*, *GIL*, *event loop* được giữ nguyên và giải thích ở lần đầu xuất hiện, vì đó là từ bạn sẽ gặp trong tài liệu, mã nguồn và các cuộc phỏng vấn.

Các ô ghi chú được đánh dấu như sau:

> **Lưu ý:** cảnh báo về một cái bẫy hay gặp, hoặc một giới hạn cần biết trước khi dùng.

> **Mới trong Python 3.15:** tính năng mới có từ phiên bản này, kèm số PEP. Các ô tương tự dùng cho 3.14, 3.13.

> **Góc AI:** nơi chủ đề của chương gặp thế giới AI: thư viện học máy, mô hình ngôn ngữ, agent sinh code.

## Lời cảm ơn và lời mời

Cuốn sách này đứng trên vai của rất nhiều người: Guido van Rossum và những người đã xây dựng Python suốt hơn ba mươi lăm năm, tác giả của hàng trăm PEP, những người viết tài liệu chính thức mà tôi đã đọc đi đọc lại khi viết sách, và cộng đồng Python Việt Nam đã đặt cho tôi những câu hỏi hay nhất.

Sách là một dự án sống. Mỗi khi Python có phiên bản mới, code mẫu được chạy lại và nội dung được cập nhật. Nếu bạn thấy lỗi, một ví dụ không chạy, một giải thích khó hiểu, hay một con số đã lỗi thời, hãy mở issue trên kho mã nguồn của sách. Mỗi góp ý giúp người đọc sau đi nhanh hơn một chút.

Bây giờ, hãy gặp Lan. Đã gần nửa đêm, và cô vẫn đang cộng doanh thu bằng tay.

*Tommy Pham*
