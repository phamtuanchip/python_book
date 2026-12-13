---
title: "Phần 5 — Python và AI"
intro: true
---

# Phần 5 — Python và AI

Mùa xuân 2027, Sổ nhỏ không còn là một script. Nó đã thành một package có CLI, có cơ sở dữ liệu SQLite chống nhập trùng, có API web nội bộ và bộ test chạy mỗi lần ai đó sửa code. Ba mươi tám cửa hàng Hoa Mai dùng nó hằng ngày. Báo cáo từng mất 40 phút hồi mùa tựu trường năm trước giờ chạy trong vài giây. Lan, cô kế toán từng cộng doanh thu bằng Excel tới nửa đêm, giờ là người mà Minh, cậu thực tập sinh, chạy sang hỏi mỗi khi test đỏ.

Nhưng có một việc vẫn chưa được tự động hóa: những câu hỏi của chị Hà. "Tuần trước cửa hàng số 17 bán vở thế nào?", "Mùa này so với năm ngoái?", "Danh mục nào đang giảm?". Câu nào cũng cần ai đó viết một đoạn Python, chạy, kiểm tra rồi trả lời. Mỗi câu mười lăm phút, mỗi tuần vài chục câu.

Tú, kỹ sư dữ liệu của nhóm, người mê numpy và mô hình ngôn ngữ, có một ý tưởng: để một mô hình AI đọc câu hỏi tiếng Việt, *tự viết code Python*, chạy trên dữ liệu của Sổ nhỏ, rồi trả lời. Bản demo đầu tiên của Tú cho đúng con số. Nó cũng làm anh Bảo, người phụ trách hạ tầng, mất ngủ: code do máy viết, chạy trên máy của công ty, với quyền của ai?

Phần này đi theo dự án "trợ lý hỏi đáp số liệu" từ ý tưởng tới khi chạy được an toàn. Phần này có ba chương:

**Chương 27, Python trong kỷ nguyên AI**, trả lời câu hỏi của Tú: vì sao mô hình được huấn luyện bằng Python, dữ liệu được xử lý bằng Python, và khi làm việc thì AI cũng viết Python? Chúng ta đi qua hai mươi năm lịch sử có nguồn kiểm chứng: NumPy, SciPy, IPython/Jupyter, scikit-learn, CUDA, TensorFlow, PyTorch, JAX. Sau đó ta tự viết hồi quy, một mạng nơ-ron và một bộ autograd tí hon bằng numpy thuần, và đi xuống tầng CPython để thấy "ngôn ngữ keo" nghĩa là gì ở mức bytecode và byte bộ nhớ.

**Chương 28, AI agent chạy code Python**, trả lời câu hỏi của anh Bảo. Ta dựng vòng lặp agent và tool calling với một "LLM giả" chạy cục bộ, rồi dựng các lớp phòng thủ cho code do máy viết: kiểm tra cây cú pháp, tiến trình con cô lập có timeout và giới hạn tài nguyên. Rồi ta chứng minh bằng code vì sao những lớp đó *không phải* sandbox, và ranh giới thật phải đến từ container, gVisor, Firecracker hoặc WebAssembly.

**Chương 29, Chất lượng mã và CI**, bắt đầu từ một pull request suýt đưa mã độc vào dự án, qua một tên gói mà trợ lý AI gợi ý. Ta dựng dây chuyền kiểm tra tự động: ruff, kiểm tra kiểu, pytest với coverage, pre-commit, GitHub Actions với uv. Ta cũng đi sâu vào chuỗi cung ứng phần mềm: lockfile có hash, pip-audit, typosquatting, attestation theo PEP 740.

Người mới học lập trình có thể đọc phần này như một bức tranh về nơi Python đang được dùng nhiều nhất hiện nay, và học thói quen bảo vệ hệ thống ngay từ đầu. Lập trình viên đã có kinh nghiệm sẽ thấy Góc chuyên sâu của mỗi chương: đường đi của `a @ b` qua BLAS, đồ thị đối tượng cho phép thoát khỏi `exec`, và cách `sys.monitoring` sửa bytecode để coverage gần như không tốn gì.

Một lưu ý về phạm vi: sách không dạy huấn luyện mô hình ngôn ngữ, cũng không ôm hết các framework học sâu. Ví dụ chỉ dùng numpy và thư viện chuẩn, chạy được trên laptop không có GPU. Chỗ nào cần API thật, code được đánh dấu rõ và sách không in output tự bịa.
