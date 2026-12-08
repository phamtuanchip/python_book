# Lập trình Python: Từ cơ bản đến thực chiến

**Bản 0.1 · Tiếng Việt · Python 3.11+**

## Lời mở đầu

Thứ Hai, Lan nhận hai tệp CSV từ một cửa hàng. Một tệp có tiếng Việt, một tệp có dòng tiền trống. Quản lý hỏi: “Tháng này bán được bao nhiêu?”. Nếu nhập một tệp hai lần, doanh thu bỗng tăng gấp đôi. Ta đi theo Lan từ một phép cộng tới một chương trình biết kiểm tra dữ liệu, chống nhập trùng và lập báo cáo. Cửa hàng và dữ liệu đều hư cấu. Dự án dùng để học, không thay thế phần mềm kế toán.

Cuốn sách dành cho người mới và lập trình viên chuyển từ Java hoặc JavaScript. Nếu đã viết ứng dụng, có thể đi thẳng tới chương 14 rồi quay lại các chương giải thích từng quyết định. Mã chạy ngoại tuyến và chỉ dùng thư viện chuẩn.

**Mục lục:** 00 Lịch sử, tốc độ và so sánh ngôn ngữ · 01 Môi trường · 02 Kiểu và tiền · 03 Cấu trúc dữ liệu · 04 Vòng lặp · 05 Hàm · 06 Mô-đun và lớp dữ liệu · 07 CSV/JSON · 08 Ngoại lệ · 09 Iterator và composition · 10 Kiểm thử · 11 SQLite · 12 CLI, packaging và API · 13 Đồng thời và hiệu năng · 14 Dự án Sổ nhỏ · 15 Vận hành và AI · Phụ lục lời giải.


## Chương 00. Trước khi viết dòng đầu tiên

Bạn không cần học thuộc cú pháp. Hãy nhìn bốn bước: nhận dữ liệu, kiểm tra, tính, rồi trình bày. Đọc một đoạn mã bằng cách chỉ tay vào từng dòng và hỏi tên nào vừa xuất hiện, đối tượng nào đổi, kết quả đang ở đâu.

![Từ file .py qua trình thông dịch tới kết quả](images/first-run.svg)

**Terminal** là nơi gõ lệnh như `python code/ch01.py`. **Editor** là nơi viết và lưu source. **Interpreter** là chương trình đọc và thực thi Python. Nếu terminal báo không tìm được file, kiểm tra thư mục hiện tại trước (`Get-Location` hoặc `pwd`). Nếu bắt đầu thấy dấu `>>>`, bạn đã vào phiên tương tác Python; thử `2 + 3`, sau đó gõ `exit()` để trở về terminal. Đừng gõ lệnh PowerShell sau dấu `>>>`.

### Python ra đời để làm gì?

Cuối năm 1989, Guido van Rossum bắt đầu viết Python khi làm việc tại CWI ở Hà Lan. Ông đã làm với ngôn ngữ ABC và muốn có một ngôn ngữ thuận tiện để viết công cụ cho hệ điều hành phân tán Amoeba. Tháng 2/1991, ông đưa Python lên Usenet. Tên gọi đến từ chương trình hài Monty Python, không phải con trăn. [Lời kể của Guido trong Python FAQ](https://docs.python.org/3/faq/general.html#why-was-python-created-in-the-first-place).

| Mốc | Điều đáng nhớ với người học |
|---|---|
| **1989–1991: từ công cụ nội bộ đến mã công khai** | Nhu cầu ban đầu là diễn đạt công việc tự động hóa rõ ràng, không phải xây ngôn ngữ riêng cho AI. |
| **2008: Python 3.0** | Chấp nhận thay đổi không tương thích để sửa thiết kế cũ. Ví dụ dễ thấy: `print()` là hàm và văn bản `str` được phân biệt với dữ liệu nhị phân `bytes`. [Ghi chú Python 3.0](https://docs.python.org/3/whatsnew/3.0.html). |
| **2020: Python 2 hết hỗ trợ** | Python 2 và 3 đã tồn tại song song nhiều năm. Nếu thấy bài hướng dẫn còn `print "hello"`, đừng dùng nó để cài môi trường mới. [Python Software Foundation: Sunsetting Python 2](https://www.python.org/doc/sunset-python-2/). |
| **Từ Python 3.9: nhịp phát hành hằng năm** | Theo [PEP 602](https://peps.python.org/pep-0602/), bản tính năng của CPython ra khoảng mỗi năm. Bản vá và vòng đời hỗ trợ là chuyện khác. Không nhất thiết nâng phiên bản ngay khi có bản mới: hãy kiểm tương thích thư viện và chạy test. |
| **2022: CPython 3.11** | Interpreter có thêm cơ chế chuyên biệt hóa một số lệnh khi đủ thông tin lúc chạy. Nhóm CPython báo trung bình nhanh hơn 25% so với 3.10 trên bộ pyperformance, với bản build GCC trên Ubuntu Linux. Con số này không dự đoán tốc độ của ứng dụng riêng. [Faster CPython](https://docs.python.org/3.11/whatsnew/3.11.html#faster-cpython). |

**Python và CPython khác gì?** Python là ngôn ngữ và các quy tắc mà mã phải tuân theo. CPython là một hiện thực của ngôn ngữ, cũng là trình thông dịch ta dùng trong sách. Nâng CPython có thể làm cùng đoạn mã chạy nhanh hơn mà không đổi cú pháp. Khi thấy bài viết nói “Python nhanh hơn”, hãy hỏi họ đang nói về ngôn ngữ, trình thông dịch hay thư viện cụ thể.

### Tốc độ nào đang được nói tới?

| Câu hỏi | Cách đo | Ví dụ với Sổ nhỏ |
|---|---|---|
| **Ngôn ngữ thay đổi nhanh không?** | Xem nhịp bản tính năng, hỗ trợ và các thay đổi không tương thích. | Quy định hỗ trợ Python 3.11 trở lên; thử bản mới trong môi trường riêng trước khi đổi môi trường của cả nhóm. |
| **Cộng đồng và hệ sinh thái phát triển nhanh không?** | Xem hoạt động trên một nền tảng và mốc thời gian cụ thể; nhìn cả sức khỏe của thư viện mình cần. | GitHub ghi nhận Python vượt JavaScript trong báo cáo 2024, còn TypeScript vượt cả hai theo thước đo contributors của GitHub vào tháng 8/2025. Đây là hai lát cắt lịch sử, không phải bảng xếp hạng mọi nơi hay tiêu chí tuyển dụng. [GitHub 2024](https://github.blog/developer-skills/githubs-top-blog-posts-of-2024/), [GitHub 2025](https://github.blog/ai-and-ml/github-copilot/why-ai-is-pushing-developers-toward-typed-languages/). |
| **Kỹ sư viết tính năng nhanh không?** | Đo từ lúc nhận yêu cầu đến lúc có bản chạy đúng, gồm sửa lỗi, review và test. | Python có sẵn CSV, JSON và SQLite, nên Lan thử được luồng nhập trước khi dựng máy chủ. Nếu đội đã có dịch vụ Java với quyền truy cập và quy trình triển khai sẵn, thêm việc vào dịch vụ đó có thể nhanh hơn mở một dịch vụ Python. |
| **Người dùng chờ lâu không?** | Đo thời gian, bộ nhớ và tải với cùng dữ liệu, máy, phiên bản và điều kiện chạy. | Nếu đọc đĩa hay ghi SQLite chiếm phần lớn thời gian, đổi ngôn ngữ có thể không giúp. Nếu profile cho thấy một vòng lặp thuần Python chiếm hầu hết CPU, lúc đó mới thử sửa thuật toán, dùng thư viện native hoặc chuyển đúng phần nóng. |

Python thường phát huy thế mạnh ở phần điều phối. Ví dụ một kỹ sư gọi phép toán tensor bằng Python, còn PyTorch giao nhiều phép tính nặng cho mã C++. GPU cũng không tự xử lý vòng lặp Python; nó chạy kernel mà thư viện gọi. Chi phí gọi quá nhiều phép toán nhỏ, chuyển dữ liệu giữa CPU và GPU, hoặc chờ đồng bộ vẫn cần đo. [PyTorch: Python và C++ frontend](https://docs.pytorch.org/cppdocs/frontend.html).

**Bài tự thử.** Ba ví dụ dưới đây đều in 70000. Đừng bấm giờ một lần rồi xếp hạng Python, Java và JavaScript: lần chạy có thể chủ yếu đo thời gian khởi động interpreter hoặc JVM. Để so thuật toán, dùng dữ liệu đại diện, đo phần tính riêng và thời gian toàn lệnh riêng, lặp nhiều lần, giữ điều kiện giống nhau.

### Python phổ biến đến đâu? Ba thước đo, ba câu trả lời

*Số liệu chốt ngày 08/12/2026. Mỗi nguồn đo một nhóm khác nhau. Không lấy trung bình hoặc ghép các số dưới đây thành thị phần toàn cầu.*

#### Tỷ lệ dùng Python trong khảo sát Stack Overflow

~~~mermaid
xychart-beta
    title "Người trả lời cho biết đã dùng Python, 2017–2026"
    x-axis ["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"]
    y-axis "% người trả lời câu hỏi" 0 --> 70
    line [31.7, 38.8, 41.7, 44.1, 48.2, 48.1, 49.3, 51.0, 57.9, 58.0]
~~~

| Năm | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dùng Python | 31,7% | 38,8% | 41,7% | 44,1% | 48,2% | 48,1% | 49,3% | 51,0% | 57,9% | 58,0% |

Trong [chuỗi số liệu Stack Overflow 2017–2026](https://survey.stackoverflow.co/2026/technology/data/languages-timeseries), Python tăng **26,3 điểm phần trăm** từ 2017 đến 2026. Tăng mạnh nhất trong hai năm gần đây là **2024 → 2025 (+6,9 điểm)**, rồi gần như đi ngang **2025 → 2026 (+0,1 điểm)**. Đây là các lần khảo sát khác nhau, không theo dõi cùng một nhóm người qua thời gian.

Năm 2026, **8.184/14.099** người trả lời câu hỏi cho biết đã dùng Python, xếp **#4** sau JavaScript (62,0%), SQL (58,4%) và HTML/CSS (58,2%). TypeScript ở 43,8%, Java 27,6%, C++ 24,3%, C 21,8% và Rust 18,0%. Câu hỏi cho chọn nhiều đáp án, nên các tỷ lệ không cộng thành 100%, cũng không phải tỷ lệ trên toàn bộ lập trình viên thế giới. [Bảng dữ liệu 2026](https://survey.stackoverflow.co/2026/technology/data/languages).

#### Vị trí của Python trong hai bảng xếp hạng

| Nguồn | Python thay đổi hạng thế nào? | Nguồn đo gì? |
|---|---|---|
| GitHub Octoverse | **#3** năm [2018](https://github.blog/news-insights/octoverse/the-state-of-the-octoverse-machine-learning/) → **#1** năm [2024](https://github.blog/jp/2024-12-17-octoverse-2024/) → **#2** năm 2025 và 2026. Năm 2026: TypeScript #1, Python #2, JavaScript #3. | Theo [phương pháp Octoverse 2026](https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/#methodology), GitHub đếm tài khoản có hoạt động theo ngôn ngữ chính của repo; một tài khoản có thể tính ở nhiều ngôn ngữ. Không đếm số dòng mã. Phạm vi và kỳ đo của báo cáo có thay đổi qua các năm. |
| [TIOBE](https://www.tiobe.com/tiobe-index/) | Hạng trung bình 12 tháng: **#20** (2001) → **#8** (2006) → **#7** (2011) → **#5** (2016) → **#2** (2021) → **#1** (2026). Riêng tháng 12/2026: **#1**, điểm chỉ số **22,49%**, giảm **1,15 điểm phần trăm** so với tháng 12/2025. | Chỉ số phổ biến dựa trên tín hiệu từ công cụ tìm kiếm và các trang web. Điểm 22,49% không phải tỷ lệ người dùng Python hay tỷ lệ mã nguồn Python. |

**Cách đọc:** Python từ #1 xuống #2 trên GitHub nhưng lượng tài khoản đóng góp hằng tháng của Python vẫn tăng thêm **3,23 triệu** từ tháng 9/2025 đến tháng 9/2026. TypeScript tăng nhiều hơn, **3,62 triệu**. Một ngôn ngữ có thể tăng về số người tham gia nhưng giảm về thứ hạng nếu đối thủ tăng nhanh hơn. [Octoverse 2026](https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/#language-choice-has-new-influence).

### Một bài toán, ba ngôn ngữ

Bài toán: lọc số tiền dương và cộng lại. Số mẫu là VND nguyên nhỏ; ba ví dụ đều phải in 70000. Khác cú pháp, cùng thuật toán: duyệt từng phần tử, kiểm tra điều kiện, cập nhật tổng. Ban đầu cứ viết vòng lặp; khi hiểu rõ hãy thử comprehension, stream hay reduce.

~~~python
# compare.py
sales = [45_000, -1, 25_000]
total = 0
for sale in sales:
    if sale > 0:
        total += sale
print(total)
~~~

~~~java
// Compare.java
public class Compare {
    public static void main(String[] args) {
        int[] sales = {45_000, -1, 25_000};
        long total = 0;
        for (int sale : sales) {
            if (sale > 0) {
                total += sale;
            }
        }
        System.out.println(total);
    }
}
~~~

~~~javascript
// compare.mjs
const sales = [45_000, -1, 25_000];
let total = 0;
for (const sale of sales) {
    if (sale > 0) {
        total += sale;
    }
}
console.log(total);
~~~

Trong Python, khối lệnh dựa vào thụt lề và `:`. Java khai báo kiểu biến và kiểm tra nhiều lỗi kiểu trước khi chạy; JavaScript và Python thường phát hiện sai kiểu lúc chạy, dù có công cụ kiểm tra tĩnh bổ sung. JavaScript `Number` có giới hạn số nguyên chính xác; Java `long` có phạm vi hữu hạn; số nguyên `int` của Python có độ chính xác tùy ý trong giới hạn tài nguyên. Ba ví dụ nhỏ không đo hiệu năng.

| Nếu đang cân nhắc | Điểm tương đồng | Dùng ngôn ngữ nào và vì sao |
|---|---|---|
| **Python và Java** | Hàm/phương thức, điều kiện, lớp, ngoại lệ, hệ sinh thái backend. | Python cho script dữ liệu và prototype ít nghi thức. Java hợp hệ thống đã chuẩn JVM, cần kiểm tra kiểu sớm và đồng bộ công cụ của nhóm. So sánh bằng benchmark đúng workload, không bằng số dòng. |
| **Python và JavaScript/TypeScript** | List/array, dict/map, hàm hạng nhất, I/O bất đồng bộ. | JavaScript là lựa chọn tự nhiên cho mã chạy trong trình duyệt; TypeScript thêm kiểm tra kiểu trước khi biên dịch sang JavaScript. Python thuận tiện cho xử lý dữ liệu và automation ngoài trình duyệt. Strict equality `===` ở JS không phải cùng ký hiệu với Python `==`. |
| **Python và C** | Cả hai có vòng lặp, hàm và mô-đun/tổ chức source. | C hữu ích khi cần ABI native, nhúng hoặc quyền kiểm soát bộ nhớ thấp tầng. Python hữu ích khi cần xử lý tệp hoặc ráp thư viện nhanh. Một ứng dụng có thể dùng Python điều phối và gọi thư viện native cho phép tính nặng. |
| **Python và Rust** | Cùng có iterator, pattern và thư viện đồ sộ, nhưng cơ chế khác nhau. | Rust hợp thành phần cần hiệu năng, kiểm soát tài nguyên và ownership được compiler kiểm tra; Python hợp thử nghiệm nhanh và xử lý nghiệp vụ thay đổi. `match` của Python không cung cấp những bảo đảm kiểu như Rust. |

**Bài thử đầu tiên:** đổi `-1` thành `10_000` và dự đoán kết quả trước khi chạy. Nếu lệch, in `sale` và `total` trong vòng lặp để thấy trạng thái sau mỗi lượt. Đừng chuyển sang ngôn ngữ khác để né một lỗi thuật toán.

## Chương 01. Chạy chương trình đầu tiên

**Mục tiêu:** chọn đúng trình thông dịch, tạo môi trường ảo, chạy một tệp. Lan ghi ba khoản bán vào chương trình trước khi đụng Excel.

Cài Python từ [python.org](https://www.python.org/downloads/). Mở PowerShell trên Windows hoặc terminal trên macOS/Linux. Chạy lệnh dưới đây ở thư mục chứa sách và mã nguồn.

~~~powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\python.exe code\ch01.py
~~~

~~~bash
python3 --version
python3 -m venv .venv
.venv/bin/python code/ch01.py
~~~

Gọi trực tiếp Python trong môi trường ảo nên không cần thay chính sách chạy script PowerShell. `-m` bảo chính interpreter đó chạy mô-đun. Khi cần cài thư viện, `python -m pip` giúp tránh gọi nhầm pip của môi trường khác. Những chương sau dùng `python` để chỉ interpreter đã chọn.

~~~python
# ch01.py
sales = [45_000, 30_000, 25_000]
print(f"Tổng hôm nay: {sum(sales):,} VND")
~~~

Kết quả: `Tổng hôm nay: 100,000 VND`. Dấu gạch dưới trong số làm mã dễ đọc; dấu phẩy đầu ra do định dạng `:,`, chưa phải định dạng tiền kiểu Việt Nam. Nếu terminal in sai dấu, kiểm tra encoding và font thay vì sửa bỏ dấu trong nguồn.

**Lỗi hay gặp.** Đặt tên tệp là `csv.py` có thể che mô-đun chuẩn `csv`. Dùng `import sys; print(sys.executable)` nếu editor và terminal chạy hai bản Python khác nhau. Dùng bốn dấu cách cho một cấp thụt lề.

**Bài tập 01.** Thêm khoản 12.500 VND và in số giao dịch.

## Chương 02. Biến, kiểu và tiền

**Mục tiêu:** phân biệt số, chuỗi và dữ liệu chưa biết. Một ô CSV có chữ `45000` chưa phải số VND trong chương trình.

![Tên biến và đối tượng](images/names.svg)

Biến là tên gắn với đối tượng. `'45' + '5'` là chuỗi `'455'`; `45 + 5` là số 50. Chuyển kiểu ở biên nhận dữ liệu, đừng rải `int(...)` trong phần tính toán. `None` là không có giá trị; `0` là một giá trị. `if not amount` gộp cả hai, nên dùng `amount is None` khi phân biệt chúng.

~~~python
# ch02.py
from decimal import Decimal, ROUND_HALF_UP

gross = Decimal("105.75")
rate = Decimal("0.075")
tax = (gross * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
print(f"{tax:.2f}")  # 7.93
print(int("45000") + 25000)  # 70000
~~~

Với số tiền VND nguyên, ta dùng `int` và ghi rõ đơn vị trong tên `amount_vnd`. Với tỷ lệ cần tính chính xác, dùng `Decimal` từ chuỗi. `Decimal(0.1)` mang theo xấp xỉ của `float`. Làm tròn từng dòng rồi cộng đôi khi khác với cộng rồi làm tròn; đây là quyết định nghiệp vụ, không phải mẹo định dạng. Xem [decimal](https://docs.python.org/3.13/library/decimal.html).

**Lỗi hay gặp.** `bool('False')` là `True` vì chuỗi không rỗng. Khi đọc tùy chọn dạng văn bản, quy định rõ giá trị nào được chấp nhận.

**Bài tập 02.** Tính 7,5% của 35,00, làm tròn hai chữ số theo `ROUND_HALF_UP`.

## Chương 03. Danh sách, từ điển và tập hợp

**Mục tiêu:** chọn cấu trúc dựa trên việc cần làm. Lan cần giữ thứ tự nguồn, tìm ID và cộng tiền theo nhóm.

![Chọn cấu trúc cho từng thao tác](images/collections.svg)

- `list` giữ thứ tự, cho phép trùng, vị trí bắt đầu từ 0.
- `tuple` nhóm vài giá trị có vị trí ý nghĩa. Tuple không đổi được phần tử trực tiếp nhưng một list nằm bên trong vẫn có thể sửa.
- `dict` ánh xạ khóa sang giá trị. Từ chối nếu ghi đè là lỗi. Dict giữ thứ tự chèn; dùng `sorted` nếu báo cáo cam kết một thứ tự khác.
- `set` tiện để kiểm tra tồn tại hoặc loại trùng; không dựa vào thứ tự duyệt set.

~~~python
# ch03.py
records = [("A1", "sach", 45000), ("A2", "but", 25000), ("A1", "sach", 45000)]
seen, totals = set(), {}
for txn_id, category, amount in records:
    if txn_id in seen:
        continue
    seen.add(txn_id)
    totals[category] = totals.get(category, 0) + amount
print(sorted(totals.items()))
~~~

Kết quả là `[('but', 25000), ('sach', 45000)]`. Đây chỉ là ví dụ về set: nếu cùng ID nhưng số tiền khác, không được bỏ dòng thứ hai một cách im lặng. Chương 11 so cả nội dung. Đừng biến list thành set trong từng vòng lặp nếu chỉ cần xây set một lần.

**Lỗi hay gặp.** `d[key]` ném `KeyError` khi thiếu khóa. `d.get(key, 0)` chỉ phù hợp khi 0 thực sự có nghĩa, không dùng để che trường bắt buộc bị thiếu.

**Bài tập 03.** Lập dict đếm số lần xuất hiện trong `['A', 'B', 'A']`.

## Chương 04. Điều kiện và vòng lặp

**Mục tiêu:** lọc nhưng không làm mất dấu dòng lỗi. Lan tách dòng hợp lệ để cộng và dòng bị loại để kiểm tra.

~~~python
# ch04.py
raw_amounts = ["45000", "", "-5", "25000"]
valid, rejected = [], []
for line_no, raw in enumerate(raw_amounts, start=2):
    value = raw.strip()
    if not value.isascii() or not value.isdecimal():
        rejected.append(line_no)
        continue
    amount = int(value)
    if amount <= 0:
        rejected.append(line_no)
    else:
        valid.append(amount)
print(sum(valid), rejected)  # 70000 [3, 4]
~~~

`enumerate` cho cả chỉ số và giá trị; bắt đầu từ 2 vì giả định dòng 1 là header. Đây là ví dụ trên list, không phải cách đếm dòng thật của CSV nhiều dòng. Dùng `continue` khi đã xử lý xong một trường hợp; `break` dừng cả vòng. Comprehension hợp với phép lọc ngắn; nếu cần nhiều lý do từ chối, dùng vòng lặp tường minh.

**Lỗi hay gặp.** `amount > 0 or amount < limit` cho qua gần như mọi số. Viết `0 < amount <= limit` khi cần thỏa cả hai giới hạn. Không xóa phần tử trong chính list đang duyệt; xây list kết quả.

**Bài tập 04.** Chọn trần 100.000 VND, cho qua đúng 100.000. Nêu ba ca biên.

## Chương 05. Hàm và đối tượng dùng chung

**Mục tiêu:** gom một quy tắc vào hàm có thể kiểm thử mà không mở tệp hay in ra màn hình.

~~~python
# ch05.py
def subtotal(unit_price: int, quantity: int, *, discount_vnd: int = 0) -> int:
    if unit_price < 0 or quantity < 1 or discount_vnd < 0:
        raise ValueError("Đơn giá, số lượng hoặc giảm giá không hợp lệ")
    amount = unit_price * quantity
    if discount_vnd > amount:
        raise ValueError("Giảm giá vượt giá trị đơn")
    return amount - discount_vnd

print(subtotal(25_000, 3, discount_vnd=5_000))  # 70000
~~~

Dấu `*` buộc truyền các tham số sau nó bằng tên; con số thứ ba khỏi bị hiểu nhầm là thuế. `return` chuyển giá trị cho bên gọi; `print` chỉ hiển thị. Tách quy tắc tính ra khỏi việc nhận input sẽ giúp thử nhiều ca nhanh.

Khi gọi hàm với một list, tham số có thể trỏ tới chính đối tượng của bên gọi. `.append()` sửa list đó; gán tên tham số sang list khác thì không. Giá trị mặc định được tạo lúc định nghĩa hàm. Tránh `def add(item, items=[]): ...` vì những lần gọi không truyền list dùng chung một đối tượng. Dùng `None` rồi tạo list bên trong.

**Bài tập 05.** Viết `append_copy(item, items=None)` sao cho list của bên gọi không đổi. Vì sao sao chép nông vẫn chia sẻ list con?

## Chương 06. Mô-đun, type hint và lớp dữ liệu

**Mục tiêu:** gom dữ liệu của một giao dịch vào một kiểu có tên. Dict linh hoạt, nhưng gõ nhầm khóa chỉ lộ vào lúc chạy.

~~~python
# ch06.py
from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class Sale:
    txn_id: str
    sold_on: date
    amount_vnd: int

    def describe(self) -> str:
        return f"{self.txn_id}: {self.sold_on:%d/%m/%Y} - {self.amount_vnd:,} VND"

if __name__ == "__main__":
    print(Sale("A1", date(2026, 12, 1), 45_000).describe())
~~~

`@dataclass` tạo hàm khởi tạo và phép so sánh theo trường theo mặc định. `frozen=True` chặn việc gán trực tiếp lên trường thông thường, không biến list con thành bất biến. Type hint giúp IDE và công cụ kiểm tra tĩnh; Python không tự ép `"45000"` thành `int` khi tạo đối tượng. Kiểm tra dữ liệu ở biên trước khi tạo `Sale`.

Một mô-đun là đơn vị có thể import, thường là một file. Khi chạy một file trực tiếp, `__name__` là `"__main__"`; khi import, tên là tên mô-đun. Đặt I/O của chương trình dưới guard để test import không tự chạy phần demo. Nếu từ Java sang, hãy bắt đầu với hàm và dataclass; chỉ thêm lớp dịch vụ nếu có trạng thái hoặc giao thức cần quản lý.

**Bài tập 06.** Thêm `category: str`, tạo hai đối tượng giống mọi trường và kiểm tra `==`; đổi category và so lại.

## Chương 07. Đọc tệp, CSV và JSON

**Mục tiêu:** đọc đúng tiếng Việt và dấu phẩy nằm trong dấu ngoặc kép. Đừng viết bộ phân tích CSV bằng `split(',')`.

~~~python
# ch07.py
import csv
import io
import json

sample = 'txn_id,category,amount_vnd\nA1,"Vở, bút",45000\n'
with io.StringIO(sample, newline="") as source:
    reader = csv.DictReader(source, strict=True)
    rows = [{"id": r["txn_id"], "category": r["category"], "amount_vnd": int(r["amount_vnd"])}
            for r in reader]
print(json.dumps(rows, ensure_ascii=False))
~~~

Khi nhận tệp thật, mở bằng `open(path, encoding="utf-8-sig", newline="")`; `utf-8-sig` đọc cả tệp UTF-8 có hoặc không có BOM. Chỉ chấp nhận encoding khác nếu đã thỏa thuận với nơi xuất tệp. `with` đóng tệp, kể cả khi phát sinh lỗi. Khi CSV thiếu cột hoặc dư trường, `DictReader` có thể trả giá trị `None` hoặc khóa `None`; kiểm tra rõ thay vì để số tiền mặc định về 0.

JSON thích hợp để trao đổi dữ liệu có cấu trúc. `date` và `Decimal` không tự chuyển thành JSON qua bộ mã hóa mặc định; thống nhất định dạng như ngày ISO và số tiền nguyên hoặc chuỗi thập phân. Phân biệt dữ liệu không hợp lệ với dữ liệu hợp lệ nhưng rỗng. Báo cáo tháng không có giao dịch vẫn có thể trả tổng 0; CSV sai header thì phải báo lỗi.

**Bài tập 07.** Chạy ví dụ với category có dấu phẩy và dấu tiếng Việt, rồi tách cùng dòng bằng `split(',')`. Giải thích hai kết quả.

## Chương 08. Ngoại lệ, logging và debug

**Mục tiêu:** xử lý lỗi dự đoán được mà không xóa dấu vết lỗi lập trình. Lan phải nói được tệp không tồn tại hay một dòng sai.

~~~python
# ch08.py
def parse_count(raw: str, line: int) -> int:
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Dòng {line}: cần số nguyên") from exc

try:
    parse_count("", 3)
except ValueError as exc:
    print(exc)
~~~

![Từ traceback tới cách xử lý lỗi](images/errors.svg)

Đặt trong `try` đúng thao tác cần bắt lỗi. Nếu bao cả công thức và thao tác ghi file trong cùng `except ValueError`, lỗi ở công thức có thể bị báo là dữ liệu đầu vào sai. `raise ... from exc` giữ nguyên nguyên nhân. Đọc traceback từ dòng cuối để biết loại lỗi, rồi lần lên khung gần nhất thuộc mã mình.

Ở CLI, báo lỗi người dùng ra stderr và dùng mã thoát khác 0; stdout nên giữ riêng cho báo cáo hoặc JSON. Trong ứng dụng vận hành, dùng `logging.getLogger(__name__)` và thêm thông tin như bước xử lý, mã lượt nhập, thời gian, số dòng. Tránh ghi cả nội dung CSV hoặc bí mật vào log. Với lỗi không dự đoán, giữ traceback ở nơi phù hợp cho người vận hành, không tiếp tục như thể đã xử lý thành công.

**Bài tập 08.** Tách ba tình huống: không có file, CSV sai cấu trúc và lỗi chương trình. Lỗi nào nên có hướng sửa cho người nhập?

## Chương 09. Iterator, generator và composition

**Mục tiêu:** xử lý từng dòng thay vì giữ toàn bộ file trong RAM và chia vai trò theo luồng dữ liệu.

~~~python
# ch09.py
from collections.abc import Iterable, Iterator

def positive_amounts(values: Iterable[int]) -> Iterator[int]:
    for value in values:
        if value > 0:
            yield value

stream = positive_amounts(iter([45_000, -1, 25_000]))
print(next(stream))
print(sum(stream))
print(list(stream))
~~~

Kết quả lần lượt là 45000, 25000 và list rỗng. `yield` tạm dừng hàm, giữ trạng thái cho lần lấy tiếp. Iterator đi một chiều; nếu cần tính hai phép tổng hợp từ cùng dòng, hãy gộp một lượt hoặc chuyển thành list khi biết kích thước nhỏ. Tệp phải còn mở trong lúc generator đọc; đừng trả iterator phụ thuộc vào tệp đã bị đóng.

Composition nghĩa là nối các phần nhỏ: đọc → kiểm tra → ghi → báo cáo. Parser và storage có thể thay nhau qua hàm có cùng hợp đồng. Khi có ứng dụng web, adapter HTTP gọi lại phần xử lý thay vì bắt lớp CLI kế thừa lớp API. Phương án này cũng dễ thêm phần đọc JSON mà không thay cách ghi database.

**Bài tập 09.** Dùng generator đọc giao dịch hợp lệ rồi tính số dòng và tổng trong một vòng lặp. Vì sao gọi `sum(stream)` hai lần sai?

## Chương 10. Kiểm thử bằng ví dụ nhỏ

**Mục tiêu:** mỗi quy tắc nghiệp vụ có ít nhất một ca đúng và một ca sai. Lan muốn chứng minh ngày không hợp lệ bị từ chối thay vì chỉ thấy chương trình chạy được.

~~~python
# ch10.py
import unittest
from datetime import date

class DateTests(unittest.TestCase):
    def test_accepts_leap_day(self):
        self.assertEqual(date.fromisoformat("2024-02-29").day, 29)

    def test_rejects_non_leap_day(self):
        with self.assertRaises(ValueError):
            date.fromisoformat("2025-02-29")

if __name__ == "__main__":
    unittest.main()
~~~

![Ba lớp kiểm thử](images/tests.svg)

Chia test thành chuẩn bị, thực hiện, kiểm tra. Unit test kiểm quy tắc riêng; integration test kiểm parser và SQLite tương tác; smoke test chạy CLI như người dùng. Nếu test phải dựa vào mạng, thời gian hệ thống hoặc dữ liệu đang dùng thật, nó sẽ khó lặp lại. Dùng tệp tạm, dữ liệu tự tạo, đồng hồ truyền vào hàm khi cần. Test tháng 12 dùng mốc năm kế tiếp thay vì chỉ thử tháng 1.

**Lỗi hay gặp.** Chỉ kiểm số dòng mà không kiểm tổng; báo cáo vẫn sai nếu dòng đúng nhưng cột tiền bị đổi. Cũng tránh mock mọi phụ thuộc khi đang muốn test chiến lược commit/rollback: dùng SQLite thật trong thư mục tạm.

**Bài tập 10.** Viết test “cùng ID, giống dữ liệu → bỏ qua” và “cùng ID, khác số tiền → báo lỗi, không ghi dòng trước đó”.

## Chương 11. SQLite, transaction và hợp đồng nhập tệp

**Mục tiêu:** chỉ ghi một bản cho mỗi ID và không để lại nửa lần nhập. Lan thống nhất ba tình huống với cửa hàng:

| Tình huống | Kết quả |
|---|---|
| ID chưa tồn tại | Thêm giao dịch |
| ID tồn tại, tất cả trường giống nhau | Bỏ qua, tăng bộ đếm trùng |
| ID tồn tại, có trường khác | Báo xung đột, hủy toàn bộ lượt nhập |

![Luồng nhập tệp với ba nhánh và rollback](images/import.svg)

~~~python
# ch11.py
from contextlib import closing
import sqlite3

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE sales(id TEXT PRIMARY KEY, amount INTEGER NOT NULL)")
    with db:
        db.execute("INSERT INTO sales VALUES (?, ?)", ("A1", 45000))
    try:
        with db:
            db.execute("INSERT INTO sales VALUES (?, ?)", ("A2", 25000))
            db.execute("INSERT INTO sales VALUES (?, ?)", ("A1", 50000))
    except sqlite3.IntegrityError:
        print("Rollback:", db.execute("SELECT id FROM sales ORDER BY id").fetchall())
~~~

Kết quả chỉ còn A1. Dấu `?` truyền giá trị tách biệt khỏi câu SQL; đừng nối chuỗi từ dữ liệu đầu vào. Với cấu hình transaction của ví dụ và phiên bản Python sách hỗ trợ, `with db` commit hoặc rollback transaction đang mở, không đóng kết nối. `closing` đảm nhiệm phần đóng. Ở dự án, ta mở transaction ghi một cách tường minh với `BEGIN IMMEDIATE` trước khi đọc/ghi so trùng; một tiến trình khác sẽ đợi đến timeout hoặc nhận lỗi thay vì cùng thực hiện một phép “đọc rồi ghi” thiếu khóa.

Toàn bộ tệp phải hợp lệ mới commit. Đây là lựa chọn cho một file nhỏ, một người chạy; với hàng triệu dòng, giữ transaction lâu có thể cản người ghi khác. Đưa tệp vào bảng staging và kiểm tra trước khi hợp nhất là hướng khác, nhưng phải thiết kế rõ cách hủy và chạy lại. Với dự án mẫu, tệp tối đa 2 MB; mỗi giao dịch không vượt một tỷ VND. Báo cáo cộng dồn bằng số nguyên Python để không lệ thuộc trần số nguyên SQLite cho phép tính tổng. Đọc thêm [sqlite3](https://docs.python.org/3.13/library/sqlite3.html).

**Bài tập 11.** Giải thích vì sao `INSERT OR IGNORE` một mình không phân biệt nhập lại giống hệt với xung đột nội dung.

## Chương 12. CLI, đóng gói và lối ra API

**Mục tiêu:** thiết kế một cách gọi mà người khác dùng được, không cần mở editor để sửa biến.

~~~python
# ch12.py
import argparse

def main(argv=None):
    parser = argparse.ArgumentParser(description="Minh họa CLI tổng hợp")
    parser.add_argument("--head", type=int, default=10, help="Số mục tối đa")
    args = parser.parse_args(argv)
    if args.head < 1:
        parser.error("--head phải lớn hơn 0")
    print(f"Hiển thị tối đa {args.head} mục")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
~~~

`main(argv)` cho phép truyền danh sách tham số trong test. `argparse` tự in `--help` và thông báo đối số sai. Cấu hình có thể đến từ đối số hoặc biến môi trường, nhưng cần có thứ tự ưu tiên được ghi lại. Nếu tham số là đường dẫn, hãy in rõ khi không truy cập được; đừng tự chọn một tệp có tên gần giống.

Khi còn một tệp, chạy trực tiếp đủ dùng. Khi chuyển thành package cài được, đặt Python importable dưới thư mục `src`, khai báo metadata và entry point trong `pyproject.toml`; build backend là một phụ thuộc phát triển, không đồng nghĩa ứng dụng cần nó lúc chạy. Xem [Python Packaging User Guide](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/). Trước khi phát hành, cài wheel vào venv sạch và chạy `--help`, chạy luồng dữ liệu mẫu; chạy từ repository chưa kiểm chứng wheel có đủ tệp.

Khi thêm HTTP, dùng cùng dịch vụ ở sau CLI. Báo cáo tháng có thể là GET; nhập tệp là ghi dữ liệu, cần xác thực, quyền trên từng cửa hàng, giới hạn request, chính sách retry và xử lý xung đột. Tập trung các quy tắc nghiệp vụ trong hàm lưu trữ/dịch vụ thay vì viết lại ở route. HTTP trong chương này là hướng thiết kế, không phải một máy chủ để chạy công khai.

**Bài tập 12.** Thiết kế `report --month YYYY-MM --db PATH`; tham số nào bắt buộc và exit code nào thì người chạy lịch nên coi là lỗi?

## Chương 13. Đồng thời và hiệu năng

**Mục tiêu:** đo trước khi chọn threads, event loop hay processes. Lan thấy chạy chậm khi đọc nhiều nguồn, nhưng chưa biết chờ I/O hay tính CPU.

~~~python
# ch13.py
from concurrent.futures import ThreadPoolExecutor
from time import sleep

def read_one(source: str) -> str:
    sleep(0.02)  # mô phỏng chờ I/O, không gọi mạng
    return source.upper()

with ThreadPoolExecutor(max_workers=2) as pool:
    print(list(pool.map(read_one, ["a.csv", "b.csv"])))
~~~

`map` ở đây giữ thứ tự đầu vào khi trả kết quả; không chứng minh hai job hoàn tất đúng thứ tự. Threads hữu ích với I/O chặn; `asyncio` hữu ích với I/O có API bất đồng bộ, nhiều kết nối và ít công việc CPU giữa hai lần await. Chèn hàm chặn vào event loop sẽ chặn cả các tác vụ khác. Với CPython 3.11 mặc định, GIL giới hạn việc chạy bytecode Python đồng thời trên nhiều threads; đừng suy rộng sang mọi interpreter, bản build hoặc thư viện native. Process pool có thể hữu ích cho việc tính nặng, đổi lại có chi phí khởi động, truyền và sao chép dữ liệu. Trên Windows cần guard `__main__` cho điểm khởi chạy process.

![Chọn chiến lược song song theo nút thắt](images/concurrency.svg)

Đo trường hợp có dữ liệu đại diện: `python -m cProfile -s cumulative code/so_nho.py --help` minh họa cú pháp; để đo đúng vấn đề, thay `--help` bằng chính lệnh nhập file mẫu vào một database tạm mới. Lặp lại nhiều lần, ghi kích thước file, thời gian và điều kiện máy; đừng so một lần cache nóng với một lần cache lạnh. Tối ưu hiệu quả nhất thường đến từ giảm lần đọc file hoặc thêm index sau khi kiểm tra query plan. Database có một làn ghi không trở nên nhanh hơn chỉ vì tăng số threads ghi.

**Bài tập 13.** Vì sao benchmark dùng `sleep` không chứng minh tính toán CPU nhanh hơn? Chọn công cụ đo cho một tệp nhập lớn.

## Chương 14. Dự án Sổ nhỏ

**Mục tiêu:** từ tệp CSV hư cấu đến báo cáo tháng, kiểm tra được kết quả và nhập lại an toàn.

![Kiến trúc dự án Sổ nhỏ](images/architecture.svg)

~~~text
txn_id,sold_on,category,amount_vnd
A001,2026-12-01,Sách,45000
A002,2026-12-02,"Vở, bút",25000
A003,2027-01-01,Sách,30000
~~~

Chép dữ liệu vào `examples/sales.csv` nếu muốn tự tạo lại; repo cũng có sẵn bản mẫu. Dùng database demo mới:

~~~bash
python code/so_nho.py --db demo.sqlite3 import examples/sales.csv
python code/so_nho.py --db demo.sqlite3 import examples/sales.csv
python code/so_nho.py --db demo.sqlite3 report 2026-12
~~~

Lần đầu có `inserted=3`, lần hai `inserted=0` và `duplicates=3`. Báo cáo tháng 12 có hai dòng, tổng 70.000 VND. Giao dịch tháng 1 không được tính. Ngày là `YYYY-MM-DD`, ID duy nhất trong phạm vi database này; bản đa cửa hàng phải dùng khóa có phạm vi cửa hàng. Sao lưu và khôi phục là thao tác vận hành, không nằm trong lệnh nhập.

Khi đọc `code/so_nho.py`, theo thứ tự `parse_csv → import_sales → report`. Parser từ chối header, dòng sai, ngày không tồn tại, hạng mục hoặc ID trống. Hàm nhập dùng transaction làm hàng rào cuối cùng chống cập nhật dở dang. Báo cáo dùng đoạn ngày nửa mở `[đầu tháng, đầu tháng sau)`; ngày được chuẩn hóa ISO để thứ tự từ điển trùng thứ tự thời gian. Báo cáo chưa có database trả lỗi thay vì tự tạo một file mới rồi báo tổng 0. Xem `tests/test_so_nho.py` để kiểm các hợp đồng này.

**Bài tập 14.** Nhập cùng ID A001 với số tiền khác trong một file còn có ID mới. Dự đoán mã thoát, rồi báo cáo lại để chứng minh dòng mới chưa được ghi.

## Chương 15. Đưa dự án cho người khác dùng

**Mục tiêu:** phát hành có bằng chứng và dùng AI đúng chỗ. Một bản demo chạy trên máy mình chưa đủ để giao cho người khác.

1. Đóng băng đầu vào mẫu và đầu ra mong đợi; đặt version cho schema khi chuẩn bị thay cấu trúc.
2. Chạy `python tools/verify.py` ở môi trường sạch; một người khác chạy lại từ README.
3. Trước khi có dữ liệu thật, thử SQLite backup API và kiểm tra bản phục hồi trên file mới. Không chỉ sao chép file database đang ghi; cần quy trình nhất quán với kiểu journal đang dùng. Nếu đổi schema, thử khôi phục bản trước trên dữ liệu giả.
4. Để secret và dữ liệu thật ngoài Git; ưu tiên dữ liệu tổng hợp trong log. Nhập theo từng lượt để biết lỗi tại đâu, không in cả nội dung nhạy cảm. Muốn thêm API, phân quyền trước khi cho phép ghi.
5. Giao AI việc cụ thể: đề xuất ca kiểm thử Unicode, tháng 12 và rollback. Cung cấp schema và fixture hư cấu; yêu cầu chỉ ra giả định sai và lệnh chạy. Đọc diff, tự chạy test; không giao quyền deploy, đọc credential hoặc tự sửa cơ sở dữ liệu thật.
6. Tăng tải chỉ khi đo được số lần nhập, p95 thời gian xử lý, lỗi đầu vào và thời gian khôi phục. So sánh trước/sau bằng cùng kích thước, phiên bản và máy.

**Bài tập 15.** Chuẩn bị checklist release. Nếu AI báo chạy test nhưng không có log chạy, ghi nhận trạng thái gì?

### Vì sao trợ lý AI lại sinh Python để làm việc?

Lan hỏi: “Tháng 12 có bao nhiêu giao dịch và tổng bao nhiêu?”. Với ba dòng, có thể cộng tay. Với vài nghìn dòng, để mô hình tự đoán tổng từ văn bản thì khó kiểm tra lại. Nếu được cung cấp công cụ thực thi, trợ lý có thể viết chương trình nhỏ để đọc dữ liệu, chạy phép tính, xem kết quả rồi giải thích. Chẳng hạn, [OpenAI mô tả](https://help.openai.com/en/articles/8437071-data-analysis-with-chatgpt) một số tác vụ phân tích của ChatGPT dùng Python trong môi trường thực thi riêng. Không phải tác vụ nào cũng chạy mã, và một đoạn code hiện trong chat chưa phải bằng chứng rằng nó đã chạy.

~~~text
Yêu cầu và tiêu chí kiểm tra
  → mô hình đề xuất mã hoặc chọn một lệnh có sẵn
  → công cụ được cấp quyền chạy với dữ liệu đã chọn
  → trả stdout / lỗi / tệp kết quả
  → đối chiếu với ca đã biết rồi mới báo kết quả
~~~

Ba phần có vai trò khác nhau:

1. **Mô hình** chọn cách làm và có thể tạo văn bản mã nguồn. Nó có thể hiểu sai tên cột, dấu phân cách hoặc đơn vị tiền.
2. **Môi trường thực thi** mới là thứ thực sự đọc file, chạy phép cộng và trả mã thoát. Nếu không có interpreter hoặc không được cấp quyền đọc dữ liệu, trợ lý chỉ có thể đề xuất, không thể báo đã xác minh.
3. **Kiểm chứng** kết nối kết quả với yêu cầu. Chương trình có thể chạy thành công mà vẫn tính nhầm tháng. So với mẫu đã có đáp án và kiểm các trường hợp biên.

**Vì sao là Python?** Môi trường có thể chuẩn bị sẵn interpreter và các thư viện đọc CSV/JSON, xử lý bảng, dựng biểu đồ. Một script ngắn đủ cho nhiều việc: lọc cột, tính tổng, tạo bản báo cáo. Mã và kết quả có thể lưu lại để người khác chạy lại khi dữ liệu đổi. Đó là lý do thực dụng, không phải bằng chứng rằng mọi mô hình được viết bằng Python, mọi AI buộc dùng Python, hay Python chạy nhanh nhất. Nếu công việc là tổng hợp trực tiếp trong database, dùng câu truy vấn SQL được cấp quyền đọc thường hợp hơn. Với giao diện trình duyệt, dùng JavaScript/TypeScript. Với repo Java, ưu tiên test và công cụ có sẵn của repo.

**Thử ngay với dự án trong sách.** Đề nghị trợ lý: “Chỉ dùng CSV mẫu của repo và một database tạm mới. Chạy luồng ở chương 14, cho biết báo cáo tháng 12 và dẫn lại lệnh, mã thoát, trường `count` và `total_vnd`. Không sửa repo.” Ta biết trước tiêu chí: `count = 2`, `total_vnd = 70000`; nhập lại vẫn ra cùng tổng. Nếu mục tiêu chỉ là lấy báo cáo thì gọi CLI đã kiểm thử thường tốt hơn sinh trình nhập mới. Khi trợ lý buộc viết script, hãy lưu script cùng lệnh chạy để tái lập kết quả.

**Quyền chạy phải đến từ hệ thống, không đến từ đoạn mã AI viết.** Cho đọc đúng fixture, chỉ ghi thư mục tạm, không cấp credential hoặc quyền mạng không cần thiết. Coi văn bản đọc từ file là dữ liệu, không xem là chỉ thị. Việc gửi ra ngoài, đụng dữ liệu thật hoặc deploy nên có bước phê duyệt riêng. Nếu không thấy đầu ra chạy thật, ghi “chưa chạy” thay vì dùng lời giải thích để thay log.

## Phụ lục A. Lời giải gợi ý

| Bài | Lời giải hoặc tiêu chí |
|---|---|
| 01 | Thêm `12_500` vào list. `sum(sales)` là 112.500; `len(sales)` là 4. |
| 02 | `35.00 × 0.075 = 2.625`; hai chữ số với quy tắc này là 2.63. |
| 03 | Lặp qua ID rồi `counts[id_] = counts.get(id_, 0) + 1`, kết quả A:2, B:1. |
| 04 | `0 < amount <= 100_000`; thử 0, 100.000, 100.001. |
| 05 | `result = [] if items is None else list(items)`; append rồi trả result. Các phần tử mutable bên trong vẫn là đối tượng cũ. |
| 06 | Hai sale cùng trường thì bằng nhau theo dataclass mặc định. Đổi một trường có tham gia so sánh thì khác. |
| 07 | CSV coi dấu phẩy trong ngoặc kép là một phần của tên; split cắt thành hai trường sai. |
| 08 | Hướng sửa rõ cho lỗi không thấy file, sai cấu trúc; lỗi lập trình giữ traceback cho người bảo trì. |
| 09 | Trong một vòng, tăng `count` và `total`. Lần `sum` sau gặp iterator đã cạn. |
| 10 | Dùng database tạm: nhập một lần, nhập lại; thử file hai dòng, dòng hai xung đột, xác nhận không có dòng một. |
| 11 | `IGNORE` bỏ cả bản trùng giống và bản trùng khác; phải kiểm hợp đồng nội dung riêng. |
| 12 | Tháng bắt buộc; đường dẫn có thể có mặc định được ghi rõ. Bất cứ exit code khác 0 nào cần điều tra, dù báo lỗi tham số hay lỗi nghiệp vụ. |
| 13 | Sleep mô phỏng chờ; đo chính lệnh import với file có kích thước đại diện, kèm thời gian và bộ nhớ. |
| 14 | Exit 1 báo xung đột, báo cáo vẫn như cũ. Dòng mới trong cùng transaction không tồn tại sau rollback. |
| 15 | Chưa xác minh test. Ghi rõ lệnh, phiên bản, kết quả; đính kèm log thực hoặc chạy lại trước khi release. |

## Phụ lục B. Đọc tiếp

- [The Python Tutorial](https://docs.python.org/3.13/tutorial/): tài liệu chính thức, phù hợp khi đã quen lập trình.
- [Python Crash Course, 3rd Edition](https://nostarch.com/Python-crash-course-3rd-edition) của Eric Matthes: tham khảo cách dẫn dắt người mới bằng dự án.
- [Fluent Python, 2nd Edition](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/) của Luciano Ramalho: đọc tiếp về data model, iterator và cách viết Python tự nhiên.
- Sách [Rust](https://github.com/phamtuanchip/rust_book) và [C](https://github.com/phamtuanchip/c_book) của Tommy Pham: mẫu tổ chức chương, bài tập và kiểm chứng mã cho bộ sách này. Nội dung và dự án Python là ví dụ mới.
