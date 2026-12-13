---
chapter: 10
title: "Ngoại lệ và logging"
part: 2
code: code/chapter-10
---

# Chương 10. Ngoại lệ và logging

## Mục tiêu

Chương trình nào chạm vào dữ liệu thật cũng sẽ gặp dữ liệu sai. Câu hỏi không phải "có lỗi hay không" mà là "khi lỗi xảy ra, chúng ta biết được bao nhiêu, và mất bao lâu để sửa". Chương này dạy cách để lỗi *nói đủ*. Đọc xong chương, bạn sẽ:

- đọc traceback từ dưới lên và tìm đúng khung thuộc code của mình;
- viết `try`/`except`/`else`/`finally` bọc đúng thao tác có thể sai, không hơn;
- thiết kế cây ngoại lệ riêng cho ứng dụng, dùng `raise ... from` để giữ nguyên nhân gốc và `add_note` để thêm ngữ cảnh;
- gom nhiều lỗi một lúc bằng `ExceptionGroup` và `except*`;
- cấu hình `logging` đúng cách: logger theo module, mức độ, handler, formatter, `logger.exception`;
- hiểu vì sao trong CPython hiện đại `try` gần như miễn phí còn `raise` thì không, và vì sao giữ một ngoại lệ có thể giữ cả đống dữ liệu trong bộ nhớ.

## Câu chuyện: ngày 31 tháng 2 ở dòng 4.812

Đầu tháng 6/2026, Hoa Mai gửi lại toàn bộ dữ liệu quý 1 của 38 cửa hàng để đối soát với kế toán. Lan chạy công cụ nhập lúc 9 giờ sáng thứ Tư, đi pha cà phê, quay lại thì màn hình chỉ có thế này:

```text
Traceback (most recent call last):
  ...
ValueError: day 31 must be in range 1..28 for month 2 in year 2026
```

Không có tên file. Không có số dòng. Cửa hàng 1 tới 16 đã nhập xong, cửa hàng 17 làm chương trình chết, và 21 cửa hàng còn lại chưa được đụng tới.

Lan mất gần một tiếng để tìm ra thủ phạm: dòng 4.812 trong file của cửa hàng số 17 có ngày `2026-02-31`. Nhân viên cửa hàng gõ tay một hóa đơn bị nhập sót, nhầm tháng 3 thành tháng 2.

Chị Hà ghé qua bàn:

— Một dòng sai mà cả 38 cửa hàng phải chờ à em?

— Vâng... em sửa tay dòng đó rồi chạy lại.

— Lần sau có dòng sai thì sao? Chị cần biết ngay *cửa hàng nào, dòng nào, sai gì*, để chị gọi cho họ. Và chị không muốn một dòng sai chặn cả lô.

Chiều hôm đó anh Quân kéo ghế ngồi cạnh Lan.

— Có hai việc khác nhau mà người mới hay gộp làm một, — anh nói. — Việc thứ nhất: khi có lỗi, *nói gì*. Đó là ngoại lệ. Việc thứ hai: *ghi lại cho ai đọc, lúc nào*. Đó là logging. Em làm tốt việc thứ nhất trước. Và tuyệt đối đừng sửa bằng `except: pass`. Chỗ nào có `except: pass` là chỗ đó sẽ có tiền biến mất.

## Kiến thức

### 1. Đọc traceback từ dưới lên

Trước khi xử lý lỗi, chúng ta phải đọc được lỗi. Ví dụ dưới đây tái hiện phiên bản ngây thơ của công cụ nhập: không xử lý gì cả. Dữ liệu của cửa hàng 17 được sinh trong bộ nhớ bởi module phụ `_du_lieu_cua_hang_17.py` (4.812 dòng kể cả dòng tiêu đề, dòng cuối có ngày 31/02).

{{py:chapter-10/ngoai_le_ngay_31_02}}

{{out:chapter-10/ngoai_le_ngay_31_02}}

![Đọc một lỗi từ dưới lên: loại lỗi, vị trí, cách xử lý](assets/images/errors.svg)

Traceback được in theo thứ tự lời gọi: khung ngoài cùng ở trên, khung gây lỗi ở dưới. Vì vậy hãy đọc **từ dưới lên**, như hình minh họa:

1. **Dòng cuối là triệu chứng**: loại ngoại lệ (`ValueError`) và thông điệp. Python 3.15 viết thông điệp khá rõ: ngày 31 phải nằm trong khoảng 1..28 cho tháng 2 năm 2026.
2. **Khung ngay trên là vị trí**: file, số dòng, tên hàm, và chính dòng code. Các dấu `~~~^^^` (từ Python 3.11, PEP 657) chỉ chính xác biểu thức con nào ném lỗi: `date.fromisoformat(...)`, không phải `int(...)` nằm cùng dòng.
3. **Các khung phía trên là đường đi**: ai gọi ai để tới đó. Khi lỗi nằm sâu trong thư viện, hãy lần lên tới khung *đầu tiên thuộc code của mình*. Đó thường là chỗ cần sửa.

Traceback này đủ cho lập trình viên biết *dòng code nào* lỗi, nhưng không cho chị Hà biết *dòng dữ liệu nào* sai. Thông tin đó tồn tại lúc lỗi xảy ra (biến `row` vẫn còn trong khung `doc_giao_dich`) nhưng không ai đưa nó vào ngoại lệ. Nhiệm vụ của mục sau là đưa nó vào.

Để ý thêm một điều: dòng "Dòng này không bao giờ được in" đúng là không được in. Ngoại lệ không được bắt sẽ đi ngược lên qua mọi khung, tới tầng ngoài cùng thì interpreter in traceback ra stderr và thoát với mã 1. Không có gì "chạy tiếp".

### 2. Ném đúng lỗi, với đủ ngữ cảnh

Đây là phiên bản Lan viết lại sau buổi chiều với anh Quân.

{{py:chapter-10/ngoai_le_bao_loi_co_ngu_canh}}

{{out:chapter-10/ngoai_le_bao_loi_co_ngu_canh}}

Có năm ý tưởng trong ví dụ này.

**Cây ngoại lệ riêng.** `SoNhoError` là gốc của mọi lỗi nghiệp vụ, `DongKhongHopLe` là một nhánh, mang theo các trường có cấu trúc: `tep`, `dong`, `ly_do`. Lợi ích kép: người gọi có thể bắt `SoNhoError` để xử lý mọi lỗi nghiệp vụ mà không vô tình nuốt `KeyError` do bug lập trình; và code xử lý đọc được `exc.dong` thay vì phải phân tích chuỗi thông điệp. Kế thừa từ `Exception`, không bao giờ từ `BaseException`: nhánh `BaseException` dành cho `KeyboardInterrupt`, `SystemExit`, những thứ không nên bị bắt nhầm.

**Bọc hẹp.** Trong `doc_giao_dich`, khối `try` chỉ bọc *đúng một* lời gọi `date.fromisoformat`. Nếu bọc cả vòng lặp, một `KeyError` do gõ sai tên cột cũng sẽ bị báo thành "ngày không tồn tại", và chúng ta sẽ đi gọi điện cho cửa hàng vì lỗi của chính mình. Quy tắc: chỉ bắt lỗi bạn biết cách xử lý, ở chỗ bạn có đủ ngữ cảnh để xử lý.

**`raise ... from exc`.** Câu lệnh này gắn ngoại lệ gốc vào `__cause__` của ngoại lệ mới. Output in "nguyên nhân gốc: ValueError(...)". Khi traceback được in đầy đủ (phần cuối output), Python in cả hai tầng, nối bằng câu "The above exception was the direct cause of the following exception". Không có `from`, Python vẫn giữ ngoại lệ cũ trong `__context__` nhưng in câu "During handling of the above exception, another exception occurred", một câu làm người đọc tưởng code xử lý lỗi bị lỗi. Nếu bạn thật sự muốn giấu nguyên nhân (ví dụ nó chứa dữ liệu nhạy cảm), dùng `raise ... from None`.

**`add_note`** (từ Python 3.11, PEP 678) thêm một dòng ghi chú vào ngoại lệ đã có, mà không phải tạo ngoại lệ mới. Nó rất hợp cho các tầng trung gian: tầng đọc file biết dòng nào, tầng điều phối biết lượt nhập nào và ai chạy. Ghi chú nằm trong `exc.__notes__` và được in ở cuối traceback, như dòng "Lượt nhập: 2026-06-03, người chạy: Lan". Lệnh `raise` trần (không đối số) trong `except` ném lại *chính* ngoại lệ đang xử lý, giữ nguyên traceback.

**`else` và `finally`.** Khối `else` chỉ chạy khi `try` không ném gì. Đặt code "khi thành công" vào `else` thay vì cuối khối `try` giúp `try` hẹp hơn: lỗi trong code thành công không bị `except` bên trên bắt nhầm. Khối `finally` luôn chạy: dù thành công, dù lỗi, dù đã `return`. Output in "-- xong ..." ở cả hai trường hợp. `finally` là nơi trả tài nguyên (đóng file, nhả khóa), dù trong thực tế chúng ta thường dùng `with` thay cho nó (Chương 12 và 16).

Với 4.811 dòng hợp lệ, tổng là 491.276.000 đồng (dữ liệu hư cấu sinh bằng seed cố định). Với file lỗi, hàm `nhap` trả `None` và chương trình đi tiếp. Thông điệp lỗi giờ có đúng thứ chị Hà cần: "cua_hang_17.csv, dòng 4.812: ngày '2026-02-31' không tồn tại". Số dòng lấy từ `reader.line_num` của `csv`, đếm cả dòng tiêu đề, khớp với số dòng nhân viên cửa hàng thấy khi mở file trong Excel.

> **Lưu ý:** EAFP (*easier to ask forgiveness than permission*: cứ làm, lỗi thì bắt) là phong cách Python ưa chuộng hơn LBYL (*look before you leap*: kiểm tra trước). `date.fromisoformat` tự kiểm tra lịch tốt hơn mọi hàm kiểm tra ta tự viết. Nhưng Góc chuyên sâu sẽ cho thấy EAFP có giá khi lỗi xảy ra *thường xuyên*.

### 3. Nhiều lỗi một lúc: ExceptionGroup và `except*`

Mong muốn thứ hai của chị Hà: một dòng sai không được chặn cả lô. Và hơn thế, chị muốn danh sách *mọi* lỗi trong một lần chạy, để gọi cho mỗi cửa hàng một cuộc, không phải sửa một lỗi, chạy lại, gặp lỗi tiếp theo, chạy lại...

Python 3.11 thêm đúng công cụ cho việc này: `ExceptionGroup` gói nhiều ngoại lệ thành một, và cú pháp `except*` để xử lý từng loại trong nhóm (PEP 654). Nó được thiết kế cho đồng thời (một `TaskGroup` ở Chương 20 có thể có nhiều task cùng lỗi), nhưng kiểm tra dữ liệu là chỗ dùng tự nhiên không kém.

{{py:chapter-10/ngoai_le_exception_group}}

{{out:chapter-10/ngoai_le_exception_group}}

`kiem_tra` duyệt mọi dòng của một cửa hàng và thu lỗi vào list; hết vòng mới ném một `ExceptionGroup` chứa tất cả. `kiem_tra_tat_ca` lại gom các nhóm của từng cửa hàng thành một nhóm lớn. Kết quả là một cây: gốc là "lượt nhập tháng 2", các nhánh là cửa hàng, lá là từng lỗi cụ thể.

`except* LoiNgay` khác `except` thường ở chỗ: nó không bắt cả nhóm, mà *tách* ra phần của nhóm khớp kiểu `LoiNgay`, giữ nguyên cấu trúc lồng. Phần còn lại tiếp tục đi xuống `except* LoiSoTien`. Cả hai khối đều chạy, điều không bao giờ xảy ra với `except` thường. Nếu sau tất cả các khối `except*` vẫn còn ngoại lệ chưa được xử lý, phần đó được ném tiếp ra ngoài.

Một chi tiết trong output đáng để ý: nhánh "cửa hàng 17: 2 lỗi" chỉ còn *một* lá `LoiNgay`. Khi tách, Python tạo nhóm con mới bằng `derive()` nhưng giữ thông điệp gốc, nên con số "2 lỗi" trong thông điệp không còn đúng với nội dung nhóm con. Đừng nhét số đếm vào thông điệp nhóm nếu bạn định tách nó; hãy đếm từ `exceptions`.

`eg.split(LoiNgay)` làm cùng việc tách nhưng thủ công, trả về cặp (khớp, không khớp). Hàm `dem_la` đi đệ quy để đếm 4 lỗi lá. Trong thực tế bạn sẽ viết một hàm tương tự để in báo cáo lỗi phẳng cho người vận hành.

Dòng cuối dùng cú pháp mới: `except ValueError, TypeError:` không cần ngoặc (từ Python 3.14, PEP 758). Trước 3.14, dòng này là lỗi cú pháp và phải viết `except (ValueError, TypeError):`. Lưu ý PEP 758 chỉ bỏ ngoặc khi *không* có `as`; viết `except ValueError, TypeError as e:` vẫn là lỗi cú pháp, để tránh nhầm với cú pháp Python 2. Nếu code của bạn cần chạy trên Python cũ hơn 3.14, cứ giữ ngoặc.

**Khi nào không nên dùng ExceptionGroup.** Khi chỉ có một lỗi có thể xảy ra, hoặc khi lỗi đầu tiên làm các bước sau vô nghĩa (file không mở được thì không có dòng nào để kiểm tra), cứ ném ngoại lệ đơn. Gom lỗi chỉ có ý nghĩa khi các kiểm tra độc lập với nhau.

### 4. logging: ghi cho ai đọc, lúc nào

Ngoại lệ nói cho *code gọi* biết chuyện gì xảy ra. Logging nói cho *con người* (người vận hành, anh Bảo lúc ba giờ sáng, chính bạn tuần sau) biết chương trình đã làm gì. `print` không làm được việc đó: không có mức độ, không tắt bật được theo module, không gửi được tới file hay hệ thống tập trung, và lẫn với output thật của chương trình.

{{py:chapter-10/logging_nhap_cua_hang}}

{{out:chapter-10/logging_nhap_cua_hang}}

Hệ thống `logging` có bốn khái niệm:

- **Logger**: thứ code gọi tới. Logger có tên phân cấp theo dấu chấm (`sonho.nhap` là con của `sonho`), và quy ước là mỗi module dùng `logging.getLogger(__name__)`, nên cây logger trùng với cây package. Output dòng cuối xác nhận cha của `sonho.nhap` là `sonho`.
- **Level** (mức độ): `DEBUG` < `INFO` < `WARNING` < `ERROR` < `CRITICAL`. Mỗi logger và mỗi handler có ngưỡng riêng. Logger `sonho` đặt `DEBUG`, nhưng handler màn hình đặt `INFO`, nên dòng `log.debug("bắt đầu...")` không xuất hiện.
- **Handler**: gửi bản ghi đi đâu (màn hình, file, syslog, HTTP). Bản ghi từ logger con được "truyền ngược" (*propagate*) lên logger cha và dùng handler của cha. Vì thế chỉ cần gắn handler ở gốc `sonho`.
- **Formatter**: bản ghi trông thế nào. Format ở đây dùng trường tùy biến `%(cua_hang)s`, được truyền qua `extra={"cua_hang": ma}`; tham số `defaults` của formatter (từ Python 3.10) cho giá trị `--` khi không có `extra`.

`log.exception(...)` ghi ở mức `ERROR` *kèm traceback đầy đủ*, chỉ nên gọi bên trong `except`. Đây là thứ thay cho `traceback.print_exc()`. Để ý trong `nhap_cua_hang`, sau khi ghi log, chúng ta vẫn `raise` lại: tầng này chỉ *ghi nhận*, việc *quyết định* (bỏ qua cửa hàng 17, tiếp tục các cửa hàng khác) thuộc về tầng điều phối bên ngoài. Kết quả: 2/3 cửa hàng nhập thành công, cửa hàng 17 vào danh sách lỗi, cửa hàng 21 có cảnh báo file rỗng.

Có một nguyên tắc dễ vi phạm: **log hoặc ném, đừng làm cả hai ở mọi tầng.** Nếu mỗi tầng đều `log.exception` rồi `raise`, một lỗi sẽ xuất hiện năm lần trong log với năm traceback lồng nhau. Hãy log ở *một* nơi: nơi lỗi được xử lý dứt điểm. Ví dụ trên log ở tầng thấp vì cần số dòng; trong ứng dụng thật, phương án gọn hơn là gói số dòng vào ngoại lệ (như mục 2) và log một lần ở tầng điều phối.

Ba dòng cuối minh họa vì sao luôn viết `log.info("... %s", x)` chứ không phải `log.info(f"... {x}")`. Với kiểu `%`, logging chỉ định dạng chuỗi khi bản ghi *thật sự* được xuất. `log.debug` bị lọc nên `Dat.__str__` không bao giờ được gọi; `log.info` thì có. Với f-string, chuỗi được dựng trước khi gọi hàm, tốn CPU kể cả khi bản ghi bị bỏ. Trong vòng lặp hai triệu dòng ở Phần 3, khác biệt này đo được.

> **Lưu ý:** cấu hình logging (gọi `dictConfig` hoặc `basicConfig`) là việc của *ứng dụng*, đặt ở điểm vào chương trình. Thư viện chỉ được `getLogger(__name__)` và ghi, không bao giờ tự cấu hình handler. Formatter trong ví dụ bỏ thời gian để output tất định; trong production hãy thêm `%(asctime)s`, và cân nhắc ghi JSON một dòng mỗi bản ghi để hệ thống log tập trung đọc được.

> **Góc bảo mật (anh Bảo):** đừng bao giờ log cả dòng CSV, mật khẩu, token, hay số điện thoại khách hàng. Log thường được giữ lâu hơn dữ liệu, và được nhiều người đọc hơn.

## Góc chuyên sâu: try miễn phí, raise không miễn phí, và traceback giữ gì

Sau khi viết xong bản nhập mới, Lan hỏi: "Em bọc `try` quanh mỗi dòng trong vòng lặp 2 triệu lần. Có chậm không anh?"

Anh Quân cười: "Mười năm trước anh sẽ trả lời khác. Giờ thì xem đây."

{{py:chapter-10/ngoai_le_chi_phi}}

{{out:chapter-10/ngoai_le_chi_phi}}

**Zero-cost exception.** Tới Python 3.10, mỗi lần vào khối `try`, interpreter thực thi lệnh `SETUP_FINALLY` để đẩy một "khối xử lý" lên một ngăn xếp riêng của frame, và lệnh `POP_BLOCK` khi ra. Chi phí nhỏ, nhưng trả ở mọi lần đi qua, kể cả khi không có lỗi. Từ Python 3.11, CPython chuyển sang mô hình **zero-cost exception** (theo issue bpo-40222, xem "What's New In Python 3.11" tại https://docs.python.org/3/whatsnew/3.11.html): không còn lệnh nào khi vào hay ra `try`. Thay vào đó, trình biên dịch sinh một **bảng ngoại lệ** (`co_exceptiontable`, 12 byte cho hàm nhỏ này) nằm cạnh bytecode, ghi "nếu lỗi xảy ra trong khoảng lệnh L1 tới L2, nhảy tới L3". Bảng chỉ được tra *khi có lỗi*.

Output xác nhận: không có `SETUP_FINALLY`. Đường "không lỗi" của `co_try` giống hệt bytecode của hàm không có `try`, chỉ thêm một `NOP` (giữ chỗ cho số dòng của câu lệnh `try`, để traceback và debugger báo đúng dòng). Phép đo trên máy tác giả xác nhận chênh lệch nằm trong mức nhiễu (dưới 30%; thực tế thường vài phần trăm qua lại).

**Nhưng raise thì đắt.** Khi lỗi thật sự xảy ra, CPython phải: tạo đối tượng ngoại lệ (gọi `__init__`, định dạng thông điệp), tạo đối tượng traceback cho từng khung đi qua, tra bảng ngoại lệ, đẩy thông tin ngoại lệ lên (`PUSH_EXC_INFO`), so khớp kiểu (`CHECK_EXC_MATCH`), rồi dọn dẹp. Phép đo cho thấy `co_try("31/02")` (ném và bắt `ValueError`) chậm hơn bản LBYL kiểm tra `isdigit()` trước ít nhất 3 lần; trên máy tác giả, khoảng hơn chục lần. Hệ quả thực tế:

- Lỗi **hiếm** (một dòng sai trong 4.812 dòng): dùng EAFP thoải mái, gần như không tốn gì.
- Lỗi **thường xuyên** (một nửa số dòng thiếu một cột tùy chọn): kiểm tra trước bằng `if`, hoặc dùng API không ném lỗi như `dict.get`.

**`except ... as exc` tự xóa `exc`.** Output in `exc còn tồn tại sau except? False`. Python biên dịch `except E as exc: ...` thành `try: ... finally: del exc`. Lý do: ngoại lệ giữ traceback, traceback giữ frame, frame giữ biến cục bộ, trong đó có... chính `exc`. Nếu không xóa, ta có một vòng tham chiếu chỉ bộ thu gom vòng (Chương 18) mới dọn được, và mọi thứ trong frame sống lâu hơn cần thiết. Muốn dùng ngoại lệ sau khối `except`, phải gán nó cho một tên khác, như `luu = e`.

**Traceback giữ frame, frame giữ dữ liệu.** Phần cuối ví dụ cho thấy cái giá của việc "cất ngoại lệ lại để báo sau". `luu.__traceback__` là một chuỗi đối tượng traceback; mỗi cái trỏ tới một frame (`tb_frame`), và frame giữ mọi biến cục bộ của hàm, kể cả `du_lieu`. Chúng ta theo dõi `du_lieu` bằng `weakref` (tham chiếu yếu, không giữ đối tượng sống): khi còn giữ `luu`, `du_lieu` còn sống. Chỉ khi đặt `luu.__traceback__ = None`, frame được giải phóng và `du_lieu` biến mất. Trong công cụ nhập thật, `du_lieu` có thể là 4.812 dòng đã đọc; nếu bạn gom 38 ngoại lệ vào một list để báo cáo cuối lượt, bạn có thể đang giữ cả 38 file trong RAM. Khi chỉ cần thông điệp và số dòng, hãy lưu chúng (`str(e)`, `e.dong`) thay vì lưu ngoại lệ; hoặc dùng `traceback.TracebackException.from_exception(e)`, một bản chụp đã "tách" khỏi frame.

**`sys.exception()`** (từ Python 3.11) trả về ngoại lệ đang được xử lý, thay cho `sys.exc_info()[1]`. Ngoài khối `except`, nó là `None`: mỗi khung chỉ "nhìn thấy" ngoại lệ trong thời gian xử lý.

Tham khảo mã nguồn: phần xử lý bảng ngoại lệ nằm ở `Python/ceval.c` (nhãn `exception_unwind`) và định dạng bảng được mô tả trong `InternalDocs/exception_handling.md` của kho https://github.com/python/cpython.

## Lỗi thường gặp

**`except:` trần hoặc `except Exception: pass`.** Bắt mọi thứ rồi im lặng là cách chắc chắn nhất để làm mất dữ liệu. `except:` trần còn bắt cả `KeyboardInterrupt` và `SystemExit`, khiến Ctrl+C không dừng được chương trình. Nếu thật sự cần bắt rộng ở tầng ngoài cùng, hãy `log.exception(...)` rồi thoát với mã khác 0.

**`try` quá rộng.** Bọc 50 dòng trong một `try ... except ValueError` thì bất kỳ `ValueError` nào trong 50 dòng đó cũng bị coi là "dữ liệu sai". Bọc đúng biểu thức có thể sai, đưa phần còn lại vào `else`.

**Mất nguyên nhân gốc.** `except ValueError: raise DongKhongHopLe(...)` không có `from` vẫn giữ `__context__`, nhưng thông điệp traceback gây hiểu nhầm. `except ValueError as e: raise DongKhongHopLe(str(e))` còn tệ hơn nếu sau đó ai đó dùng `from None`: mất hết traceback gốc. Dùng `raise ... from exc`.

**Dùng ngoại lệ cho luồng điều khiển thường xuyên.** Như Góc chuyên sâu đã đo, raise tốn kém. Nếu "lỗi" xảy ra ở phần lớn số lần gọi, nó không phải lỗi mà là một nhánh logic; viết nó bằng `if`.

**f-string trong lời gọi log.** `log.debug(f"dòng {row}")` dựng chuỗi kể cả khi DEBUG tắt. Dùng `log.debug("dòng %s", row)`.

**Gọi `logging.basicConfig()` trong thư viện, hoặc gọi nhiều lần.** `basicConfig` chỉ có tác dụng lần đầu (trừ khi `force=True`), và thư viện cấu hình logging sẽ giành quyền của ứng dụng. Cấu hình một lần, ở điểm vào.

**Thông điệp lỗi không hành động được.** "Dữ liệu không hợp lệ" không giúp ai. "cua_hang_17.csv, dòng 4.812: ngày '2026-02-31' không tồn tại" giúp chị Hà gọi đúng người, hỏi đúng câu.

## Bài tập

1. Chạy `ngoai_le_ngay_31_02.py`, đọc traceback từ dưới lên và chỉ ra khung đầu tiên thuộc code của bạn. Sửa `doc_giao_dich` để `except` bọc cả `int(row["amount_vnd"])`, rồi cho một dòng có số tiền "45.000đ". Thông điệp có còn đúng không? Tách thành hai `try` riêng.
2. Thêm lớp `ThieuCot(SoNhoError)` ném khi file CSV thiếu cột `sold_on`. Phải kiểm tra ở đâu để lỗi được báo *một lần* cho cả file, không phải 4.812 lần?
3. Viết lại `ngoai_le_exception_group.py` sao cho thông điệp mỗi nhóm cửa hàng không chứa số đếm, và in một bảng phẳng "cửa hàng | dòng | loại lỗi | chi tiết" từ cây lỗi.
4. Thêm một `logging.FileHandler` ghi mức `DEBUG` vào file `nhap.log` (trong thư mục tạm), trong khi màn hình vẫn chỉ hiện `INFO`. Kiểm tra rằng file có dòng "bắt đầu, ... dòng".
5. Viết một hàm `nhap_38_cua_hang()` không bao giờ dừng vì lỗi của một cửa hàng, nhưng cuối lượt ném một `ExceptionGroup` chứa mọi lỗi nếu có. Đảm bảo nó không giữ dữ liệu của các cửa hàng lỗi trong bộ nhớ (gợi ý: `TracebackException` hoặc chỉ giữ thông tin cần thiết).
6. **Thử thách.** Đo chi phí `raise` theo độ sâu: viết hàm đệ quy sâu 1, 10, 100 khung rồi ném lỗi ở đáy và bắt ở đỉnh. Chi phí tăng tuyến tính theo độ sâu không? Đọc `dis` để giải thích khung nào phải tạo đối tượng traceback.

Gợi ý: (2) kiểm tra `reader.fieldnames` trước vòng lặp. (5) lưu `TracebackException.from_exception(e)` thay vì `e`. (6) mỗi khung mà ngoại lệ đi qua thêm một đối tượng traceback vào chuỗi; đo bằng `timeit` và in tỉ lệ.

## Tóm tắt

- Đọc traceback từ dưới lên: loại lỗi → vị trí (dấu `^^^` chỉ đúng biểu thức) → đường đi; tìm khung đầu tiên thuộc code của mình.
- Bọc `try` hẹp; phần thành công vào `else`; dọn dẹp vào `finally` (hoặc `with`).
- Cây ngoại lệ riêng kế thừa `Exception`, mang trường có cấu trúc. `raise ... from exc` giữ nguyên nhân; `add_note` (3.11) thêm ngữ cảnh ở tầng trung gian.
- `ExceptionGroup` + `except*` (3.11) gom và xử lý nhiều lỗi độc lập; `except A, B:` không ngoặc từ 3.14 (PEP 758).
- logging: `getLogger(__name__)`, cấu hình một lần ở điểm vào, `%`-style lười, `log.exception` trong `except`, log ở một nơi.
- Từ 3.11, `try` gần như miễn phí nhờ bảng ngoại lệ; `raise` thì đắt (trên máy tác giả hơn chục lần so với kiểm tra trước). Traceback giữ frame và mọi biến cục bộ: đừng cất ngoại lệ lâu.

Với công cụ nhập mới, Lan chạy lại quý 1: 37 cửa hàng nhập xong trong một lượt, cửa hàng 17 có một dòng lỗi được báo rõ ràng, chị Hà gọi một cuộc điện thoại là xong. Nhưng cô để ý chương trình giờ đọc cả file vào list trước khi xử lý, và file cả năm của Hoa Mai sẽ lớn gấp nhiều lần. Chương 11 dạy cách xử lý dữ liệu *theo luồng*, từng dòng một.
