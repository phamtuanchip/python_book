---
chapter: 13
title: "Kiểm thử: từ unittest đến pytest"
part: 2
code: code/chapter-13
---

# Chương 13. Kiểm thử: từ unittest đến pytest

## Mục tiêu

Tới đây công cụ của Lan đã có module, class, xử lý lỗi và đọc được đủ loại file. Nó đủ lớn để một thay đổi nhỏ ở chỗ này làm hỏng một thứ ở chỗ khác mà không ai hay. Chương này dạy cách viết **test tự động**: những đoạn code chạy code của chúng ta và kêu lên khi kết quả sai. Đọc xong chương, bạn sẽ:

- viết được test bằng `unittest` của thư viện chuẩn, và hiểu vì sao phần lớn dự án Python hiện nay dùng **pytest**;
- dùng thành thạo bốn công cụ chính của pytest: **fixture**, **parametrize**, **monkeypatch** và `unittest.mock`;
- biết cách viết **test dữ liệu vàng** (golden test) cho báo cáo, thứ mà nhóm Sổ nhỏ dùng tới tận cuối sách;
- hiểu câu lệnh `assert` được biên dịch thành bytecode gì, vì sao nó biến mất với `python -O`, và pytest làm cách nào để in ra thông báo lỗi chi tiết từ một câu `assert` trần.

Với người đến từ Java hay C#, pytest sẽ có vẻ "quá tự do": không cần lớp, không cần kế thừa, không cần hàm `assertEquals`. Cái tự do đó có cái giá của nó, và Góc chuyên sâu sẽ cho thấy pytest phải làm khá nhiều việc phía sau để có được nó.

## Câu chuyện: hộp bút giá 4,5 triệu đồng

Cuối tháng 5/2026, cửa hàng số 17 của Hoa Mai đổi phần mềm thu ngân. File CSV mới ghi số tiền theo kiểu Việt Nam, có dấu chấm ngăn cách hàng nghìn: `1.250.000` thay vì `1250000`. Script của Lan đọc `int("1.250.000")` và ngã ngay dòng đầu.

Lan sửa trong mười phút. Hàm `parse_so_tien` mới bỏ hết dấu chấm trước khi đổi sang số. Cô chạy thử với file của cửa hàng 17, ra con số đẹp, đẩy lên và đi ăn trưa.

Ba ngày sau, chị Hà gọi Lan sang bàn.

— Em xem giúp chị. Báo cáo cửa hàng 9 tháng này cao bất thường. Có một hộp bút bán bốn triệu rưỡi.

Lan mở file của cửa hàng 9. Máy thu ngân ở đó vẫn là phần mềm cũ, nhưng một nhân viên đã nhập tay vài dòng bằng Excel, và Excel trên máy đó ghi số theo kiểu Mỹ, có hai số lẻ: `45000.00`. Với hàm cũ, `int("45000.00")` ném lỗi và Lan sẽ biết ngay. Hàm mới bỏ dấu chấm, được `"4500000"`, đổi thành bốn triệu rưỡi đồng, lặng lẽ, không một lời phàn nàn.

Anh Quân ngồi nghe từ bàn bên cạnh.

— Lúc sửa cho cửa hàng 17, em có thử lại với file của 37 cửa hàng còn lại không?

— Em chỉ thử file của 17 thôi anh.

— Thế thì không phải lỗi của em, mà là lỗi của quy trình. Mỗi lần sửa, em phải tự tay kiểm lại mọi thứ đã từng đúng. Người không làm nổi việc đó quá vài lần. Máy thì làm được nghìn lần một ngày.

Anh kéo ghế sang.

— Mình viết test đi. Bắt đầu bằng đúng cái lỗi này: gặp `"45000.00"` thì hàm phải *từ chối*, không được đoán.

## Kiến thức

### 1. Test tự động là gì, và test ở đâu

Một **test** là một hàm nhỏ: chuẩn bị dữ liệu, gọi code cần kiểm, rồi khẳng định kết quả bằng `assert`. Khi chạy một **bộ test** (test suite), công cụ gọi lần lượt từng hàm test, ghi lại cái nào đạt, cái nào hỏng, và in báo cáo. Giá trị thật của test không nằm ở lần chạy đầu tiên mà ở lần thứ một trăm: mỗi khi code thay đổi, toàn bộ những gì đã từng đúng được kiểm lại trong vài giây. Đó là **test hồi quy** (regression test), chính thứ Lan thiếu khi sửa hàm cho cửa hàng 17.

Không phải lỗi nào cũng nên bắt ở cùng một tầng. Nhóm Sổ nhỏ chia test thành ba lớp, như hình dưới.

![Ba lớp kiểm thử: unit, integration, smoke](assets/images/tests.svg)

**Unit test** kiểm một hàm hay một lớp nhỏ, cô lập, chạy trong vài mili giây: đọc số tiền, đọc ngày, cộng theo tháng. Đây là nơi bắt phần lớn lỗi, và là trọng tâm của chương này. **Integration test** kiểm nhiều thành phần ghép với nhau, ví dụ bộ đọc CSV cộng với cơ sở dữ liệu SQLite; chúng ta sẽ viết loại này ở Chương 22. **Smoke test** chạy chương trình như người dùng thật, qua dòng lệnh, và chỉ kiểm vài điều cốt lõi; Chương 23 sẽ làm việc đó khi Sổ nhỏ có CLI.

Một quy tắc thực tế: test càng thấp thì càng nhiều, càng nhanh. Hàng trăm unit test chạy trong một giây, vài chục integration test, và một nắm smoke test.

Toàn bộ chương này kiểm một module nghiệp vụ nhỏ, rút gọn từ công cụ của Lan:

{{code:chapter-13/_bao_cao_ch13.py}}

Lưu ý hàm `parse_so_tien` đã được sửa theo bài học của câu chuyện: chuỗi hoặc gồm toàn chữ số, hoặc phải khớp mẫu `\d{1,3}(?:\.\d{3})+` (dấu chấm nằm đúng sau từng nhóm ba chữ số). Mọi thứ khác, kể cả `"45000.00"`, đều bị từ chối bằng `ValueError`. Và hàm `_hom_nay()` được tách riêng thay vì gọi `dt.date.today()` thẳng trong `bao_cao`. Lý do sẽ rõ ở mục 7.

### 2. unittest: kiểm thử kiểu "cổ điển"

Python có sẵn module `unittest` từ năm 2001, thiết kế theo khuôn JUnit của Java. Test là phương thức có tên bắt đầu bằng `test` trong một lớp kế thừa `unittest.TestCase`. Kiểm tra kết quả bằng các phương thức `assertEqual`, `assertTrue`, `assertRaises`... Phương thức `setUp` chạy trước *mỗi* test để chuẩn bị dữ liệu mới.

{{py:chapter-13/unittest_tong_doanh_thu}}

{{out:chapter-13/unittest_tong_doanh_thu}}

Bộ test có năm ca, một ca cố ý sai để chúng ta xem báo lỗi. `unittest` cho biết dòng nào hỏng và hai giá trị khác nhau: `1250000 != 1250001`. Mỗi lớp test là một nhóm logic; `setUp` đảm bảo mỗi test nhận một danh sách `self.dong` mới tinh, nên test này không thể làm bẩn dữ liệu của test kia.

Thường thì chúng ta không gọi `TextTestRunner` bằng tay như trong ví dụ (làm vậy chỉ để in ra stdout cho sách). Cách chạy thông dụng là từ dòng lệnh:

```bash
python -m unittest discover -s tests -v
```

`unittest` hoàn toàn dùng được, và bộ test của chính CPython vẫn được viết chủ yếu theo kiểu này. Nhưng nó có vài điểm khiến người viết mệt: phải nhớ hơn hai chục phương thức `assert*`, phải bọc mọi thứ trong lớp kể cả khi chỉ có một hàm test, và dữ liệu dùng chung giữa các test phải đi qua `setUp`/`tearDown` theo đúng cấu trúc kế thừa. Khi bộ test lớn lên, đó là rất nhiều code thủ tục.

### 3. pytest: chỉ cần `assert`

**pytest** là thư viện ngoài (dự án này khóa phiên bản 9.2 trong `code/uv.lock`), và là lựa chọn mặc định của phần lớn dự án Python hiện nay. Test trong pytest chỉ là một hàm có tên bắt đầu bằng `test_`, nằm trong file có tên `test_*.py`. Kiểm tra kết quả bằng câu lệnh `assert` có sẵn của Python:

```python
def test_cong_ba_dong():
    assert sum(map(parse_so_tien, ["45.000", "25.000", "30000"])) == 100_000
```

Chạy bằng `pytest` (hoặc `uv run pytest`, hoặc `python -m pytest`) ở gốc dự án. pytest tự **khám phá** (discover) file và hàm test theo quy ước tên, không cần đăng ký ở đâu.

Câu hỏi tự nhiên: nếu chỉ dùng `assert` trần, làm sao pytest biết hai vế có giá trị gì để báo lỗi? Một câu `assert a == b` sai thông thường chỉ ném `AssertionError` không kèm thông tin gì. Ví dụ sau tạo một file test có hai test cố ý sai rồi chạy pytest trên nó:

{{py:chapter-13/pytest_thong_bao_assert}}

{{out:chapter-13/pytest_thong_bao_assert}}

Hãy đọc kỹ báo cáo. Với test thứ nhất, pytest không chỉ nói `70000 == 75000` sai, mà còn nói `70000` đến từ đâu: `where 70000 = sum([45000, 25000])`. Với test thứ hai, nó so sánh hai `dict` và chỉ ra chính xác khác biệt: vế phải có thêm khóa `'2027-01'`. Không có phương thức `assertDictEqual` nào được gọi. Phép màu này có tên là **assertion rewriting**, và chúng ta sẽ mở nó ra ở Góc chuyên sâu.

Mã thoát của pytest là `1` khi có test hỏng, `0` khi tất cả đạt. Hệ thống CI (Chương 29) dựa vào đúng con số này để quyết định có cho trộn code hay không.

Kiểm tra một hàm *phải* ném ngoại lệ thì dùng `pytest.raises`, có thể kèm biểu thức chính quy kiểm nội dung thông báo:

```python
with pytest.raises(ValueError, match="không hợp lệ"):
    parse_so_tien("45000.00")
```

Khi viết test cho ca "ngày 31/02" ở Chương 10, nhóm phát hiện một chi tiết nhỏ mà đáng giá: trên Python 3.15.2, thông báo của `datetime.date(2026, 2, 31)` là `day 31 must be in range 1..28 for month 2 in year 2026`, khác với chuỗi `day is out of range for month` mà nhiều bài viết cũ trên mạng vẫn trích. Test dùng `match=` với một chuỗi quá cụ thể sẽ gãy khi thông báo của thư viện thay đổi giữa các phiên bản. Bài học: chỉ khớp phần ổn định, ở đây là `"must be in range"`, hoặc tốt hơn là chỉ kiểm kiểu ngoại lệ.

### 4. Bố cục một bộ test

Trong code mẫu của sách, test nằm cạnh code ở `code/chapter-13/`. Ở một dự án thật, nhóm Sổ nhỏ dùng bố cục quen thuộc:

```text
so_nho/
├── pyproject.toml
├── src/so_nho/
│   ├── __init__.py
│   └── bao_cao.py
└── tests/
    ├── conftest.py          # fixture dùng chung
    ├── du_lieu_vang/        # file "đáp án" cho golden test
    └── test_bao_cao.py
```

Cấu hình pytest đặt trong `pyproject.toml`, mục `[tool.pytest.ini_options]`. File `code/pyproject.toml` của sách có `addopts = "-q -p no:cacheprovider"`: chạy ở chế độ gọn và không ghi thư mục cache `.pytest_cache`.

Tên file test trong một bộ test phải **duy nhất**. Ở chế độ import mặc định, pytest thêm thư mục chứa file test vào `sys.path` rồi import file đó như một module cấp cao nhất; hai file `test_utils.py` ở hai thư mục khác nhau (không có `__init__.py`) sẽ xung đột tên module. Đây là lý do sách đặt tên `test_bao_cao_ch13.py` chứ không phải `test_bao_cao.py`.

### 5. Fixture: chuẩn bị dữ liệu mà không lặp lại

Gần như mọi test đều cần chuẩn bị một thứ gì đó: một file CSV mẫu, một kết nối cơ sở dữ liệu, một thư mục tạm. Trong `unittest`, việc đó nằm trong `setUp`. Trong pytest, nó là **fixture**: một hàm được đánh dấu `@pytest.fixture`, và test nào cần thì chỉ việc **khai báo tên fixture làm tham số**. pytest nhìn chữ ký hàm test, thấy tham số `file_sales_mau`, tìm fixture cùng tên, gọi nó và truyền kết quả vào. Kiểu "tiêm phụ thuộc" (dependency injection) này không cần framework, không cần cấu hình.

Fixture dùng chung cho cả thư mục đặt trong file `conftest.py`. pytest tự nạp file này, không cần `import`:

{{code:chapter-13/conftest.py}}

Fixture thứ nhất đơn giản: trả về đường dẫn tới `code/data/sales.csv`, file mẫu ba giao dịch của sách. Fixture thứ hai thú vị hơn ở hai điểm.

Thứ nhất, nó dùng một fixture khác: `tmp_path`, fixture có sẵn của pytest, trả về một thư mục tạm **riêng cho từng test** (một `pathlib.Path`). Fixture có thể phụ thuộc fixture, tạo thành một đồ thị mà pytest tự giải theo đúng thứ tự.

Thứ hai, nó không trả về dữ liệu mà trả về một **hàm tạo dữ liệu**. Đây là mẫu "fixture nhà máy" (factory fixture): mỗi test tự quyết định nội dung CSV của mình, còn chi tiết như tiêu đề cột, encoding, chỗ để file thì nằm gọn trong fixture.

Còn hai khả năng của fixture chúng ta chưa dùng trong ví dụ nhưng cần biết. Một là **phạm vi** (scope): `@pytest.fixture(scope="session")` chỉ tạo một lần cho cả phiên chạy, hợp cho thứ đắt như nạp một file 2,4 triệu dòng; mặc định là `"function"`, tạo lại cho mỗi test. Hai là **dọn dẹp bằng `yield`**: code trước `yield` là chuẩn bị, giá trị sau `yield` được đưa cho test, code sau `yield` chạy khi test xong, kể cả khi test hỏng.

```python
@pytest.fixture
def ket_noi():
    conn = sqlite3.connect(":memory:")
    yield conn
    conn.close()   # luôn chạy, như khối finally
```

### 6. parametrize: một test, nhiều bộ dữ liệu

Hàm `parse_so_tien` cần thử với nhiều đầu vào: có dấu chấm, không dấu chấm, có khoảng trắng, số 0; và những đầu vào phải bị từ chối: rỗng, hai số lẻ kiểu `45000.00` của cửa hàng 9, dấu chấm thập phân, dấu phẩy, số âm, ký pháp khoa học. Viết mười hàm test gần giống hệt nhau là lãng phí. `@pytest.mark.parametrize` cho phép viết một hàm và liệt kê dữ liệu thành bảng. Đây là toàn bộ bộ test của chương:

{{code:chapter-13/test_bao_cao_ch13.py}}

Ví dụ sau gọi `pytest.main()` ngay trong Python với cờ `-v` để in tên từng test:

{{py:chapter-13/chay_bo_test_ch13}}

{{out:chapter-13/chay_bo_test_ch13}}

Mười bảy test từ mười hàm. Mỗi bộ dữ liệu của `parametrize` thành một test riêng có **ID** trong ngoặc vuông, như `test_parse_so_tien_tu_choi[45,5]`. Nếu một bộ hỏng, các bộ khác vẫn chạy, và báo cáo chỉ đúng bộ nào hỏng. Muốn chạy lại riêng một ca, chỉ cần dán ID đó vào dòng lệnh: `pytest "test_bao_cao_ch13.py::test_parse_so_tien_tu_choi[45,5]"`. Với dữ liệu khó đọc, có thể đặt ID tự chọn bằng `pytest.param(..., id="so-am")`.

Hãy chú ý test `test_ngay_31_thang_2_bi_tu_choi`. Sự cố "dòng 4.812 của cửa hàng số 17" ở Chương 10 giờ đã thành một test hồi quy. Từ nay, không ai có thể vô tình làm hàm `parse_ngay` chấp nhận ngày 31/02 mà không bị bộ test bắt lại. Đây là một thói quen nên có: **mỗi lỗi tìm thấy trong thực tế trở thành ít nhất một test**, viết *trước* khi sửa, chạy thấy đỏ, sửa, chạy thấy xanh.

### 7. monkeypatch: thay thế môi trường trong phạm vi một test

Hàm `bao_cao()` in ngày lập báo cáo. Nếu nó gọi `dt.date.today()` trực tiếp, kết quả thay đổi mỗi ngày và không thể so với một đáp án cố định. Hàm `dinh_dang_vnd()` đọc biến môi trường `SO_NHO_DON_VI`; test muốn thử giá trị khác thì phải sửa môi trường của cả tiến trình.

Fixture có sẵn `monkeypatch` giải quyết cả hai, với một bảo đảm quan trọng: **mọi thứ được trả về như cũ khi test kết thúc**. Trong bộ test:

- `monkeypatch.setenv("SO_NHO_DON_VI", "VND")` đặt biến môi trường; test kế tiếp `test_bien_moi_truong_da_duoc_tra_lai` kiểm rằng biến đó đã biến mất.
- `monkeypatch.setattr(bc, "_hom_nay", lambda: dt.date(2027, 1, 5))` thay hàm `_hom_nay` *trong module* `bc` bằng một hàm luôn trả về ngày cố định.

Đây là lý do module tách `_hom_nay()` ra: tạo một **điểm nối** (seam) để test chen vào. Thay trực tiếp `datetime.date.today` không được, vì `datetime.date` là kiểu viết bằng C, không cho gán thuộc tính. Thiết kế code sao cho dễ test, ở đây là gom mọi phụ thuộc vào thời gian, mạng, ngẫu nhiên về vài hàm nhỏ có thể thay thế, là kỹ năng quan trọng hơn bất kỳ thủ thuật mock nào.

### 8. unittest.mock: đối tượng giả cho thế giới bên ngoài

Từ tháng 6, Sổ nhỏ bắt đầu gọi API nội bộ của từng cửa hàng để lấy doanh thu thay vì chờ file CSV. Test không được gọi mạng thật: chậm, không tất định, và có thể làm thay đổi dữ liệu thật. Module `unittest.mock` (thư viện chuẩn, dùng được cả trong pytest) cung cấp đối tượng giả:

{{py:chapter-13/mock_api_cua_hang}}

{{out:chapter-13/mock_api_cua_hang}}

Năm điều cần rút ra từ output.

Một: `Mock()` "có" mọi thuộc tính. `m.get_json` tự sinh ra khi được truy cập lần đầu, và mỗi lời gọi được ghi lại trong `call_args_list` để test kiểm sau. `return_value` quyết định giá trị trả về.

Hai: `side_effect` nhận một danh sách (mỗi lần gọi lấy một phần tử) hoặc một ngoại lệ (ném ra khi gọi). Đây là cách giả lập "cửa hàng 17 không trả lời" mà không cần tắt mạng thật.

Ba, và đây là cái bẫy: vì `Mock` trơn chấp nhận mọi thứ, gõ nhầm `get_jsn` vẫn chạy, trả về một `Mock` khác. Test có thể xanh trong khi code gọi một phương thức không tồn tại.

Bốn: `create_autospec(ClientThat, instance=True)` tạo mock theo đúng **chữ ký** của lớp thật. Tên sai thì `AttributeError`, thiếu tham số `url` thì `TypeError`. Trong code thật, luôn ưu tiên autospec.

Năm: `mock.patch.object(bc, "_hom_nay", ...)` là phiên bản `monkeypatch` của thư viện chuẩn, dùng như context manager hay decorator. Có một quy tắc gây nhầm lẫn nhiều nhất: **patch tại nơi tên được tra cứu, không phải nơi nó được định nghĩa**. Nếu `bao_cao.py` viết `from datetime import date` rồi gọi `date.today()`, thì phải patch `bao_cao.date`, không phải `datetime.date`, vì `bao_cao` đã giữ tham chiếu riêng của nó tới đối tượng `date` từ lúc import.

> **Lưu ý:** mock nhiều là dấu hiệu thiết kế có vấn đề. Nếu một test phải giả ba lớp và năm phương thức mới chạy được, có lẽ hàm đó đang làm quá nhiều việc. Ở test `test_tong_cac_cua_hang_goi_dung_url`, `tong_cac_cua_hang` nhận `client` làm tham số chứ không tự tạo client bên trong; nhờ vậy test chỉ cần truyền vào một `Mock`, không cần `patch` gì cả.

### 9. Test dữ liệu vàng

Báo cáo doanh thu là văn bản nhiều dòng: tiêu đề, từng tháng, căn lề, dấu chấm ngăn cách nghìn. Viết `assert` cho từng dòng thì dài và dễ bỏ sót. **Test dữ liệu vàng** (golden test, hay snapshot test) làm khác: lưu một lần kết quả *đã được người kiểm duyệt* vào file, rồi mỗi lần chạy test so toàn bộ kết quả mới với file đó.

File vàng của chương:

{{code:chapter-13/du_lieu_vang/bao_cao_sales.txt}}

Con số khớp với file mẫu của sách: tháng 12/2026 có A001 45.000 và A002 25.000, tổng 70.000 đồng; tháng 1/2027 có A003 30.000 đồng. Test `test_bao_cao_khop_du_lieu_vang` cố định ngày lập báo cáo bằng `monkeypatch`, sinh báo cáo, rồi so từng ký tự với file vàng.

Khi định dạng báo cáo thay đổi *có chủ đích* (chị Hà muốn thêm cột số giao dịch chẳng hạn), chạy test một lần với biến môi trường `CAP_NHAT_VANG=1` để ghi đè file vàng, rồi **đọc diff của file vàng trong git** trước khi commit. Bước đọc diff là phần cốt lõi: golden test không biết thế nào là đúng, nó chỉ biết thế nào là *giống lần trước*. Người duyệt diff mới là người quyết định cái mới có đúng không.

Ba quy tắc để golden test không trở thành gánh nặng: output phải tất định (cố định ngày, seed ngẫu nhiên, thứ tự dict/set); file vàng nhỏ và đọc được bằng mắt; ghi file bằng `newline="\n"` để Windows và Linux cho cùng một nội dung.

### 10. Vài công cụ khác nên biết

`pytest.approx` so sánh số thực có dung sai: `assert 0.1 + 0.2 == pytest.approx(0.3)`. Với tiền thì đừng cần tới nó, vì Sổ nhỏ dùng số nguyên đồng và `Decimal` (Chương 3).

**Marker** đánh dấu test: `@pytest.mark.skipif(sys.platform == "win32", reason="...")` để bỏ qua theo điều kiện, `@pytest.mark.xfail` cho lỗi đã biết nhưng chưa sửa. Chạy một nhóm test theo tên bằng `pytest -k "so_tien"`, dừng ở lỗi đầu tiên bằng `-x`, xem 10 test chậm nhất bằng `--durations=10`.

**Độ phủ** (coverage) đo dòng code nào đã được test chạy qua, bằng plugin `pytest-cov` hoặc công cụ `coverage.py`. Môi trường của sách chỉ cài numpy và pytest nên không có ví dụ chạy được ở đây. Độ phủ 100% không có nghĩa là không có lỗi: hàm `parse_so_tien` cũ của Lan được "phủ" hoàn toàn bởi một test duy nhất với `"1.250.000"`, vậy mà vẫn sai với `"45000.00"`. Độ phủ cho biết chỗ nào *chưa* được test, không cho biết chỗ nào đã được test *đủ*.

**Kiểm thử dựa trên thuộc tính** (property-based testing, thư viện Hypothesis) sinh ngẫu nhiên hàng trăm đầu vào và kiểm một tính chất chung, ví dụ "với mọi số nguyên không âm `n`, `parse_so_tien(dinh_dang(n)) == n`". Đây là bước tiếp theo tự nhiên sau `parametrize`; bài tập thử thách cuối chương cho bạn tự viết một phiên bản nhỏ bằng `random`.

## Góc chuyên sâu: `assert` bên dưới, và cách pytest viết lại nó

Anh Quân hỏi Lan: "Em có tò mò tại sao pytest biết `70000` đến từ `sum([45000, 25000])` không? Lúc chạy, `assert` chỉ thấy một giá trị `False`."

Bắt đầu từ tầng thấp nhất. Câu lệnh `assert` được trình biên dịch CPython xử lý đặc biệt:

{{py:chapter-13/assert_bytecode_va_rewrite}}

{{out:chapter-13/assert_bytecode_va_rewrite}}

**Phần 1** là bytecode của `assert tong == 70000, "lệch doanh thu"` trên CPython 3.15. Không có lời gọi hàm nào tên `assert`. Trình biên dịch sinh ra: tải `tong` và hằng số, so sánh (`COMPARE_OP` với đánh dấu `bool(==)` nghĩa là kết quả được ép thẳng về bool), nhảy qua nếu đúng (`POP_JUMP_IF_TRUE`). Nếu sai, nó tải `AssertionError` bằng `LOAD_COMMON_CONSTANT`, một chỉ thị lấy thẳng đối tượng từ bảng hằng của trình thông dịch, không tra tên trong `builtins`. Vì vậy, gán đè `AssertionError = ...` trong module của bạn không ảnh hưởng tới `assert`. Thông báo được truyền vào lời gọi rồi `RAISE_VARARGS` ném ra. Chỉ thị `NOT_TAKEN` là đánh dấu cho bộ theo dõi nhánh của trình thông dịch, không làm gì khi chạy. Nhánh sai không lưu bất kỳ thông tin nào về giá trị của `tong`; nó chỉ có chuỗi `"lệch doanh thu"`.

**Phần 2** cho thấy điều hệ quả: chạy với `python -O`, cờ `__debug__` thành `False` và trình biên dịch **không sinh bytecode nào** cho câu `assert`. Không phải là bỏ qua khi chạy, mà là không tồn tại trong bytecode. Từ đó rút ra quy tắc mà Chương 10 đã nhắc: **không bao giờ dùng `assert` để kiểm tra dữ liệu đầu vào trong code chạy thật**. `assert so_tien >= 0` trong hàm nhập liệu sẽ biến mất trên một máy chủ chạy với `-O` (hoặc biến môi trường `PYTHONOPTIMIZE=1`), và tiền âm sẽ lọt vào sổ cái. Kiểm tra đầu vào phải dùng `if ...: raise ValueError(...)`. `assert` chỉ dùng cho các bất biến nội bộ "không thể sai" và cho test.

**Phần 3** là câu trả lời cho câu hỏi của anh Quân. pytest không chạy file test của bạn như Python bình thường. Trước khi import một file test (hoặc `conftest.py`), pytest đọc mã nguồn, phân tích thành cây AST (`ast.parse`), rồi **viết lại** mỗi câu `assert`: tách biểu thức thành từng biến trung gian `@py_assert1`, `@py_assert2`... sao cho khi điều kiện sai, mọi giá trị trung gian vẫn còn đó để định dạng thành thông báo. Tên biến bắt đầu bằng `@` là có chủ đích: ký tự này không hợp lệ trong định danh Python, nên không thể đụng tên với biến của bạn. Cây AST đã sửa được biên dịch thẳng thành code object, không qua mã nguồn, nên trình biên dịch không bao giờ thấy ký tự `@` ở dạng văn bản. Một câu `assert` ba dòng đã phình từ 16 nút AST thành 124 nút.

Cơ chế nối việc này vào `import` là hệ thống import hook mà Chương 8 đã mô tả. pytest chèn một đối tượng `AssertionRewritingHook` vào **đầu** danh sách `sys.meta_path`. Chạy một test in ra `[type(h).__name__ for h in sys.meta_path]` trên máy tác giả cho kết quả `['AssertionRewritingHook', 'type', 'type', 'type']`: hook của pytest đứng trước ba finder mặc định của CPython. Mỗi lệnh `import` đi qua nó trước; nếu module là file test, hook tự đọc, viết lại, biên dịch.

Kết quả biên dịch được lưu đệm trong `__pycache__` với tên riêng, ví dụ `test_a.cpython-315-pytest-9.2.0.pyc`. Phần đuôi `pytest-9.2.0` đảm bảo bản viết lại của phiên bản pytest này không bị nhầm với file `.pyc` thường của CPython, và cũng không bị dùng lại khi nâng cấp pytest.

Hệ quả thực tế của cơ chế này:

- Chỉ file test, `conftest.py` và plugin được viết lại. Một `assert` trong module nghiệp vụ `_bao_cao_ch13.py` vẫn cho thông báo trần. Muốn viết lại cả module hỗ trợ test (ví dụ `tests/helpers.py`), gọi `pytest.register_assert_rewrite("tests.helpers")` *trước khi* module đó được import.
- Nếu module test đã bị import trước khi pytest kịp cài hook, pytest cảnh báo `PytestAssertRewriteWarning` và thông báo lỗi sẽ nghèo nàn.
- `assert (a == b, "thông báo")` với ngoặc bao cả hai là một tuple không rỗng, luôn đúng. CPython 3.15 cảnh báo `SyntaxWarning: assertion is always true` ngay lúc biên dịch; pytest cũng cảnh báo riêng. Đừng bỏ qua cảnh báo đó.
- Chi phí viết lại chỉ trả một lần cho mỗi file nhờ bộ đệm `.pyc`. Trên bộ test nhiều nghìn file, lần chạy đầu tiên sau khi xóa `__pycache__` chậm hơn hẳn các lần sau.

Lan nhìn đoạn code đã viết lại một lúc lâu.

— Vậy là pytest dịch lại test của em trước khi chạy.

— Đúng. Và nó dùng đúng những công cụ em có trong thư viện chuẩn: `ast`, `importlib`, `marshal`. Không có gì bí mật cả. Em đọc file `_pytest/assertion/rewrite.py` một buổi chiều là hiểu hết.

## Lỗi thường gặp

**Test phụ thuộc thứ tự.** Test A ghi vào một biến toàn cục hay một file cố định, test B đọc nó. Chạy cả bộ thì xanh, chạy riêng B thì đỏ. Mỗi test phải tự chuẩn bị mọi thứ nó cần qua fixture; dùng `tmp_path` thay cho đường dẫn cố định; dùng `monkeypatch` thay cho gán trực tiếp vào module.

**Patch nhầm chỗ.** `mock.patch("datetime.date")` khi module của bạn đã `from datetime import date`. Patch phải nhắm vào tên trong module *sử dụng* nó: `mock.patch("so_nho.bao_cao.date")`.

**Dùng `Mock` trơn cho đối tượng có giao diện rõ ràng.** Test xanh trong khi code gọi phương thức không tồn tại. Dùng `create_autospec` hoặc `Mock(spec=LopThat)`.

**Golden test không tất định.** File vàng chứa ngày hôm nay, đường dẫn máy người viết, thứ tự của một `set`. Test đỏ trên máy người khác hoặc ngày mai. Cố định mọi nguồn biến động trước khi chụp file vàng.

**Cập nhật file vàng mà không đọc diff.** Chạy `CAP_NHAT_VANG=1` mỗi khi test đỏ biến golden test thành vô dụng: nó sẽ "khẳng định" bất kỳ lỗi nào vừa xuất hiện.

**`match=` quá cụ thể.** Khớp nguyên văn thông báo lỗi của thư viện chuẩn hay thư viện ngoài, như ví dụ `day is out of range` ở mục 3. Thông báo có thể đổi giữa các phiên bản Python.

**Kiểm tra đầu vào bằng `assert` trong code thật.** Biến mất với `-O`. Dùng `raise`.

**Test quá nhiều chi tiết cài đặt.** Test kiểm hàm private gọi bao nhiêu lần, theo thứ tự nào, khiến mọi lần tái cấu trúc đều làm đỏ test dù hành vi không đổi. Test hành vi nhìn thấy được từ bên ngoài; chỉ kiểm lời gọi (như `assert_called_with`) ở ranh giới với thế giới bên ngoài.

## Bài tập

1. Viết lại lớp `KiemTraNgay` trong `unittest_tong_doanh_thu.py` thành các hàm test pytest. Dùng `parametrize` để thử năm ngày hợp lệ (cả hai định dạng `YYYY-MM-DD` và `DD/MM/YYYY`) và ba ngày không hợp lệ (31/02, 29/02/2026, 00/01/2026).
2. Thêm vào `conftest.py` một fixture `bo_giao_dich` có `scope="module"` trả về danh sách `GiaoDich` đọc từ `sales.csv`. In một dòng trong fixture và chạy `pytest -s` để thấy nó chỉ chạy một lần cho cả file test. Điều gì xảy ra nếu một test sửa danh sách đó (gợi ý: `GiaoDich` là frozen, nhưng list thì không)?
3. Viết test cho `tong_cac_cua_hang` khi cửa hàng thứ hai ném `TimeoutError`: hàm phải để ngoại lệ bay ra ngoài, và chỉ hai lời gọi đã được thực hiện. Dùng `create_autospec` thay cho `Mock()`.
4. Thêm cột "số giao dịch" vào báo cáo trong `_bao_cao_ch13.py`. Chạy test, thấy golden test đỏ, đọc thông báo diff của pytest, rồi cập nhật file vàng bằng `CAP_NHAT_VANG=1`. Kiểm bằng mắt rằng nội dung mới đúng trước khi coi bài tập là xong.
5. Viết một file `test_*.py` có một `assert` đặt trong hàm hỗ trợ nằm ở module khác. Chạy pytest để thấy thông báo lỗi nghèo nàn, rồi sửa bằng `pytest.register_assert_rewrite` trong `conftest.py`.
6. **Thử thách.** Viết một "kiểm thử thuộc tính" mini không dùng thư viện ngoài: sinh 1.000 số nguyên ngẫu nhiên (seed cố định) trong khoảng 0 tới 10 tỉ, định dạng mỗi số bằng `dinh_dang_vnd` (bỏ đơn vị), đưa qua `parse_so_tien`, và khẳng định nhận lại đúng số ban đầu. Khi tìm thấy phản ví dụ, hãy làm thêm bước **thu nhỏ** (shrinking): thử các số nhỏ hơn để tìm phản ví dụ đơn giản nhất. Sau đó thử sửa `parse_so_tien` cho có lỗi (ví dụ quay về phiên bản "bỏ hết dấu chấm") và xem kiểm thử của bạn bắt được không.

*Gợi ý:* bài 2: fixture phạm vi module trả về cùng một đối tượng list cho mọi test, nên một test `append` sẽ làm bẩn các test sau; trả về `tuple` để tránh. Bài 6: thu nhỏ đơn giản nhất là thử lần lượt `n // 10`, `n // 2`, `n - 1` chừng nào còn thất bại.

## Tóm tắt

- Test tự động biến "kiểm lại mọi thứ đã từng đúng" từ việc không ai làm nổi thành việc máy làm trong vài giây. Mỗi lỗi thật nên thành một test hồi quy.
- `unittest` có sẵn, theo khuôn JUnit; pytest gọn hơn: hàm `test_*`, câu `assert` trần, khám phá test tự động, mã thoát 0/1 cho CI.
- **Fixture** chuẩn bị dữ liệu bằng cách khai báo tên làm tham số; đặt trong `conftest.py` để dùng chung; `tmp_path` cho thư mục tạm riêng, `yield` để dọn dẹp, `scope` để dùng lại.
- **parametrize** biến một hàm thành nhiều test có ID riêng.
- **monkeypatch** thay biến môi trường, thuộc tính module trong phạm vi một test và tự trả lại; **unittest.mock** tạo đối tượng giả, ưu tiên `create_autospec`; patch tại nơi tên được tra cứu.
- **Test dữ liệu vàng** so toàn bộ output với một file đã được duyệt; output phải tất định, và cập nhật file vàng luôn đi kèm đọc diff.
- `assert` được biên dịch thành một phép so sánh và lệnh nhảy, biến mất hoàn toàn với `-O`, nên không dùng để kiểm tra dữ liệu trong code thật. pytest cài `AssertionRewritingHook` vào `sys.meta_path`, viết lại cây AST của file test để giữ các giá trị trung gian, và lưu bản biên dịch riêng trong `__pycache__`.

Chương tiếp theo đi thêm một bước: thay vì chờ test chạy mới thấy lỗi, chúng ta dùng **type hint** để công cụ phân tích bắt lỗi trước cả khi chạy chương trình.
