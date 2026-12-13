---
title: "Phần 3 — Chuyên sâu: bên trong Python"
intro: true
---

# Phần 3 — Chuyên sâu: bên trong Python

Đầu tháng 9/2026, mùa tựu trường. Trong ba tuần, 38 cửa hàng của chuỗi Văn phòng phẩm Hoa Mai bán nhiều vở, bút, cặp sách hơn cả quý trước cộng lại. Sáng thứ Hai, bộ phận kế toán của Hoa Mai đổ vào hệ thống của Sổ nhỏ toàn bộ dữ liệu giao dịch của mùa cao điểm: **2,4 triệu dòng**.

Công cụ mà Lan xây suốt Phần 2 xử lý đúng từng dòng. Nó có module, có class, có test, có type hint. Bộ test xanh. Bộ kiểm tra kiểu không báo gì. Và báo cáo tổng hợp mùa tựu trường chạy mất **40 phút**.

Chị Hà đứng sau lưng Lan, nhìn thanh tiến trình nhích từng chút.

— Bốn mươi phút, — chị nói. — Hoa Mai muốn xem báo cáo này mỗi sáng trong suốt mùa cao điểm, và họ muốn xem lại mỗi khi sửa một con số. Họ hỏi chị là sao một cái bảng tính tổng lại chậm hơn cả lúc họ làm bằng Excel.

Lan không có câu trả lời. Code của cô *đúng*. Cô chưa bao giờ phải nghĩ tới chuyện nó nhanh hay chậm.

Anh Quân kéo ghế ngồi xuống.

— Đến lúc em phải biết Python làm gì bên dưới mỗi dòng code rồi. Không phải để viết code khó hiểu hơn. Mà để khi nó chậm, em biết *tại sao* chậm, thay vì đoán.

Phần 3 là phần dành cho câu hỏi "bên dưới nó làm gì?", câu hỏi mà anh Quân hỏi từ đầu sách. Chúng ta sẽ đi theo đúng con đường mà Lan đi trong bốn tháng cuối năm 2026, từ cách các đối tượng Python cư xử, xuống tới trình thông dịch, rồi ra ngoài tới nhiều lõi CPU và nhiều kết nối mạng cùng lúc:

- **Chương 15, Mô hình dữ liệu.** Vì sao `len(x)`, `x + y`, `for a in x` hoạt động với cả kiểu bạn tự viết: các phương thức dunder, so sánh và băm, giao thức container. Đây là ngữ pháp mà mọi thư viện Python lớn đều nói.
- **Chương 16, Decorator và context manager.** Hai công cụ để tách phần "việc chính" khỏi phần "việc xung quanh": đo thời gian, thử lại khi mạng chập chờn, mở rồi đóng 38 file một cách an toàn.
- **Chương 17, Descriptor và metaclass.** Cơ chế đứng sau `property`, `dataclass`, ORM: cách Python tra một thuộc tính và cách một lớp được tạo ra.
- **Chương 18, Bên trong CPython.** Bytecode, đếm tham chiếu, bộ thu gom rác, bộ cấp phát bộ nhớ, trình thông dịch tự chuyên biệt hóa và JIT thử nghiệm.
- **Chương 19, Thread, process và free-threading.** GIL là gì, khi nào nó cản đường và khi nào không; `multiprocessing`, `concurrent.futures`, bản CPython không có GIL, và subinterpreter.
- **Chương 20, asyncio.** Kéo dữ liệu của 38 cửa hàng song song mà không cần 38 thread: event loop, coroutine, `TaskGroup`, timeout.
- **Chương 21, Hiệu năng.** Đo trước khi sửa: `timeit`, `profiling.sampling` mới trong Python 3.15, `tracemalloc`; rồi thuật toán, vector hóa bằng numpy, và các lối ra khi Python thuần không đủ.

Cuối Phần 3, báo cáo 40 phút sẽ còn vài giây. Nhưng con số đó không phải mục tiêu chính. Mục tiêu là khi đọc một đoạn code Python bất kỳ, bạn hình dung được trình thông dịch sẽ làm những gì với nó: bao nhiêu đối tượng được tạo, bao nhiêu lần tra từ điển, bao nhiêu lần chờ mạng. Đó là khác biệt giữa người *dùng* Python và người *hiểu* Python.

Phần này giả định bạn đã quen với mọi thứ trong Phần 1 và Phần 2, đặc biệt là lớp (Chương 9), iterator và generator (Chương 11), test (Chương 13) và type hint (Chương 14). Các Góc chuyên sâu sẽ dùng `dis`, `sys.getsizeof`, `sys.getrefcount` và `timeit` thường xuyên. Mọi con số đo được in ra từ ví dụ chạy thật trên máy tác giả, và chúng ta sẽ nói rõ con số nào phụ thuộc vào máy.
