---
chapter: 27
title: "Python trong kỷ nguyên AI"
part: 5
code: code/chapter-27
---

# Chương 27. Python trong kỷ nguyên AI

## Mục tiêu

Ai làm AI hôm nay gần như chắc chắn sẽ gặp Python: notebook của nhà nghiên cứu, script huấn luyện mô hình, ví dụ trong tài liệu của các thư viện học sâu, và cả đoạn code mà trợ lý AI tự viết khi bạn hỏi nó một câu về số liệu. Chương này trả lời câu hỏi "vì sao lại là Python?" bằng lịch sử có nguồn và bằng code chạy được, không bằng khẩu hiệu. Đọc xong chương, bạn sẽ:

- nắm được chuỗi sự kiện NumPy → SciPy → scikit-learn → TensorFlow/PyTorch/JAX, cùng vai trò của IPython/Jupyter và CUDA, kèm mốc thời gian có link kiểm chứng;
- hiểu cụm từ "Python là ngôn ngữ keo" theo nghĩa kỹ thuật: Python điều phối, còn vòng lặp nặng chạy trong mã C, C++ hoặc CUDA;
- tự viết hồi quy tuyến tính, một mạng nơ-ron nhỏ và một bộ autograd tí hon bằng numpy thuần, để thấy framework học sâu thực ra tự động hóa những gì;
- đi xuống tầng CPython để thấy `a @ b` đi qua những đâu, và vì sao một list float tốn bộ nhớ gấp khoảng bốn lần một mảng numpy;
- biết khi nào Python *không* phải lựa chọn tốt trong một hệ thống AI.

Chương này mở đầu Phần 5. Nó dựa trên numpy ở Chương 21 và Chương 25, và data model (`__add__`, `__mul__`) ở Chương 15.

## Câu chuyện: "Sao cái gì về AI cũng là Python?"

Tháng 5/2027, bản Sổ nhỏ đóng gói ở Chương 26 đã chạy ổn ở cả 38 cửa hàng Hoa Mai. Chị Hà bắt đầu có một thói quen mới: mỗi sáng thứ Hai, chị nhắn cho Lan ba bốn câu hỏi về số liệu. "Tuần trước cửa hàng số 17 bán vở nhiều hơn hay ít hơn tuần trước nữa?" "Mùa tựu trường năm nay so với năm ngoái thế nào?" Mỗi câu Lan mất mười lăm phút viết một đoạn Python, chạy, kiểm tra lại, rồi trả lời. Mười lăm phút nhân bốn câu nhân năm mươi tuần là một con số làm Lan hơi chột dạ.

Chiều thứ Sáu, Tú kéo ghế sang bàn Lan, mở laptop.

— Em làm thử cái này cuối tuần. Chị Hà hỏi bằng tiếng Việt, mô hình ngôn ngữ đọc câu hỏi, *tự viết* code Python, chạy trên dữ liệu của mình, rồi trả lời. Chị xem này.

Trên màn hình, một đoạn hội thoại: câu hỏi của chị Hà, bên dưới là một khối code Python dùng `csv` và `Decimal`, bên dưới nữa là kết quả và một câu trả lời gọn gàng.

Anh Quân đi ngang, dừng lại, đọc kỹ đoạn code.

— Nó viết code đúng kiểu nhà mình đấy. `Decimal` cho tiền, không phải `float`.

— Vì em đưa cho nó vài file mẫu trong repo — Tú cười. — Nhưng có một điều em vẫn thắc mắc. Mình hỏi nó bằng tiếng Việt, nó trả lời bằng tiếng Việt, mà code nó viết thì luôn là Python. Em thử bảo nó tính bằng cách khác, nó vẫn quay về Python. Mô hình được huấn luyện bằng PyTorch, dữ liệu xử lý bằng Python, giờ đến lượt nó *làm việc* cũng bằng Python. Sao lại thế ạ?

Anh Bảo ngồi bàn bên, không ngẩng đầu khỏi màn hình:

— Và ai cho phép code do máy viết chạy trên máy của công ty?

Câu hỏi của anh Bảo sẽ chiếm trọn Chương 28. Câu hỏi của Tú là chủ đề của chương này. Anh Quân kéo thêm một cái ghế:

— Câu trả lời không nằm ở tốc độ, cũng không phải ở cú pháp đẹp. Nó nằm ở chuyện ai đã viết những thư viện nào, vào năm nào, và chúng nói chuyện với nhau ra sao. Kể từ đầu nhé.

## Kiến thức

### 1. Hai mươi năm xếp gạch: từ Numeric tới NumPy, SciPy

Python không được thiết kế cho tính toán khoa học. Như Chương 1 đã kể, Guido van Rossum viết nó như một ngôn ngữ thuận tiện cho công việc tự động hóa. Thứ biến Python thành ngôn ngữ của khoa học dữ liệu là một chuỗi thư viện do cộng đồng xây dần, mỗi viên gạch đặt lên viên trước.

Viên gạch đầu là mảng số. Một list Python chứa các *đối tượng*, mỗi đối tượng nằm rải rác trên heap. Nhà khoa học cần thứ khác: một khối số liền mạch trong bộ nhớ, có kiểu cố định, để mã C hoặc Fortran duyệt thật nhanh. Hai thư viện Numeric và Numarray cùng giải bài toán này theo hai cách khác nhau, và cộng đồng bị chia đôi. Theo [trang giới thiệu chính thức của NumPy](https://numpy.org/about/), NumPy "được tạo ra năm 2005, xây trên nền công việc ban đầu của Numeric và Numarray"; người sáng lập là Travis Oliphant. NumPy hợp nhất hai nhánh và trở thành *kiểu mảng chung* mà mọi thư viện khoa học sau này nói chuyện bằng nó.

Viên gạch thứ hai là thuật toán: SciPy gom tối ưu hóa, tích phân, đại số tuyến tính, thống kê. Bài báo [SciPy 1.0 (Virtanen và cộng sự, Nature Methods 2020)](https://arxiv.org/abs/1907.10121) ghi rằng SciPy 1.0 ra cuối năm 2017, "khoảng 16 năm sau bản 0.1". Mười sáu năm ở bản 0.x nói lên một điều quan trọng: hệ sinh thái này lớn lên chậm, do các nhà khoa học tự viết công cụ cho mình, không do một công ty lớn quyết định từ trên xuống.

Mức độ tin cậy mà nó đạt được thì có thể đo. Bài báo [*Array programming with NumPy* (Harris và cộng sự, Nature 2020)](https://arxiv.org/abs/2006.10256) ghi rằng NumPy là một phần quan trọng trong bộ phần mềm dùng để phát hiện sóng hấp dẫn và tạo ra hình ảnh đầu tiên của một hố đen. Khi những thí nghiệm như vậy tin một thư viện, các phòng thí nghiệm khác cũng yên tâm dùng nó.

Ngay cả cú pháp Python cũng thay đổi vì cộng đồng này. [PEP 465](https://peps.python.org/pep-0465/) thêm toán tử `@` cho phép nhân ma trận (từ Python 3.5). Trước đó, người dùng numpy phải viết `np.dot(np.dot(a, b), c)`, vì dấu `*` đã dành cho nhân từng phần tử. Một ngôn ngữ đa dụng chấp nhận một toán tử *chỉ có kiểu dữ liệu bên thứ ba dùng*. Hiếm ngôn ngữ nào làm vậy. Nó cho thấy cộng đồng khoa học có tiếng nói lớn thế nào trong Python.

Ví dụ đầu tiên của chương đặt cạnh nhau hai cách tính tích vô hướng của hai vector một triệu phần tử:

{{py:chapter-27/ai_vong_lap_vs_numpy}}
{{out:chapter-27/ai_vong_lap_vs_numpy}}

Hai kết quả trùng nhau tới ba chữ số thập phân, nhưng bản numpy nhanh hơn ít nhất 20 lần. Ví dụ cố ý chỉ in kết luận dạng đúng/sai để output tất định. Trên máy tác giả, tỉ lệ thực tế cao hơn nhiều. Cần đọc đúng con số này: *Python không trở nên nhanh hơn*. Vòng lặp `for` vẫn chậm như ở Chương 18 và 21. Cái thay đổi là vòng lặp đã *rời khỏi* Python. Dòng `a @ b` chỉ sinh một lệnh bytecode, phần còn lại diễn ra trong mã C đã biên dịch. Đó là mẫu hình của toàn bộ chương.

### 2. Notebook: nơi nhà nghiên cứu sống

Thư viện chưa đủ. Nhà khoa học còn cần một *chỗ làm việc*: gõ một dòng, thấy kết quả ngay, vẽ biểu đồ, ghi chú, rồi gửi cho đồng nghiệp chạy lại. Theo [tài liệu lịch sử của IPython](https://ipython.readthedocs.io/en/stable/about/history.html), IPython bắt đầu năm 2001, do Fernando Pérez viết khi còn là nghiên cứu sinh ở Đại học Colorado Boulder. Các tác giả kể trong bài [*The state of Jupyter* trên O'Reilly](https://www.oreilly.com/radar/the-state-of-jupyter/) rằng phiên bản notebook đầu tiên phát hành mùa hè 2011. Năm 2014, khi notebook bắt đầu chạy được cả kernel không phải Python, phần lớn dự án được đổi tên thành Jupyter.

Notebook biến Python thành ngôn ngữ *thử nghiệm* của AI: nạp dữ liệu ở ô đầu, thử mười kiến trúc ở các ô sau, để lại cả quá trình thành tài liệu đọc được. Theo [GitHub Octoverse 2024](https://github.blog/news-insights/octoverse/octoverse-2024/), lượng dùng Jupyter Notebook trên GitHub tăng hơn 170% kể từ 2022. Cũng báo cáo đó ghi nhận Python trở thành ngôn ngữ được dùng nhiều nhất trên GitHub, vượt JavaScript sau mười năm JavaScript đứng đầu.

Cần đọc các con số này cẩn thận. Đến [Octoverse 2026](https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/#language-choice-has-new-influence), TypeScript lên #1, Python về #2. Trong [khảo sát Stack Overflow 2026](https://survey.stackoverflow.co/2026/technology/data/languages), 58,0% người trả lời câu hỏi về ngôn ngữ cho biết có dùng Python, xếp thứ tư. Mỗi nguồn đo một nhóm người khác nhau theo một cách khác nhau, nên đừng cộng hay lấy trung bình chúng. Điều chung là Python đứng trong nhóm đầu ở mọi thước đo, và đi lên rõ nhất trong những năm AI bùng nổ.

Notebook cũng có mặt trái. Lan sẽ gặp nó ở Chương 29: thứ tự chạy các ô không được ghi lại, biến cũ còn sót trong bộ nhớ, rất khó test, rất khó review. Notebook là chỗ để *khám phá*. Code chạy thật hằng ngày nên nằm trong module có test.

### 3. Máy học cổ điển: scikit-learn và một API đồng nhất

Trước học sâu là máy học "cổ điển": hồi quy, cây quyết định, SVM, phân cụm. Theo [trang giới thiệu của scikit-learn](https://scikit-learn.org/stable/about.html), dự án bắt đầu năm 2007 như một đề tài Google Summer of Code của David Cournapeau. Năm 2010, một nhóm ở INRIA tiếp quản và phát hành bản công khai đầu tiên ngày 1/2/2010.

Đóng góp lớn nhất của scikit-learn không phải một thuật toán cụ thể, mà là *hình dạng API*: mọi mô hình đều có `fit(X, y)` và `predict(X)`, mọi bước tiền xử lý đều có `fit` và `transform`. `X` luôn là mảng numpy hai chiều. Nhờ vậy người học chỉ cần học cách dùng một lần. Thư viện mới cũng chọn bắt chước giao diện này để người dùng không phải học lại.

Để thấy "huấn luyện mô hình" thực chất là gì, ta tự viết bài toán đơn giản nhất bằng numpy thuần. Tú muốn ước lượng doanh thu tuần mùa tựu trường của mỗi cửa hàng theo số học sinh sống quanh đó. Dữ liệu dưới đây là giả lập, có seed cố định.

{{py:chapter-27/ai_hoi_quy_numpy}}
{{out:chapter-27/ai_hoi_quy_numpy}}

Đọc output từ trên xuống. Ở epoch 0, sai số bình phương trung bình (MSE) là 442,58, vì tham số ban đầu bằng 0 nên mô hình đoán sai hoàn toàn. Sau 10 vòng còn 6,15. Từ vòng 50 trở đi MSE dừng ở 1,0622, xấp xỉ phương sai của nhiễu mà ta cố ý thêm vào (độ lệch chuẩn 1). Mô hình không thể tốt hơn mức nhiễu đó. Gradient descent tìm ra `y ≈ 3,940 + 2,467·x`, gần với "sự thật ẩn" `4 + 2,5x`. Lời giải đóng của `np.linalg.lstsq` cho đúng cùng con số.

Toàn bộ "học máy" ở đây gói trong bốn dòng trong vòng lặp: dự đoán, đo sai số, tính đạo hàm, sửa tham số. Mỗi dòng xử lý cả 38 cửa hàng cùng lúc nhờ vector hóa. Đổi 38 thành 38 triệu thì code vẫn y nguyên, chỉ thời gian chạy tăng. Đây là lý do numpy là ngôn ngữ chung: thuật toán được viết theo *mảng*, không theo *phần tử*.

Phép chuẩn hóa `xs = (x - mean) / std` không phải chi tiết thừa: bỏ nó đi thì learning rate 0,1 làm tham số phân kỳ (Bài tập 2).

### 4. Học sâu: TensorFlow, PyTorch, JAX — và CUDA ở tầng dưới

Học sâu cần hai thứ mà numpy không có sẵn. Thứ nhất là **đạo hàm tự động**: mạng có hàng tỉ tham số, không ai tự viết đạo hàm cho từng tham số. Thứ hai là **GPU**: phép nhân ma trận khổng lồ chạy nhanh hơn rất nhiều trên hàng nghìn lõi song song.

GPU lập trình được cho mục đích chung bắt đầu với CUDA của NVIDIA. Theo [ghi chú phát hành CUDA 1.0](https://developer.download.nvidia.com/compute/cuda/1.0/CUDA_Release_Notes_linux_1.0.txt), bản beta công khai đầu tiên (0.8) ra tháng 2/2007 và bản 1.0 ra tháng 6/2007. CUDA là C/C++ mở rộng. Không nhà nghiên cứu nào muốn viết kernel CUDA cho mỗi thí nghiệm. Họ muốn viết `y = W @ x + b` rồi để thư viện lo phần còn lại.

Rồi các framework lớn lần lượt ra đời, tất cả đều chọn Python làm giao diện chính:

| Framework | Mốc (có nguồn) | Ý tưởng chính |
|---|---|---|
| TensorFlow (Google) | Mã nguồn mở ngày 9/11/2015, giấy phép Apache 2.0 ([Google Research](https://research.google/blog/tensorflow-googles-latest-machine-learning-system-open-sourced-for-everyone/)) | Thời đầu: dựng đồ thị tính toán trước, rồi chạy |
| PyTorch (Facebook/Meta) | Ra mắt đầu năm 2017; bản 1.0 ngày 7/12/2018 ([Meta Engineering](https://engineering.fb.com/2018/12/07/ai-research/pytorch-developer-ecosystem-expands-1-0-stable-release)) | Đồ thị "động": code Python bình thường, ghi lại đồ thị khi chạy |
| JAX (Google) | Mô tả trong repo: "composable transformations of Python+NumPy programs" ([jax-ml/jax](https://github.com/jax-ml/jax)) | API giống numpy, cộng các phép biến đổi `grad`, `jit`, `vmap` |

PyTorch đáng chú ý vì cách nó thắng được cảm tình của giới nghiên cứu: nó cố trông giống Python và numpy nhất có thể. Bài ["PyTorch, a year in…"](https://pytorch.org/blog/a-year-in/) của chính nhóm PyTorch kể rằng một trong những yêu cầu lớn nhất của người dùng là các tính năng numpy quen thuộc như broadcasting và advanced indexing, và nhóm đã chủ động đưa API lại gần numpy. Cùng bài đó kể một chi tiết đáng nhớ: họ viết lại phần lõi để giảm chi phí framework cho mỗi phép toán, từ hơn 10 micro giây xuống còn khoảng 1 micro giây. Đó là cái giá của việc gọi từ Python vào C++ ở mỗi phép toán. Ta sẽ đo chính chi phí ấy ở Góc chuyên sâu.

Để thấy framework tự động hóa cái gì, hãy làm thủ công một lần. Ví dụ sau huấn luyện mạng hai lớp học hàm XOR, bài toán kinh điển mà một mô hình tuyến tính không giải được. Mọi thứ, kể cả lan truyền ngược, đều viết tay bằng numpy:

{{py:chapter-27/ai_mang_no_ron_xor}}
{{out:chapter-27/ai_mang_no_ron_xor}}

Loss giảm từ 0,9844 xuống 0,0011 sau 3.000 bước, và bốn dự đoán đúng cả bốn: 0, 1, 1, 0. Mạng có 33 tham số. Mô hình ngôn ngữ mà Tú dùng có số tham số nhiều hơn hàng tỉ lần, nhưng *cấu trúc vòng lặp y hệt*: forward, loss, backward, update. Khác biệt nằm ở hai chỗ. Phần backward mà ta viết tay 7 dòng được framework sinh tự động. Còn các phép `@` chạy trên GPU qua thư viện như cuBLAS, thay vì chạy trên CPU.

Phần "backward tự động" nghe như phép màu, nhưng ý tưởng cốt lõi vừa trong một trang code. Mỗi phép tính ghi lại *nó được tạo ra từ đâu* và *đạo hàm cục bộ của nó là gì*. Khi gọi `.backward()`, ta đi ngược đồ thị theo quy tắc chuỗi. Python làm việc này rất tự nhiên nhờ data model ở Chương 15: chỉ cần định nghĩa `__add__` và `__mul__`, biểu thức `w * x + b` bình thường sẽ tự dựng đồ thị.

{{py:chapter-27/ai_autograd_mini}}
{{out:chapter-27/ai_autograd_mini}}

Đạo hàm tính bằng autograd (`-3,029371` và `2,019580`) khớp với đạo hàm số tính bằng sai phân trung tâm tới sáu chữ số. Đây cũng là cách người viết framework kiểm thử autograd của mình: so với đạo hàm số trên các đầu vào nhỏ. Lớp `Value` dùng `__slots__` (Chương 9) vì một đồ thị có thể có hàng triệu nút. PyTorch làm đúng việc này, chỉ khác là mỗi nút giữ một *tensor* thay vì một số, và hàm `_backward` được viết bằng C++/CUDA.

PyTorch chọn cách "ghi đồ thị khi chạy" (eager): `if`, `for`, `print`, `pdb` đều dùng được bên trong mô hình, đổi lại mỗi phép toán phải quay về Python một lần. JAX và `torch.compile` của PyTorch 2 giải quyết theo hướng ngược lại: *truy vết* hàm Python một lần để lấy đồ thị, rồi biên dịch cả đồ thị thành mã máy tối ưu. Python khi đó gần như chỉ là ngôn ngữ để *mô tả* phép tính.

### 5. "Ngôn ngữ keo": Python điều phối, C/C++/CUDA làm việc nặng

Giờ có thể nói chính xác hơn câu "Python là ngôn ngữ keo". Một chương trình huấn luyện mô hình có ba tầng:

```text
┌──────────────────────────────────────────────────────────────┐
│ Python: đọc cấu hình, nạp dữ liệu, định nghĩa mô hình,       │
│         vòng lặp huấn luyện, log, lưu checkpoint             │  ← mili giây/bước
├──────────────────────────────────────────────────────────────┤
│ C/C++ của framework: điều phối toán tử, autograd, cấp phát   │
│ bộ nhớ thiết bị, chọn kernel phù hợp dtype/shape             │  ← micro giây/toán tử
├──────────────────────────────────────────────────────────────┤
│ Kernel CUDA / BLAS / cuDNN: nhân ma trận, tích chập,         │
│ attention — nơi tiêu gần hết FLOP                            │  ← phần lớn thời gian
└──────────────────────────────────────────────────────────────┘
```

Tài liệu PyTorch nói thẳng về tầng giữa: [frontend C++ của PyTorch](https://docs.pytorch.org/cppdocs/frontend.html) dùng cùng phần lõi C++ mà frontend Python gọi xuống. Khi một bước huấn luyện mất 200 mili giây trên GPU, vài chục micro giây Python dùng để gọi hàm là không đáng kể. Python thắng nhờ mọi thứ ở *xung quanh* vòng lặp: đọc dữ liệu, thử nghiệm nhanh, vẽ biểu đồ, rồi notebook, thư viện, cộng đồng. Tốc độ không phải lý do.

Lý do Python làm keo tốt cũng có tính kỹ thuật. CPython có C API ổn định từ rất sớm, nên viết module mở rộng bằng C là việc quen thuộc. [PEP 3118](https://peps.python.org/pep-3118/) chuẩn hóa *buffer protocol*: một đối tượng có thể cho đối tượng khác nhìn thẳng vào vùng nhớ của mình mà không phải sao chép. Bạn sẽ thấy nó hoạt động trong Góc chuyên sâu.

Cũng vì những lý do đó, trợ lý AI trong câu chuyện của Tú viết Python. Môi trường chạy code của các trợ lý thường cài sẵn interpreter cùng thư viện đọc CSV, xử lý bảng, vẽ biểu đồ. Chẳng hạn, [OpenAI mô tả](https://help.openai.com/en/articles/8437071-data-analysis-with-chatgpt) một số tác vụ phân tích dữ liệu của ChatGPT dùng Python trong môi trường thực thi riêng. Một script ngắn đủ cho nhiều việc, và mã cùng kết quả lưu lại được để người khác chạy lại. Đó là lý do thực dụng. Nó không chứng minh rằng mọi AI buộc phải dùng Python. Nếu dữ liệu nằm trong cơ sở dữ liệu, một câu SQL chỉ đọc thường hợp hơn. Nếu kết quả hiển thị trên trình duyệt, JavaScript là lựa chọn tự nhiên.

### 6. Khi nào Python *không* phải câu trả lời

Một chương về "Python trong AI" mà chỉ kể điểm mạnh thì thiếu trung thực. Có ít nhất bốn chỗ Python thường bị thay thế:

| Tình huống | Vì sao Python yếu | Thường dùng gì |
|---|---|---|
| Phục vụ mô hình với độ trễ thấp, tải lớn | Chi phí mỗi lời gọi, GIL (trên bản mặc định), bộ nhớ mỗi tiến trình | Server suy luận viết bằng C++/Rust; mô hình xuất ra định dạng trung gian |
| Chạy trên điện thoại, thiết bị nhúng | Interpreter cộng thư viện quá nặng | Runtime gọn của framework, mã C/C++ |
| Tiền xử lý dữ liệu theo từng phần tử, không vector hóa được | Vòng lặp Python chậm (Chương 21) | Viết lại phần nóng bằng Rust/C (PyO3, Cython), hoặc dùng thư viện cột như polars |
| Viết kernel GPU mới | Python không chạy trên GPU | CUDA C++, hoặc DSL nhúng trong Python để *sinh* kernel |

Với Sổ nhỏ, kết luận rất thực tế. Lan không huấn luyện mô hình ngôn ngữ, cũng không viết kernel CUDA. Việc của nhóm là *dùng* một mô hình có sẵn qua API, cho nó viết code Python để trả lời câu hỏi của chị Hà, và bảo đảm code đó không phá gì. Chương 28 làm đúng việc ấy.

## Góc chuyên sâu: một lời gọi `a @ b` đi qua những đâu

Anh Quân luôn hỏi "bên dưới nó làm gì?". Ta trả lời cho dòng `a @ b` trong ví dụ đầu chương, và đo cái giá của đối tượng Python, thứ mà numpy được sinh ra để tránh.

{{py:chapter-27/ai_ngon_ngu_keo}}
{{out:chapter-27/ai_ngon_ngu_keo}}

**Bytecode: một lệnh duy nhất.** Phần cuối output cho thấy hàm `nhan_ma_tran` biên dịch thành ba lệnh. Lệnh đầu nạp `a` và `b` lên stack (trên 3.15 hai lệnh `LOAD_FAST` được gộp thành siêu lệnh `LOAD_FAST_BORROW_LOAD_FAST_BORROW`, dạng "mượn" tham chiếu mà không tăng refcount; xem Chương 18). Lệnh thứ hai là `BINARY_OP @`. Lệnh cuối trả kết quả. Interpreter thấy `BINARY_OP` với toán tử `@`, gọi `PyNumber_MatrixMultiply`. Hàm này tra *slot* `nb_matrix_multiply` trên kiểu của `a`. Với ndarray, slot đó trỏ vào mã C của numpy (từ Python, ta thấy nó dưới dạng `<slot wrapper '__matmul__' of 'numpy.ndarray' objects>`). Từ đây trở đi, interpreter không chạy thêm lệnh bytecode nào cho tới khi phép nhân xong.

**Trong numpy: ufunc, dtype, rồi BLAS.** `matmul` của numpy là một *ufunc tổng quát*. Nó kiểm tra shape và dtype của hai mảng, chọn vòng lặp C phù hợp (ví dụ float64 × float64), rồi với mảng đủ lớn sẽ gọi thư viện BLAS mà numpy được liên kết cùng (OpenBLAS trong các bản wheel phổ biến). BLAS dùng lệnh SIMD và nhiều luồng. Nhiều vòng lặp C của numpy nhả GIL trong khi tính, nên luồng Python khác vẫn chạy được (Chương 19). Toàn bộ chi phí phía Python là *một* lần tra slot và *một* đối tượng kết quả được tạo ra. Một triệu lần nhân-cộng không tạo ra một triệu `PyFloatObject`.

**Cái giá của đối tượng Python.** Output đo bằng `sys.getsizeof`: một `float` Python tốn 24 byte (8 byte refcount, 8 byte con trỏ kiểu, 8 byte giá trị). List 1.000 float tổng cộng tốn 32.856 byte. Con số này gồm bảng con trỏ của list (đã được cấp dư khi list lớn dần trong comprehension) cộng 1.000 đối tượng float riêng lẻ. Mảng numpy cùng nội dung chỉ cần 8.000 byte dữ liệu, ít hơn khoảng 4,1 lần. Bộ nhớ chưa phải toàn bộ câu chuyện. Duyệt list nghĩa là đuổi theo 1.000 con trỏ tới 1.000 địa chỉ rải rác trên heap. Duyệt ndarray là đọc một dải byte liên tục, đúng kiểu truy cập mà bộ nhớ đệm CPU và lệnh SIMD được thiết kế để phục vụ.

**Strides: shape chỉ là cách nhìn.** Ma trận 3×4 float64 có strides `(32, 8)`: sang dòng kế tiếp nhảy 32 byte, sang cột kế tiếp nhảy 8 byte. Phép chuyển vị `m.T` không sao chép gì cả, chỉ đổi strides thành `(8, 32)`. `np.shares_memory` xác nhận hai mảng dùng chung bộ nhớ. Rất nhiều phép "biến hình" trong numpy và PyTorch (transpose, slice, reshape trên mảng liền mạch) chỉ tốn O(1) vì lý do này. Mặt trái của nó: một view không liền mạch có thể khiến phép tính sau phải sao chép ngầm.

**Buffer protocol: keo ở mức byte.** `memoryview(arr)` cho thấy định dạng `d` (double), kích thước phần tử 8 byte, tổng 8.000 byte, và không phải chỉ đọc. Ghi `42.0` qua memoryview thì `arr[0]` đổi theo ngay: hai đối tượng Python, một vùng nhớ. Chiều ngược lại, `np.frombuffer` bọc một `bytearray` thành mảng float64. Ghi `3.25` vào phần tử 2 thì byte 16–23 của bytearray thành `0000000000000a40`, chính là biểu diễn IEEE 754 little-endian của 3,25. Đây là cơ chế giúp numpy, thư viện ảnh, thư viện âm thanh và mã C trao dữ liệu cho nhau mà không sao chép. Giữa các framework học sâu có một chuẩn tương tự cho cả bộ nhớ GPU là DLPack. numpy hỗ trợ nó qua `ndarray.__dlpack__` và `np.from_dlpack`, nên một tensor đi từ thư viện này sang thư viện khác được mà không phải chép lại.

**Chi phí "qua biên giới".** Nếu mỗi lần gọi từ Python vào C tốn khoảng một micro giây, thì một phép toán chiếm 100 micro giây tính toán sẽ bị chi phí gọi lấn khoảng 1%, còn một phép toán trên mảng 10 phần tử thì bị chi phí gọi lấn át hoàn toàn. Đó là lý do bài "PyTorch, a year in…" coi việc giảm chi phí mỗi toán tử là ưu tiên. Đó cũng là lý do bạn nên gộp phép tính thành mảng lớn thay vì gọi numpy trong vòng lặp Python trên từng phần tử. Bài tập 4 cho bạn tự tìm điểm hòa vốn trên máy mình.

**Còn JIT và free-threading của CPython?** JIT thử nghiệm (PEP 744) và bản free-threaded (PEP 703, 779) ở Chương 18–19 giúp phần code Python thuần, tức tầng điều phối: nạp dữ liệu song song, tiền xử lý không bị GIL chặn. Chúng không làm phép nhân ma trận nhanh hơn, vì phép nhân đó chưa bao giờ chạy trong interpreter.

## Lỗi thường gặp

**Viết vòng lặp Python trên từng phần tử của ndarray.** `for i in range(len(a)): total += a[i] * b[i]` còn *chậm hơn* làm việc với list. Mỗi lần `a[i]` phải đóng hộp một số C thành đối tượng `numpy.float64` mới. Hoặc dùng phép toán trên cả mảng, hoặc chuyển sang list bằng `tolist()` nếu bắt buộc phải lặp.

**Quên dtype.** `np.array([1, 2, 3]) / 2` ra float, nhưng `np.array([1, 2, 3], dtype=np.int8) * 100` tràn số *không báo lỗi*. Với tiền tệ, numpy không có kiểu thập phân chính xác. Giữ `Decimal` ở tầng nghiệp vụ (Chương 3) và chỉ dùng float cho mô hình thống kê, nơi sai số nhỏ chấp nhận được.

**Tưởng view là bản sao.** `b = a[::2]; b[0] = 99` làm `a[0]` đổi theo. Khi cần bản độc lập, gọi `.copy()` rõ ràng. Lỗi này càng khó thấy với tensor PyTorch, vì nhiều phép toán có biến thể "in-place" kết thúc bằng dấu gạch dưới.

**Để notebook thành sản phẩm.** Code chạy đúng trong notebook nhờ một biến tạo ở ô đã xóa từ ba hôm trước. Sang máy khác, code không chạy nữa. Trước khi đưa vào sản phẩm, chuyển logic thành module, chạy lại từ đầu trong tiến trình mới, viết test.

## Bài tập

1. **Tích vô hướng ba cách.** Trong `ai_vong_lap_vs_numpy.py`, thêm cách thứ ba: `sum(x * y for x, y in zip(xs, ys))`, và cách thứ tư: `math.sumprod(xs, ys)` (từ Python 3.12). Đo cả bốn trên máy bạn và xếp hạng. Cách nào gần numpy nhất? Vì sao?
2. **Bỏ chuẩn hóa.** Trong `ai_hoi_quy_numpy.py`, dùng thẳng `x` thay cho `xs` mà giữ learning rate 0,1. Chuyện gì xảy ra với MSE? Tìm learning rate lớn nhất vẫn hội tụ, và giải thích bằng độ lớn của `grad_w` so với `grad_b`.
3. **Mở rộng autograd.** Thêm `__sub__`, `__neg__`, `__pow__` (số mũ là hằng số) và `exp()` vào lớp `Value`. Dùng chúng huấn luyện lại bài hồi quy ở mục 3 cho *một* cửa hàng mỗi bước (gradient descent ngẫu nhiên). Kiểm tra đạo hàm bằng sai phân trung tâm.
4. **Điểm hòa vốn.** Viết script đo thời gian `a @ b` với numpy so với vòng lặp Python cho vector dài 1, 10, 100, 1.000, 10.000 phần tử. Từ độ dài nào numpy bắt đầu thắng trên máy bạn? Ghi kết quả dạng tỉ lệ, không ghi số giây tuyệt đối.
5. **Thử thách: mạng nơ-ron cho dữ liệu thật hơn.** Sinh dữ liệu hai lớp hình vành khuyên (điểm trong hình tròn bán kính 1 là lớp 0, điểm trong vành 1,5–2 là lớp 1), seed cố định. Sửa `ai_mang_no_ron_xor.py` để học bài này với 16 nơ-ron ẩn, mini-batch 32 điểm. In độ chính xác trên một tập kiểm tra tách riêng. Viết test pytest bảo đảm độ chính xác trên 95%.

**Gợi ý.** (1) `math.sumprod` là hàm C nên nhanh hơn generator vài lần, nhưng vẫn phải đọc từng `PyFloatObject`, nên chưa bằng numpy. (2) Không chuẩn hóa thì MSE tăng vọt rồi thành `inf` hoặc `nan`. Learning rate an toàn nhỏ hơn cỡ một bậc, vì độ cong theo `w` tỉ lệ với trung bình của x². (3) `__sub__` có thể viết là `self + (-other)`. Đạo hàm của `exp` là chính nó. (4) Với vector rất ngắn, chi phí gọi vào numpy lớn hơn công việc, nên vòng lặp Python có thể thắng. (5) Dùng `rng.permutation` để xáo dữ liệu mỗi epoch. Nhớ tách tập kiểm tra *trước* khi huấn luyện.

## Tóm tắt

- Python thành ngôn ngữ của AI nhờ một chuỗi thư viện do cộng đồng xây dần, mỗi lớp dựng trên lớp trước. NumPy (2005) hợp nhất Numeric và Numarray thành kiểu mảng chung. SciPy (1.0 cuối 2017) gom thuật toán. IPython (2001) rồi Jupyter (2014) cho nhà nghiên cứu chỗ làm việc. scikit-learn (bắt đầu 2007, công khai 2010) chuẩn hóa API `fit`/`predict`. TensorFlow (2015), PyTorch (2017) và JAX đưa đạo hàm tự động và GPU (CUDA, 2007) vào tầm tay người viết Python.
- "Ngôn ngữ keo" nghĩa là Python điều phối còn vòng lặp nặng chạy trong C/C++/CUDA. `a @ b` chỉ là một lệnh `BINARY_OP`. Phần việc thật nằm trong ufunc và BLAS.
- Huấn luyện mô hình là vòng lặp forward → loss → backward → update. Autograd chỉ là ghi lại đồ thị tính toán và áp dụng quy tắc chuỗi theo chiều ngược, và data model của Python làm việc này rất tự nhiên.
- Đối tượng Python đắt: một float 24 byte, list float tốn bộ nhớ gấp khoảng 4 lần ndarray và rải rác trên heap. Strides, view và buffer protocol (PEP 3118) cho phép chia sẻ dữ liệu không sao chép.
- Python yếu ở phục vụ mô hình độ trễ thấp, thiết bị nhúng và vòng lặp không vector hóa được. Ở đó người ta dùng C++/Rust, nhưng thường vẫn giữ Python làm ngôn ngữ mô tả.
- Trợ lý AI viết Python để làm việc vì môi trường thực thi có sẵn interpreter và thư viện dữ liệu, mã lại tái lập được. Chạy code do máy viết là một rủi ro mới, và Chương 28 sẽ xử lý nó.
