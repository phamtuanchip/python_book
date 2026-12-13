---
chapter: 29
title: "Chất lượng mã và CI"
part: 5
code: code/chapter-29
---

# Chương 29. Chất lượng mã và CI

## Mục tiêu

Khi một phần ba số dòng code mới do AI viết và một thực tập sinh gửi pull request mỗi ngày, mắt người không thể là lớp kiểm tra duy nhất. Chương này dựng dây chuyền kiểm tra tự động cho Sổ nhỏ, từ lúc gõ phím tới lúc merge, và đi sâu vào phần thường bị bỏ quên nhất: **chuỗi cung ứng phần mềm**. Đọc xong chương, bạn sẽ:

- dùng ruff (lint và format), một trình kiểm tra kiểu (mypy, pyright hoặc ty), pytest kèm coverage, và pre-commit, mỗi công cụ ở đúng chỗ của nó;
- tự viết một linter tí hon bằng `ast` và một công cụ đo coverage bằng `sys.monitoring`, để hiểu các công cụ lớn làm gì bên dưới;
- dựng workflow GitHub Actions với `setup-uv`, `uv sync --locked`, ghim action theo commit SHA, quyền tối thiểu;
- hiểu `uv.lock` bảo vệ bạn thế nào (hash từng file), quét lỗ hổng bằng pip-audit, nhận diện typosquatting và tên gói do AI "bịa";
- biết PEP 740 (attestation) và Trusted Publishing thay đổi việc phát hành gói ra sao.

Chương nối tiếp kiểm thử ở Chương 13, type hint ở Chương 14, đóng gói ở Chương 23 và câu chuyện AI agent ở Chương 28.

## Câu chuyện: pull request số 214

Tháng 8/2027, trợ lý số liệu đã chạy được một tháng. Chị Hà hỏi mỗi ngày, anh Bảo đọc log mỗi tuần, chưa có sự cố nào. Minh, thực tập sinh vào từ đầu năm, được giao tính năng xuất báo cáo ra file Excel cho kế toán của Hoa Mai.

Thứ Năm, Minh mở pull request số 214. Mô tả ngắn gọn: "Thêm xuất Excel. Code do trợ lý AI gợi ý, em đã chạy thử, ra file đẹp." Lan mở diff ra đọc. Ba trăm dòng. Cô đọc tới dòng 40 thì dừng lại:

```python
def xuat_bao_cao(dong, cot_tien=[]):
    gia_vnd = float(dong["gia"])
```

Giá trị mặc định khả biến, dùng chung giữa các lần gọi (Chương 7). Tiền bằng `float` (Chương 3). Hai lỗi mà chính Lan từng mắc từ hơn một năm trước. Cô kéo xuống `pyproject.toml`: một dependency mới tên `openpyxl-styles-pro`. Lan chưa từng nghe tên này.

Cô gọi Minh sang.

— Em lấy gói này ở đâu?

— Trợ lý gợi ý ạ. Em `uv add` thì cài được luôn, nên em nghĩ là có thật.

Anh Bảo, nghe thấy từ "cài được luôn", đẩy ghế sang. Ba người mở trang PyPI của gói. Nó được tạo cách đây chín ngày, có một phiên bản duy nhất, không có link mã nguồn, mô tả chép nguyên từ một thư viện khác. Trong file `setup.py` có một đoạn mã hóa base64 chạy ngay lúc cài.

Không ai nói gì trong mấy giây. Rồi anh Quân, từ cuối phòng:

— Không phải lỗi của Minh. Lỗi của mình, vì để một thực tập sinh và một mô hình ngôn ngữ làm việc mà không có lưới an toàn nào. Người review mệt thì bỏ sót, máy thì không mệt. Lan, tuần này em dựng dây chuyền kiểm tra. Bảo lo phần chuỗi cung ứng.

Máy của Minh được cài lại từ đầu. Các token trên máy đó bị thu hồi. Cả nhóm học được một từ mới: *slopsquatting*.

## Kiến thức

### 1. Kim tự tháp phản hồi: lỗi bị bắt càng sớm càng rẻ

Một lỗi có thể bị bắt ở năm chỗ, theo thứ tự chi phí tăng dần:

| Tầng | Khi nào chạy | Công cụ | Mất bao lâu |
|---|---|---|---|
| Editor | Lúc gõ | Language server (Pylance/pyright, ty, ruff server) | Tức thì |
| pre-commit | Lúc `git commit` | ruff, kiểm tra file, `uv lock --check` | Vài giây |
| CI | Mỗi push/pull request | Toàn bộ test, type check, audit, nhiều hệ điều hành | Vài phút |
| Review | Trước merge | Người đọc diff | Vài giờ |
| Production | Sau triển khai | Log, giám sát, chị Hà gọi điện | Vài ngày, và mất uy tín |

Nguyên tắc rất đơn giản: **máy làm việc của máy, người làm việc của người**. Máy bắt các lỗi có thể mô tả bằng luật: giá trị mặc định khả biến, import thừa, sai kiểu, test đỏ, gói có lỗ hổng đã biết. Người review tập trung vào những gì máy không thấy: thiết kế có hợp lý không, tên có rõ không, tính năng có đúng ý chị Hà không. Một pull request còn đỏ ở CI thì chưa cần người đọc.

Với code do AI sinh, nguyên tắc này càng quan trọng. Mô hình viết code *trông* chuyên nghiệp, đặt tên đẹp, có docstring, nên người review dễ chủ quan. Như nghiên cứu ở mục 7 cho thấy, mô hình còn có thể bịa ra tên gói không tồn tại.

### 2. Linter và formatter: ruff

**Formatter** sắp lại code theo một phong cách cố định: khoảng trắng, xuống dòng, dấu nháy. Nó không đổi ý nghĩa chương trình. Mục đích của nó là *chấm dứt tranh luận*: diff chỉ còn chứa thay đổi thật, không còn những dòng đổi vì người này thích nháy đơn, người kia thích nháy kép. **Linter** tìm mẫu code đáng ngờ, những thứ hợp lệ về cú pháp nhưng thường là lỗi.

[Ruff](https://docs.astral.sh/ruff/) của Astral (công ty làm ra uv) gộp cả hai. Tài liệu của nó mô tả ruff là "linter và formatter Python cực nhanh, viết bằng Rust". Theo tài liệu đó, ruff nhanh hơn 10–100 lần so với các linter như Flake8 và formatter như Black, và thay thế được Flake8 cùng plugin, Black, isort, pyupgrade, autoflake. Trên dự án cỡ Sổ nhỏ, tốc độ không phải chuyện sống còn. Lợi ích thật là *một* công cụ, *một* file cấu hình, thay vì năm.

Để hiểu linter làm gì, ta tự viết một cái. Linter tí hon dưới đây duyệt AST (như lớp kiểm tra ở Chương 28) với năm luật, trong đó có đúng hai lỗi trong pull request số 214:

{{py:chapter-29/cl_linter_mini_ast}}
{{out:chapter-29/cl_linter_mini_ast}}

Năm dòng chẩn đoán, mỗi dòng có `file:dòng:cột`, mã luật và lý do, cùng định dạng mà ruff in ra. `SN004` bắt `import os` không dùng. Luật này cần *hai lượt*: lượt đầu ghi lại mọi tên được import, lượt sau kiểm tra tên nào chưa từng xuất hiện trong một nút `Name`. `SN002` bắt `cache={}` ở cột 26, chính là vị trí của nút `Dict`. `SN005` là luật "nghiệp vụ" riêng của Sổ nhỏ: biến có tên gợi ý tiền mà gán từ `float(...)` thì bị cảnh báo. Ruff không có luật này, nhưng cũng như mọi linter, nó không biết "tiền" trong dự án của bạn trông ra sao. Luật kiểu này đáng viết thành plugin hoặc thành test riêng của dự án.

Linter tí hon cũng có test, `test_cl_linter_mini.py`, theo đúng mẫu mà các dự án linter thật dùng: mỗi luật có một ca code *phải* kích hoạt và một ca code sạch *không được* kích hoạt. Ca âm tính quan trọng ngang ca dương tính. Một linter báo sai nhiều sẽ bị tắt, và một linter bị tắt thì vô dụng.

{{code:chapter-29/test_cl_linter_mini.py}}

Cấu hình ruff thật cho Sổ nhỏ nằm trong `pyproject.toml`. Nhóm chọn bộ luật `E`, `F` (lỗi cơ bản), `I` (sắp xếp import), `B` (bugbear, bắt luôn giá trị mặc định khả biến), `UP` (cú pháp hiện đại hơn), `S` (luật bảo mật kiểu bandit) và `RUF`:

{{code:chapter-29/ci/pyproject-chat-luong.toml}}

Chọn luật nên tăng dần. Bật hết mọi luật trên một codebase cũ sẽ sinh hàng nghìn cảnh báo, và mọi người sẽ học cách lờ chúng đi. Bắt đầu với `E` và `F`, sửa sạch, rồi thêm từng nhóm. Với code cũ chưa kịp sửa, dùng `per-file-ignores` có ghi lý do, thay vì tắt luật cho cả dự án.

### 3. Kiểm tra kiểu: mypy, pyright, ty

Chương 14 đã giới thiệu type hint và trình kiểm tra kiểu. Trong CI, ba công cụ phổ biến là mypy (lâu đời nhất, tham chiếu cho nhiều PEP về typing), pyright (của Microsoft, là lõi của Pylance trong VS Code) và [ty](https://docs.astral.sh/ty/) (của Astral). Tài liệu của ty mô tả nó là "trình kiểm tra kiểu và language server cực nhanh, viết bằng Rust", và công bố ty nhanh hơn mypy và Pyright 10–100 lần trên các benchmark mà họ dẫn. ty còn mới. Trước khi dựa hẳn vào nó, hãy đọc [trang chính sách phiên bản](https://docs.astral.sh/ty/reference/versioning/) để biết tính năng nào còn ở dạng preview.

Ba công cụ không cho kết quả giống hệt nhau. Chúng khác nhau ở cách suy luận kiểu, cách xử lý code chưa có annotation, và mức độ hỗ trợ các PEP mới. Quy tắc thực tế cho Sổ nhỏ: *chọn một* làm cổng chặn trong CI (nhóm chọn mypy ở chế độ `strict` cho thư mục `src`), còn editor của mỗi người dùng gì cũng được. Đừng chạy ba công cụ cùng chặn CI rồi mất thời gian chiều cả ba.

Với code do AI sinh, kiểm tra kiểu bắt được một loại lỗi rất hay gặp: gọi một hàm hoặc phương thức *không tồn tại* trong phiên bản thư viện đang dùng, vì mô hình đã học từ tài liệu của phiên bản khác. Một đoạn như sau sẽ bị trình kiểm tra kiểu báo lỗi trước khi chạy:

```python
from decimal import Decimal

def tong(xs: list[Decimal]) -> Decimal:
    return sum(xs).quantize("1")   # quantize cần Decimal, không phải str
```

### 4. Test và coverage

pytest đã có từ Chương 13. Trong CI, ta thêm **coverage**, tức số dòng (và nhánh) mà bộ test đã chạy qua. Plugin `pytest-cov` dùng [coverage.py](https://coverage.readthedocs.io/) bên dưới. Tùy chọn `--cov-fail-under=85` làm CI đỏ khi coverage tụt dưới ngưỡng, và `branch = true` đo cả việc mỗi `if` đã đi qua cả nhánh đúng lẫn nhánh sai hay chưa.

Coverage trả lời câu hỏi "dòng nào *chưa từng* chạy trong test?". Nó không trả lời được "code có đúng không?". Một test gọi hàm mà không `assert` gì vẫn làm coverage tăng. Hãy dùng coverage để *tìm chỗ thiếu test*, đừng biến nó thành chỉ tiêu. Đặt ngưỡng vừa phải, rồi đọc báo cáo `term-missing` để thấy cụ thể dòng nào bị bỏ sót.

Coverage.py hoạt động thế nào? Từ Python 3.12, [PEP 669](https://peps.python.org/pep-0669/) thêm `sys.monitoring`, một API cho công cụ đăng ký nhận sự kiện (dòng code chạy, hàm được gọi, nhánh được rẽ) với chi phí thấp. [Tài liệu cấu hình của coverage.py](https://coverage.readthedocs.io/en/latest/config.html) cho biết lõi đo `sysmon` dựa trên `sys.monitoring` là mặc định từ Python 3.14. Ta tự làm một bản tí hon:

{{py:chapter-29/cl_coverage_sys_monitoring}}
{{out:chapter-29/cl_coverage_sys_monitoring}}

Hàm `phi_van_chuyen` được gọi 1.000 lần, luôn với đơn 120.000 đồng ở nội thành. Báo cáo đánh `>>` cho ba dòng đã chạy và `!!` cho hai dòng chưa từng chạy: nhánh miễn phí cho đơn từ 500.000 đồng và nhánh ngoại thành. Đây chính là hai test còn thiếu. Dòng cuối mới là điểm kỹ thuật thú vị: callback chỉ chạy **3 lần** cho 1.000 lần gọi hàm. Góc chuyên sâu giải thích vì sao.

### 5. pre-commit: chặn lỗi trước khi nó rời máy

[pre-commit](https://pre-commit.com/) chạy các kiểm tra nhanh mỗi lần `git commit`. Cấu hình nằm trong `.pre-commit-config.yaml`:

{{code:chapter-29/ci/.pre-commit-config.yaml}}

Hook `ruff-check --fix` tự sửa những gì sửa được (sắp xếp import, xóa import thừa), còn `ruff-format` định dạng lại code. `detect-private-key` chặn việc lỡ commit khóa bí mật, đúng loại tai nạn mà anh Bảo sợ nhất. Hook `local` cuối cùng chạy `uv lock --check`, báo lỗi nếu ai đó sửa `pyproject.toml` mà quên cập nhật `uv.lock`.

Hai nguyên tắc khi dùng pre-commit. Thứ nhất, chỉ đặt vào đó những kiểm tra *nhanh*, tức vài giây. Bộ test đầy đủ để cho CI chạy, nếu không mọi người sẽ quen gõ `git commit --no-verify`. Thứ hai, pre-commit chạy *trên máy người dùng* và có thể bị bỏ qua, nên **CI phải chạy lại đúng các kiểm tra đó**. pre-commit giúp phản hồi đến sớm hơn, còn CI mới là cổng chặn.

Chương 27 có nhắc tới notebook: chúng khó lint, khó review vì output và metadata nằm lẫn trong JSON. Ruff lint và format được file `.ipynb`. Nhóm còn thêm một quy ước: notebook chỉ nằm trong thư mục `kham_pha/`, CI không chạy chúng, và logic nào đã ổn định phải chuyển vào module có test.

### 6. CI với GitHub Actions và uv

Workflow CI của Sổ nhỏ:

{{code:chapter-29/ci/ci-so-nho.yml}}

Từng quyết định trong file đều có lý do.

**`uv sync --locked`.** Cài *đúng* những phiên bản ghi trong `uv.lock`, và báo lỗi nếu lockfile không khớp `pyproject.toml`. Không có cờ này, CI có thể tự resolve ra phiên bản mới hơn máy lập trình viên. Khi đó "trên máy em chạy được" trở thành câu nói thật nhưng vô nghĩa. Mẫu workflow này theo [hướng dẫn tích hợp GitHub của uv](https://docs.astral.sh/uv/guides/integration/github/).

**Ghim action theo commit SHA.** `actions/checkout@v4` trỏ tới một *tag*, mà tag trong git có thể bị dời sang commit khác. Nếu tài khoản của người bảo trì action bị chiếm, kẻ tấn công dời tag và mọi workflow dùng tag đó sẽ chạy code của họ, *với quyền truy cập vào secret của bạn*. Ghim theo SHA đầy đủ (kèm chú thích phiên bản để người đọc biết) loại bỏ rủi ro này. Đổi lại, cập nhật action phải làm có chủ đích, thường nhờ bot như Dependabot. Workflow CI của chính repo sách này vẫn dùng tag (`@v4`, `@v6`). Đó là một việc cần làm ghi trong mục Bài tập.

**`permissions: contents: read`.** Token tự động `GITHUB_TOKEN` chỉ được đọc repo. Một bước bị chiếm quyền cũng không push được code hay sửa release.

**`require-checksums: true` cho setup-uv.** Kiểm checksum của bản uv tải về: chính công cụ cài đặt cũng là một phần của chuỗi cung ứng.

**Ma trận Ubuntu và Windows.** Chương 28 cho thấy `resource` chỉ có trên Unix, và chuyện đường dẫn, xuống dòng, encoding thì khác nhau giữa hai hệ điều hành. Sổ nhỏ có khách hàng dùng máy Windows, nên CI phải chạy cả hai.

**Job `audit` tách riêng.** Quét lỗ hổng phụ thuộc vào cơ sở dữ liệu bên ngoài, có thể đỏ dù không ai sửa code. Tách riêng thì một lỗ hổng mới công bố không chặn mọi pull request, nhưng vẫn hiện rõ trên bảng CI.

### 7. Chuỗi cung ứng: lockfile, audit, typosquatting, attestation

Sự cố của pull request số 214 thuộc loại tấn công đã có tên tuổi. Ngày 28/3/2024, [trang trạng thái của PyPI](https://status.python.org/incidents/dc9zsqzrs0bv) ghi nhận việc tạm ngừng đăng ký người dùng mới và tạo dự án mới "để ngăn chặn một chiến dịch tải mã độc đang diễn ra". **Typosquatting** là đăng gói có tên gần giống gói phổ biến, chờ người gõ nhầm. Với AI, có thêm một biến thể: mô hình *bịa* ra tên gói nghe hợp lý, rồi kẻ tấn công đăng ký đúng tên đó. Nghiên cứu [*We Have a Package for You!* (Spracklen và cộng sự, 2024)](https://arxiv.org/abs/2406.10279) thử 16 mô hình sinh code trên 576.000 mẫu code, ghi nhận tỉ lệ bịa tên gói trung bình ít nhất 5,2% với mô hình thương mại và 21,7% với mô hình mã nguồn mở, tổng cộng 205.474 tên gói bịa khác nhau. Cộng đồng gọi kiểu tấn công khai thác điều này là *slopsquatting*.

Phòng thủ có bốn lớp.

**Lớp 1: duyệt trước khi thêm dependency.** Mọi dependency mới phải qua người duyệt, và có thể tự động hóa bước sàng lọc đầu tiên:

{{py:chapter-29/cl_typosquat_phat_hien}}
{{out:chapter-29/cl_typosquat_phat_hien}}

Công cụ chuẩn hóa tên theo [PEP 503](https://peps.python.org/pep-0503/) (chữ thường, gộp `-`, `_`, `.`), nên `NumPy` và `python_dateutil` được nhận ra đúng là gói tin cậy. `reqeusts` (đảo hai chữ), `nunpy` (thay một chữ) và `urlib3` (thiếu một chữ) đều cách gói thật đúng 1 thao tác chỉnh sửa, và bị đánh dấu nghi ngờ. Hàm `distance` tính khoảng cách Damerau–Levenshtein rút gọn, đếm cả phép đổi chỗ hai ký tự kề nhau như một thao tác, vì gõ đảo chữ là lỗi phổ biến nhất. `pytest-cov` và `polars` không gần gói nào trong danh sách, nên nhận "CHƯA BIẾT": không phải độc hại, chỉ là cần một người đọc trang dự án, xem người bảo trì và ngày tạo. Gói `openpyxl-styles-pro` của Minh sẽ rơi vào nhóm này. Một gói chín ngày tuổi không có mã nguồn đủ để người duyệt từ chối.

**Lớp 2: lockfile có hash.** `uv.lock` ghi phiên bản chính xác *và* hash sha256 của từng file wheel/sdist. Khi cài, uv tải file về, tính hash, so với lockfile, và từ chối nếu lệch. Ví dụ sau đọc chính `code/uv.lock` của sách bằng `tomllib` (Chương 12):

{{py:chapter-29/cl_kiem_tra_lockfile}}
{{out:chapter-29/cl_kiem_tra_lockfile}}

Lockfile của sách có 7 gói lấy từ registry với 35 file, gói nào cũng có hash. Hai dependency khai báo trong `pyproject.toml` (`numpy>=2.3`, `pytest>=9`) được khóa ở 2.5.5 và 9.2.0. Phần cuối mô phỏng bước installer kiểm hash: thêm đúng một byte vào "file tải về" là hash lệch và việc cài bị từ chối. Lockfile không cho biết một gói *có tốt không*. Nó bảo đảm rằng thứ bạn đã duyệt hôm qua chính là thứ được cài hôm nay, trên mọi máy. Bản `1.2.3` của một gói không thể bị tráo nội dung sau lưng bạn.

**Lớp 3: quét lỗ hổng đã biết.** [pip-audit](https://pypi.org/project/pip-audit/), thuộc PyPA, được Trail of Bits bảo trì một phần với hỗ trợ của Google, đối chiếu danh sách gói với cơ sở dữ liệu lỗ hổng (mặc định là Python Packaging Advisory Database qua API của PyPI, tùy chọn OSV). Job `audit` trong CI xuất lockfile ra định dạng requirements bằng `uv export`, rồi chạy `uvx pip-audit --strict -r requirements.txt`. Cờ `--strict` làm audit thất bại nếu không thu thập được thông tin của bất kỳ dependency nào, tránh trường hợp "không tìm thấy lỗ hổng" chỉ vì công cụ không kiểm được.

**Lớp 4: nguồn gốc có chữ ký.** Hash trong lockfile chứng minh file *không đổi*, nhưng không chứng minh file *được ai tạo ra*. [PEP 740](https://peps.python.org/pep-0740/) (Final) mở rộng API upload và API simple repository để chỉ mục như PyPI nhận, xác minh và phục vụ *attestation*, tức chữ ký số gắn với từng file phát hành. [Blog PyPI](https://blog.pypi.org/posts/2024-11-14-pypi-now-supports-digital-attestations/) thông báo PyPI đã hoàn tất hỗ trợ PEP 740 vào tháng 11/2024. Attestation được tạo và đăng *mặc định* cho dự án phát hành từ GitHub Actions bằng Trusted Publishing qua action `pypa/gh-action-pypi-publish`. Khi Sổ nhỏ phát hành package (Chương 23), nhóm sẽ dùng đúng đường này. Trusted Publishing cũng có nghĩa là không còn API token PyPI dài hạn nằm trong secret của repo.

Bốn lớp này không thay thế nhau. Lockfile không chặn được gói độc ngay từ phiên bản đầu tiên. Audit chỉ biết lỗ hổng *đã công bố*. Attestation chứng minh nguồn gốc chứ không chứng minh ý định tốt. Lớp người duyệt, chậm và đắt, vẫn là lớp duy nhất hỏi được câu "mình có thật sự cần gói này không?".

## Góc chuyên sâu: chi phí của việc quan sát chương trình

Mọi công cụ trong chương này đều *quan sát* code: linter đọc cây cú pháp, coverage theo dõi từng dòng chạy. Cách chúng quan sát quyết định chúng chạy nhanh hay chậm.

**Linter: AST một lần, nhiều luật.** Linter tí hon của ta gọi `ast.parse` một lần, rồi một lượt `NodeVisitor` áp dụng mọi luật. Độ phức tạp là O(số nút). Phần đắt nhất trong Python là `generic_visit`: với mỗi nút, nó duyệt `_fields`, gọi `getattr`, tra phương thức `visit_<Tên>` bằng chuỗi. Đó là hàng trăm lệnh bytecode cho mỗi nút. Ruff viết bằng Rust, tự parse bằng parser riêng, và trong một lượt duyệt áp dụng mọi luật đã bật, trên nhiều file song song. Khoảng cách 10–100 lần mà Astral công bố đến từ đó. Thuật toán không khác, chỉ là "vòng lặp đã rời khỏi Python", đúng như câu chuyện numpy ở Chương 27.

**Coverage thời `sys.settrace`.** Trước Python 3.12, coverage.py dùng `sys.settrace`. Interpreter gọi hàm trace ở *mọi* sự kiện `line` của *mọi* frame, mãi mãi. Một vòng lặp chạy một triệu lần thì hàm trace cũng bị gọi một triệu lần, dù dòng đó đã được đánh dấu "đã chạy" từ lần đầu. Coverage.py có lõi viết bằng C (`ctrace`) để giảm chi phí mỗi lần gọi, nhưng *số lần gọi* thì không giảm được. Đó là lý do chạy test kèm coverage từng chậm hơn hẳn chạy test thường.

**`sys.monitoring` và `DISABLE`.** PEP 669 đổi cách làm. Công cụ đăng ký callback cho từng loại sự kiện, có thể chỉ trên từng code object (`set_local_events`). Quan trọng nhất, callback có thể trả về `sys.monitoring.DISABLE` để *tắt sự kiện đó tại đúng vị trí đó*. Bên dưới, CPython thực thi điều này bằng cách sửa bytecode. Khi bật theo dõi, các lệnh được thay bằng phiên bản "instrumented" (`INSTRUMENTED_LINE`, `INSTRUMENTED_CALL`...). Khi callback trả về `DISABLE`, lệnh tại offset đó được khôi phục về bản thường. Lần chạy sau, interpreter không còn đi qua đường kiểm tra nào nữa. Output của `cl_coverage_sys_monitoring.py` chứng minh điều này: 1.000 lần gọi hàm, mỗi lần chạy 3 dòng, tức 3.000 sự kiện tiềm năng, nhưng callback chỉ chạy **3 lần**. Coverage chỉ cần biết dòng nào *đã từng* chạy, nên sau lần đầu, chi phí ở dòng đó về gần 0.

Có một chi tiết dễ bỏ qua: bộ đếm `calls` trong ví dụ tính *mọi* lần callback được gọi, kể cả cho code object khác. Ta chỉ bật sự kiện trên đúng `phi_van_chuyen.__code__` bằng `set_local_events`, nên không có code object nào khác kích hoạt callback. Nếu dùng `set_events` (toàn cục), callback sẽ được gọi cho mọi dòng của mọi hàm trong tiến trình, kể cả code của pytest. Phạm vi theo dõi cũng là một quyết định hiệu năng.

`sys.monitoring` cấp sáu ID công cụ: `DEBUGGER_ID` là 0, `COVERAGE_ID` là 1, tiếp đó là profiler và optimizer. Nhờ vậy debugger, coverage và profiler cùng gắn được vào một tiến trình mà không giẫm chân nhau như thời `settrace` chỉ có một slot duy nhất. Ví dụ gọi `free_tool_id` trong `finally` để trả lại ID. Quên bước này thì lần `use_tool_id` sau, ví dụ của một plugin pytest, sẽ báo lỗi ID đã bị chiếm.

**Hash trong lockfile: O(kích thước file), một lần.** Kiểm sha256 tốn thời gian tuyến tính theo kích thước wheel, nhanh hơn tải mạng nhiều. Đó là lý do không có cớ nào để tắt nó. uv tính hash *trong lúc* tải, theo dòng dữ liệu, không đọc file hai lần. Còn chi phí của *không* kiểm hash thì không tính bằng mili giây.

## Lỗi thường gặp

**Bật mọi luật lint trên codebase cũ.** Hàng nghìn cảnh báo khiến mọi người tắt linter. Bật dần từng nhóm luật, sửa sạch rồi mới khóa lại trong CI.

**pre-commit chạy cả bộ test.** Commit mất hai phút, mọi người quen gõ `--no-verify`. pre-commit chỉ dành cho kiểm tra vài giây, còn lại để CI chạy.

**Không commit `uv.lock`**, hoặc chạy `uv sync` thiếu `--locked` trong CI. Khi đó mỗi lần CI chạy có thể cài một bộ phiên bản khác nhau. Với ứng dụng, *luôn* commit lockfile.

**Ghim action theo tag hay nhánh** (`@main`, `@v4`). Ghim theo SHA đầy đủ, kèm chú thích phiên bản, và để bot cập nhật.

**Lấy coverage làm chỉ tiêu.** "Phải đạt 100%" sinh ra test không có `assert`. Dùng coverage để tìm chỗ thiếu test, đặt ngưỡng vừa phải.

**`uv add` theo gợi ý của AI mà không kiểm tra.** Mở trang dự án, xem mã nguồn, người bảo trì, ngày tạo, lượt tải. Nghi ngờ mọi gói mới tạo có tên na ná gói nổi tiếng.

**`# type: ignore` và `# noqa` không ghi lý do.** Sáu tháng sau không ai biết vì sao chúng ở đó. Luôn ghi mã luật cụ thể (`# noqa: S603`) và lý do ngắn.

## Bài tập

1. **Thêm luật cho linter.** Thêm vào `cl_linter_mini_ast.py` luật `SN006`: cảnh báo `print(...)` trong code thư viện (gợi ý dùng `logging`, Chương 10), nhưng bỏ qua khi nằm trong khối `if __name__ == "__main__":`. Viết hai ca dương tính và hai ca âm tính trong test.
2. **Coverage nhánh.** Mở rộng `cl_coverage_sys_monitoring.py` để đo coverage *nhánh* bằng sự kiện `BRANCH_LEFT` và `BRANCH_RIGHT` của `sys.monitoring` (có từ Python 3.14). Báo cáo `if` nào mới đi một nhánh. Kiểm tra tên sự kiện trên Python 3.15 của bạn trước khi viết.
3. **Đo `settrace` so với `sys.monitoring`.** Viết script đếm số dòng đã chạy của một hàm được gọi 100.000 lần bằng hai cách: `sys.settrace` và `sys.monitoring` có trả về `DISABLE`. So thời gian chạy với lần chạy không theo dõi. In kết quả dạng tỉ lệ.
4. **Kiểm tra lockfile chặt hơn.** Mở rộng `cl_kiem_tra_lockfile.py` để: (a) cảnh báo gói chỉ có sdist mà không có wheel (phải build lúc cài, tức chạy code của gói ngay lúc cài); (b) liệt kê gói lấy từ nguồn không phải `https://pypi.org/simple`; (c) thoát với mã khác 0 nếu có vi phạm, để dùng được trong CI.
5. **Thử thách: ghim SHA cho chính repo sách.** Workflow `.github/workflows/ci.yml` của repo sách đang dùng tag (`actions/checkout@v4`, `astral-sh/setup-uv@v6`). Viết script Python dùng `re` để tìm mọi dòng `uses:` *không* ghim bằng SHA 40 ký tự hex và in cảnh báo. Đề xuất (nhưng chưa sửa) bản ghim SHA cho từng action, kèm cách bạn xác minh SHA đó đúng là commit của tag tương ứng.

**Gợi ý.** (1) Khi duyệt, giữ một biến cờ "đang trong khối main". Kiểm tra `ast.If` có `test` là `Compare` giữa `__name__` và `"__main__"`. (2) Đăng ký callback cho từng sự kiện nhánh. Tham số của callback cho biết offset nguồn và đích. (3) `settrace` phải trả về chính hàm trace để tiếp tục nhận sự kiện `line` trong frame. Trên máy tác giả, khoảng cách giữa hai cách lên tới nhiều lần. (4) Gói có `sdist` mà không có `wheels` trong `uv.lock`. Nguồn nằm ở `source.registry`. (5) Regex `@[0-9a-f]{40}\b`. Xác minh bằng `git ls-remote https://github.com/<owner>/<repo> refs/tags/<tag>`, nhớ rằng tag có thể là annotated tag trỏ tới commit.

## Tóm tắt

- Lỗi bị bắt càng sớm càng rẻ: editor → pre-commit → CI → review → production. Máy kiểm những gì mô tả được bằng luật, người review tập trung vào thiết kế và ý nghĩa. Code do AI sinh *trông* chuyên nghiệp nên càng cần lưới tự động.
- Ruff (Rust, của Astral) gộp linter và formatter. Linter bản chất là duyệt AST theo luật, như linter tí hon `SN001`–`SN005`. Bật luật dần dần, và viết luật nghiệp vụ riêng khi cần.
- Kiểm tra kiểu (mypy, pyright, ty): chọn một làm cổng chặn CI. ty mới và nhanh, nhưng hãy đọc chính sách phiên bản của nó trước khi dựa vào.
- Coverage tìm dòng chưa test, không chứng minh code đúng. Coverage.py dùng `sys.monitoring` (PEP 669) làm mặc định từ Python 3.14. Nhờ `DISABLE`, mỗi dòng chỉ tốn một lần callback.
- pre-commit cho phản hồi nhanh trên máy, CI chạy lại mọi thứ và là cổng chặn thật: `uv sync --locked`, action ghim SHA, `permissions` tối thiểu, ma trận hệ điều hành, job audit riêng.
- Chuỗi cung ứng có bốn lớp: duyệt dependency (typosquatting, tên gói AI bịa), lockfile có hash sha256, pip-audit cho lỗ hổng đã công bố, attestation PEP 740 cùng Trusted Publishing cho nguồn gốc. Không lớp nào thay được câu hỏi "mình có cần gói này không?".
