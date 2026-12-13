---
chapter: 2
title: "Cài đặt Python 3.15 và môi trường làm việc"
part: 1
code: code/chapter-02
---

# Chương 2. Cài đặt Python 3.15 và môi trường làm việc

## Mục tiêu

"Máy em chạy được mà" là câu nói tốn nhiều giờ công nhất trong nghề lập trình Python. Gần như luôn có cùng một nguyên nhân: hai máy, hoặc thậm chí hai cửa sổ terminal trên cùng một máy, đang dùng hai bản Python khác nhau với hai bộ thư viện khác nhau. Chương này giúp bạn dựng một môi trường mà bạn kiểm soát được hoàn toàn. Đọc xong, bạn sẽ:

- biết trên máy mình có những bản Python nào, và lệnh `python` thực sự gọi bản nào;
- cài Python 3.15 và công cụ uv, chạy được code mẫu của sách bằng một lệnh;
- dùng REPL để thử nghiệm nhanh, và biết những điểm mới của REPL từ Python 3.13;
- hiểu môi trường ảo (virtual environment) là gì, vì sao mỗi dự án cần một cái, và nó hoạt động thế nào;
- tạo một dự án có `pyproject.toml`, thêm thư viện, khóa phiên bản bằng `uv.lock`;
- hiểu `sys.path`, vì sao đặt tên file `csv.py` có thể làm hỏng chương trình;
- ở Góc chuyên sâu, thấy chuyện gì xảy ra từ lúc gõ `python` tới khi dòng code đầu tiên chạy.

## Câu chuyện: "máy em chạy được mà"

Chiều thứ Sáu, Lan về chỗ, quyết tâm tự chạy lại script của anh Quân trên máy mình. Cô mở PowerShell, gõ `python`. Thay vì trình thông dịch, Microsoft Store bật lên, mời cô cài Python. Cô đóng nó, nhớ ra năm ngoái từng tải một bản Python từ python.org để học theo một khóa học trực tuyến. Gõ `py --version`: Python 3.11. Cô chạy script. Nó chạy, in ra 70.000 đồng. Cô nhắn anh Quân: "Em chạy được rồi ạ!"

Thứ Hai, anh Quân gửi cô bản mới của script, có dùng numpy để tính thống kê. Lan chạy: `ModuleNotFoundError: No module named 'numpy'`. Cô làm theo một bài trên mạng, gõ `pip install numpy`. Cài thành công. Chạy lại: vẫn lỗi y nguyên.

Anh Quân sang, nhìn màn hình vài giây.

— Em có ba bản Python trên máy. `pip` cài numpy vào một bản, `py` chạy script bằng bản khác. Python nào cũng có kho thư viện riêng của nó.

— Thế em gỡ bớt đi ạ?

— Không cần gỡ. Mình sẽ làm cho mỗi dự án tự mang theo bản Python và thư viện của riêng nó, để không bao giờ phải đoán nữa. — Anh mở trình duyệt, gõ địa chỉ trang cài uv. — Và từ giờ, trước khi hỏi "sao không chạy", em luôn hỏi câu này trước: "mình đang chạy Python nào?"

## Kiến thức

### 1. "Python" trên máy bạn là cái gì?

Trình thông dịch Python là một chương trình bình thường: trên Windows là file `python.exe`, trên macOS và Linux thường là `python3`. Một máy có thể có nhiều bản cùng lúc. macOS và nhiều bản Linux cài sẵn một bản Python cho hệ điều hành dùng. Bạn có thể đã cài thêm từ python.org, Microsoft Store, Homebrew, Anaconda. Mỗi bản có thư mục riêng, và quan trọng nhất là **thư mục thư viện riêng** (`site-packages`).

Khi bạn gõ `python` trong terminal, hệ điều hành tìm file có tên đó trong danh sách thư mục của biến môi trường `PATH`, theo thứ tự, và chạy file đầu tiên tìm thấy. Trên Windows còn có thêm "app execution alias": nếu chưa có Python nào trong `PATH`, lệnh `python` mở Microsoft Store. Đó chính là điều Lan gặp.

Để biết lệnh `python` đang trỏ tới đâu, dùng:

```powershell
Get-Command python -All      # PowerShell: liệt kê mọi python trong PATH
py --list                    # trình quản lý Python của Windows (nếu có)
```

```bash
which -a python3             # macOS/Linux: mọi python3 trong PATH
python3 -c "import sys; print(sys.executable)"
```

Lệnh cuối là lệnh quan trọng nhất của chương: `sys.executable` là đường dẫn tuyệt đối tới chính trình thông dịch đang chạy. Khi nghi ngờ, hãy in nó ra, kể cả trong code của bạn.

Còn `pip`? `pip` là một chương trình riêng, thuộc về *một* bản Python cụ thể. Gõ `pip install numpy` thì `pip` đầu tiên trong `PATH` cài numpy vào `site-packages` của bản Python *nó* thuộc về, không nhất thiết là bản bạn dùng để chạy script. Vì vậy hướng dẫn chính thức khuyên luôn gọi `python -m pip install ...`: cờ `-m` bảo chính trình thông dịch đó chạy module `pip`, nên thư viện chắc chắn được cài vào đúng chỗ.

### 2. Cài uv và Python 3.15

Có nhiều cách cài Python. Sách chọn **uv**, công cụ do công ty Astral phát triển bằng Rust, vì nó gom vào một chỗ những việc trước đây cần năm sáu công cụ: cài chính Python, tạo môi trường ảo, cài thư viện, khóa phiên bản, chạy chương trình. Nó cũng nhanh hơn `pip` nhiều nhờ bộ nhớ đệm toàn cục và cài song song.

Cài uv theo [hướng dẫn chính thức](https://docs.astral.sh/uv/getting-started/installation/):

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```bash
# macOS và Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Mở terminal mới rồi cài Python 3.15:

```bash
uv --version                 # sách dùng uv 0.13
uv python install 3.15       # tải bản CPython 3.15 dựng sẵn
uv python list --only-installed
```

uv tải các bản CPython dựng sẵn, giải nén vào thư mục riêng của người dùng, không đụng tới bản Python hệ thống, không cần quyền quản trị. Muốn thử bản không có GIL (chương 19), cài thêm `uv python install 3.15t`.

Nếu bạn không muốn dùng uv, vẫn có thể cài từ [python.org](https://www.python.org/downloads/). Trên Windows, python.org chuyển dần sang **Python install manager** theo [PEP 773](https://peps.python.org/pep-0773/): lệnh `py install 3.15` cài một phiên bản, `py list` liệt kê các bản đã cài, còn bộ cài `.exe` truyền thống sẽ bị loại bỏ trước Python 3.16. Trên macOS, Homebrew (`brew install python@3.15`) là lựa chọn phổ biến. Mọi thứ trong sách vẫn chạy với các cách cài này; bạn chỉ cần thay `uv run` bằng việc tự kích hoạt môi trường ảo (mục 4).

Kiểm tra lại bằng cách chạy code mẫu của sách từ thư mục gốc của kho mã nguồn:

```bash
uv run --project code python code/chapter-01/tong_doanh_thu_dau_tien.py
```

Lệnh này làm khá nhiều việc. uv đọc `code/pyproject.toml` và `code/.python-version` để biết dự án cần Python 3.15 với numpy và pytest; tạo môi trường ảo `code/.venv` nếu chưa có; cài đúng phiên bản thư viện ghi trong `code/uv.lock`; rồi chạy script bằng trình thông dịch của môi trường đó. Lần sau, mọi thứ đã sẵn, lệnh chạy gần như tức thì.

### 3. REPL: phòng thí nghiệm của bạn

Gõ `python` không kèm tên file, bạn vào **REPL** (Read-Eval-Print Loop): trình thông dịch đọc một lệnh, tính, in kết quả, rồi chờ lệnh tiếp. Với code mẫu của sách, dùng `uv run --project code python`.

```pycon
>>> 45_000 + 25_000
70000
>>> _ * 2
140000
>>> sales = [45_000, 25_000]
>>> sum(sales)
70000
>>> type(sales)
<class 'list'>
```

Trong REPL, bạn không cần `print`: giá trị của biểu thức được in tự động. Biến đặc biệt `_` giữ kết quả gần nhất. Hai hàm bạn sẽ dùng nhiều nhất là `help(x)`, xem tài liệu của bất kỳ thứ gì, và `dir(x)`, liệt kê các thuộc tính của một đối tượng. Gõ `help(str.split)` để thử.

Từ Python 3.13, CPython có REPL mới, viết lại dựa trên REPL của PyPy. Những điểm bạn sẽ thấy ngay: sửa được cả khối nhiều dòng (một vòng `for` hay một hàm) bằng phím mũi tên thay vì gõ lại từng dòng; dán một đoạn code dài mà không bị lỗi thụt lề; `exit` và `quit` không cần ngoặc; F1 mở trình xem tài liệu, F2 xem lịch sử lệnh không kèm dấu nhắc, F3 bật chế độ dán. Từ 3.14, REPL tô màu cú pháp. Nếu cần REPL cũ (ví dụ terminal không hỗ trợ), đặt biến môi trường `PYTHON_BASIC_REPL=1`.

> **Lưu ý:** REPL để thử, không để làm việc thật. Đoạn nào thử thành công, chép vào file `.py`. Một phiên REPL đóng lại là mọi thứ biến mất.

Thói quen của anh Quân: mỗi khi đọc tới một hàm lạ trong sách hay trong code người khác, mở REPL thử ngay với một ví dụ nhỏ. Mọi đoạn `>>>` trong sách đều được viết để bạn gõ lại được.

### 4. Môi trường ảo: mỗi dự án một thế giới

Vấn đề của Lan sâu hơn chuyện "nhiều bản Python". Kể cả khi chỉ có một bản, hai dự án có thể cần hai phiên bản khác nhau của cùng một thư viện: dự án cũ cần numpy 1.x, dự án mới cần numpy 2.x. Cài chung vào một `site-packages` thì một trong hai sẽ hỏng.

**Môi trường ảo** (virtual environment, gọi tắt venv) giải quyết việc này. Nó là một thư mục chứa ba thứ: một "bản sao nhẹ" của trình thông dịch (thường là liên kết hoặc file chạy nhỏ trỏ về bản Python gốc), một thư mục `site-packages` riêng, và một file cấu hình `pyvenv.cfg`. Thư viện cài trong venv chỉ nằm trong venv. Xóa thư mục là xóa sạch.

Cách truyền thống, không cần uv:

```bash
python3.15 -m venv .venv          # tạo venv trong thư mục .venv
source .venv/bin/activate         # macOS/Linux: kích hoạt
python -m pip install numpy
```

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1      # Windows: kích hoạt
python -m pip install numpy
```

"Kích hoạt" không có gì bí ẩn: script `activate` chỉ đặt thư mục `bin` (hoặc `Scripts`) của venv lên đầu `PATH`, để lệnh `python` tìm thấy bản trong venv trước. Bạn hoàn toàn có thể không kích hoạt mà gọi thẳng `.venv/bin/python script.py`. uv làm đúng như vậy: `uv run` không kích hoạt gì, nó gọi thẳng trình thông dịch trong `.venv`.

Làm sao một chương trình biết nó đang chạy trong venv? Ví dụ sau trả lời bằng cách so `sys.prefix` (thư mục gốc của môi trường đang dùng) với `sys.base_prefix` (thư mục của bản Python gốc).

{{py:chapter-02/kiem_tra_moi_truong_ao}}

{{out:chapter-02/kiem_tra_moi_truong_ao}}

Hai giá trị khác nhau nghĩa là ta đang ở trong venv, ở đây là `code/.venv` mà uv tạo cho code mẫu của sách. File `pyvenv.cfg` có khóa `home` trỏ về bản Python gốc, `version_info` ghi phiên bản, `include-system-site-packages` cho biết venv có được nhìn thấy thư viện của bản gốc hay không (mặc định là không). Khóa `uv` cho biết venv này do uv tạo. Và numpy nằm trong `site-packages` của venv, không phải của Python gốc.

> **Lưu ý:** nhiều bản Linux và Homebrew đánh dấu Python hệ thống là "externally managed" theo [PEP 668](https://peps.python.org/pep-0668/): `pip install` vào đó sẽ bị từ chối với lỗi `externally-managed-environment`. Đừng tìm cách vượt qua bằng `--break-system-packages`. Hãy dùng venv.

Đừng đưa thư mục `.venv` lên Git. Nó chứa file nhị phân phụ thuộc hệ điều hành, và có thể tạo lại bất cứ lúc nào từ `pyproject.toml` và `uv.lock`.

### 5. Một dự án Python có cấu trúc thế nào

Script một file đủ cho tuần đầu. Khi có nhiều file, có test, có thư viện ngoài, bạn cần một **dự án**: một thư mục có `pyproject.toml` ở gốc. File này, chuẩn hóa qua [PEP 518](https://peps.python.org/pep-0518/) và [PEP 621](https://peps.python.org/pep-0621/), mô tả tên dự án, phiên bản, phiên bản Python cần thiết, và các thư viện phụ thuộc. Nó viết bằng TOML, một định dạng cấu hình dễ đọc.

Với uv, tạo dự án mới:

```bash
uv init --app so-nho        # tạo thư mục so-nho với pyproject.toml, main.py, README.md
cd so-nho
uv add numpy                # thêm thư viện, cập nhật pyproject.toml và uv.lock
uv add --dev pytest         # thư viện chỉ dùng khi phát triển
uv run main.py              # chạy trong venv của dự án (tự tạo nếu chưa có)
uv sync                     # đồng bộ .venv theo uv.lock (sau khi git pull chẳng hạn)
```

Có hai file quan trọng mà người mới hay nhầm vai trò. `pyproject.toml` ghi **ý định**: "tôi cần numpy từ 2.3 trở lên". `uv.lock` ghi **sự thật**: "lần cài này dùng đúng numpy bản X, tải từ địa chỉ Y, có mã băm Z", cho cả các thư viện mà numpy kéo theo. Bạn commit cả hai lên Git. Đồng nghiệp chạy `uv sync` sẽ có đúng môi trường như bạn, tới từng byte. Đó là cách chấm dứt câu "máy em chạy được". File `.python-version` ghi phiên bản Python mà uv sẽ dùng cho dự án.

Ví dụ sau dựng một dự án mẫu kiểu **src layout**, cấu trúc mà chương 23 sẽ dùng để đóng gói Sổ nhỏ, rồi đọc `pyproject.toml` bằng `tomllib`, module đọc TOML có trong thư viện chuẩn từ Python 3.11.

{{py:chapter-02/du_an_mau_pyproject}}

{{out:chapter-02/du_an_mau_pyproject}}

Trong src layout, mã nguồn nằm trong `src/<tên_gói>/`, test nằm trong `tests/`. Lý do tách như vậy sẽ rõ ở mục 6: nó ngăn test vô tình import code từ thư mục hiện tại thay vì từ gói đã cài. Bảng `[project.scripts]` khai báo một lệnh `so-nho` gọi hàm `main` trong `so_nho/cli.py`. Bảng `[dependency-groups]` (chuẩn hóa ở PEP 735) chứa thư viện chỉ dùng khi phát triển, không đi theo sản phẩm.

Với script đơn lẻ không đáng thành dự án, uv hỗ trợ **metadata nội tuyến** theo [PEP 723](https://peps.python.org/pep-0723/): khai báo phụ thuộc ngay trong một khối chú thích ở đầu file.

```python
# /// script
# requires-python = ">=3.15"
# dependencies = ["numpy"]
# ///
import numpy as np
print(np.arange(5).sum())
```

Chạy bằng `uv run bao_cao_nhanh.py`: uv đọc khối chú thích, tạo môi trường tạm có numpy, rồi chạy. Lệnh `uv init --script ten.py` tạo sẵn khối này cho bạn.

### 6. Chạy một chương trình Python: file, module và `sys.path`

Có ba cách chính để đưa code cho trình thông dịch:

```bash
python tong_doanh_thu.py          # chạy một file
python -m http.server 8000        # chạy một module theo tên (tìm trong sys.path)
python -c "print(45_000 + 25_000)" # chạy một chuỗi lệnh
```

Khi chạy một file, biến đặc biệt `__name__` của file đó có giá trị `"__main__"`. Khi file đó được `import` từ nơi khác, `__name__` là tên module. Vì vậy bạn sẽ gặp mẫu này khắp nơi:

```python
def main() -> None:
    print("Sổ nhỏ chào bạn")

if __name__ == "__main__":
    main()
```

Phần trong `if` chỉ chạy khi file được chạy trực tiếp, không chạy khi bị import. Test (chương 13) cần điều này để import hàm mà không vô tình chạy cả chương trình.

Khi gặp `import csv`, Python tìm module tên `csv` trong danh sách thư mục `sys.path`, theo thứ tự, và dùng cái tìm thấy đầu tiên. Phần tử đầu tiên của `sys.path` là **thư mục chứa script đang chạy**. Điều này tiện, vì bạn import được các file nằm cạnh script. Nhưng nó cũng là bẫy: nếu bạn đặt tên file của mình trùng với một module chuẩn, file của bạn sẽ che module chuẩn.

{{py:chapter-02/sys_path_va_ten_file_trung}}

{{out:chapter-02/sys_path_va_ten_file_trung}}

Dòng thứ hai là lỗi mà gần như mọi người mới đều gặp một lần: tạo file `csv.py` để thử thư viện csv, hoặc `random.py` để thử số ngẫu nhiên, rồi nhận về những lỗi rất khó hiểu kiểu `AttributeError: module 'csv' has no attribute 'DictReader'`. Cờ `-P` (từ Python 3.11) tắt việc chèn thư mục script vào `sys.path`, nhưng cách sửa đúng là đổi tên file. Từ 3.13, khi lỗi kiểu này xảy ra, thông báo lỗi của CPython còn gợi ý rằng file của bạn có thể đang che module chuẩn.

### 7. Editor và cấu hình tối thiểu

Bạn có thể viết Python bằng bất kỳ trình soạn thảo nào. Hai lựa chọn phổ biến nhất là VS Code với tiện ích Python của Microsoft, và PyCharm của JetBrains. Với cả hai, việc quan trọng nhất là **chọn đúng trình thông dịch**: trỏ editor tới `.venv` của dự án. VS Code thường tự phát hiện `.venv` ở gốc dự án; nếu không, dùng lệnh "Python: Select Interpreter". Nếu bỏ qua bước này, editor sẽ gạch đỏ `import numpy` dù chương trình chạy bình thường, vì editor đang nhìn vào một bản Python khác.

Cấu hình tối thiểu nên có: file lưu dạng UTF-8 (mặc định ở mọi editor hiện đại), thụt lề bằng 4 dấu cách, không dùng tab. Công cụ định dạng và kiểm tra code như ruff sẽ được giới thiệu ở chương 29; trước mắt, hãy để editor lo phần thụt lề.

## Góc chuyên sâu: từ lúc gõ `python` tới dòng code đầu tiên

Bạn gõ `python script.py` và Enter. Trước khi dòng đầu tiên của `script.py` chạy, CPython đã làm khá nhiều việc. Hiểu chúng giúp bạn gỡ những lỗi môi trường khó nhất.

**Bước 1: tìm "nhà".** Trình thông dịch cần biết thư viện chuẩn nằm ở đâu. Nó bắt đầu từ vị trí file chạy của chính nó. Nếu thấy file `pyvenv.cfg` ở thư mục đó hoặc thư mục cha, nó biết mình đang ở trong venv: đọc khóa `home` để tìm bản Python gốc (nơi có thư viện chuẩn), và đặt `sys.prefix` về thư mục venv. Toàn bộ "phép màu" của venv chỉ có vậy: một file text nhỏ đặt cạnh trình thông dịch. Không có biến môi trường nào, không có registry nào.

**Bước 2: nạp các module lõi.** Một số module cần cho quá trình khởi động, như `os`, `codecs`, `io`, được **đóng băng** (frozen) vào chính file thực thi từ Python 3.11: bytecode của chúng được biên dịch sẵn và nhúng vào trình thông dịch, nên không cần đọc file nào từ đĩa. Bạn có thể kiểm tra:

```pycon
>>> import importlib.util
>>> importlib.util.find_spec("os").origin
'frozen'
```

**Bước 3: chạy module `site`.** Đây là module được import tự động lúc khởi động (trừ khi dùng cờ `-S`). Nó thêm thư mục `site-packages` vào `sys.path`, đọc các file `.pth` trong đó (mỗi dòng là một đường dẫn cần thêm, hoặc một lệnh `import` cần chạy), rồi thử import `sitecustomize` và `usercustomize` nếu có. Đây là lý do một thư viện cài trong venv "tự nhiên" import được.

**Bước 4: chuẩn bị `sys.path[0]` và chạy script.** Thư mục chứa script được chèn vào đầu `sys.path` (trừ khi dùng `-P`), file được biên dịch thành bytecode như ta thấy ở chương 1, và vòng lặp thông dịch bắt đầu.

Ví dụ sau đo các bước này một cách gián tiếp: đếm số module đã nạp sẵn trong `sys.modules` khi chạy với các cờ khác nhau.

{{py:chapter-02/khoi_dong_trinh_thong_dich}}

{{out:chapter-02/khoi_dong_trinh_thong_dich}}

Trên máy tác giả, chỉ riêng việc khởi động đã nạp 36 module, trong đó 13 module đến từ `site` và những gì nó kéo theo (so với 23 khi dùng `-S`). `import csv` kéo thêm 5 module nữa. Và không có `site` thì cũng không có `site-packages` trong `sys.path`: numpy biến mất. Cờ `-I` (isolated) bỏ qua mọi biến môi trường `PYTHON*` và thư mục site của người dùng, tiện khi bạn muốn loại trừ ảnh hưởng của môi trường.

Muốn biết module nào nạp chậm, dùng `-X importtime`. Lệnh sau in ra (vào stderr) thời gian import của từng module, tính bằng micro giây, cột thứ hai là thời gian cộng dồn cả module con:

```bash
uv run --project code python -X importtime -c "import csv"
```

Đây là công cụ đầu tiên anh Quân dùng khi một công cụ dòng lệnh khởi động mất vài giây: thường thủ phạm là một thư viện lớn được import ở đầu file mà hiếm khi dùng tới. Chương 8 sẽ giới thiệu `lazy import` (từ Python 3.15, PEP 810) để giải quyết đúng vấn đề này.

Cuối cùng là `__pycache__`. Lần đầu import một module, CPython biên dịch nó thành bytecode và lưu vào `__pycache__/ten.cpython-315.pyc`. Lần sau, nếu thời điểm sửa đổi và kích thước file nguồn không đổi, CPython nạp thẳng bytecode, bỏ qua bước phân tích cú pháp. Tên file chứa `cpython-315` (chính là `cache_tag` ở chương 1), nên nhiều phiên bản Python có thể dùng chung một thư mục mà không ghi đè lên nhau. Thư mục này an toàn để xóa và không nên đưa lên Git. Lưu ý là script chạy trực tiếp (`python script.py`) không được lưu `.pyc`; chỉ module được import mới có.

## Lỗi thường gặp

**`pip install` thành công nhưng vẫn `ModuleNotFoundError`.** Thư viện được cài vào một bản Python khác bản đang chạy script. Kiểm tra bằng `python -c "import sys; print(sys.executable)"` và `python -m pip --version` (dòng in ra có đường dẫn). Cách sửa bền vững: dùng venv hoặc `uv add`, và luôn gọi `python -m pip` thay cho `pip`.

**Đặt tên file trùng module chuẩn.** `csv.py`, `random.py`, `json.py`, `email.py`, `test.py`, `numpy.py` đều là những cái tên gây họa. Nếu đã lỡ, nhớ xóa cả `__pycache__/` tương ứng sau khi đổi tên.

**Commit `.venv` lên Git, hoặc không commit `uv.lock`.** Ngược hoàn toàn với điều nên làm. `.venv` nằm trong `.gitignore`. `uv.lock` phải được commit với ứng dụng để mọi người có cùng môi trường.

**Gõ lệnh terminal trong REPL, hoặc gõ Python trong terminal.** Thấy dấu `>>>` nghĩa là bạn đang trong Python: `uv add numpy` sẽ là lỗi cú pháp. Gõ `exit` để ra. Ngược lại, gõ `print("x")` thẳng vào PowerShell cũng không chạy Python.

**PowerShell chặn script kích hoạt venv.** Lỗi "running scripts is disabled on this system" khi chạy `Activate.ps1`. Thay vì hạ chính sách bảo mật của cả máy, hãy dùng `uv run`, hoặc gọi thẳng `.\.venv\Scripts\python.exe`.

**Trộn lẫn conda và venv/uv.** Conda có hệ thống môi trường riêng. Kích hoạt môi trường conda rồi lại tạo venv bên trong là công thức cho những lỗi rất khó đoán. Chọn một hệ thống cho một dự án.

## Bài tập

1. Liệt kê mọi bản Python trên máy bạn (dùng các lệnh ở mục 1). Với mỗi bản, in `sys.executable` và `sys.version`. Lệnh `python` trong terminal của bạn đang trỏ tới bản nào?
2. Trong REPL, dùng `help()` và `dir()` để tìm hiểu `str.removeprefix`. Thử nó với chuỗi `"Cửa hàng 17"`. Tìm thêm hai phương thức của `str` mà bạn chưa biết, đoán chúng làm gì rồi thử.
3. Tạo dự án `thu-uv` bằng `uv init --app`, thêm numpy, xem nội dung `pyproject.toml` và tìm dòng numpy trong `uv.lock`. Xóa thư mục `.venv` rồi chạy `uv run main.py`: điều gì xảy ra?
4. Tạo một thư mục có file `random.py` chứa một dòng `print("bất ngờ!")`, và file `xuc_xac.py` gọi `import random; print(random.randint(1, 6))`. Chạy `xuc_xac.py`, giải thích kết quả. Sửa bằng hai cách: cờ `-P` và đổi tên file.
5. Viết script `moi_truong.py` in ra: phiên bản Python, có đang ở trong venv không, và numpy có import được không (dùng `importlib.util.find_spec("numpy")`, không import thật). Chạy nó bằng `uv run --project code` và bằng một Python khác trên máy bạn.
6. **Thử thách.** Dùng `python -X importtime -c "import numpy"` (trong môi trường code mẫu), chuyển stderr vào file, rồi viết một script nhỏ đọc file đó và in ra 5 module tốn thời gian import nhất (theo cột tự thân, cột đầu). Tổng thời gian import numpy trên máy bạn là bao nhiêu? So với `import csv`?

## Tóm tắt

- Một máy có thể có nhiều bản Python, mỗi bản có `site-packages` riêng. `sys.executable` cho biết bản nào đang chạy; `python -m pip` cài vào đúng bản đó.
- uv cài Python, tạo venv, cài và khóa thư viện, chạy chương trình. Code mẫu của sách chạy bằng `uv run --project code python ...`.
- REPL để thử nghiệm nhanh. REPL mới từ 3.13 sửa được khối nhiều dòng, dán code dễ dàng, tô màu từ 3.14.
- Môi trường ảo là một thư mục có trình thông dịch, `site-packages` riêng và `pyvenv.cfg`. Kích hoạt chỉ là sửa `PATH`.
- `pyproject.toml` ghi ý định, `uv.lock` ghi chính xác những gì được cài. Commit cả hai, không commit `.venv`.
- Python tìm module theo `sys.path`; thư mục của script đứng đầu, nên file trùng tên module chuẩn sẽ che module chuẩn.
- Khởi động CPython gồm: tìm `pyvenv.cfg`, nạp module lõi đã đóng băng, chạy `site` để thêm `site-packages` và xử lý `.pth`, rồi mới tới script của bạn.

Lan giờ đã có môi trường chạy được, giống hệt máy anh Quân. Chương sau, cô bắt đầu viết code thật, và gặp lỗi tiền đầu tiên của mình.
