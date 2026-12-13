---
chapter: 1
title: "Vì sao Python"
part: 1
code: code/chapter-01
---

# Chương 1. Vì sao Python

## Mục tiêu

Trước khi gõ dòng code đầu tiên, chúng ta nên biết mình đang học một thứ như thế nào: nó sinh ra để giải quyết vấn đề gì, ai quyết định nó thay đổi ra sao, nó mạnh ở đâu và yếu ở đâu. Người mới cần điều này để không học nhầm tài liệu cũ. Người đã biết ngôn ngữ khác cần nó để hiểu vì sao Python đưa ra những lựa chọn trông có vẻ lạ. Đọc xong chương này, bạn sẽ:

- nắm các mốc lịch sử chính của Python từ năm 1989 tới Python 3.15, và hiểu vì sao cuộc chuyển từ Python 2 sang 3 kéo dài hơn mười năm;
- đọc được "Zen of Python" như một bộ nguyên tắc thiết kế, không phải câu khẩu hiệu;
- phân biệt **Python** (ngôn ngữ) với **CPython** (một bản hiện thực), biết PEP là gì và ai quyết định tương lai của ngôn ngữ;
- đọc đúng các con số "Python phổ biến nhất" và biết mỗi bảng xếp hạng đo cái gì;
- hiểu vì sao Python thắng trong AI và khoa học dữ liệu, đồng thời thấy rõ ba mặt trái: tốc độ, GIL, packaging;
- nhìn thấy, ở Góc chuyên sâu, một dòng Python đi qua những chặng nào trước khi được thực thi.

## Câu chuyện: "Sao không phải Excel, hay Java?"

Sáng thứ Sáu, sau đêm cộng sổ, Lan ngồi cạnh anh Quân trước màn hình. Anh đã cài xong Python, mở một file trống và gõ chừng mười lăm dòng. Anh chạy nó. Màn hình in ra hai giao dịch của tháng 12 trong file mẫu và một dòng tổng: 70.000 đồng.

— Nó đọc thẳng file CSV ạ? — Lan hỏi. — Không cần mở Excel?

— Không cần. Ba mươi tám file thì vẫn mười lăm dòng này, thêm một vòng lặp qua các file.

Anh Bảo đi ngang, cầm cốc cà phê, dừng lại nhìn.

— Lại Python. Hệ thống thanh toán bên anh viết bằng Java, chạy mười năm chưa sập lần nào. Python chậm, lại còn cái GIL gì đó. Sao không dạy em ấy Java cho chắc?

Anh Quân không cãi. Anh quay sang Lan:

— Câu hỏi của anh Bảo đáng để trả lời nghiêm túc. Python chậm hơn Java khi chạy vòng lặp tính toán, đúng. Có GIL, đúng. Nhưng em cần gì trước: một chương trình chạy nhanh nhất, hay một chương trình đúng, làm xong trong buổi sáng, mà chị Hà đọc cũng hiểu? Mà hôm nay "chậm" là bao nhiêu? Đọc một file vài nghìn dòng thì Python hay Java đều xong trước khi em kịp chớp mắt.

— Thế khi nào thì chậm thật? — Lan hỏi.

— Khi nào đo được thì biết. — Anh Quân cười. — Đó là bài học đầu tiên. Bài thứ hai: trước khi học một ngôn ngữ, hãy biết nó từ đâu ra. Python không sinh ra để làm AI hay làm web. Nó sinh ra từ một kỳ nghỉ Giáng sinh.

## Kiến thức

### 1. Từ một dự án nghỉ lễ năm 1989

Tháng 12/1989, Guido van Rossum, một lập trình viên ở viện nghiên cứu CWI (Amsterdam, Hà Lan), tìm một dự án "cho vui" để làm trong tuần lễ Giáng sinh. Ông từng làm trong nhóm phát triển ABC, một ngôn ngữ dạy học có cú pháp rất sạch nhưng khó mở rộng, và đang làm cho dự án hệ điều hành phân tán Amoeba, nơi người ta cần một thứ ở giữa: dễ viết như shell script nhưng mạnh như C. Ông chọn viết một trình thông dịch mới, đặt tên tạm là Python, theo tên chương trình hài *Monty Python's Flying Circus* mà ông yêu thích. Con trăn trên logo đến sau. Guido kể lại chuyện này trong [lời tựa cho cuốn *Programming Python* (1996)](https://www.python.org/doc/essays/foreword/) và trong [Python FAQ](https://docs.python.org/3/faq/general.html#why-was-python-created-in-the-first-place).

Tháng 2/1991, Guido đưa mã nguồn lên Usenet. Ngay từ bản đầu, Python đã có những thứ bạn sẽ dùng trong chương 3 đến chương 7: lớp có kế thừa, xử lý ngoại lệ, hàm, và các kiểu `list`, `dict`, `str`. Thụt lề làm cú pháp, thứ gây tranh cãi nhất cho người mới nhìn Python, được thừa hưởng từ ABC.

Bảng dưới đây chỉ giữ lại những mốc có ảnh hưởng tới cách bạn học và dùng Python hôm nay:

| Mốc | Điều gì xảy ra | Vì sao bạn nên biết |
|---|---|---|
| 1991 | Bản công khai đầu tiên | Triết lý "dễ đọc" có từ đầu, không phải thêm vào sau |
| 2000 | Python 2.0: list comprehension, bộ thu gom rác cho vòng tham chiếu | Nhiều thói quen viết code "kiểu Python" bắt đầu từ đây |
| 2008 | Python 3.0: `print()` thành hàm, tách hẳn `str` (văn bản) và `bytes` (dữ liệu nhị phân) | Phá vỡ tương thích có chủ đích. Chương 4 sẽ cho thấy vì sao điều này đáng giá. [Ghi chú 3.0](https://docs.python.org/3/whatsnew/3.0.html) |
| 2018 | Guido rời vai trò "BDFL" | Python chuyển sang mô hình quản trị tập thể |
| 2020 | Python 2 hết hỗ trợ (1/1/2020) | Gặp `print "hello"` trong tài liệu là gặp tài liệu cũ. [PSF: Sunsetting Python 2](https://www.python.org/doc/sunset-python-2/) |
| 2022 | Python 3.11: dự án Faster CPython | Nhóm CPython báo trung bình nhanh hơn 25% so với 3.10 trên bộ pyperformance. [Ghi chú 3.11](https://docs.python.org/3.11/whatsnew/3.11.html#faster-cpython) |
| 2024–2025 | 3.13: free-threading và JIT thử nghiệm; 3.14: free-threading được hỗ trợ chính thức, t-string | Hai giới hạn lâu đời nhất của CPython bắt đầu được gỡ |
| 10/2026 | Python 3.15: `lazy import`, `frozendict`, `sentinel`, UTF-8 mặc định | Phiên bản của cuốn sách này |

Cuộc chuyển từ Python 2 sang 3 là bài học mà cộng đồng Python nhắc lại mỗi khi có ai đề xuất thay đổi lớn. Python 3.0 ra năm 2008, nhưng phải mười hai năm sau Python 2 mới chính thức dừng. Trong khoảng đó, các thư viện phải duy trì code chạy được trên cả hai bản, và người mới học thường không biết mình đang đọc tài liệu của bản nào. Lý do chính là Python 3 sửa một lỗi thiết kế sâu: Python 2 để lẫn văn bản và byte, nên chương trình chạy đúng với tiếng Anh nhưng hỏng khi gặp tiếng Việt, tiếng Nhật. Sửa lỗi đó không thể làm mà giữ nguyên tương thích. Kết quả là từ đó tới nay, Python tiến hóa rất thận trọng: tính năng cũ bị loại bỏ phải qua thời gian cảnh báo nhiều phiên bản, và không có kế hoạch nào cho một "Python 4" phá vỡ tương thích kiểu đó.

### 2. Zen of Python: triết lý viết thành văn

Năm 1999, Tim Peters, một trong những người đóng góp lâu năm nhất cho CPython, tóm tắt triết lý thiết kế của Python thành 19 câu cách ngôn. Sau này chúng được ghi lại thành [PEP 20](https://peps.python.org/pep-0020/) và được giấu ngay trong trình thông dịch: gõ `import this` là thấy. Ví dụ dưới đây đọc Zen như một dữ liệu và in ra những câu mà anh Quân dán trên bảng trắng của nhóm.

{{py:chapter-01/zen_cua_python}}

{{out:chapter-01/zen_cua_python}}

Đừng đọc các câu này như khẩu hiệu. Mỗi câu là một quyết định thiết kế cụ thể mà bạn sẽ gặp lại trong sách.

"Explicit is better than implicit" (tường minh tốt hơn ngầm định) là lý do Python bắt bạn viết `self` trong mọi phương thức, là lý do `"45" + 5` báo lỗi thay vì tự đổi kiểu như JavaScript. Chương 3 sẽ cho bạn thấy điều này cứu bạn khỏi bao nhiêu lỗi tính tiền.

"Readability counts" (khả năng đọc là quan trọng) là lý do Python dùng thụt lề làm cú pháp: code được đọc nhiều hơn được viết, nên hình dáng của code phải phản ánh đúng cấu trúc logic. Nó cũng là lý do có [PEP 8](https://peps.python.org/pep-0008/), hướng dẫn phong cách mà gần như mọi dự án Python tuân theo.

"Errors should never pass silently" (lỗi không bao giờ được trôi qua im lặng) là lý do Python ném ngoại lệ khi đọc sai bảng mã ký tự, thay vì lặng lẽ in ra chữ rác. Chương 10 xây cả một chương quanh câu này.

"In the face of ambiguity, refuse the temptation to guess" (khi mơ hồ, đừng đoán) là lý do `1 < "2"` báo lỗi trong Python 3, trong khi Python 2 lại vui vẻ trả về một kết quả mà chẳng ai đoán được.

### 3. Python, CPython và những bản hiện thực khác

Khi ai đó nói "Python", họ có thể đang nói về hai thứ khác nhau. **Python là một ngôn ngữ**: tập hợp các quy tắc về cú pháp và ý nghĩa, được mô tả trong [tài liệu tham chiếu ngôn ngữ](https://docs.python.org/3/reference/index.html). **CPython là một chương trình** viết bằng C, đọc code Python và thực thi nó. CPython là bản hiện thực gốc, do chính nhóm phát triển Python duy trì, và là thứ bạn tải về từ python.org hoặc cài bằng uv. Khi sách nói "bên dưới Python làm gì", gần như luôn là "bên dưới CPython làm gì".

Ví dụ sau hỏi thẳng trình thông dịch xem nó là ai:

{{py:chapter-01/thong_tin_trinh_thong_dich}}

{{out:chapter-01/thong_tin_trinh_thong_dich}}

Kết quả trên máy tác giả cho thấy ba điều sẽ theo chúng ta suốt cuốn sách. Đây là CPython 3.15.2. GIL đang bật, tức chỉ một luồng chạy bytecode Python tại một thời điểm (mục 6 và chương 19). Bản build này không có JIT, nên mọi lệnh đều đi qua trình thông dịch. Dòng `cache_tag` giải thích những file `.pyc` mang tên kiểu `tong_doanh_thu.cpython-315.pyc` mà bạn sẽ thấy trong thư mục `__pycache__`: đó là bytecode CPython đã biên dịch sẵn, gắn với đúng phiên bản 3.15.

Ngoài CPython còn có những bản hiện thực khác, mỗi bản giải một bài toán riêng:

| Bản hiện thực | Viết bằng | Dùng khi nào |
|---|---|---|
| [CPython](https://github.com/python/cpython) | C | Mặc định. Mọi thư viện đều hỗ trợ |
| [PyPy](https://pypy.org/) | RPython (một tập con của Python) | Có JIT, thường nhanh hơn nhiều với code thuần Python chạy lâu. Tương thích kém hơn với thư viện viết bằng C |
| [MicroPython](https://micropython.org/) | C | Chạy trên vi điều khiển với vài trăm KB bộ nhớ |
| [GraalPy](https://www.graalvm.org/python/) | Java (GraalVM) | Nhúng Python vào ứng dụng JVM |
| Pyodide | CPython biên dịch sang WebAssembly | Chạy Python trong trình duyệt |

Các bản này thường đi sau CPython một vài phiên bản ngôn ngữ. Lý do sâu xa khiến CPython gần như độc chiếm là **C API**: numpy, PyTorch và hàng nghìn thư viện khác viết phần lõi bằng C, C++ hoặc Rust, gắn vào CPython qua giao diện lập trình C của nó. Một bản hiện thực khác muốn chạy được các thư viện đó phải giả lập lại C API, việc vừa khó vừa chậm. Đây là con dao hai lưỡi: C API là lý do hệ sinh thái Python giàu như vậy, nhưng cũng là lý do CPython rất khó thay đổi những thứ như GIL hay cách quản lý bộ nhớ.

### 4. PEP và ai quyết định tương lai của Python

Python thay đổi qua các **PEP** (Python Enhancement Proposal, đề xuất cải tiến Python). Theo [PEP 1](https://peps.python.org/pep-0001/), PEP là tài liệu thiết kế mô tả một tính năng mới, một quy trình hay một nguyên tắc, kèm lý do và thảo luận về các phương án đã cân nhắc. Bạn sẽ gặp số PEP khắp cuốn sách: PEP 8 về phong cách, PEP 20 là Zen, PEP 484 mở đầu type hint, PEP 703 bỏ GIL. Thói quen tốt của người làm Python lâu năm là khi gặp một tính năng lạ, đọc PEP của nó. Phần "Rationale" và "Rejected ideas" thường dạy nhiều hơn tài liệu hướng dẫn, vì nó cho biết vì sao tính năng có hình dạng như vậy.

Gần ba mươi năm, người quyết định cuối cùng là Guido, với danh hiệu nửa đùa nửa thật "BDFL" (Benevolent Dictator For Life, nhà độc tài nhân từ trọn đời). Tháng 7/2018, sau cuộc tranh cãi gay gắt quanh PEP 572 (toán tử walrus `:=`, chương 5), Guido [tuyên bố rút khỏi vai trò này](https://mail.python.org/pipermail/python-committers/2018-July/005664.html). Cộng đồng chọn mô hình quản trị mới mô tả trong [PEP 13](https://peps.python.org/pep-0013/): một **Hội đồng chỉ đạo** (Steering Council) năm người, do các core developer bầu lại sau mỗi phiên bản lớn. Hội đồng chấp nhận hoặc từ chối PEP, thường sau thảo luận công khai trên [diễn đàn discuss.python.org](https://discuss.python.org/).

Cùng với PEP là **nhịp phát hành**. Theo [PEP 602](https://peps.python.org/pep-0602/), từ Python 3.9 mỗi năm có một phiên bản tính năng mới, ra vào tháng 10. Từ Python 3.13, mỗi phiên bản được sửa lỗi đầy đủ trong 2 năm, sau đó chỉ vá bảo mật thêm 3 năm, tổng cộng 5 năm. Lịch cụ thể của từng phiên bản nằm trong một PEP riêng; với 3.15 là [PEP 790](https://peps.python.org/pep-0790/).

Hệ quả thực tế: lúc nào cũng có khoảng năm phiên bản Python 3 còn được hỗ trợ. Bạn không cần nâng cấp ngay khi có bản mới, nhưng một phiên bản hết hạn vá bảo mật là rủi ro mà anh Bảo sẽ hỏi tới. Hãy thử bản mới trong môi trường riêng, chạy test, rồi mới nâng.

> **Lưu ý:** các bản "3.15.1", "3.15.2" là bản vá lỗi. Chúng không thêm tính năng ngôn ngữ, nên code viết cho 3.15.0 chạy được trên 3.15.2. Thứ cần chú ý là phiên bản tính năng: 3.14 hay 3.15.

### 5. Python phổ biến đến đâu, và đo bằng gì?

"Python là ngôn ngữ phổ biến nhất thế giới" là câu bạn sẽ đọc ở khắp nơi. Nó vừa đúng vừa sai, tùy bạn đo bằng thước nào. Ba nguồn dưới đây đo ba thứ khác nhau. Số liệu chốt ngày 10/12/2026.

**Khảo sát lập trình viên của Stack Overflow** hỏi người trả lời đã dùng ngôn ngữ nào trong năm qua. Theo [bảng dữ liệu 2026](https://survey.stackoverflow.co/2026/technology/data/languages), 58,0% người trả lời câu hỏi này (8.184 trên 14.099) đã dùng Python, xếp thứ 4 sau JavaScript (62,0%), SQL (58,4%) và HTML/CSS (58,2%). Theo [chuỗi số liệu 2017–2026](https://survey.stackoverflow.co/2026/technology/data/languages-timeseries) của cùng khảo sát, tỉ lệ này đi từ 31,7% năm 2017 lên 51,0% năm 2024, nhảy lên 57,9% năm 2025, rồi gần như đi ngang. Câu hỏi cho chọn nhiều đáp án, nên các tỉ lệ không cộng lại thành 100%. Đây cũng là những người tự nguyện trả lời khảo sát, không phải mẫu đại diện cho mọi lập trình viên.

**GitHub Octoverse** đếm tài khoản có hoạt động đóng góp, theo ngôn ngữ chính của kho mã. Python vươn lên số 1 trong báo cáo năm 2024. Theo [Octoverse 2026](https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/), thứ tự năm 2025 giữ nguyên trong năm 2026: TypeScript thứ nhất, Python thứ hai, JavaScript thứ ba. Python vẫn tăng thêm 3,23 triệu người đóng góp hằng tháng, chỉ là TypeScript tăng nhanh hơn (3,62 triệu). Một ngôn ngữ có thể tăng về số người dùng nhưng tụt hạng nếu đối thủ tăng nhanh hơn.

**Chỉ số TIOBE** đo mức độ được nhắc tới trên công cụ tìm kiếm và các trang web. Theo [TIOBE tháng 12/2026](https://www.tiobe.com/tiobe-index/), Python đứng thứ nhất với 22,49%, giảm 1,15 điểm phần trăm so với cùng kỳ năm trước. Hạng trung bình theo năm của Python trên bảng này đi từ thứ 20 năm 2001, lên thứ 8 năm 2006, thứ 5 năm 2016, thứ 2 năm 2021 và thứ 1 năm 2026. Con số 22,49% không có nghĩa một phần năm lập trình viên dùng Python, cũng không có nghĩa một phần năm mã nguồn trên thế giới là Python.

Kết luận hợp lý từ ba nguồn: Python nằm trong nhóm vài ngôn ngữ được dùng rộng rãi nhất, và đã tăng trưởng liên tục suốt một thập kỷ. Kết luận không hợp lý: lấy trung bình ba con số, hay dùng một bảng xếp hạng để quyết định dự án của bạn nên viết bằng gì.

### 6. Vì sao Python thắng trong AI và khoa học dữ liệu

Python không được thiết kế cho AI. Nó thắng vì một chuỗi lựa chọn hợp lý kéo dài hai mươi năm, và vì một mô hình mà anh Quân gọi là "Python điều phối, C làm việc nặng".

Từ cuối thập niên 1990, các nhà khoa học đã dùng Python làm "keo dán" cho các thư viện tính toán viết bằng C và Fortran. Thư viện mảng Numeric, rồi NumPy (2006), cho phép viết `a + b` với hai mảng một triệu phần tử: Python chỉ phát lệnh một lần, còn vòng lặp thật chạy trong mã C đã biên dịch. Bài báo [*Array programming with NumPy* trên tạp chí Nature (2020)](https://www.nature.com/articles/s41586-020-2649-2) mô tả NumPy là nền móng mà SciPy, pandas, scikit-learn và nhiều thư viện khoa học khác dựng lên. Khi học sâu bùng nổ trong thập niên 2010, các framework như TensorFlow và PyTorch chọn Python làm giao diện chính vì người dùng của họ, tức các nhà nghiên cứu, đã ở sẵn đó.

Ví dụ sau cho thấy mô hình này bằng con số. Cộng một triệu số nguyên theo ba cách: vòng lặp Python thuần, hàm `sum()` có sẵn (viết bằng C), và numpy.

{{py:chapter-01/so_sanh_vong_lap_va_sum}}

{{out:chapter-01/so_sanh_vong_lap_va_sum}}

Cả ba cho cùng kết quả. Trên máy tác giả, vòng lặp thuần Python chậm hơn numpy vài chục lần, còn `sum()` nằm ở giữa, chậm hơn numpy khoảng một chục lần; tỉ lệ chính xác nằm ở khung kết quả và dao động giữa các lần chạy. Máy bạn sẽ cho tỉ lệ khác, nhưng thứ tự gần như chắc chắn giữ nguyên. Đây là toàn bộ câu chuyện "Python chậm" thu nhỏ: mỗi lượt của vòng lặp `for` trong Python phải đọc bytecode, kiểm tra kiểu của `v` và `total`, tạo một đối tượng số nguyên mới. numpy làm cùng phép cộng trên một mảng số 64 bit nằm liền nhau trong bộ nhớ, bằng một vòng lặp C mà CPU có thể chạy với lệnh vector. Code của người dùng vẫn chỉ là một dòng Python.

> **Góc AI:** khi bạn huấn luyện một mô hình bằng PyTorch, phần lớn thời gian GPU chạy các kernel viết bằng CUDA hoặc C++. Python quyết định *chạy kernel nào, theo thứ tự nào*. Vì thế Python chậm thường không phải nút thắt, trừ khi bạn vô tình viết vòng lặp Python qua từng phần tử của tensor. Phần 5 đi sâu vào chủ đề này.

Lý do thứ hai ít được nhắc hơn: Python dễ đọc đối với người không phải lập trình viên chuyên nghiệp. Nhà thống kê, nhà sinh học, kỹ sư tài chính, và giờ là cả các mô hình ngôn ngữ lớn, đều viết Python tốt. Khi một AI agent cần sinh code để trả lời câu hỏi "tháng này bán được bao nhiêu", nó gần như luôn sinh Python. Đó là chủ đề của chương 28.

### 7. Mặt trái: tốc độ, GIL, packaging

Một cuốn sách chỉ khen ngôn ngữ của mình là cuốn sách quảng cáo. Anh Bảo nói đúng ba điều, và bạn nên biết chúng từ chương đầu.

**Tốc độ.** CPython là trình thông dịch. Code thuần Python thường chậm hơn code tương đương viết bằng C, Rust, Go hay Java hàng chục lần, như ví dụ trên vừa cho thấy. Từ Python 3.11, dự án Faster CPython đã cải thiện đáng kể tốc độ trình thông dịch (mục 1), và JIT thử nghiệm từ 3.13 ([PEP 744](https://peps.python.org/pep-0744/)) hứa hẹn thêm. Nhưng khoảng cách vẫn còn. Cách xử lý của người làm Python chuyên nghiệp là **đo trước, tối ưu sau**: tìm đúng chỗ nóng bằng profiler, sửa thuật toán, dùng thư viện viết bằng C, và chỉ khi đó mới viết lại phần nóng bằng ngôn ngữ khác. Chương 21 dành trọn cho việc này.

**GIL.** GIL (Global Interpreter Lock) là một khóa toàn cục trong CPython: tại mỗi thời điểm, chỉ một luồng được chạy bytecode Python. Nó làm cho CPython đơn giản và an toàn hơn, nhưng cũng có nghĩa là chạy bốn luồng tính toán trên máy tám nhân không nhanh hơn một luồng. Từ Python 3.13 có bản build không có GIL ("free-threaded", [PEP 703](https://peps.python.org/pep-0703/)). Từ 3.14, bản này được hỗ trợ chính thức ([PEP 779](https://peps.python.org/pep-0779/)), nhưng vẫn là bản cài riêng (`python3.15t`), và không phải thư viện nào cũng đã sẵn sàng. Bản mặc định bạn cài vẫn có GIL, như output ở mục 3 cho thấy. Chương 19 sẽ đo xem free-threading thay đổi được gì.

**Packaging.** Đóng gói và cài đặt thư viện là chỗ Python bị chê nhiều nhất trong hai mươi năm. Có quá nhiều công cụ: `setup.py`, `pip`, `virtualenv`, `conda`, `pipenv`, `poetry`, mỗi cái giải một phần bài toán, và hướng dẫn trên mạng thì mỗi bài một kiểu. Lỗi kinh điển "máy em chạy được" thường bắt nguồn từ việc cài thư viện vào nhầm bản Python. Tình hình đã tốt lên nhiều: `pyproject.toml` trở thành chuẩn chung, lockfile chuẩn đã có PEP, và uv gom nhiều công cụ thành một. Chương 2 và chương 23 sẽ giúp bạn đi đường ngắn nhất.

Người đến từ Java hay Rust sẽ thấy thêm mặt trái thứ tư: **kiểu chỉ được kiểm tra lúc chạy**. Type hint và mypy (chương 14) bù lại phần lớn, nhưng chúng là tùy chọn.

Vậy, nên dùng Python khi nào? Khi tốc độ viết và đọc code quan trọng hơn tốc độ chạy từng vòng lặp; khi bạn cần hệ sinh thái dữ liệu và AI; khi chương trình chủ yếu chờ file, mạng, cơ sở dữ liệu. Nên cân nhắc ngôn ngữ khác khi: bạn cần độ trễ tính bằng micro giây, phần mềm nhúng có bộ nhớ rất nhỏ, một ứng dụng di động, hay khi cả tổ chức đã chuẩn hóa trên JVM và có sẵn mọi công cụ vận hành cho nó. Câu trả lời của anh Quân cho anh Bảo không phải "Python tốt hơn Java", mà là "Python hợp với bài toán này hơn".

### 8. Script đầu tiên của Lan

Quay lại mười lăm dòng anh Quân đã gõ. Đây là nguyên văn, đọc file `code/data/sales.csv` dùng chung cho cả sách:

{{py:chapter-01/tong_doanh_thu_dau_tien}}

{{out:chapter-01/tong_doanh_thu_dau_tien}}

Bạn chưa cần hiểu từng dòng. Chỉ cần để ý vài điều. Không có khai báo kiểu cho `total`. Thư viện `csv` có sẵn tự xử lý ô `"Vở, bút"` có dấu phẩy nằm trong ngoặc kép, thứ mà Lan sẽ làm hỏng nếu tự tách bằng dấu phẩy. Giao dịch A003 ngày 01/01/2027 bị loại vì không thuộc tháng 12. Và tổng 70.000 đồng là đúng với dữ liệu. Chương 2 sẽ giúp bạn chạy được nó trên máy mình. Chương 3 và 4 giải thích `int` và chuỗi. Chương 12 trở lại với `csv` một cách nghiêm túc.

## Góc chuyên sâu: một dòng Python đi qua những đâu

Anh Quân hay hỏi "bên dưới nó làm gì?". Ta hãy trả lời câu đó cho dòng đơn giản nhất trong script của Lan: `total = total + amount`. Khi bạn chạy `python tong_doanh_thu.py`, CPython không đọc rồi thực thi từng dòng chữ như nhiều người tưởng. Nó đi qua bốn chặng:

```text
mã nguồn (.py)
   │  tokenizer: cắt chuỗi ký tự thành token
   ▼
token: NAME 'total', OP '=', NAME 'total', OP '+', NAME 'amount'
   │  parser (PEG, từ 3.9): dựng cây cú pháp
   ▼
AST: Assign(targets=[Name 'total'], value=BinOp(Name 'total', Add, Name 'amount'))
   │  compiler: sinh bytecode, tối ưu nhỏ
   ▼
bytecode (đối tượng code, lưu vào __pycache__/*.pyc)
   │  vòng lặp thông dịch (ceval.c): đọc từng lệnh, thực thi
   ▼
kết quả
```

Thư viện chuẩn cho phép nhìn vào từng chặng: `tokenize` cho token, `ast` cho cây cú pháp, `dis` cho bytecode.

{{py:chapter-01/dis_tu_ma_nguon_den_bytecode}}

{{out:chapter-01/dis_tu_ma_nguon_den_bytecode}}

Hãy đọc kỹ phần bytecode. Phép gán ba từ trở thành bốn lệnh máy ảo (ví dụ đã lọc đi `RESUME`, lệnh đánh dấu đầu hàm). `LOAD_FAST_BORROW_LOAD_FAST_BORROW` đẩy hai biến cục bộ lên ngăn xếp của máy ảo trong một lệnh gộp. Hậu tố `BORROW` nghĩa là "mượn" tham chiếu mà không tăng bộ đếm tham chiếu, một tối ưu của các bản CPython gần đây. `BINARY_OP +` lấy hai giá trị ra, cộng, đẩy kết quả vào. `STORE_FAST` gán kết quả cho `total`. Biến cục bộ được truy cập bằng chỉ số trong một mảng cố định (`FAST`), không phải tra từ điển theo tên. Đó là lý do code đặt trong hàm thường chạy nhanh hơn code đặt ở cấp module.

Còn `BINARY_OP` thực sự làm gì? Nó không biết trước `total` là số nguyên, số thực hay chuỗi. Mỗi lần chạy, nó phải nhìn kiểu của hai đối tượng rồi mới chọn cách cộng. Đây chính là cái giá của kiểu động, và là lý do vòng lặp thuần Python ở mục 6 chậm. Từ Python 3.11, CPython có **trình thông dịch tự chuyên biệt hóa** ([PEP 659](https://peps.python.org/pep-0659/)): sau vài lần chạy, nếu thấy `BINARY_OP` luôn gặp hai số nguyên, nó tự thay lệnh đó bằng phiên bản chuyên cho số nguyên, bỏ qua bước kiểm tra tổng quát. Bạn có thể thấy các lệnh chuyên biệt bằng `dis.dis(add, adaptive=True)` sau khi gọi hàm vài chục lần. Đây là nguồn gốc chính của mức tăng tốc ở Python 3.11. JIT ở 3.13 trở đi đi thêm một bước: dịch chuỗi lệnh đã chuyên biệt thành mã máy.

Một chi tiết vui để kết thúc: module `this` mà ta import ở mục 2 tự nó là một trò đùa về Zen. Mã nguồn của nó không chứa Zen dưới dạng chữ thường, mà dưới dạng mã hóa ROT13 (dịch mỗi chữ cái đi 13 vị trí), cùng một đoạn code giải mã cố tình viết khó đọc. Một file vi phạm "Beautiful is better than ugly" để in ra chính câu đó.

{{py:chapter-01/zen_ma_hoa_rot13}}

{{out:chapter-01/zen_ma_hoa_rot13}}

Bài học thật sự: thư viện chuẩn là mã nguồn mở, phần lớn viết bằng Python. Muốn biết `csv.DictReader` hay `this` làm gì, bạn mở file của nó ra đọc. Gõ `import csv; print(csv.__file__)` để biết file nằm ở đâu.

## Lỗi thường gặp

**Học theo tài liệu Python 2.** Dấu hiệu nhận biết: `print "xin chao"` không có ngoặc, `raw_input()`, `xrange()`, `u"chuỗi"` khắp nơi, `except Exception, e:`. Những tài liệu đó đã cũ ít nhất sáu năm. Hãy kiểm tra phiên bản trước khi học theo bất kỳ hướng dẫn nào.

**Đồng nhất Python với CPython.** "Python có GIL" là cách nói tắt. Chính xác là "CPython bản mặc định có GIL". PyPy có GIL riêng, bản free-threaded của CPython không có. Khi đọc một benchmark "Python chậm/nhanh", hãy hỏi đó là bản hiện thực nào, phiên bản nào, đo cái gì.

**Kết luận về tốc độ từ một lần bấm giờ.** Chạy `python script.py` một lần rồi so với `java Script` một lần thường chỉ đo thời gian khởi động trình thông dịch hay JVM. Đo hiệu năng cần dữ liệu đại diện, lặp nhiều lần, và đo riêng phần tính toán. Ví dụ ở mục 6 lấy lần nhanh nhất trong năm lượt vì lý do đó.

## Bài tập

1. Gõ `import this` trong REPL (chương 2 chỉ cách mở REPL). Chọn hai câu trong Zen mà bạn thấy khó hiểu nhất, và viết lại bằng tiếng Việt theo cách hiểu của bạn. Quay lại hai câu đó sau khi đọc xong Phần 2.
2. Mở [PEP 602](https://peps.python.org/pep-0602/) và trả lời: Python 3.15 sẽ hết hạn vá bảo mật vào năm nào? Còn Python 3.11? Dự án ở công ty bạn (hoặc một dự án mã nguồn mở bạn thích) đang dùng phiên bản nào, có còn được hỗ trợ không?
3. Sửa `so_sanh_vong_lap_va_sum.py` để N lần lượt là 1.000, 100.000 và 10.000.000. Tỉ lệ giữa vòng lặp và numpy thay đổi thế nào khi N nhỏ? Vì sao với N rất nhỏ, numpy có thể không còn nhanh nhất? (Gợi ý: chi phí cố định của mỗi lời gọi.)
4. Dùng `dis.dis` xem bytecode của hai hàm: một hàm `return a * b + c` và một hàm `return a if a > b else b`. Đoán ý nghĩa từng lệnh trước khi tra [tài liệu module `dis`](https://docs.python.org/3/library/dis.html).
5. Viết khoảng 200 từ trả lời anh Bảo: với một bài toán cụ thể của bạn, chọn Python hay ngôn ngữ khác, vì sao? Nêu ít nhất một mặt trái.
6. **Thử thách.** Trong `dis_tu_ma_nguon_den_bytecode.py`, gọi `add(1, 2)` khoảng 100 lần rồi in `dis.dis(add, adaptive=True)`. Lệnh `BINARY_OP` đã thành lệnh gì? Giờ gọi thêm `add(1.5, 2.5)` nhiều lần và xem lại. Giải thích điều bạn thấy bằng cơ chế ở Góc chuyên sâu.

## Tóm tắt

- Python ra đời từ dự án nghỉ lễ của Guido van Rossum tháng 12/1989, công bố năm 1991. Python 3 (2008) phá vỡ tương thích để tách `str` và `bytes`. Python 2 hết hỗ trợ từ 2020.
- Zen of Python (PEP 20) là bộ nguyên tắc thiết kế cụ thể: tường minh, dễ đọc, không im lặng trước lỗi, không đoán khi mơ hồ.
- Python là ngôn ngữ; CPython là bản hiện thực chuẩn, viết bằng C. C API của CPython là nền của hệ sinh thái thư viện, đồng thời là lý do CPython khó thay đổi.
- Ngôn ngữ phát triển qua PEP. Từ 2019, Hội đồng chỉ đạo năm người (PEP 13) ra quyết định. Mỗi tháng 10 có một phiên bản mới (PEP 602), được hỗ trợ tổng cộng 5 năm.
- Python nằm trong nhóm ngôn ngữ phổ biến nhất theo cả Stack Overflow, GitHub và TIOBE, nhưng mỗi nguồn đo một thứ khác nhau.
- Python thắng trong AI và dữ liệu nhờ mô hình "Python điều phối, C làm việc nặng". Mặt trái là tốc độ code thuần Python, GIL, packaging phức tạp, và kiểm tra kiểu lúc chạy.
- Bên dưới, CPython biến mã nguồn thành token, AST, bytecode, rồi thực thi trong vòng lặp thông dịch có khả năng tự chuyên biệt hóa.

Chương tiếp theo, Lan cài Python 3.15 lên máy mình, và học cách để "máy em chạy được" cũng là "máy anh chạy được".
