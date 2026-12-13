---
chapter: 23
title: "CLI và đóng gói"
part: 4
code: code/chapter-23
---

# Chương 23. CLI và đóng gói

## Mục tiêu

Một script chạy được trên máy người viết là một nửa công việc. Nửa còn lại là để người khác cài được, gọi được, hiểu được nó báo lỗi gì, và biết mình đang dùng bản nào. Chương này đi trọn nửa còn lại đó: biến thư mục code của Lan thành một file duy nhất mà kế toán Hoa Mai cài bằng một lệnh.

Đọc xong chương này, bạn sẽ:

- viết giao diện dòng lệnh bằng `argparse` với lệnh con, tùy chọn, giá trị mặc định và thông báo lỗi tử tế;
- hiểu hợp đồng giữa một chương trình dòng lệnh và thế giới bên ngoài: `stdout`, `stderr` và **mã thoát**;
- viết hàm `main(argv)` sao cho CLI được test như một hàm bình thường;
- tổ chức một package theo **src layout**, khai báo `pyproject.toml`, và hiểu entry point thật ra là gì;
- build ra wheel và sdist bằng `uv build`, mở wheel ra xem bên trong, cài nó vào môi trường sạch;
- đánh số phiên bản có ý nghĩa, và biết vì sao `0.10.0` mới hơn `0.9.0`;
- và trong Góc chuyên sâu, đo xem một CLI mất thời gian vào đâu khi khởi động, rồi dùng `lazy import` (từ Python 3.15, PEP 810) để cắt bớt.

## Câu chuyện: "Em gõ gì bây giờ?"

Hai tuần sau vụ doanh thu nhân đôi, bộ nhập SQLite của Lan và Minh đã chạy ổn định trên máy Lan. Chị Hà quyết định tới lúc giao cho khách. Người nhận đầu tiên là chị Thủy, kế toán trưởng chuỗi Hoa Mai, dùng một chiếc laptop Windows chưa bao giờ cài Python.

Minh được giao việc gửi. Cậu nén thư mục dự án, viết kèm một email sáu bước: cài Python, mở terminal, `cd` vào thư mục, tạo môi trường ảo, đặt biến `PYTHONPATH`, chạy file. Ba mươi phút sau điện thoại reo.

— Em ơi, chị làm tới bước ba. Nó bảo `ModuleNotFoundError`. Em gõ gì bây giờ?

Minh xin chị Thủy chụp màn hình. Chị đã giải nén vào một thư mục tên "Sổ nhỏ (2)", mở terminal ở thư mục khác, và gõ nhầm một dấu gạch chéo. Sau ba cuộc gọi nữa, chương trình chạy. Chiều hôm đó Lan sửa một lỗi nhỏ và hỏi Minh:

— Chị Thủy đang dùng bản nào nhỉ?

Minh mở miệng định trả lời rồi khựng lại. Bản cậu gửi sáng nay là thư mục trên máy lúc chín giờ. Không có số, không có tên. Không ai biết trong đó đã có bản sửa tuần trước hay chưa.

Anh Bảo ngồi bàn bên, vẫn nhìn vào màn hình của mình:

— Còn một chuyện nữa. Tối qua tôi đặt lịch cho máy chủ chạy thử bộ nhập của các cậu. File hỏng, chương trình in ra chữ "Lỗi!" rất to. Lịch báo thành công.

— Sao lại thành công được ạ? — Minh hỏi.

— Vì chương trình của cậu *nói* là nó thành công. Máy không đọc chữ "Lỗi!". Máy đọc mã thoát.

Anh Quân kéo ghế lại, vẽ lên bảng ba ô: *gọi*, *cài*, *đánh số*.

— Ba chuyện khác nhau, nhưng cùng một gốc. Từ trước tới giờ các em viết chương trình cho chính mình. Bây giờ các em viết một **hợp đồng** với người khác, và với cả cái máy chạy lịch lúc hai giờ sáng. Hợp đồng thì phải viết rõ.

## Kiến thức

### 1. `argparse`: một chương trình, nhiều động từ

Cách thô sơ nhất để nhận đối số là đọc `sys.argv`, một list chuỗi mà hệ điều hành đưa cho chương trình. Với một đối số thì ổn. Tới đối số thứ ba, ta bắt đầu tự viết code để kiểm tra thiếu thừa, chuyển kiểu, in hướng dẫn, và làm tệ hơn `argparse`, thứ đã có sẵn trong thư viện chuẩn.

Ý tưởng của `argparse` là **khai báo**: ta mô tả chương trình nhận những gì, thư viện lo phần phân tích, kiểm tra, báo lỗi và sinh trang `--help`. Những công cụ như `git` hay `uv` có nhiều động từ (`git commit`, `git push`), mỗi động từ có đối số riêng. Trong `argparse` chúng là **lệnh con** (subcommand), tạo bằng `add_subparsers`:

{{py:chapter-23/cli_argparse_subcommand}}

{{out:chapter-23/cli_argparse_subcommand}}

Có năm điều đáng chú ý trong ví dụ này.

Thứ nhất, đối số chia làm hai loại. `csv_file` không có dấu gạch đầu, là đối số **vị trí**: bắt buộc, hiểu theo thứ tự. `--cua-hang` là **tùy chọn**: hiểu theo tên, đứng ở đâu cũng được, thường không bắt buộc. Ở đây mã cửa hàng được đặt `required=True`, nghe hơi mâu thuẫn ("tùy chọn bắt buộc") nhưng có lý do: `import hm17.csv HM17` rất dễ gõ ngược thứ tự, còn `--cua-hang HM17` thì không. Với thao tác ghi dữ liệu tiền, rõ ràng quan trọng hơn ngắn.

Thứ hai, `argparse` tự đổi dấu gạch ngang thành gạch dưới khi đặt tên thuộc tính: `--cua-hang` thành `args.cua_hang`.

Thứ ba, `choices=["bang", "json"]` biến việc kiểm tra giá trị thành một dòng khai báo. Gõ nhầm `jsn`, người dùng không chỉ thấy các lựa chọn hợp lệ mà còn được gợi ý `maybe you meant 'json'?`. Trên Python 3.15 gợi ý này có sẵn, ta không phải bật gì.

Thứ tư, thiếu `required=True` ở `add_subparsers` thì gõ `so-nho` trống không sẽ *không* báo lỗi: `args.command` bằng `None` và chương trình lặng lẽ không làm gì, hoặc chết ở một dòng khó hiểu phía sau. Đây là cái bẫy kinh điển của lệnh con.

Thứ năm, mọi lỗi cú pháp đều kết thúc bằng mã thoát 2. Con số đó không phải ngẫu nhiên, và nó đưa ta tới hợp đồng thật sự của một chương trình dòng lệnh.

### 2. Ba kênh của một chương trình: stdout, stderr, mã thoát

Một chương trình dòng lệnh nói chuyện với bên ngoài qua ba kênh, và mỗi kênh có người nghe riêng.

**`stdout`** dành cho *kết quả*: thứ mà người dùng muốn lưu vào file hoặc đưa cho chương trình khác. **`stderr`** dành cho *thông báo*: lỗi, cảnh báo, tiến độ. Hai luồng này tách nhau để lệnh `so-nho bao-cao 2026-12 > thang12.txt` ghi đúng báo cáo vào file, còn thông báo lỗi vẫn hiện trên màn hình. In lỗi ra `stdout` là trộn câu "không mở được file" vào giữa số liệu của kế toán.

**Mã thoát** là một số nguyên nhỏ, dành cho *máy*. Quy ước chung: 0 là thành công, khác 0 là thất bại. Lịch chạy tự động, hệ thống CI và toán tử `&&` của shell đều chỉ nhìn con số này. Đó là lỗi mà anh Bảo gặp: chương trình bắt ngoại lệ, in chữ "Lỗi!", rồi kết thúc êm với mã 0. Trong mắt bộ lập lịch, đêm đó mọi thứ đều tốt.

Sổ nhỏ dùng ba mã: 0 là ổn, 1 là dữ liệu có vấn đề (file hỏng, xung đột, thiếu database), 2 là gọi sai cú pháp. Mã 2 theo `argparse`. Phân biệt 1 với 2 có ích thật: 1 nghĩa là hãy gọi cho cửa hàng, 2 nghĩa là hãy gọi cho người viết lịch chạy.

Từ đây ví dụ của chương dùng một gói nhỏ nhưng đầy đủ tên `tong_hop_doanh_thu`, đứng giữa script một file ở Phần 1 và gói `so_nho` ở Chương 26. Đây là toàn bộ giao diện của nó:

{{code:chapter-23/tong_hop_doanh_thu/src/tong_hop_doanh_thu/cli.py}}

Hãy để ý cách chia việc. `build_parser()` chỉ mô tả cú pháp. Mỗi lệnh con là một hàm nhận `args` và **trả về** mã thoát; `set_defaults(func=cmd_tong)` gắn hàm vào lệnh, nên `main` không cần chuỗi `if`/`elif` nào. `main(argv=None)` nhận danh sách đối số: để `None` thì `argparse` tự lấy từ `sys.argv`, truyền list vào thì dùng list đó. Chính tham số nhỏ này làm cho CLI test được.

`main` cũng là ranh giới đổi ngoại lệ thành lời nói. Người dùng gõ sai tên file xứng đáng nhận một câu "không mở được ...", không phải hai mươi dòng traceback. Nhưng chỉ bắt những lỗi *dự kiến được*. Một `KeyError` do chính ta viết sai thì cứ để traceback hiện ra, kèm mã thoát 1 mà Python tự trả; giấu nó đi là giấu bug. Nguyên tắc này đã gặp ở Chương 10.

Giờ chạy gói như người dùng thật, trong một tiến trình riêng:

{{py:chapter-23/cli_ma_thoat_python_m}}

{{out:chapter-23/cli_ma_thoat_python_m}}

Lệnh `kiem-tra` cho thấy cả ba kênh làm việc cùng lúc: câu tóm tắt "1 lỗi" ra `stdout`, chi tiết dòng nào sai ra `stderr`, mã thoát 1 báo cho máy biết đừng đi tiếp. Số tiền `45.000` bị từ chối vì dấu chấm: với người Việt đó là bốn mươi lăm nghìn, với `float()` đó là bốn mươi lăm. Đoán hộ người dùng ở chỗ này là cách nhanh nhất để sai một nghìn lần.

Câu lệnh `python -m tong_hop_doanh_thu` chạy được nhờ file `__main__.py` của package, cơ chế đã nói ở Chương 8. File đó chỉ có hai dòng: import `main`, rồi `raise SystemExit(main())`. Giá trị mà `main` trả về trở thành mã thoát của tiến trình.

### 3. Test CLI như test một hàm

Vì `main` nhận `argv` và trả về số, test không cần mở tiến trình mới:

{{code:chapter-23/test_tong_hop_doanh_thu_cli.py}}

Fixture `capsys` của pytest bắt riêng `stdout` và `stderr`, nên ta kiểm được cả việc *thông báo đi đúng kênh*: test thứ hai khẳng định `stdout` chỉ có đúng câu tóm tắt còn vị trí lỗi `x.csv:2` nằm ở `stderr`. Với lỗi cú pháp, `argparse` gọi `sys.exit(2)`, tức là ném `SystemExit`; `pytest.raises` bắt được như mọi ngoại lệ khác.

Cách này nhanh hơn chạy tiến trình con rất nhiều, vì không phải khởi động trình thông dịch cho mỗi test. Nhưng nó bỏ qua một đoạn đường thật: file `__main__.py`, entry point, biến môi trường. Vì vậy mỗi gói nên có thêm *một* test chạy bằng `subprocess`, kiểu `--version`, để chắc rằng cánh cửa trước mở được. Đây là hình kim tự tháp ở Chương 13: nhiều test nhanh ở dưới, vài test trọn đường ở trên.

### 4. `pyproject.toml` và src layout

Để người khác cài được, thư mục code phải tự mô tả mình: tên gì, bản mấy, cần Python nào, phụ thuộc gì, lệnh nào được tạo ra khi cài. Tất cả nằm trong một file `pyproject.toml`:

{{code:chapter-23/tong_hop_doanh_thu/pyproject.toml}}

Bảng `[project]` là phần metadata chuẩn hóa bởi [PEP 621](https://peps.python.org/pep-0621/), công cụ nào cũng đọc được. `name` là **tên phân phối**, thứ ta gõ khi cài, theo lệ dùng dấu gạch ngang. Tên package để `import` thì dùng gạch dưới, vì `import tong-hop-doanh-thu` là một phép trừ. Hai tên có thể khác hẳn nhau; `dependencies` nhận tên phân phối, câu `import` nhận tên package.

`requires-python = ">=3.15"` không phải trang trí: trình cài đặt sẽ từ chối cài trên phiên bản cũ hơn, thay vì cài xong rồi nổ `SyntaxError` ở máy khách. Danh sách `dependencies` ở đây rỗng, và đó là một tính năng. Mỗi phụ thuộc thêm vào là một thứ có thể hỏng trên máy chị Thủy.

Bảng `[build-system]` nói ai biến thư mục này thành gói cài được. Theo [PEP 517](https://peps.python.org/pep-0517/), công cụ phía trước (`uv`, `pip`) tách rời khỏi **backend** phía sau (`uv_build`, `hatchling`, `setuptools`...). Đổi backend không làm người dùng phải đổi lệnh.

Còn cấu trúc thư mục thì theo **src layout** mà Chương 2 đã giới thiệu:

```text
tong_hop_doanh_thu/            <- gốc dự án
├── pyproject.toml
├── README.md
└── src/
    └── tong_hop_doanh_thu/    <- package thật, thứ được cài
        ├── __init__.py
        ├── __main__.py
        └── cli.py
```

Vì sao phải thêm một tầng `src/`? Vì Python đặt thư mục hiện tại vào `sys.path` trong nhiều tình huống. Nếu package nằm ngay ở gốc, mọi thứ chạy được trên máy Lan *kể cả khi chưa cài gì*, và lỗi thiếu file trong gói chỉ lộ ra ở máy khách. Với `src/`, đứng ở gốc mà `import tong_hop_doanh_thu` sẽ thất bại cho tới khi gói được cài. Hơi bất tiện một chút, và đó là mục đích: nó buộc ta test đúng thứ sẽ giao đi.

### 5. Entry point: lệnh `so-nho` từ đâu ra

Dòng quan trọng nhất trong file cấu hình là `tong-hop-doanh-thu = "tong_hop_doanh_thu.cli:main"`. Vế trái là tên lệnh. Vế phải là một chuỗi theo mẫu `module:đối_tượng`. Khi cài gói, trình cài đặt tạo một file thực thi nhỏ mang tên đó trong thư mục lệnh của môi trường (`Scripts\` trên Windows, `bin/` trên Linux và macOS). File đó import module, lấy đối tượng, gọi nó, và lấy giá trị trả về làm mã thoát.

Không có phép màu nào, và ta tự làm lại được bằng vài dòng:

{{py:chapter-23/cli_entry_point_tu_pyproject}}

{{out:chapter-23/cli_entry_point_tu_pyproject}}

`EntryPoint.load()` chỉ là `importlib.import_module` rồi `getattr`. Biết điều đó, bạn đọc được ngay hai lỗi hay gặp: `ModuleNotFoundError` nghĩa là vế trước dấu hai chấm sai hoặc package không nằm trong wheel; `AttributeError` nghĩa là vế sau sai.

Kết quả 70.000 đồng cho tháng 12 là con số quen thuộc từ Chương 12. Chỉ khác là lần này nó đi qua một lệnh mà người ngoài gõ được.

> **Lưu ý:** Entry point không chỉ dùng cho lệnh. Các công cụ như pytest dùng cùng cơ chế để tìm plugin: một gói khai báo entry point trong nhóm mà pytest biết tên, và pytest tự tìm thấy nó sau khi cài.

### 6. `uv build`: từ thư mục tới một file

Giờ tới bước đóng gói. Đứng ở thư mục gói và chạy:

```bash
uv build
```

Trên máy tác giả, lệnh in ra bốn dòng:

```text
Building source distribution...
Building wheel from source distribution...
Successfully built dist\tong_hop_doanh_thu-0.1.0.tar.gz
Successfully built dist\tong_hop_doanh_thu-0.1.0-py3-none-any.whl
```

Có hai sản phẩm. File `.tar.gz` là **sdist** (source distribution): mã nguồn kèm cấu hình, cần build thêm một bước trước khi cài. File `.whl` là **wheel**: đã build xong, cài chỉ là giải nén vào đúng chỗ. Đọc kỹ dòng thứ hai: wheel được build *từ sdist*, không phải từ thư mục đang làm việc. Nhờ vậy, nếu sdist thiếu một file thì bước sau hỏng ngay trên máy ta.

Tên wheel có cấu trúc: tên, phiên bản, rồi ba thẻ `py3-none-any`. Chúng có nghĩa là chạy trên mọi Python 3, không phụ thuộc ABI của CPython, không phụ thuộc hệ điều hành. Wheel của numpy thì khác: nó chứa mã C đã biên dịch, nên có một file riêng cho từng cặp phiên bản Python và nền tảng. Nếu bạn từng thấy `pip` hì hục biên dịch C trong lúc cài một gói, đó là lúc nó không tìm được wheel hợp với máy bạn và phải lùi về sdist.

Wheel thật ra là một file zip ([PEP 427](https://peps.python.org/pep-0427/)). Mở ra xem bằng chính thư viện chuẩn:

```bash
python -m zipfile -l dist/tong_hop_doanh_thu-0.1.0-py3-none-any.whl
```

```text
tong_hop_doanh_thu/__init__.py
tong_hop_doanh_thu/__main__.py
tong_hop_doanh_thu/cli.py
tong_hop_doanh_thu-0.1.0.dist-info/WHEEL
tong_hop_doanh_thu-0.1.0.dist-info/entry_points.txt
tong_hop_doanh_thu-0.1.0.dist-info/METADATA
tong_hop_doanh_thu-0.1.0.dist-info/RECORD
```

(Danh sách trên đã lược cột ngày giờ, kích thước và các dòng thư mục.) Ba file đầu là package. Phần còn lại là thư mục `.dist-info`: `METADATA` chép từ bảng `[project]`, `entry_points.txt` chứa lệnh, `RECORD` liệt kê từng file kèm hash sha256. Nhờ `RECORD`, gỡ một gói biết chính xác phải xóa những file nào. `README.md` không nằm ở đây dưới dạng file, vì nội dung của nó đã được chép vào `METADATA`.

Hãy tập thói quen mở wheel ra xem trước khi gửi. Hai loại sự cố bị bắt ở bước này: thiếu file dữ liệu mà code cần, và thừa file không nên có, chẳng hạn một file `.env` chứa mật khẩu.

### 7. Cài vào một môi trường sạch

Wheel chạy trên máy người viết chưa chứng minh được gì. Phép thử thật là một môi trường trống:

```bash
uv venv thu --python 3.15
uv pip install --python thu dist/tong_hop_doanh_thu-0.1.0-py3-none-any.whl
```

Với công cụ dòng lệnh cho người dùng cuối, có cách gọn hơn. `uv tool install <file.whl>` tạo một môi trường ảo riêng cho gói, rồi đặt riêng *lệnh* của nó vào một thư mục trong `PATH`. Chị Thủy gõ được lệnh từ bất kỳ thư mục nào, không cần biết môi trường ảo là gì, và hai công cụ cần hai phiên bản khác nhau của cùng một thư viện không đụng nhau. Công cụ `pipx` làm việc tương tự.

Còn đưa lên [PyPI](https://pypi.org/) thì sao? Lệnh là `uv publish`, nhưng Sổ nhỏ không dùng, vì đây là công cụ nội bộ cho một khách hàng. Gửi file wheel qua kênh riêng hoặc một kho gói nội bộ là đủ. Nếu một ngày bạn publish thật, hãy nhớ hai điều. Một phiên bản đã đưa lên PyPI thì không ghi đè được, chỉ có thể ra bản mới. Và dùng [Trusted Publishing](https://docs.pypi.org/trusted-publishers/) từ CI thay vì cất token dài hạn trên laptop. Chương 29 nói kỹ hơn về chuỗi cung ứng.

### 8. Số phiên bản là một lời hứa

Câu hỏi "chị Thủy đang dùng bản nào?" giờ có câu trả lời: `tong-hop-doanh-thu --version`. Còn lại là cho con số đó một ý nghĩa.

**Semantic versioning** ([semver.org](https://semver.org/lang/vi/)) đề nghị ba số `MAJOR.MINOR.PATCH`. Tăng PATCH khi sửa lỗi mà không đổi cách dùng. Tăng MINOR khi thêm tính năng mà người dùng cũ không phải làm gì. Tăng MAJOR khi phá vỡ điều gì đó người khác đang dựa vào: đổi tên lệnh, đổi định dạng JSON, đổi schema database. Với CLI, "điều người khác dựa vào" rộng hơn ta tưởng. Nếu kế toán có một file Excel đọc cột thứ hai của báo cáo, thì thứ tự cột là một phần của hợp đồng.

{{py:chapter-23/cli_phien_ban_semver}}

{{out:chapter-23/cli_phien_ban_semver}}

Hai dòng đầu là lý do không bao giờ so phiên bản như so chuỗi. Theo thứ tự chuỗi, `0.10.0` đứng *trước* `0.2.0`, vì ký tự `1` nhỏ hơn ký tự `2`. Một đoạn code tự cập nhật viết `if moi > cu` trên hai chuỗi sẽ chạy đúng suốt chín bản, rồi im lặng ngừng cập nhật ở bản thứ mười. Cách sửa rất ngắn: tách thành tuple số nguyên, vì Python so tuple theo từng phần tử (Chương 6).

Dòng `1.0.0-rc.1` ở cuối output lộ ra một ca biên. Theo đúng thứ tự semver, bản thử nghiệm đứng trước bản chính thức, nên nó *thỏa* điều kiện `< 1.0.0`. Nhưng người viết `<1.0.0` thường muốn nói "đừng đưa tôi bất cứ thứ gì của 1.0". Python có chuẩn riêng cho chuyện này, [PEP 440](https://peps.python.org/pep-0440/) (nay nằm trong tài liệu của PyPA), và thư viện `packaging` cài đặt chuẩn đó: nó viết bản này là `1.0.0rc1` và loại nó khỏi `<1.0`. Lớp `Version` trong ví dụ chỉ để hiểu cơ chế. Trong code thật, hãy dùng `packaging.version.Version`.

> **Lưu ý:** Đừng ghi số phiên bản ở nhiều nơi rồi quên đồng bộ. Gói ví dụ ghi ở hai chỗ, `pyproject.toml` và `__init__.py`, cho dễ đọc. Dự án thật nên để một nguồn duy nhất, chẳng hạn đọc lại từ metadata đã cài: `importlib.metadata.version("tong-hop-doanh-thu")`. Nếu vẫn giữ hai chỗ, hãy viết một test so hai giá trị.

## Góc chuyên sâu: CLI mất gì trong nửa giây đầu tiên?

Chị Thủy dùng được một tuần thì nhắn: "Chạy đúng rồi, nhưng gõ `--help` mà cũng phải đợi." Với một máy chủ chạy cả tháng, thời gian khởi động chẳng ai quan tâm. Với CLI, người dùng trả nó *ở mỗi lần gõ lệnh*.

Trước khi dòng đầu tiên của `main` chạy, trình thông dịch phải khởi tạo, nạp module `site`, rồi thực thi toàn bộ các câu `import` ở đầu file. Mỗi `import` là một chuỗi việc: tìm file trong từng thư mục của `sys.path`, đọc bytecode từ `__pycache__`, giải mã, rồi **chạy thân module** từ trên xuống, kể cả các `import` bên trong nó. Ta đếm được mỗi câu import kéo theo bao nhiêu module:

{{py:chapter-23/cli_khoi_dong_lazy_import}}

{{out:chapter-23/cli_khoi_dong_lazy_import}}

`import wsgiref.simple_server` kéo theo 89 module, gấp khoảng bốn lần `argparse`: nó cần `http.server`, `socketserver`, rồi cả họ `email` để phân tích header. Một CLI có lệnh `phuc-vu` để mở API, nếu đặt câu import đó ở đầu file, sẽ bắt cả `--help` và `bao-cao` trả tiền cho một máy chủ web không ai gọi.

Số module chỉ là dấu hiệu, thời gian mới là thứ người dùng cảm thấy. Trên máy tác giả, một tiến trình `python -I -c pass` mất khoảng 60 mili giây. Thêm `import argparse` thì khoảng 95, `wsgiref.simple_server` khoảng 185, `numpy` khoảng 220. Các con số này dao động theo máy, nhưng thứ bậc thì ổn định. Muốn biết module nào là thủ phạm, đừng đoán, hãy chạy:

```bash
python -X importtime -c "import argparse"
```

Python in ra một cây import kèm thời gian riêng và thời gian cộng dồn của từng module. Với `argparse`, phần lớn thời gian cộng dồn thuộc về `re`, module biểu thức chính quy mà nó cần.

Cách chữa truyền thống là dời câu `import` vào trong hàm. Nó có tác dụng, nhưng phụ thuộc bị rải khắp file và công cụ kiểm tra mã hay phàn nàn. Python 3.15 có cú pháp riêng, **`lazy import`** ([PEP 810](https://peps.python.org/pep-0810/), đã gặp ở Chương 8): câu import vẫn nằm ở đầu file, nhưng module chỉ được nạp ở lần *dùng* đầu tiên.

Hai dòng output giữa ví dụ cho thấy điều xảy ra bên trong. Ngay sau `lazy import sqlite3`, `sys.modules` chưa có `sqlite3`, và tên `sqlite3` trong `globals()` trỏ tới một đối tượng kiểu `lazy_import`, một tờ giấy hẹn. Khi chương trình đọc tên đó lần đầu để gọi `connect`, trình thông dịch nạp module thật rồi thay tờ giấy hẹn trong `globals()`. Từ đó về sau, truy cập tên này là truy cập biến toàn cục bình thường. Chi phí chỉ trả một lần, và chỉ trả khi cần.

Cái giá là thời điểm báo lỗi. Với import thường, thiếu thư viện thì chương trình chết ngay lúc khởi động. Với `lazy import`, nó chết giữa chừng, ở lệnh đầu tiên chạm tới module đó. Vì vậy hãy dùng nó cho những nhánh ít khi chạy và nặng, và để test chạm vào từng nhánh. Gói `so_nho` ở Chương 26 làm đúng như thế với module API của nó.

Phần cuối output soi một gói thật trong môi trường của sách. pytest khai báo lệnh `pytest` bằng đúng cơ chế ở Mục 5, và thư mục `.dist-info` của nó có các file ta vừa thấy trong wheel, cộng thêm vài file do trình cài đặt ghi lúc cài: `INSTALLER` cho biết ai đã cài, `REQUESTED` đánh dấu gói được yêu cầu trực tiếp chứ không phải bị kéo theo. Toàn bộ "cơ sở dữ liệu các gói đã cài" của Python chỉ là những thư mục văn bản như vậy. Hỏng thì mở ra đọc được.

## Lỗi thường gặp

**In lỗi rồi thoát với mã 0.** Chương trình bắt ngoại lệ, `print("Lỗi!")`, rồi hết. Con người thấy lỗi, máy thấy thành công. Luôn `return 1` hoặc `raise SystemExit(1)`.

**In thông báo tiến độ ra `stdout`.** `so-nho bao-cao --json | jq` hỏng vì dòng "Đang đọc..." nằm trước JSON. Mọi thứ không phải kết quả thì ra `stderr`.

**`type=bool` trong `argparse`.** `--verbose False` cho ra `True`, vì `bool("False")` là `True`: mọi chuỗi không rỗng đều đúng. Dùng `action="store_true"` hoặc `argparse.BooleanOptionalAction`.

**Quên `required=True` cho lệnh con.** Gõ lệnh trống thì chương trình không báo gì. Xem Mục 1.

**Đặt package ở gốc rồi ngạc nhiên khi khách báo `ModuleNotFoundError`.** Code chạy được vì thư mục hiện tại nằm trong `sys.path`. Dùng src layout và thử trên môi trường sạch.

**Gửi thư mục dự án thay vì gói.** Thư mục chứa `.venv`, dữ liệu thử, có khi cả mật khẩu, mà không có số phiên bản. Gửi wheel.

**Sửa code rồi build lại cùng một số phiên bản.** Hai file wheel cùng tên mà khác nội dung, và không ai còn biết mình đang chạy bản nào. Mỗi lần giao là một số mới, dù chỉ sửa một dấu phẩy.

## Bài tập

1. **(Dễ)** Thêm tùy chọn `--dinh-dang {bang,json}` cho lệnh `tong` của gói `tong_hop_doanh_thu`. Viết test kiểm tra rằng ở chế độ JSON, toàn bộ `stdout` đọc được bằng `json.loads`.
2. **(Dễ)** Viết test so `__version__` với trường `version` trong `pyproject.toml` (đọc bằng `tomllib`). Cố ý làm lệch hai giá trị để thấy test đỏ.
3. **(Trung bình)** Build gói bằng `uv build`, cài vào một môi trường mới bằng `uv venv` và `uv pip install`, rồi chạy `tong-hop-doanh-thu tong` trên file `sales.csv`. Mở thư mục `.dist-info` vừa cài và đối chiếu file `RECORD` với nội dung wheel.
4. **(Trung bình)** Cho lệnh `tong` đọc từ `stdin` khi tên file là `-`, để `type sales.csv | tong-hop-doanh-thu tong -` (Windows) hoặc `cat sales.csv | ...` chạy được. Lưu ý BOM và mã hóa của `sys.stdin`.
5. **(Khó)** Lệnh `tong` hiện tin tưởng dữ liệu: gặp số tiền `45.000` nó sẽ chết bằng `ValueError` với traceback. Sửa để nó báo tên file và số dòng ra `stderr` rồi thoát với mã 1, mà không nuốt những `ValueError` do bug của chính chương trình.
6. **(Thử thách)** Viết cơ chế plugin tối giản: gói chính tìm mọi entry point trong nhóm `so_nho.xuat` bằng `importlib.metadata.entry_points(group=...)`, mỗi entry point là một hàm xuất báo cáo. Tạo một gói thứ hai khai báo hàm xuất Markdown, cài cả hai vào một môi trường, và cho thấy gói chính dùng được nó mà không sửa dòng nào.

**Gợi ý.** (4) `argparse.FileType` đã bị khuyến cáo không dùng từ Python 3.14; hãy nhận `Path`, so với `Path("-")`, rồi đọc `sys.stdin.buffer` và tự giải mã `utf-8-sig`. (5) Tách hàm đọc dữ liệu ra, cho nó ném một ngoại lệ riêng kiểu `DuLieuSai(ValueError)`, và chỉ bắt lớp đó trong `main`. Đây là cách gói `so_nho` làm với `InputError`. (6) Khóa trong `pyproject.toml` là `[project.entry-points."so_nho.xuat"]`.

## Tóm tắt

- `argparse` để ta khai báo cú pháp và nhận lại phần kiểm tra, thông báo lỗi và `--help`. Nhớ `required=True` cho lệnh con.
- Hợp đồng của CLI có ba kênh: kết quả ra `stdout`, thông báo ra `stderr`, thành bại ở mã thoát (0 ổn, 1 lỗi dữ liệu, 2 sai cú pháp).
- `main(argv=None) -> int` làm CLI test được như một hàm. Thêm một test bằng tiến trình con cho trọn đường.
- `pyproject.toml` mô tả gói; src layout buộc ta test thứ sẽ giao; entry point chỉ là chuỗi `module:hàm` được import rồi gọi.
- `uv build` sinh sdist và wheel. Wheel là file zip: mở ra xem trước khi gửi, cài thử vào môi trường sạch.
- Số phiên bản là lời hứa về tương thích. So phiên bản bằng `packaging`, không so chuỗi.
- CLI trả chi phí import ở mỗi lần gọi. Đo bằng `-X importtime`, và dùng `lazy import` (từ Python 3.15) cho nhánh nặng ít dùng.

Chị Thủy giờ có lệnh riêng của mình. Nhưng yêu cầu thứ ba trên bảng trắng vẫn còn: ban giám đốc Hoa Mai không muốn gõ lệnh, họ muốn mở trình duyệt. Chương 24 mở cánh cửa đó, và anh Bảo sẽ đứng ngay cạnh nó.
