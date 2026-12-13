---
title: "Phần 4 — Thực chiến: đưa Sổ nhỏ ra dùng thật"
intro: true
---

# Phần 4 — Thực chiến: đưa Sổ nhỏ ra dùng thật

Sáng thứ Hai đầu tháng 1/2027, văn phòng Sổ nhỏ có thêm một cái bàn. Trên bàn là một chiếc laptop mới tinh còn dán nhãn kiểm kê, và cạnh đó là Minh, 22 tuổi, sinh viên năm cuối, thực tập sinh đầu tiên của công ty.

Anh Quân dẫn Minh đi một vòng giới thiệu, rồi dừng lại ở bàn Lan.

— Từ hôm nay Minh ngồi cạnh em. Em hướng dẫn Minh nhé.

Lan hơi khựng lại. Mười tháng trước, chính cô là người ngồi cộng doanh thu bằng Excel tới nửa đêm, cộng sai vì một file bị nhập hai lần, và anh Quân là người kéo ghế ngồi cạnh cô. Giờ đến lượt cô kéo ghế.

Chương trình của Lan đã đi một quãng dài: từ script `tong_doanh_thu.py` ở Phần 1, thành công cụ có module, class, test ở Phần 2, rồi ở Phần 3 được mổ xẻ tới bytecode để báo cáo từ 40 phút còn vài giây. Nhưng nó vẫn là *công cụ của Lan*. Chạy được trên máy Lan, bằng một câu lệnh Lan nhớ thuộc lòng, đọc dữ liệu từ một thư mục mà chỉ Lan biết quy ước đặt tên.

Cuộc họp đầu năm của chị Hà kết thúc bằng bốn yêu cầu, ghi lên bảng trắng:

1. Mỗi tối, 38 cửa hàng Hoa Mai gửi file bán hàng trong ngày. Gửi lại một file **không được** làm doanh thu tăng gấp đôi.
2. Kế toán Hoa Mai phải tự chạy được báo cáo trên máy của họ, không cần gọi Lan.
3. Ban giám đốc Hoa Mai muốn xem số liệu trên một trang web nội bộ.
4. Cuối mỗi tháng, chỉ ra cửa hàng nào, ngày nào có số liệu "lạ".

Anh Bảo đọc xong, thêm một dòng bằng bút đỏ: *"Và không ai được đọc dữ liệu của cửa hàng khác qua một ô tìm kiếm."*

Phần 4 là con đường từ "script chạy được trên máy tôi" tới "phần mềm người khác cài và dùng được". Không có cú pháp mới nào lớn. Thứ mới là kỷ luật: dữ liệu phải sống sót qua lỗi giữa chừng, câu lệnh phải có hợp đồng rõ ràng, phiên bản phải có ý nghĩa, và mọi cửa mở ra bên ngoài đều phải có khóa.

- **Chương 22, SQLite và giao dịch.** Rời file CSV, chuyển sang cơ sở dữ liệu có sẵn trong thư viện chuẩn. Tham số hóa để chặn SQL injection, transaction để không bao giờ ghi nửa chừng, khóa duy nhất và `INSERT ... ON CONFLICT` để nhập lại bao nhiêu lần cũng như một lần. Chỉ mục, `EXPLAIN QUERY PLAN` và chế độ WAL.
- **Chương 23, CLI và đóng gói.** `argparse` với lệnh con, `pyproject.toml`, src layout, entry point, `uv build` ra wheel, và vì sao `0.10.0` lớn hơn `0.9.0` dù chuỗi nói ngược lại.
- **Chương 24, Dịch vụ web.** HTTP là văn bản đi trên TCP; WSGI là một lời gọi hàm; JSON API nhỏ viết bằng thư viện chuẩn, test không cần mạng; rồi ASGI, FastAPI và Django ở dạng bối cảnh, kèm những điều tối thiểu về bảo mật.
- **Chương 25, Phân tích dữ liệu.** `statistics`, numpy, nhóm theo cửa hàng và tháng, phát hiện ngày bất thường bằng thống kê bền vững; pandas và polars ở dạng bối cảnh.
- **Chương 26, Dự án Sổ nhỏ.** Ghép tất cả thành gói `so_nho` 1.0: có test, có CLI, có API, cài được bằng một file wheel.

Phần này cũng là nơi Lan học giải thích cho người khác. Minh sẽ hỏi những câu Lan từng hỏi, và cô trả lời theo cách anh Quân từng trả lời cô: hỏi ngược lại "bên dưới nó làm gì?".

Phần 4 giả định bạn đã quen với module và package (Chương 8), ngoại lệ (Chương 10), file và CSV (Chương 12), pytest (Chương 13) và numpy ở mức Chương 21. Mọi ví dụ chỉ dùng thư viện chuẩn, numpy và pytest; các framework web và thư viện bảng dữ liệu được nhắc tới để bạn biết đường đi tiếp, không phải để cài đặt.
