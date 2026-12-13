---
chapter: 5
title: "Điều khiển luồng: if, vòng lặp, walrus và match"
part: 1
code: code/chapter-05
---

# Chương 5. Điều khiển luồng: if, vòng lặp, walrus và match

## Mục tiêu

Bốn chương đầu cho chúng ta những viên gạch: tên, đối tượng, số, chuỗi. Một chương trình thật còn cần biết *chọn* và *lặp*: giao dịch này là hoàn tiền hay đơn lớn, đọc tiếp dòng sau hay dừng lại, lệnh này là "tổng" hay "nhập". Đó là việc của điều khiển luồng (*control flow*).

Đọc xong chương này, bạn sẽ:

- viết rẽ nhánh bằng `if`/`elif`/`else`, hiểu "truthiness" (giá trị nào được coi là đúng/sai) và hai toán tử `and`/`or` thực sự trả về gì;
- dùng thành thạo `for` trên mọi iterable, `range`, `enumerate`, `zip(strict=True)`, `while`, `break`, `continue`, và mệnh đề `else` của vòng lặp mà nhiều lập trình viên Python lâu năm vẫn né;
- dùng toán tử walrus `:=` đúng chỗ và biết chỗ nào không nên;
- viết `match`/`case` (structural pattern matching) với mẫu dãy, mẫu mapping, mẫu lớp, mẫu OR, guard và `as`;
- nhìn xuống bytecode để thấy rằng mọi thứ trên chỉ là các lệnh nhảy, và đo được vì sao `match` không phải "switch nhanh như C".

## Câu chuyện: bảng phân loại của chị Hà

Thứ Năm, giữa tháng 3/2026. Script cộng doanh thu của Lan đã chạy đúng con số 70.000 đồng cho tháng 12, và chị Hà bắt đầu có thêm câu hỏi.

— Lan ơi, chị không chỉ cần tổng. Chị cần biết bao nhiêu đơn là đơn nhỏ, bao nhiêu là đơn sỉ. Hoa Mai muốn làm chương trình chiết khấu cho khách mua sỉ mùa tựu trường. À, có cả mấy đơn âm tiền nữa, là hàng trả lại, đừng cộng lẫn vào.

Lan mở Excel theo phản xạ, gõ một hàm `IF` lồng bốn tầng. Công thức dài tới mức thanh công thức phải cuộn ngang. Anh Quân đi ngang, nhìn màn hình một lúc rồi kéo ghế ngồi xuống.

— Em đang viết chương trình đấy, chỉ là viết trong ô Excel thôi. Bốn tầng `IF` lồng nhau là một chuỗi `if`/`elif` trong Python. Mà ở Python, nó đọc được.

— Nhưng còn các lệnh nữa anh. Chị Hà muốn công cụ nhận lệnh kiểu "tong 17" để tính riêng cửa hàng 17, hoặc nhận một đoạn JSON hoàn tiền từ hệ thống của Hoa Mai. Em định viết một đống `if` kiểm tra độ dài list, kiểm tra khóa dict...

— Python có `match` từ bản 3.10. Nó sinh ra cho đúng việc đó: nhìn vào *hình dạng* của dữ liệu. Nhưng trước khi dùng nó, anh muốn em hiểu `if` và vòng lặp thật kỹ. Rồi cuối buổi mình mở `dis` ra xem bên dưới, em sẽ thấy cả ba thứ thật ra là một.

## Kiến thức

### 1. if, elif, else và truthiness

Câu lệnh `if` của Python không có gì bí ẩn: một điều kiện, một khối thụt lề, các nhánh `elif` tùy chọn, và một `else` cuối. Khác với C hay Java, Python không có dấu ngoặc nhọn; thụt lề *là* cú pháp. Khác với Java, điều kiện không cần là kiểu `bool`: bất kỳ đối tượng nào cũng có thể đứng sau `if`.

{{py:chapter-05/dieukhien_phan_loai_don}}

{{out:chapter-05/dieukhien_phan_loai_don}}

Hàm `phan_loai` là bản Python của công thức Excel bốn tầng. Có vài điểm đáng dừng lại.

**So sánh nối chuỗi.** Dòng `elif 0 < so_tien < 50_000` được Python hiểu là `0 < so_tien and so_tien < 50_000`, với `so_tien` chỉ được tính một lần. Đây là cú pháp hiếm ngôn ngữ nào có, và nó đọc đúng như ký hiệu toán học. Trong ví dụ, điều kiện `0 <` thật ra thừa (các nhánh trên đã loại số âm và số 0), nhưng viết rõ giúp người đọc không phải lần ngược lại. Dấu gạch dưới trong `50_000` chỉ để dễ đọc, có từ Python 3.6.

**Thứ tự nhánh quan trọng.** Python thử các nhánh từ trên xuống và dừng ở nhánh đầu tiên đúng. Nếu Lan đặt `elif so_tien < 500_000` lên trước nhánh đơn nhỏ, mọi đơn dưới 50.000 đồng sẽ bị gọi là "đơn vừa". Đây là lỗi logic không có thông báo lỗi nào báo cho bạn.

**Truthiness.** Bảng "Giá trị nào là falsy?" trong output cho thấy quy tắc: số 0 ở mọi kiểu (`0`, `0.0`, `Decimal('0')`), chuỗi rỗng, container rỗng và `None` là *falsy*; gần như mọi thứ khác là *truthy*. Chú ý ba bẫy: chuỗi `" "` (một dấu cách) là truthy vì nó không rỗng; `[0]` là truthy vì list có một phần tử, bất kể phần tử đó là gì; và chuỗi `"0"` là truthy. Khi đọc CSV, mọi ô đều là chuỗi, nên `if dong["so_luong"]:` sẽ đúng cả khi ô chứa `"0"`. Hãy chuyển kiểu trước khi kiểm tra.

Bên dưới, `bool(x)` gọi `x.__bool__()`; nếu lớp không định nghĩa `__bool__`, Python thử `__len__()` và coi độ dài 0 là sai; nếu không có cả hai, đối tượng luôn đúng. Chương 15 sẽ quay lại giao thức này khi chúng ta tự viết container.

**`and`/`or` trả về toán hạng, không phải `True`/`False`.** `"" or "Cửa hàng chưa đặt tên"` trả về chuỗi thứ hai; `"17" and "Hoa Mai"` trả về `"Hoa Mai"`. Quy tắc: `a or b` trả về `a` nếu `a` truthy, ngược lại trả về `b`; `a and b` trả về `a` nếu `a` falsy, ngược lại trả về `b`. Cả hai đều *đoản mạch* (*short-circuit*): nếu kết quả đã rõ sau toán hạng đầu, toán hạng sau không được tính. Thành ngữ `ten = ten_nhap or "mặc định"` rất phổ biến, nhưng nhớ cái bẫy truthiness: nếu `0` là giá trị hợp lệ, `so_luong or 1` sẽ biến số 0 thành 1. Khi đó hãy viết rõ `so_luong if so_luong is not None else 1`.

**Biểu thức điều kiện.** `ghi_chu.strip() if ghi_chu else "(không có ghi chú)"` là phiên bản một dòng của `if`/`else`, trả về giá trị. Nó tương đương toán tử ba ngôi `c ? a : b` của C nhưng đặt điều kiện ở giữa. Dùng nó cho những lựa chọn ngắn; khi một trong hai vế dài hơn nửa dòng, quay về `if` thường.

> **Lưu ý:** So sánh với `None` luôn dùng `is`/`is not`, không dùng `==`. `None` là singleton, `is` so sánh danh tính nên nhanh và không bị một lớp có `__eq__` lạ đánh lừa. Chương 3 đã giải thích `is` và `==` khác nhau thế nào.

### 2. Vòng lặp for: lặp trên iterable, không lặp trên chỉ số

Người đến từ C hay Java thường viết `for (int i = 0; i < n; i++)`. Vòng `for` của Python không làm thế. Nó lặp trực tiếp trên các phần tử của một *iterable*: list, tuple, chuỗi, dict, tệp đang mở, kết quả của `range`, `zip`, `enumerate`... Khi cần chỉ số, bạn xin chỉ số một cách tường minh bằng `enumerate`.

{{py:chapter-05/dieukhien_vong_lap}}

{{out:chapter-05/dieukhien_vong_lap}}

**`enumerate` và `zip`.** Phần 1 của output đánh số dòng bắt đầu từ 1 nhờ `enumerate(..., start=1)`. Mỗi bước, `enumerate` trả về một cặp `(chỉ_số, phần_tử)`, và phần tử ở đây lại là một cặp từ `zip`. Cú pháp `for so_dong, (ma, sl) in ...` mở gói cả hai tầng trong một dòng. `zip` ghép nhiều iterable song song, dừng khi iterable ngắn nhất hết. Chính hành vi "dừng âm thầm" đó từng gây nhiều lỗi khó thấy: hai cột lệch nhau một dòng và bạn mất dữ liệu mà không hay. Từ Python 3.10 (PEP 618), `zip(..., strict=True)` ném `ValueError` khi độ dài khác nhau, như phần 5 của output. Với dữ liệu tiền bạc, hãy bật `strict=True` theo mặc định.

**`range`** sinh dãy số nguyên mà không tạo list: `range(10**9)` chỉ tốn vài chục byte vì nó tính phần tử khi cần. Bạn sẽ thấy `range` nhiều trong ví dụ, nhưng trong code xử lý dữ liệu thật, nếu bạn viết `for i in range(len(ds)):` rồi dùng `ds[i]`, gần như chắc chắn có cách viết đẹp hơn bằng `enumerate` hoặc `zip`.

**`continue` và `break`.** Phần 2 cho thấy `continue` nhảy sang bước kế tiếp (bỏ qua `VO-96` vì chỉ có 3 cái) còn `break` thoát hẳn vòng lặp khi gặp `THUOC-K`. Cả hai chỉ tác động lên vòng lặp *trong cùng* chứa chúng. Python không có `break 2` hay nhãn như Java; muốn thoát hai tầng, hãy tách vòng lặp vào một hàm và dùng `return`.

**`else` của vòng lặp.** Đây là tính năng gây tranh cãi nhất của mục này. Khối `else` gắn với `for` (hoặc `while`) chạy *khi vòng lặp kết thúc bình thường*, nghĩa là không gặp `break`. Hàm `tim_trung` dùng nó đúng như mục đích thiết kế: tìm kiếm. Nếu tìm thấy mã trùng, `break`; nếu duyệt hết mà không thấy, `else` báo "không có mã trùng". Không có `else`, chúng ta phải dùng thêm một biến cờ `tim_thay = False`.

Cái tên `else` là một lựa chọn không may. Đọc `for ... else` nhiều người hiểu thành "nếu vòng lặp không chạy lần nào thì...". Sai. Một cách nhớ: hãy đọc nó là `nobreak`. Nhiều nhóm phát triển cấm `for ... else` trong quy ước code vì lý do dễ đọc; nếu bạn dùng, hãy kèm một chú thích như trong ví dụ.

**Vòng `while`.** Phần 4 tính số tháng trả góp: lặp *khi* điều kiện còn đúng, không biết trước số bước. Đây là chỗ hợp lý của `while`. Khi số bước biết trước, hoặc khi lặp trên một tập dữ liệu, `for` gần như luôn tốt hơn vì không thể quên tăng biến đếm. Một vòng `while` quên cập nhật `con_no` sẽ chạy mãi; một vòng `for` thì không.

### 3. Toán tử walrus :=

Python 3.8 (PEP 572) thêm toán tử `:=`, tên chính thức là *assignment expression*, tên thân mật là "walrus" vì trông như mắt và ngà của con hải mã. Nó gán giá trị cho một tên *và* trả về giá trị đó, nên dùng được ở giữa một biểu thức.

PEP 572 là một trong những PEP gây tranh luận lớn nhất lịch sử Python. Sau đợt tranh luận đó, Guido van Rossum tuyên bố rời vai trò BDFL (*Benevolent Dictator For Life*) vào tháng 7/2018, theo thư ông gửi danh sách python-committers ([nguồn](https://mail.python.org/pipermail/python-committers/2018-July/005664.html)). Python sau đó chuyển sang mô hình Hội đồng điều hành (Steering Council, PEP 13). Một toán tử hai ký tự đã thay đổi cách cả cộng đồng ra quyết định.

{{py:chapter-05/dieukhien_walrus}}

{{out:chapter-05/dieukhien_walrus}}

Bốn tình huống trong ví dụ là bốn chỗ walrus thực sự có ích, hoặc thực sự nguy hiểm.

**Đọc theo khối.** Trước walrus, vòng đọc tệp theo khối thường viết là `while True: khoi = f.read(n); if not khoi: break`. Với walrus, điều kiện và phép gán gộp vào một dòng: `while (khoi := du_lieu.read(11)):`. Khi `read` trả về chuỗi rỗng (hết dữ liệu), chuỗi rỗng là falsy và vòng lặp dừng. Dấu ngoặc quanh `khoi := ...` không bắt buộc ở đây, nhưng nên có để người đọc thấy ngay đây là phép gán.

**Regex.** `if (m := MAU.fullmatch(dong)) is not None:` vừa kiểm tra vừa giữ đối tượng match để dùng trong khối. Ở đây ngoặc là bắt buộc: không có ngoặc, `m := MAU.fullmatch(dong) is not None` sẽ gán kết quả của phép so sánh `is not None` (một `bool`) cho `m`, vì `:=` có độ ưu tiên thấp nhất.

**Comprehension.** `[t for ten in ten_hang if (t := chuan_hoa(ten))]` gọi `chuan_hoa` đúng một lần cho mỗi phần tử (output đếm được 5 lần cho 5 phần tử), vừa dùng kết quả để lọc chuỗi rỗng, vừa giữ kết quả đó làm phần tử. Không có walrus, bạn phải gọi hàm hai lần hoặc viết hai comprehension lồng nhau.

**Rò phạm vi.** Phần 4 cho thấy một điều bất ngờ: biến của walrus bên trong comprehension *rò ra* phạm vi bao ngoài, nên `tong` bằng 100.000 sau khi comprehension chạy xong. Biến lặp `x` thì không rò. Đây là quy tắc có chủ đích trong PEP 572 để mẫu "lũy kế" như trên hoạt động, nhưng nó cũng có nghĩa walrus trong comprehension là một *tác dụng phụ*. Hãy dùng ít.

> **Lưu ý:** Walrus không thay được phép gán thường. `x := 5` đứng một mình là `SyntaxError`; quy ước là chỉ dùng `:=` khi nó làm code ngắn hơn *và* rõ hơn. Nếu bạn phải đọc một dòng hai lần mới hiểu, hãy tách nó ra.

### 4. match/case: rẽ nhánh theo hình dạng dữ liệu

Python có `match` từ 3.10 (PEP 634, đặc tả; PEP 635, lý do; PEP 636, hướng dẫn). Nhìn qua nó giống `switch` của C, nhưng bản chất khác hẳn: `match` không so sánh một giá trị với các hằng, nó *khớp mẫu cấu trúc* (*structural pattern matching*), kiểm tra kiểu, độ dài, khóa, thuộc tính, và *bóc* các phần ra thành biến trong cùng một bước.

Công cụ của Lan cần nhận lệnh từ ba nguồn: dòng lệnh (một list token như `["tong", "17"]`), hệ thống của Hoa Mai (dict từ JSON), và các đối tượng `GiaoDich` trong code. Một khối `match` xử lý cả ba:

{{py:chapter-05/dieukhien_match_lenh}}

{{out:chapter-05/dieukhien_match_lenh}}

Đọc từ trên xuống, chúng ta gặp gần như mọi loại mẫu.

**Mẫu dãy (sequence pattern).** `case ["tong"]` khớp một dãy có đúng một phần tử bằng `"tong"`. `case ["tong", cua_hang]` khớp dãy hai phần tử, phần tử đầu là `"tong"`, phần tử thứ hai được *gán* vào tên `cua_hang`. Đây là điểm cần nhớ nhất của `match`: một tên trần trong mẫu là *biến bắt* (*capture*), không phải phép so sánh. `case ["nhap", *cac_tep]` dùng `*` để bắt phần còn lại thành list, giống mở gói tuple.

Mẫu dãy khớp `list`, `tuple` và các kiểu đăng ký là `collections.abc.Sequence`, *trừ* `str`, `bytes`, `bytearray`. Đó là lý do chuỗi `"tong 17"` không khớp mẫu `["tong", ...]` nào và rơi xuống `case str() as chuoi`. Nếu chuỗi được coi là dãy ký tự, `case [a, b]` sẽ khớp mọi chuỗi hai ký tự, và đó là một nguồn lỗi khủng khiếp. Test `test_chuoi_khong_phai_sequence_pattern` khóa lại hành vi này.

**Guard.** `case ["tong", cua_hang] if cua_hang.isdigit()` thêm điều kiện sau mẫu. Nếu mẫu khớp nhưng guard sai, Python *tiếp tục* thử case sau, nên `["tong", "mười bảy"]` đi xuống tận `case _`. Lưu ý: các biến bắt đã được gán ngay cả khi guard sai; đừng dựa vào việc chúng chưa tồn tại.

**Mẫu OR.** `["thoat" | "quit" | "q"]` khớp bất kỳ phương án nào. Mọi phương án phải bắt cùng một tập biến.

**Mẫu mapping.** `{"loai": "hoan_tien", "ma": str(ma), **_khac}` khớp mọi mapping *có* các khóa đó (khóa thừa vẫn khớp; `**_khac` chỉ để gom chúng lại nếu cần). Bên trong, `str(ma)` là *mẫu lớp*: giá trị phải là `str`, và được bắt vào `ma`. Dict `{"loai": "xoa_het"}` không khớp case đầu nhưng khớp `{"loai": loai}`.

**Mẫu lớp.** `GiaoDich(so_tien=tien) if tien < 0` kiểm tra `isinstance(lenh, GiaoDich)` rồi lấy thuộc tính `so_tien`. `GiaoDich(ma=ma, cua_hang=17 | 23 as ch)` kết hợp mẫu OR trên giá trị hằng với `as` để vừa so sánh vừa bắt giá trị đã khớp. Dataclass tự sinh `__match_args__`, nên bạn cũng có thể viết theo vị trí: `GiaoDich(ma, tien, ch)`.

**Mẫu giá trị và cái bẫy lớn nhất.** Vì tên trần là biến bắt, đoạn sau *không* làm điều bạn nghĩ:

```python
TONG = "tong"
match lenh:
    case TONG:          # bắt MỌI giá trị vào tên TONG, không so sánh!
        ...
```

Python thậm chí báo `SyntaxError: name capture 'TONG' makes remaining patterns unreachable` nếu còn case phía sau. Muốn so sánh với một hằng có tên, tên đó phải có dấu chấm: `case Lenh.TONG:` (thành viên enum, chương 9) hoặc `case cau_hinh.TONG:`.

**`case _`** là ký tự đại diện, khớp mọi thứ mà không gán gì. Nếu không có case nào khớp và không có `case _`, `match` đơn giản là không làm gì, không có lỗi. Đây khác với `match` của Rust (bắt buộc phủ hết các trường hợp). Trong code xử lý dữ liệu, hãy luôn có `case _` để không âm thầm bỏ qua đầu vào lạ.

Bộ test đi kèm chạy bằng pytest (chương 13 sẽ giải thích chi tiết):

{{code:chapter-05/test_dieukhien_match_lenh.py}}

Khi nào *không* nên dùng `match`? Khi bạn chỉ so sánh một giá trị với vài hằng số, `if`/`elif` hoặc một dict ánh xạ thường ngắn hơn và nhanh hơn, như Góc chuyên sâu sẽ đo. `match` tỏa sáng khi dữ liệu có *hình dạng*: cây cú pháp, thông điệp JSON nhiều loại, lệnh có số đối số thay đổi.

## Góc chuyên sâu: điều khiển luồng chỉ là lệnh nhảy

Anh Quân mở terminal. "Em tưởng `for`, `if`, `match` là ba thứ khác nhau. Với máy ảo CPython, chúng đều là các lệnh nhảy có điều kiện trên một mảng bytecode. Xem này."

{{py:chapter-05/dieukhien_ben_trong}}

{{out:chapter-05/dieukhien_ben_trong}}

**Vòng for trong bytecode.** Hàm `tim_am` (tìm số âm đầu tiên, có `for ... else`) biên dịch thành một khuôn mẫu mà bạn sẽ gặp trong mọi vòng lặp:

- `GET_ITER` gọi `iter(xs)` một lần, đặt iterator lên stack.
- `FOR_ITER` gọi `next()` trên iterator. Nếu có phần tử, nó đặt phần tử lên stack và đi tiếp vào thân vòng lặp; nếu iterator hết (`StopIteration` ở tầng C, không có ngoại lệ Python nào thực sự được tạo cho list), nó nhảy tới nhãn kết thúc.
- `POP_JUMP_IF_TRUE` là câu `if x < 0`. Nếu đúng, nhảy tới khối `break`; nếu không, `JUMP_BACKWARD` quay về `FOR_ITER`.
- `END_FOR` đánh dấu lối ra bình thường của vòng lặp, và ngay sau đó là `RETURN_VALUE` của khối `else`.

Vậy `else` của vòng lặp không có lệnh bytecode riêng nào. Nó đơn giản là phần code nằm ở lối ra "hết phần tử" của `FOR_ITER`, còn `break` là một cú nhảy vượt qua đoạn đó. Khi hiểu như vậy, cái tên `nobreak` trở nên hiển nhiên.

Bạn có thể tự chạy `python -m dis` trên một tệp, hoặc `dis.dis(ham)` trong REPL, để thấy đầy đủ. Trên 3.15, bạn sẽ thấy các lệnh như `LOAD_FAST_BORROW` (nạp biến cục bộ mà không tăng đếm tham chiếu khi trình biên dịch chứng minh được là an toàn) và `NOT_TAKEN` (một lệnh rỗng đánh dấu nhánh không lấy, phục vụ việc theo dõi nhánh cho công cụ). Tên và số hiệu lệnh bytecode thay đổi qua mỗi phiên bản; đừng viết code phụ thuộc vào chúng. Chương 18 sẽ đi sâu vào trình thông dịch chuyên biệt hóa (*specializing adaptive interpreter*, PEP 659) đã thay `COMPARE_OP` chung bằng phiên bản riêng cho `int` khi chạy nóng.

**`and` không phải một lệnh.** Nếu viết `if x > 0 and x < 10:`, bytecode không có lệnh `AND` nào. Có hai cặp `COMPARE_OP` + `POP_JUMP_IF_...` nối tiếp: so sánh đầu sai thì nhảy luôn, không chạy so sánh thứ hai. Đoản mạch không phải một "tối ưu hóa", nó chính là cách `and` được biên dịch.

**`match` không phải bảng nhảy.** Trong C, một `switch` trên số nguyên dày đặc thường được trình biên dịch biến thành bảng nhảy (*jump table*): tra một mảng địa chỉ, O(1) bất kể bao nhiêu nhánh. Nhiều người kỳ vọng `match` của Python cũng thế. Không phải vậy. Ví dụ sinh ba hàm 40 nhánh bằng `exec`: `theo_if` (chuỗi `if`/`elif`), `theo_match` (40 `case` hằng số) và `theo_dict` (một lần `dict.get`). Đếm lệnh `COMPARE_OP` trong bytecode: cả `if`/`elif` lẫn `match` đều có đúng 40, dict có 0. Ở dòng `match` cuối, bạn thấy lại các lệnh chuyên dụng: `MATCH_SEQUENCE` kiểm tra "có phải dãy không", `GET_LEN` lấy độ dài, `MATCH_MAPPING`, `MATCH_KEYS`, `MATCH_CLASS`; nhưng sau mỗi lệnh đó vẫn là so sánh và nhảy tuần tự từng case.

Đo bằng `timeit` (trên máy tác giả, lấy giá trị nhỏ nhất của 7 lần đo để giảm nhiễu, và chỉ in theo bậc vì số tuyệt đối thay đổi theo máy): khi khóa khớp nhánh đầu, `if`/`elif` và `match` ngang hoặc nhanh hơn dict vì chúng chỉ làm một phép so sánh, trong khi dict phải băm khóa và gọi phương thức. Khi khóa khớp nhánh cuối, cả hai chậm hơn dict từ 3 lần trở lên, vì phải đi qua 40 phép so sánh. Chi phí của `match` với hằng số tăng tuyến tính theo số case, O(n), như `if`/`elif`; dict dispatch là O(1) trung bình.

Ba bài học rút ra:

1. Khi cần ánh xạ *giá trị → hành động* với nhiều nhánh, dict (`{"tong": xu_ly_tong, "nhap": xu_ly_nhap}`) vừa nhanh vừa mở rộng được lúc chạy.
2. Khi dùng `if`/`elif` hoặc `match` với nhiều nhánh, đặt nhánh thường gặp nhất lên đầu. Đó là tối ưu rẻ nhất có thể.
3. Đừng chọn `match` vì tốc độ. Chọn nó vì khả năng bóc tách cấu trúc mà `if` phải viết bằng mười dòng `isinstance` và `len`.

Ngoài lề cho người đến từ Java/C#: `match` của Python không kiểm tra tính đầy đủ (*exhaustiveness*) lúc biên dịch. Các công cụ kiểm tra kiểu như mypy và pyright có thể làm việc đó khi bạn match trên một enum hoặc union kết hợp `typing.assert_never` trong `case _`; chương 14 sẽ dùng mẹo này.

## Lỗi thường gặp

**Dùng `=` thay `==` trong điều kiện.** `if so_tien = 0:` là `SyntaxError` trong Python, tốt hơn C nơi nó là một phép gán hợp lệ. Nhưng `if (x := 0):` thì hợp lệ và luôn sai. Đừng dùng walrus khi ý bạn là so sánh.

**So sánh với `True`/`False`/`None` bằng `==`.** `if co == True:` thừa và có thể sai với các lớp định nghĩa `__eq__` lạ; viết `if co:`. Với `None`, luôn dùng `is None`.

**Truthiness của chuỗi số.** Ô CSV `"0"` là truthy. Ô `"0.0"` cũng vậy. Chuyển kiểu trước, kiểm tra sau.

**Sửa list trong khi đang lặp trên nó.** `for x in ds: if x < 0: ds.remove(x)` sẽ bỏ sót phần tử, vì list co lại dưới chân iterator. Hãy tạo list mới: `ds = [x for x in ds if x >= 0]`, hoặc lặp trên bản sao `for x in ds[:]`. Với dict, thêm/xóa khóa trong lúc lặp ném `RuntimeError: dictionary changed size during iteration`.

**`zip` cắt cụt âm thầm.** Dùng `strict=True` khi các dãy phải cùng độ dài.

**Hiểu `for ... else` là "nếu không lặp lần nào".** `else` chạy khi không có `break`, kể cả khi vòng lặp đã chạy đủ mọi bước.

**Tên trần trong `case` là biến bắt.** `case LENH_TONG:` bắt mọi thứ. Dùng tên có dấu chấm, chuỗi hoặc số hằng.

**Thiếu `case _`.** `match` không báo gì khi không case nào khớp; dữ liệu lạ bị bỏ qua trong im lặng.

**Biến lặp sống sót sau vòng lặp.** Sau `for x in ds:`, tên `x` vẫn tồn tại và giữ phần tử cuối (Python không có phạm vi khối như Java). Nếu `ds` rỗng, `x` không được gán, và dùng nó sẽ gây `NameError`. Hàm `tim_am` trong Góc chuyên sâu cố ý dùng `x` sau vòng lặp, nhưng chỉ ở nhánh có `break`, nơi chắc chắn `x` đã được gán.

## Bài tập

1. **Phân loại có chiết khấu.** Viết lại `phan_loai` để trả về cả nhãn và tỉ lệ chiết khấu (`"đơn lớn"` được 5%, `"đơn vừa"` 2%, còn lại 0%). Thử viết bằng `if`/`elif`, rồi bằng `bisect` trên danh sách ngưỡng (chương 6 sẽ giới thiệu `bisect`). Phiên bản nào dễ thêm bậc mới hơn?
2. **Tìm giao dịch đầu tiên của cửa hàng 17.** Cho list các tuple `(ma, cua_hang, tien)`, dùng `for ... else` in ra giao dịch đầu tiên của cửa hàng 17 hoặc "không có". Viết lại không dùng `else` bằng `next(..., None)` trên một generator expression. So sánh độ dễ đọc.
3. **Đọc tệp theo dòng với walrus.** Dùng `io.StringIO` chứa vài dòng CSV, viết vòng `while (dong := f.readline()):` cộng cột tiền. Vì sao vòng lặp không dừng ở dòng trống giữa tệp mà chỉ dừng ở cuối tệp? (Gợi ý: dòng trống là `"\n"`.)
4. **Mở rộng bộ xử lý lệnh.** Thêm vào `xu_ly` lệnh `["xuat", dinh_dang]` trong đó `dinh_dang` chỉ nhận `"csv"` hoặc `"json"`, và mẫu mapping `{"loai": "chuyen_kho", "tu": int(tu), "den": int(den)}`. Viết thêm test parametrize cho cả trường hợp khớp và không khớp.
5. **Thử thách: dispatch table.** Viết lại `xu_ly` cho các lệnh dạng list bằng một dict ánh xạ từ khóa lệnh (`"tong"`, `"nhap"`, `"q"`...) sang hàm, giữ nguyên toàn bộ test. Đo bằng `timeit` với 40 lệnh khác nhau và giải thích kết quả bằng những gì bạn thấy trong `dis`. Khi nào phiên bản dict *không* thay được `match`?

Gợi ý: bài 2, `next((g for g in ds if g[1] == 17), None)`. Bài 3, `readline()` trả về `"\n"` cho dòng trống (truthy) và `""` chỉ khi hết tệp. Bài 5, dict không thay được các mẫu dựa trên cấu trúc (mapping, lớp, guard); kết hợp cả hai là thực tế nhất.

## Tóm tắt

- `if`/`elif`/`else` thử nhánh từ trên xuống; so sánh nối chuỗi `a < x < b` đọc như toán học. Điều kiện có thể là đối tượng bất kỳ: số 0, container rỗng, `""` và `None` là falsy.
- `and`/`or` đoản mạch và trả về một trong hai toán hạng; cẩn thận với thành ngữ `x or mac_dinh` khi `0` là giá trị hợp lệ.
- `for` lặp trên iterable; dùng `enumerate` cho chỉ số, `zip(strict=True)` cho các dãy song song (từ Python 3.10, PEP 618). `else` của vòng lặp chạy khi không có `break`.
- Walrus `:=` (từ Python 3.8, PEP 572) gán trong biểu thức; hợp với đọc theo khối, regex, comprehension lọc-rồi-giữ; dùng tiết chế.
- `match`/`case` (từ Python 3.10, PEP 634) khớp hình dạng dữ liệu: mẫu dãy, mapping, lớp, OR, guard, `as`. Tên trần là biến bắt; luôn có `case _`.
- Bên dưới, mọi thứ là lệnh nhảy trong bytecode: `FOR_ITER`, `POP_JUMP_IF_*`, `MATCH_*`. `match` với hằng là O(n) như `if`/`elif`; cần O(1) thì dùng dict.

Chương 6 sẽ giải quyết lỗi "nhập trùng" mà Lan gặp từ chương 1, bằng các cấu trúc dữ liệu cốt lõi: list, tuple, dict, set, và `frozendict` mới trong Python 3.15.
