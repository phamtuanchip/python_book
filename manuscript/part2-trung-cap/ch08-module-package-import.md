---
chapter: 8
title: "Module, package và hệ thống import"
part: 2
code: code/chapter-08
---

# Chương 8. Module, package và hệ thống import

## Mục tiêu

Một tệp `.py` là một module. Một thư mục các module là một package. Câu lệnh `import` nối chúng lại. Nghe đơn giản, và với chương trình nhỏ thì đúng là đơn giản. Nhưng khi chương trình lớn lên, hệ thống import là nơi sinh ra một họ lỗi rất riêng của Python: tệp tự đặt tên trùng thư viện chuẩn, import vòng tròn, "chạy được trong IDE nhưng không chạy được ở terminal", công cụ dòng lệnh mất cả giây để khởi động chỉ vì nạp những thứ không dùng tới.

Đọc xong chương này, bạn sẽ:

- hiểu `import` làm gì theo từng bước: tìm (*finder*), nạp (*loader*), chạy code module *một lần*, lưu vào `sys.modules`;
- tổ chức code thành package có `__init__.py`, import tương đối, `__all__`, và chạy package bằng `python -m`;
- hiểu `__name__ == "__main__"` thật ra nghĩa là gì;
- chẩn đoán và sửa hai lỗi kinh điển: che tên thư viện chuẩn và import vòng tròn;
- dùng `lazy import` (từ Python 3.15, PEP 810) để trì hoãn việc nạp module, và đo được lợi ích của nó;
- đi xuống tầng dưới: bytecode `IMPORT_NAME`, `sys.meta_path`, và tự viết một finder/loader.

## Câu chuyện: tệp csv.py của Lan

Thứ Hai đầu tháng 4/2026. Hoa Mai vừa đồng ý dùng thử công cụ cho cả 38 cửa hàng, và Lan quyết định chia `tong_doanh_thu.py` ba trăm dòng thành nhiều tệp. Cô tạo một thư mục `sonho`, đặt vào đó `tien.py` cho các hàm tiền, `doc_tep.py` cho phần đọc CSV, `bao_cao.py` cho phần in. Để thử nhanh mấy tùy chọn của module `csv` (dấu phân cách, ký tự trích dẫn), cô tạo thêm một tệp nháp ngay cạnh script chính, đặt tên rất tự nhiên: `csv.py`.

Script chính chết ngay dòng đầu tiên dùng `csv.DictReader`:

```text
AttributeError: module 'csv' has no attribute 'DictReader'
```

— Sao lại không có ạ? — Lan hỏi. — Chương trước em dùng `csv.DictReader` suốt mà.

Anh Quân nhìn cây thư mục và chỉ vào tệp nháp.

— `import csv` không biết em muốn module `csv` *nào*. Nó tìm theo một danh sách thư mục, và thư mục chứa script của em đứng đầu danh sách. Nó tìm thấy tệp nháp của em trước thư viện chuẩn, và từ đó cả tiến trình chỉ có một `csv` là tệp nháp ấy.

Lan đổi tên tệp nháp. Chương trình chạy được mười phút thì tới lỗi thứ hai: `bao_cao.py` cần bảng tồn kho trong `kho.py`, còn `kho.py` lại cần hàm in của `bao_cao.py`. `ImportError: cannot import name 'TON_KHO'`.

Chiều hôm đó anh Bảo ghé qua, cầm theo một câu hỏi khác hẳn:

— Cái công cụ dòng lệnh của em, gõ `--help` thôi mà mất gần nửa giây. Sau này cron chạy nó mỗi phút cho 38 cửa hàng đấy.

Anh Quân gật gù. — Ba lỗi, một nguyên nhân: em chưa biết `import` thật sự làm gì. Ngồi xuống đây.

## Kiến thức

### 1. import làm gì: tìm, nạp, chạy một lần, lưu cache

Khi Python gặp `import x`, nó làm bốn việc:

1. **Tra cache.** Nếu `"x"` đã có trong dict `sys.modules`, lấy luôn module đó, xong.
2. **Tìm.** Hỏi lần lượt các *finder* trong `sys.meta_path` xem ai biết module `x`. Finder trả về một *spec* (`ModuleSpec`): module ở đâu, ai nạp nó.
3. **Nạp và chạy.** Tạo một đối tượng module rỗng, *đặt nó vào `sys.modules` trước*, rồi để *loader* chạy toàn bộ code cấp module của `x` trong namespace của đối tượng đó.
4. **Gán tên.** Gán đối tượng module cho tên `x` trong namespace hiện tại.

```text
import x
   │
   ▼
"x" in sys.modules? ──có──► dùng lại module đã có ──────────────────┐
   │ không                                                          │
   ▼                                                                │
sys.meta_path: BuiltinImporter → FrozenImporter → PathFinder        │
   │ (PathFinder duyệt sys.path: thư mục script, stdlib, site-packages)
   ▼                                                                │
spec (origin, loader) ──► tạo module rỗng ──► sys.modules["x"] = m  │
                                   │                                │
                                   ▼                                │
                        loader chạy code của x.py trong m.__dict__  │
                                   │                                │
                                   ▼                                ▼
                         gán tên x trong namespace hiện tại ◄───────┘
```

Ví dụ đầu tiên cho thấy từng bước:

{{py:chapter-08/import_tim_module}}

{{out:chapter-08/import_tim_module}}

**`__name__` và `sys.path[0]`.** Khi chạy một tệp bằng `python ten_tep.py`, module đó có tên `__main__`, không phải tên tệp. Và thư mục chứa tệp được chèn vào đầu `sys.path`, nơi `PathFinder` tìm module. Đó là lý do `import _dem_nap` tìm thấy tệp `_dem_nap.py` nằm cạnh, và cũng là lý do tệp `csv.py` của Lan "thắng" thư viện chuẩn.

**Code module chạy đúng một lần.** `_dem_nap.py` in một dòng mỗi khi code cấp module của nó chạy. Hai câu `import _dem_nap` chỉ in một lần; lần thứ hai lấy từ `sys.modules`, và cả hai tên cùng trỏ tới một đối tượng. Đây là hành vi bạn nên dựa vào: module là singleton tự nhiên của Python. Một biến cấp module (một kết nối, một cache) được chia sẻ bởi mọi nơi import module đó. `importlib.reload` buộc chạy lại code (dòng in thứ hai), nhưng giữ *cùng* đối tượng module, nên những ai đã `from _dem_nap import X` vẫn cầm `X` cũ. `reload` dùng cho REPL và gỡ lỗi, đừng dùng trong code sản phẩm.

**Mỗi module ở đâu.** `importlib.util.find_spec` chạy bước "tìm" mà không nạp. Output cho thấy bốn loại nguồn: `sys` là module *built-in*, biên dịch sẵn vào tệp thực thi của Python, loader là `BuiltinImporter`; `_dem_nap` và `csv` là tệp nguồn nạp bởi `SourceFileLoader`; `json` là một *package* (origin là `__init__.py`, có `submodule_search_locations`); và `khong_ton_tai` không ai tìm thấy, nên `import` sẽ ném `ModuleNotFoundError` (lớp con của `ImportError`, từ Python 3.6). Còn một loại nữa không có trong ví dụ: module *frozen*, bytecode đóng băng vào tệp thực thi để khởi động nhanh. Từ Python 3.11, các module mà quá trình khởi động cần (như `os`, `codecs`, `io`) được đóng băng sẵn.

**Module là đối tượng thường.** `type(_dem_nap)` là `module`; namespace của nó là một dict (`vars(_dem_nap)`) với các khóa đặc biệt `__name__`, `__file__`, `__loader__`, `__spec__`, `__package__`... Và `sys.modules` có hơn 20 module dù script chỉ import 5: bản thân quá trình khởi động của Python đã nạp sẵn nhiều module.

Python cũng ghi bytecode đã biên dịch của mỗi module nguồn vào `__pycache__/ten.cpython-315.pyc` để lần sau khỏi biên dịch lại (chương 1 đã nhắc). Tệp `.pyc` được kiểm tra theo thời điểm sửa của tệp nguồn; xóa `__pycache__` luôn an toàn.

### 2. Package: thư mục có __init__.py

Một **package** là module có thể chứa module con. Dạng phổ biến nhất (*regular package*) là một thư mục có tệp `__init__.py`. Đây là bản rút gọn của package Sổ nhỏ mà Lan dựng, đặt trong `code/chapter-08/sonho_mini/`:

```text
sonho_mini/
├── __init__.py     # chạy khi "import sonho_mini"; định nghĩa API công khai
├── __main__.py     # chạy khi "python -m sonho_mini"
├── doc_tep.py      # đọc CSV; import tương đối module anh em .tien
└── tien.py         # hàm tiền: tong_tien, dinh_dang, _lam_tron
```

{{code:chapter-08/sonho_mini/__init__.py}}

{{code:chapter-08/sonho_mini/doc_tep.py}}

Và chương trình dùng nó:

{{py:chapter-08/import_goi_package}}

{{out:chapter-08/import_goi_package}}

**`__init__.py` là mặt tiền.** Khi `import sonho_mini`, Python chạy `__init__.py`. Tệp này import `doc_giao_dich` từ `.doc_tep` và `tong_tien`, `dinh_dang` từ `.tien` để người dùng gọi thẳng `sonho_mini.doc_giao_dich(...)` mà không cần biết cấu trúc bên trong. Đây gọi là *re-export*: cấu trúc tệp là chi tiết cài đặt, `__init__.py` là API. Sau này Lan có thể tách `doc_tep.py` thành ba tệp mà không ai phải sửa code. Output cho thấy import package kéo theo cả hai module con vào `sys.modules`, với tên đầy đủ `sonho_mini.doc_tep` và `sonho_mini.tien`.

Package có thêm thuộc tính `__path__`, danh sách thư mục nơi tìm module con. `doc_tep.__package__` là `"sonho_mini"`: Python dùng nó để giải nghĩa import tương đối.

**Import tương đối.** Trong `doc_tep.py`, `from . import tien` nghĩa là "module `tien` trong cùng package với tôi"; `from .. import x` đi lên một cấp. Import tương đối gắn module với package của nó: đổi tên package không phải sửa các dòng import bên trong. Import tuyệt đối (`from sonho_mini import tien`) rõ ràng hơn khi đọc; PEP 8 khuyến nghị import tuyệt đối, chấp nhận tương đối trong package có cấu trúc phức tạp. Chọn một kiểu và nhất quán.

Mục 5 của output là cái giá của import tương đối: chạy thẳng `python sonho_mini/doc_tep.py` cho lỗi `attempted relative import with no known parent package`. Chạy như script, tệp có tên `__main__` và không thuộc package nào, nên `.` không có nghĩa. Cách đúng là chạy như module trong package: `python -m sonho_mini.doc_tep`.

**`__all__` và `import *`.** `from sonho_mini import *` chỉ lấy các tên trong `__all__`: output là đúng ba tên `dinh_dang`, `doc_giao_dich`, `tong_tien`, không có `__version__` hay các module con. Không có `__all__`, `import *` lấy mọi tên không bắt đầu bằng `_`. `import *` làm mờ nguồn gốc của tên và dễ ghi đè tên khác; dùng nó trong REPL thì được, trong code thì không. Nhưng hãy vẫn khai báo `__all__`: nó là tài liệu sống về API công khai, và các công cụ như kiểm tra kiểu, sinh tài liệu đều đọc nó.

**Quy ước dấu gạch dưới.** `_lam_tron` trong `tien.py` bắt đầu bằng `_`: "nội bộ, đừng dùng từ ngoài". Python không chặn ai import nó (test của chương này cố ý import để kiểm tra), đó là một hợp đồng giữa người viết và người dùng.

**`python -m` và `__main__.py`.** `python -m sonho_mini` tìm package qua hệ thống import (không phải theo đường dẫn tệp), rồi chạy `sonho_mini/__main__.py` với tên `__main__`. Output in ra `[__main__ trong gói sonho_mini]`: `__name__` là `__main__` nhưng `__package__` vẫn là `sonho_mini`, nên import tương đối `from .doc_tep import tong_thang` hoạt động. `-m` cũng là cách đúng để chạy công cụ trong môi trường ảo: `python -m pip`, `python -m pytest`, `python -m venv`.

**`if __name__ == "__main__":`** Giờ bạn hiểu thành ngữ này: khối bên dưới chỉ chạy khi tệp được chạy trực tiếp, không chạy khi tệp bị import. Nhờ nó, `dieukhien_match_lenh.py` ở chương 5 vừa là ví dụ chạy được, vừa là module mà test import vào. Đặt code "chạy chương trình" vào một hàm `main()` và gọi nó trong khối này, như `__main__.py` của `sonho_mini` làm, để test gọi được `main()` trực tiếp:

{{code:chapter-08/test_import_sonho_mini.py}}

> **Lưu ý:** Còn một loại package nữa: *namespace package* (PEP 420, từ Python 3.3), thư mục *không có* `__init__.py`. Nó cho phép nhiều thư mục ở nhiều nơi cùng góp module vào một package, hữu ích cho hệ thống plugin của các dự án lớn. Với code của bạn, luôn tạo `__init__.py` (dù rỗng): quên nó có thể khiến một thư mục trùng tên ở đâu đó trong `sys.path` âm thầm được nhận làm package.

### 3. Lỗi kinh điển 1: che tên thư viện chuẩn

Ví dụ sau dựng lại đúng sự cố của Lan trong một thư mục tạm, chạy bằng tiến trình con:

{{py:chapter-08/import_che_ten_chuan}}

{{out:chapter-08/import_che_ten_chuan}}

Khi chưa có `csv.py`, `bao_cao.py` đọc CSV bình thường. Khi có, dòng `(csv.py của Lan đang chạy!)` cho thấy `import csv` đã nạp tệp nháp, và `csv.DictReader` không tồn tại. Từ Python 3.13, thông báo lỗi tự chẩn đoán: *consider renaming '.../csv.py' since it has the same name as the standard library module named 'csv'*. Với người mới, dòng gợi ý này tiết kiệm cả buổi chiều.

Các tên hay bị đặt nhầm nhất: `csv.py`, `json.py`, `random.py`, `test.py`, `email.py`, `string.py`, `logging.py`, và tên của chính thư viện bạn đang học (`numpy.py`, `pytest.py`). Danh sách đầy đủ các module chuẩn có trong `sys.stdlib_module_names` (từ Python 3.10).

**Cách phòng:**

- Đừng đặt tên tệp trùng module chuẩn hay thư viện đã cài. Đặt code vào package có tên riêng (`sonho/doc_csv.py`) thay vì rải tệp ở thư mục gốc.
- Dùng `python -P` (từ Python 3.11) hoặc biến môi trường `PYTHONSAFEPATH=1`: không chèn thư mục của script vào `sys.path`. Phần 3 của output: cùng thư mục, có `-P` thì thư viện chuẩn thắng. Đây cũng là một biện pháp bảo mật: chạy một script trong thư mục Downloads sẽ không vô tình import một tệp `.py` độc hại nằm cạnh nó.

### 4. Lỗi kinh điển 2: import vòng tròn

Hãy nhớ bước 3 ở mục 1: module được đặt vào `sys.modules` *trước* khi code của nó chạy xong. Đó là cơ chế cho phép import vòng tròn không lặp vô hạn, và cũng là nguồn của lỗi.

{{py:chapter-08/import_vong_tron}}

{{out:chapter-08/import_vong_tron}}

Theo dõi phiên bản sai: `chay.py` import `kho`. Python tạo module `kho` rỗng, đưa vào `sys.modules`, bắt đầu chạy `kho.py`. Dòng đầu `from bao_cao import in_bao_cao` làm Python tạm dừng `kho`, chuyển sang chạy `bao_cao.py`. Dòng đầu của nó là `from kho import TON_KHO`. `kho` đã có trong `sys.modules` (nên không lặp vô hạn), nhưng mới chạy được dòng đầu tiên: `TON_KHO` chưa được gán. `ImportError`.

Trên Python 3.15.2 của tác giả, thông báo lỗi gợi ý *consider renaming '&lt;tmp&gt;/kho.py' if it has the same name as a library you intended to import*, một gợi ý lạc hướng trong trường hợp này. Các phiên bản cũ hơn nói thẳng *cannot import name 'TON_KHO' from partially initialized module 'kho' (most likely due to a circular import)*. Dù thông báo nói gì, khi thấy `cannot import name` với một tên bạn chắc chắn có định nghĩa, hãy nghĩ đến import vòng tròn trước tiên, và đọc traceback: nó liệt kê chuỗi `kho.py` → `bao_cao.py` → `kho` rõ ràng.

**Ba cách sửa, theo thứ tự ưu tiên ngược:**

- **Import module thay vì import tên.** Phiên bản "đỡ hơn" dùng `import kho` rồi truy cập `kho.TON_KHO` *bên trong hàm*. `import kho` thành công ngay vì chỉ cần đối tượng module (đang dở dang); thuộc tính `TON_KHO` chỉ được tra khi `in_bao_cao()` thực sự chạy, lúc đó `kho` đã chạy xong. Hoạt động, nhưng vòng phụ thuộc vẫn còn đó, chờ ai đó thêm một dòng `from` vào.
- **Import trong hàm.** Chuyển `from kho import TON_KHO` vào trong thân `in_bao_cao`. Thường gặp trong code thật, nhưng che giấu phụ thuộc.
- **Phá vòng tròn.** Phiên bản "tốt nhất" tách thứ mà cả hai cùng cần (`TON_KHO`) ra module thứ ba `du_lieu.py`. Giờ phụ thuộc là một đồ thị không chu trình: `kho` → `du_lieu`, `bao_cao` → `du_lieu`. Import vòng tròn gần như luôn là triệu chứng của ranh giới module đặt sai: hai module biết quá nhiều về nhau.

Quy tắc kiến trúc giúp tránh vòng tròn ngay từ đầu: chia package thành tầng, tầng dưới không bao giờ import tầng trên. Với Sổ nhỏ: `tien`, `du_lieu` ở dưới cùng; `doc_tep` trên chúng; `bao_cao` trên nữa; `__main__` trên cùng.

### 5. lazy import: chỉ nạp khi thật sự dùng (Python 3.15)

Câu hỏi của anh Bảo về nửa giây khởi động là chuyện rất thật. Công cụ dòng lệnh thường import mọi thứ ở đầu tệp: thư viện HTTP cho lệnh đồng bộ, thư viện email cho lệnh gửi báo cáo, `asyncio` cho lệnh kéo dữ liệu song song. Người dùng gõ `--help`, và Python vẫn nạp hết. Trước đây cách duy nhất là chuyển `import` vào trong hàm, làm code rối và phụ thuộc bị giấu đi.

Python 3.15 thêm từ khóa mềm `lazy` (PEP 810): `lazy import x` và `lazy from x import y`. Câu lệnh tạo ngay tên `x`, nhưng gắn với một đối tượng ủy quyền; module chỉ thật sự được tìm, nạp và chạy vào lần đầu tên đó được *dùng* (quá trình gọi là *reify*). PEP 810 được Hội đồng điều hành chấp nhận tháng 11/2025, sau khi đề xuất trước đó, PEP 690 (lazy import ngầm định cho toàn bộ chương trình), bị từ chối. Khác biệt cốt lõi: PEP 810 là *tường minh và cục bộ*, bạn đánh dấu từng import, và chỉ những import đó bị ảnh hưởng.

{{py:chapter-08/import_lazy_pep810}}

{{out:chapter-08/import_lazy_pep810}}

**Trước và sau khi dùng.** Sau `lazy import _kho_nang`, module chưa có trong `sys.modules`, nhưng có trong `sys.lazy_modules` (tập tên các module đang chờ nạp). Chế độ mặc định, `sys.get_lazy_imports()`, là `normal`: chỉ những import có từ khóa `lazy` mới lười. Dòng `>>> _kho_nang: đang nạp (tốn kém)...` chỉ xuất hiện khi chương trình truy cập `_kho_nang.BANG_GIA`. Từ đó, module nằm trong `sys.modules` và mọi thứ như import thường. `lazy from json import dumps` cũng vậy: `json` chỉ được nạp lúc gọi `dumps` lần đầu.

**Giới hạn cú pháp.** Output phần 3 cho thấy các quy tắc, đã chạy thử trên 3.15.2: `lazy import` chỉ được dùng ở cấp module, không được trong hàm hay class (import trong hàm vốn đã "lười" theo nghĩa chỉ chạy khi hàm chạy), không được trong khối `try`/`except` (vì lỗi import bị trì hoãn sẽ không bao giờ rơi vào `except` đó), và không có dạng `lazy from x import *`. `lazy` là *từ khóa mềm* (*soft keyword*, như `match`, `case`, `type`): ngoài ngữ cảnh import, `lazy = 3` vẫn là một phép gán hợp lệ, nên code cũ đặt biến tên `lazy` không bị hỏng.

**Đo lợi ích.** Phần 4 chạy ba tiến trình con, mỗi tiến trình import năm module chuẩn (`asyncio`, `http.client`, `email.message`, `argparse`, `decimal`) mà không dùng tới, rồi đếm `sys.modules` và đo thời gian câu lệnh import (lấy giá trị nhỏ nhất của 5 lần). Trên máy tác giả: import thường nạp thêm 145 module so với lazy import, và lazy import nhanh hơn trên 10 lần. Con số 145 nói lên điều quan trọng: chi phí của một `import` không phải là một tệp mà là cả cây phụ thuộc bắc cầu của nó.

Lợi ích thật trong công cụ của bạn phụ thuộc vào việc lệnh thực sự dùng những gì. PEP 810 nêu rằng trong thực tế thời gian khởi động có thể giảm 50–70%, nhưng không kèm nghiên cứu cụ thể cho con số đó; hãy đo trên chính chương trình của bạn. Công cụ đo có sẵn: `python -X importtime -c "import sonho"` in thời gian nạp từng module (cột "self" và "cumulative", tính bằng micro giây) ra stderr.

**Bật cho toàn chương trình.** `python -X lazy_imports=all` (hoặc biến môi trường `PYTHON_LAZY_IMPORTS=all`, hoặc `sys.set_lazy_imports("all")`) biến mọi import đủ điều kiện ở cấp module thành lười, không cần sửa code. Phần 4 cho thấy chạy code import thường với `-X lazy_imports=all` cho đúng số module như lazy import tường minh. `sys.set_lazy_imports_filter(ham)` cho phép loại trừ những module cần nạp ngay. PEP 810 mô tả thêm chế độ `none` (tắt mọi lazy import); bản 3.15.2 trên máy tác giả chỉ chấp nhận `normal` và `all`, `sys.set_lazy_imports("none")` ném `ValueError`. Hãy kiểm tra trên phiên bản của bạn.

**Tương thích ngược.** Thư viện cần chạy cả trên Python cũ có thể khai báo `__lazy_modules__ = ["json", "asyncio"]` ở cấp module: Python 3.15 coi các import tên đó là lười, phiên bản cũ bỏ qua biến này và import bình thường. Tác giả đã chạy thử cơ chế này trên 3.15.2.

**Khi nào không nên lười.** Lazy import dời *thời điểm* lỗi: một module thiếu hay có lỗi cú pháp sẽ không báo lúc khởi động mà báo ở lần dùng đầu, có thể sâu trong một nhánh hiếm khi chạy. Module có *tác dụng phụ* khi import (đăng ký plugin, đăng ký codec, cấu hình logging) sẽ không làm việc đó cho tới khi có ai chạm vào nó. Và chi phí không mất đi, chỉ chuyển sang lần dùng đầu: với một dịch vụ web chạy lâu, bạn thường *muốn* trả chi phí lúc khởi động hơn là ở request đầu tiên của người dùng. Lazy import hợp nhất với công cụ dòng lệnh nhiều lệnh con, script ngắn, và thư viện lớn có nhiều phần tùy chọn.

> **Mới trong Python 3.15:** `lazy import` / `lazy from ... import` (PEP 810), `sys.lazy_modules`, `sys.get_lazy_imports()`, `sys.set_lazy_imports()`, `sys.set_lazy_imports_filter()`, tùy chọn `-X lazy_imports`, biến `PYTHON_LAZY_IMPORTS` và `__lazy_modules__`. Bản thân thư viện chuẩn 3.15 cũng đã dùng lazy import ở vài chỗ: ngay khi khởi động, `sys.lazy_modules` trên máy tác giả đã có các tên như `warnings`, `traceback`, `locale`.

## Góc chuyên sâu: đường đi của một câu lệnh import

Anh Quân mở một ví dụ cuối. "Import không phải phép màu của trình biên dịch như `#include` trong C. Nó là một lời gọi hàm lúc chạy, và em có thể chen vào giữa."

{{py:chapter-08/import_meta_path}}

{{out:chapter-08/import_meta_path}}

### Bytecode: IMPORT_NAME là một lời gọi hàm

Phần 1 biên dịch ba dạng import. `import json` thành `IMPORT_NAME json` rồi `STORE_NAME json`. `from decimal import Decimal as D` thành `IMPORT_NAME decimal`, `IMPORT_FROM Decimal` (lấy thuộc tính, hoặc module con), rồi `STORE_NAME D`. Và `lazy import csv` biên dịch thành *cùng* lệnh `IMPORT_NAME`, chỉ khác cờ hiển thị là `csv + lazy`: tính lười là một cờ trên lệnh, không phải cơ chế riêng.

`IMPORT_NAME` gọi hàm `__import__` trong builtins, và hàm đó (cài đặt trong `importlib._bootstrap`, phần lớn viết bằng Python rồi đóng băng vào tệp thực thi) thực hiện bốn bước ở mục 1. Vì import là lời gọi hàm lúc chạy, `import` trong thân hàm chỉ tốn một lần tra `sys.modules` sau lần đầu; đó là lý do mẫu "import trong hàm" tồn tại từ trước PEP 810.

Mỗi module còn có một *khóa import* riêng: nếu hai luồng cùng import một module lần đầu, một luồng chạy code module, luồng kia chờ. Nhờ vậy code cấp module không bao giờ chạy hai lần song song, kể cả trên bản free-threaded (chương 19).

### sys.meta_path và giao thức finder/loader

Phần 2: `sys.meta_path` mặc định có ba finder, được hỏi lần lượt:

- `BuiltinImporter`: module biên dịch sẵn vào tệp thực thi (`sys`, `builtins`, `_io`...).
- `FrozenImporter`: module đóng băng.
- `PathFinder`: duyệt từng mục của `sys.path`. Với mỗi mục, nó dùng một *path entry finder* (`FileFinder` cho thư mục thường, `zipimporter` cho tệp zip) và cache nội dung thư mục trong `sys.path_importer_cache`. Đó là lý do một tệp mới tạo *trong khi chương trình đang chạy* đôi khi không import được ngay: gọi `importlib.invalidate_caches()`.

Giao thức rất nhỏ. Một *finder* có phương thức `find_spec(fullname, path, target)` trả về `ModuleSpec` hoặc `None` ("không phải việc của tôi, hỏi người tiếp theo"). Một *loader* có `exec_module(module)` để điền nội dung vào module, và tùy chọn `create_module(spec)`. Cả hai đều có lớp cơ sở trừu tượng trong `importlib.abc`.

Ví dụ cài hai finder ở đầu `sys.meta_path`:

- `NgheLen` luôn trả `None`, chỉ ghi lại tên được hỏi. Sau ba câu import, nó bị hỏi 45 lần: `cau_hinh_hoa_mai`, `email`, `email.message`, rồi chuỗi phụ thuộc bắc cầu như `binascii`, `re`... Một câu `import email.message` kéo theo hàng chục module, và mỗi module đi qua đúng đường đi này. `dis` đã có trong `sys.modules` nên `import dis as dis_lan_hai` không hỏi finder nào cả: bước 1, tra cache, kết thúc mọi thứ.
- `NapTuChuoi` vừa là finder vừa là loader: khi được hỏi `cau_hinh_hoa_mai`, nó trả một spec với origin `<bộ nhớ>`, và `exec_module` chạy mã nguồn lấy từ một dict. Không có tệp nào trên đĩa. `cau_hinh_hoa_mai.SO_CUA_HANG` là 38.

Đây chính là cơ chế mà các công cụ thật dùng: pytest viết lại câu lệnh `assert` trong tệp test bằng một hook import (chương 13), các trình đóng gói ứng dụng thành một tệp chạy được nạp module từ bên trong tệp nén, các hệ thống plugin nạp module từ cơ sở dữ liệu. Python còn có `sys.path_hooks` ở tầng thấp hơn, để dạy `PathFinder` đọc một loại mục `sys.path` mới.

Sức mạnh này cũng là rủi ro, và anh Bảo sẽ nhắc lại ở Phần 5: ai ghi được vào một thư mục trong `sys.path`, hay chèn được một finder vào `sys.meta_path`, là chạy được code trong tiến trình của bạn ngay lần `import` tiếp theo. Tệp `.pth` trong `site-packages` (được chạy lúc khởi động) là một đường tấn công chuỗi cung ứng đã từng bị khai thác. Vì vậy: `-P`/`PYTHONSAFEPATH` cho script, môi trường ảo riêng cho mỗi dự án, và lockfile (chương 29).

### Một câu hỏi phỏng vấn kinh điển

"`from module import x` có nhanh hơn `import module` rồi dùng `module.x` không?" Bây giờ bạn trả lời được từ nguyên lý: cả hai đều nạp *toàn bộ* `module` (bước 3 chạy hết code module trong mọi trường hợp), nên chi phí import như nhau. Khác biệt duy nhất là lúc dùng: `x` là một lần tra tên global, `module.x` là tra global cộng tra thuộc tính. Trong vòng lặp nóng, khác biệt đó nhỏ, và inline cache của trình thông dịch từ Python 3.11 thu hẹp nó hơn nữa. Chọn theo độ rõ ràng, không theo tốc độ.

## Lỗi thường gặp

**Đặt tên tệp trùng module chuẩn hoặc thư viện đã cài.** Thông báo `has no attribute` với một hàm bạn biết chắc là có; Python 3.13+ còn gợi ý đổi tên. Đổi tên, xóa `__pycache__` cũ, dùng `-P`.

**Import vòng tròn.** `cannot import name 'X'` với một tên chắc chắn tồn tại. Đọc traceback để thấy chu trình; tách phần dùng chung ra module riêng.

**Chạy tệp trong package như script.** `attempted relative import with no known parent package`. Dùng `python -m package.module` từ thư mục chứa package.

**"Chạy được trong IDE, không chạy được ở terminal".** IDE thường thêm thư mục gốc dự án vào `sys.path`; terminal thì không. In `sys.path` ở cả hai nơi để so. Cách bền vững: biến dự án thành package cài được vào môi trường ảo (chương 23).

**Sửa `sys.path` trong code** (`sys.path.append("..")`). Chạy được trên máy bạn, vỡ ở mọi nơi khác. Cấu trúc package đúng và `python -m` làm việc này tốt hơn.

**Code nặng ở cấp module.** Kết nối cơ sở dữ liệu, đọc tệp lớn, gọi mạng ngay khi import làm chậm mọi nơi import module đó, kể cả test. Đặt vào hàm, gọi khi cần.

**Kỳ vọng `importlib.reload` cập nhật mọi nơi.** Ai đã `from m import x` vẫn giữ `x` cũ.

**`lazy import` trong `try`/`except ImportError`.** Là `SyntaxError`. Muốn có phương án dự phòng khi thiếu module, giữ import thường trong `try`.

**Lazy import module có tác dụng phụ.** Module đăng ký plugin hay cấu hình logging khi import sẽ không làm việc đó cho tới lần dùng đầu.

## Bài tập

1. **Tìm module.** Viết script nhận tên module từ dòng lệnh và in: tìm thấy không, origin, loại loader, có phải package không, có trong `sys.stdlib_module_names` không. Thử với `os`, `sys`, `json`, `numpy`, `sonho_mini`.
2. **Mở rộng package.** Thêm vào `sonho_mini` module `bao_cao.py` có hàm `bao_cao_theo_nhom(duong_dan) -> dict[str, str]`, re-export nó trong `__init__.py`, cập nhật `__all__`, và thêm lệnh con `python -m sonho_mini nhom`. Viết test.
3. **Phá vòng tròn.** Cho ba module `a` → `b` → `c` → `a` (mỗi cái `from ... import` một hằng của cái kế tiếp). Chạy, đọc traceback, rồi sửa bằng cách tách hằng ra module `chung.py`. Vẽ đồ thị phụ thuộc trước và sau.
4. **Đo thời gian import.** Chạy `python -X importtime -c "import email.message"` và tìm ba module tốn thời gian "self" nhiều nhất. Viết lại bằng `lazy import` và so sánh tổng thời gian; in tỉ lệ, không in số tuyệt đối.
5. **Bộ lọc lazy import.** Dùng `sys.set_lazy_imports("all")` kèm `sys.set_lazy_imports_filter` để mọi import đều lười *trừ* các module bắt đầu bằng `sonho_mini`. Kiểm chứng bằng `sys.modules` và `sys.lazy_modules`. (Tra docstring của `sys.set_lazy_imports_filter` để biết hàm lọc nhận những đối số nào.)
6. **Thử thách: finder đọc module từ tệp zip đã mã hóa.** Viết một `MetaPathFinder` + `Loader` nạp module từ một dict `{ten: bytes}` mà nội dung là mã nguồn đã đảo byte (hoặc XOR với một khóa). Hỗ trợ cả package (spec có `submodule_search_locations`). Thảo luận với anh Bảo: cơ chế này có làm mã nguồn "an toàn" không?

Gợi ý: bài 5, hàm lọc trả `False` để buộc import ngay. Bài 6, đặt `is_package=True` khi gọi `importlib.util.spec_from_loader`; và câu trả lời cho anh Bảo là không: ai chạy được chương trình thì đọc được khóa giải mã trong chính chương trình đó.

## Tóm tắt

- `import x`: tra `sys.modules` → hỏi các finder trong `sys.meta_path` → loader chạy code module *một lần* (module được đưa vào `sys.modules` trước khi chạy) → gán tên. Module là đối tượng, là singleton tự nhiên.
- Chạy tệp thì `__name__` là `__main__` và thư mục của tệp đứng đầu `sys.path`; đó là gốc của lỗi che tên thư viện chuẩn. `python -P` (từ 3.11) tắt hành vi này.
- Package là thư mục có `__init__.py`; `__init__.py` là mặt tiền API, `__all__` khai báo tên công khai, `__main__.py` cho `python -m`. Import tương đối chỉ có nghĩa bên trong package.
- Import vòng tròn xảy ra khi module dở dang bị hỏi tên chưa định nghĩa; sửa bằng cách phá chu trình, chia package theo tầng.
- `lazy import` (từ Python 3.15, PEP 810) trì hoãn nạp module tới lần dùng đầu; chỉ ở cấp module, ngoài `try`; `-X lazy_imports=all` bật cho cả chương trình; `__lazy_modules__` cho tương thích ngược. Đo bằng `-X importtime` và `sys.modules`.
- Bên dưới: `IMPORT_NAME` gọi `__import__` của `importlib._bootstrap`; finder trả `ModuleSpec`, loader chạy `exec_module`. Tự viết finder/loader là cách pytest, plugin và trình đóng gói làm việc, và cũng là lý do môi trường Python phải được bảo vệ.

Package của Lan đã có hình hài. Nhưng bên trong, mỗi giao dịch vẫn là một `dict` có thể gõ nhầm khóa. Chương 9 sẽ thay chúng bằng class.
