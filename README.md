# Lập trình Python: Từ cơ bản đến thực chiến

Giáo trình tiếng Việt cho người mới và lập trình viên chuyển ngôn ngữ. Bạn theo Lan xây **Sổ nhỏ**, chương trình nhập CSV, chống nhập trùng và lập báo cáo tháng bằng SQLite.

**[Đọc bản HTML](https://phamtuanchip.github.io/python_book/) · [Tải PDF](docs/lap-trinh-python.pdf) · [Xem Markdown](MANUSCRIPT.md)**

![Kiến trúc Sổ nhỏ](images/architecture.svg)

- **0.1:** 16 chương (00–15), bài tập có lời giải cho chương 01–15, tám sơ đồ SVG và một dự án từ đầu đến cuối.
- **Điểm bắt đầu:** chương 00 nếu chưa từng gõ lệnh terminal. Nếu đã biết Java/JavaScript, xem cùng một bài toán viết bằng cả ba ngôn ngữ ở chương 00.
- **Yêu cầu:** Python 3.11+; không cần pip, tài khoản, API key hay cơ sở dữ liệu từ xa. Dữ liệu trong repo là hư cấu.

## Chạy trong 5 phút

~~~bash
python --version
python code/ch01.py
python code/so_nho.py --db demo.sqlite3 import examples/sales.csv
python code/so_nho.py --db demo.sqlite3 report 2026-12
python tools/verify.py
~~~

Trên Windows nếu lệnh `python` không đúng, dùng `py -3`; trên macOS/Linux có thể dùng `python3`. Lần nhập file mẫu đầu tiên ghi 3 giao dịch; báo cáo tháng 12 ghi 2 giao dịch và tổng 70.000 VND; chạy lại lệnh nhập không tăng tổng. Hãy bắt đầu với một file SQLite mới cho bài học.

## Cấu trúc repo

| Đường dẫn | Nội dung |
|---|---|
| [MANUSCRIPT.md](MANUSCRIPT.md) | Sách, bài tập và lời giải |
| [code/](code/) | Mã của từng chương, ví dụ so sánh, dự án Sổ nhỏ |
| [examples/](examples/) | CSV hư cấu, có chữ tiếng Việt và dấu phẩy trong ngoặc |
| [tests/](tests/) | Test SQLite, CLI, Unicode, lỗi dữ liệu và tháng giao năm |
| [tools/verify.py](tools/verify.py) | Đối chiếu mã mẫu với sách, chạy ví dụ và test |
| [images/](images/) | Sơ đồ bằng SVG, có mô tả trong Markdown |

Khi sửa ví dụ, cập nhật đồng thời khối mã trong sách và file tương ứng; trình verify bắt lệch giữa bản in và mã Python. Ví dụ Java và JavaScript ở chương 00 có thể chạy riêng với JDK và Node.js, không phải phụ thuộc khi học Python. Dự án mẫu là CLI cục bộ, không phải hệ thống kế toán hoặc dịch vụ web.

## Dựng lại HTML và PDF

HTML/PDF lấy từ `MANUSCRIPT.md`. Hình và biểu đồ được nhúng vào HTML, không cần thư viện JavaScript từ xa. GitHub Pages phục vụ thư mục `docs` trên `main`.

~~~bash
python -m pip install Markdown==3.11
python tools/build_book.py --pdf
~~~

Tùy chọn `--pdf` dùng Edge hoặc Chromium/Chrome để in A4. Có thể chỉ định `--browser` nếu không tìm thấy. Không truyền `--pdf` nếu chỉ muốn dựng HTML. Sau khi sửa nội dung, sinh lại cả hai và kiểm tra trước khi commit thư mục `docs`.
