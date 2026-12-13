---
title: "Phần 2 — Trung cấp: từ script thành công cụ"
intro: true
---

# Phần 2 — Trung cấp: từ script thành công cụ

Đầu tháng 4/2026, script `tong_doanh_thu.py` của Lan đã làm được những việc mà một tháng trước cô còn làm bằng Excel tới nửa đêm. Nó đọc hai tệp CSV, bỏ giao dịch trùng bằng một set, gộp đúng tên mặt hàng tiếng Việt dù tệp đến từ máy Mac hay Windows, cộng tiền bằng `Decimal` không lệch một đồng. Nó có năm hàm, mỗi hàm có test.

Rồi chị Hà mang tới tin vui, cũng là tin xấu.

— Hoa Mai đồng ý dùng thử công cụ của mình cho cả 38 cửa hàng. Từ tuần sau, mỗi cửa hàng gửi một tệp mỗi ngày. Và họ muốn báo cáo theo tuần, theo nhóm hàng, theo cửa hàng, có cả hàng trả lại.

Lan mở script ra và thấy vấn đề ngay. Một tệp dài gần ba trăm dòng, mọi thứ trộn vào nhau: đọc CSV, chuẩn hóa tên, tính tiền, in báo cáo. Muốn thêm báo cáo theo tuần, cô phải cuộn qua phần đọc tệp. Muốn Tú dùng lại hàm chuẩn hóa tên cho việc khác, Tú phải sao chép nó. Mỗi giao dịch là một `dict`, và không có gì ngăn ai đó gõ nhầm tên khóa.

Anh Quân đọc lướt rồi nói một câu Lan sẽ nhớ suốt quý hai:

— Script là thứ em chạy. Công cụ là thứ người khác dùng được, sửa được, và tin được. Khác nhau ở cấu trúc, không ở số dòng.

Phần 2 là ba tháng, từ tháng 4 đến tháng 6/2026, Lan biến script thành công cụ. Mỗi chương giải quyết một vấn đề thật mà công cụ gặp phải khi lớn lên:

- **Chương 8** chia script thành module và package. Lan học hệ thống import của Python hoạt động thế nào, vì sao một tệp đặt tên `csv.py` có thể làm hỏng cả chương trình, cách tránh import vòng tròn, và `lazy import` mới trong Python 3.15 giúp công cụ dòng lệnh khởi động nhanh hơn.
- **Chương 9** thay những `dict` giao dịch dễ gõ nhầm bằng class và dataclass, đi qua kế thừa, MRO, property, `__slots__` và enum.
- **Chương 10** xử lý sự cố đáng nhớ nhất của quý: một ngày 31/02 ở dòng 4.812 trong tệp của cửa hàng số 17 làm chương trình chết giữa chừng. Ngoại lệ, `ExceptionGroup`, `add_note` và logging biến một traceback khó hiểu thành báo cáo lỗi có tên tệp, số dòng và hướng xử lý.
- **Chương 11** dạy iterator và generator, để công cụ xử lý tệp lớn mà không nạp cả tệp vào bộ nhớ.
- **Chương 12** làm việc với tệp và định dạng dữ liệu: `pathlib`, CSV, JSON, TOML, và nén zstd mới có trong thư viện chuẩn.
- **Chương 13** xây bộ test với pytest: fixture, parametrize, mock, và "dữ liệu vàng" để mọi thay đổi đều được đối chiếu với kết quả đã biết đúng.
- **Chương 14** thêm type hint, để mypy và các công cụ tương tự bắt lỗi trước khi chương trình chạy, như lỗi gõ nhầm tên khóa đã lấy mất 45.000 đồng của cửa hàng số 3.

Với người mới, Phần 2 là lúc Python thôi là "ngôn ngữ viết script" và trở thành ngôn ngữ xây phần mềm. Với người đã biết Java, C# hay Go, đây là phần đáng đọc chậm: hệ thống import, mô hình đối tượng và cách Python xử lý ngoại lệ khác những ngôn ngữ đó ở nhiều chỗ tinh tế. Các Góc chuyên sâu sẽ đi qua `sys.meta_path`, chuyện gì thật sự xảy ra khi bạn viết `a.x`, vì sao `try` gần như miễn phí còn `raise` thì không, và một generator đang tạm dừng thật ra là một frame bị đông lạnh.

Cuối Phần 2, công cụ của Lan có package, có class, có test, có type hint, và chạy qua dữ liệu quý 1 của 38 cửa hàng mà không chết ở dòng nào. Nhưng nó vẫn chậm. Mùa tựu trường sẽ chứng minh điều đó.
