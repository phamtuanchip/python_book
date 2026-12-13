---
title: "Phần 1 — Nền tảng: đêm cộng sổ"
intro: true
---

# Phần 1 — Nền tảng: đêm cộng sổ

Mười một giờ bốn mươi tối thứ Năm, giữa tháng 3/2026. Văn phòng Sổ nhỏ trên tầng bốn một tòa nhà ở Cầu Giấy đã tắt gần hết đèn, chỉ còn bàn của Lan sáng màn hình. Trên đó là hai file CSV mà chuỗi Văn phòng phẩm Hoa Mai gửi sang chiều nay: một file từ máy bán hàng của các cửa hàng phía Hà Nội, một file từ chiếc MacBook của chị kế toán phụ trách các cửa hàng ngoại thành. Chị Hà cần con số tổng doanh thu tháng 2 trước cuộc họp chín giờ sáng mai.

Lan mở cả hai file bằng Excel, dán chồng lên nhau, kéo công thức `SUM` xuống cuối cột. Con số hiện ra lớn hơn tháng trước gần ba mươi phần trăm. Cô nhìn nó rất lâu. Hoa Mai không mở thêm cửa hàng nào, cũng không có đợt khuyến mãi lớn. Cô lọc theo mã giao dịch và phát hiện vài trăm dòng xuất hiện ở cả hai file: một cửa hàng đã gửi dữ liệu hai lần. Xóa trùng xong, cô lập bảng tổng theo mặt hàng, và Excel lại bày ra một chuyện kỳ quặc khác: "Sách" xuất hiện hai lần, ở hai dòng riêng, viết giống hệt nhau.

Lúc một giờ sáng, Lan gửi con số cho chị Hà kèm một dòng: "Em chưa chắc lắm ạ."

Sáng hôm sau, anh Quân đọc tin nhắn đó trước cả chị Hà. Anh kéo ghế sang bàn Lan, nhìn file Excel một lúc rồi hỏi: "Nếu tháng sau Hoa Mai gửi ba mươi tám file, mỗi cửa hàng một file, em định làm thế nào?"

Lan không trả lời được. Anh Quân mở terminal trên máy cô và gõ một lệnh cài Python.

Phần 1 bắt đầu từ buổi sáng đó. Trong bảy chương, chúng ta đi cùng Lan từ chỗ chưa từng viết một dòng code tới lúc cô có script `tong_doanh_thu.py` đầu tiên: đọc file, bỏ dòng trùng, gộp đúng tên mặt hàng tiếng Việt, cộng tiền không sai một đồng.

- **Chương 1** trả lời câu hỏi Lan đặt ra ngay khi anh Quân mở terminal: vì sao là Python? Chúng ta nhìn lại lịch sử ngôn ngữ từ năm 1989, triết lý "Zen of Python", cách cộng đồng ra quyết định qua PEP, và cả những mặt trái mà người quảng bá Python ít khi nhắc.
- **Chương 2** cài Python 3.15 bằng uv, tạo môi trường ảo, làm quen với REPL và cấu trúc một dự án. Góc chuyên sâu xem chuyện gì xảy ra trong khoảnh khắc từ lúc bạn gõ `python` tới khi dòng code đầu tiên chạy.
- **Chương 3** giải thích mô hình "tên và đối tượng" của Python, các kiểu số, và lý do tiền không bao giờ được lưu bằng `float`.
- **Chương 4** đi vào chuỗi, Unicode và bytes, nơi tìm ra thủ phạm của hai chữ "Sách".
- **Chương 5 đến 7** dạy điều khiển luồng, các cấu trúc dữ liệu và hàm. Đó là những viên gạch để script của Lan lớn lên thành công cụ ở Phần 2.

Nếu bạn đã biết một ngôn ngữ khác, Phần 1 sẽ đi khá nhanh. Nhưng hãy để ý chương 3 và chương 4: nhiều lập trình viên Java và JavaScript dùng Python nhiều năm vẫn hiểu sai hai chủ đề này, và Góc chuyên sâu ở đó sẽ cho bạn thấy CPython lưu một con số hay một chữ tiếng Việt trong bộ nhớ như thế nào.

Còn nếu bạn mới bắt đầu, đừng lo khi có điều chưa hiểu ngay lần đầu. Lan cũng vậy. Cô chỉ có một lợi thế: một người hướng dẫn kiên nhẫn, và thói quen gõ lại mọi thứ để tự kiểm chứng. Cuốn sách cố gắng làm người hướng dẫn đó. Phần gõ lại là việc của bạn.
