---
chapter: 25
title: "Phân tích dữ liệu"
part: 4
code: code/chapter-25
---

# Chương 25. Phân tích dữ liệu

## Mục tiêu

Tới giờ Sổ nhỏ trả lời được câu "bán được bao nhiêu". Chương này dạy nó, và dạy ta, trả lời câu khó hơn: "con số này có bình thường không?". Công cụ không nhiều: module `statistics`, vài cấu trúc trong `collections`, và numpy. Phần khó nằm ở chỗ khác: chọn đúng phép so sánh, và không tin một con số chỉ vì máy tính in ra nó.

Đọc xong chương này, bạn sẽ:

- tóm tắt một dãy số bằng trung bình, trung vị, độ lệch chuẩn và tứ phân vị, và biết khi nào trung bình nói dối;
- nhóm dữ liệu theo nhiều khóa bằng `defaultdict`, `Counter`, và tránh được bẫy của `itertools.groupby`;
- chuyển cùng bài toán sang ma trận numpy: mặt nạ boolean, `axis`, broadcasting;
- phát hiện ngày bất thường bằng thống kê **bền vững** (median và MAD), và giảm báo động giả bằng cách chọn đúng nhóm để so;
- biết pandas và polars giải quyết phần nào, và khi nào nên dùng chúng;
- và trong Góc chuyên sâu, nhìn vào bố cục bộ nhớ của numpy để hiểu vì sao nó nhanh, và ba cách nó có thể cho kết quả sai mà không báo lỗi.

## Câu chuyện: cửa hàng tệ nhất chuỗi

Đầu tháng 3/2027, chị Hà mở họp bằng một bảng xếp hạng cô vừa nhờ Minh làm: tăng trưởng doanh thu tháng 12 so với tháng 11 của 38 cửa hàng. Đứng đầu là HM23, tăng 25,3%. Đứng cuối là HM17, Hoa Mai Hà Đông, giảm 10%.

— Ban giám đốc họ muốn cử người xuống Hà Đông, — chị nói. — Cả chuỗi tăng mà có một chỗ giảm. Họ đang bàn chuyện thay cửa hàng trưởng.

Tú, kỹ sư dữ liệu của nhóm, nhíu mày nhìn bảng:

— Các cửa hàng khác chênh nhau nhiều không anh Minh?

— Hai mươi chín cửa hàng tăng trên 15%, — Minh đọc. — Không có cửa hàng nào khác giảm cả.

— Thế thì lạ quá. Lạ kiểu này thì em nghi số trước khi nghi người.

Lan mở dữ liệu ngày của HM17, kéo xuống tháng 11. Doanh thu mỗi ngày quanh chín, mười triệu. Rồi một dòng: ngày 14/11, 94.930.000 đồng.

Cả phòng im lặng vài giây.

— Thừa một số 0, — Lan nói. — Chín triệu tư, gõ thành chín mươi tư triệu. Tháng 12 của họ không giảm. Tháng 11 của họ bị thổi lên.

Minh tái mặt. Cái bảng là của cậu, công thức đúng, phép chia đúng, và suýt nữa có một người mất việc vì nó.

— Em kiểm tra code hai lần rồi mà, — cậu nói nhỏ.

— Code không sai, — Tú nói. — Em hỏi dữ liệu một câu, nó trả lời đúng câu đó. Chỉ là chưa ai hỏi *trước* câu kia: dữ liệu này có đáng tin không?

Anh Quân gật đầu:

— Vậy hôm nay ta đảo thứ tự. Nhìn hình dạng dữ liệu trước, tìm chỗ lạ, rồi mới tính cái cần tính. Và làm sao để lần sau máy tự chỉ ra dòng đó, không cần Lan kéo chuột.

## Kiến thức

### 1. Nhìn dữ liệu trước: `statistics`

Dữ liệu của chương do module `_du_lieu_hoa_mai.py` sinh ra: doanh thu ngày của 38 cửa hàng từ 01/09 tới 31/12/2026, seed cố định. Nó mô phỏng những điều có thật trong bán lẻ: nửa đầu tháng 9 bán mạnh vì tựu trường, cuối tuần cao hơn ngày thường, cuối tháng 12 có thiệp và lịch. Và nó cài sẵn hai điểm hỏng: HM17 ngày 14/11 nhập thừa một số 0, HM05 ngày 03/10 máy bán hàng hỏng nên doanh thu bằng 0. Biết trước đáp án giúp ta chấm điểm được từng phương pháp.

Việc đầu tiên với một dãy số lạ là tóm tắt nó bằng vài con số. Module `statistics` của thư viện chuẩn làm được phần lớn:

{{py:chapter-25/phan_tich_thong_ke_co_ban}}

{{out:chapter-25/phan_tich_thong_ke_co_ban}}

Hãy đọc hai dòng trung bình và trung vị cạnh nhau. **Trung bình** (mean) của HM01 là khoảng 15,2 triệu, **trung vị** (median, giá trị đứng giữa khi sắp thứ tự) là khoảng 13,6 triệu. Hai con số lệch nhau hơn 10% là một tín hiệu: có một nhóm ngày rất cao kéo trung bình lên. Ở đây là mùa tựu trường. Nếu chị Hà hỏi "một ngày thường cửa hàng bán được bao nhiêu", câu trả lời đúng là trung vị. Nếu chị hỏi "cả tháng sẽ thu bao nhiêu", hãy dùng trung bình rồi nhân với số ngày. Không con số nào đúng hơn. Chúng trả lời hai câu hỏi khác nhau.

**Độ lệch chuẩn** đo mức dao động quanh trung bình. `stdev` chia cho `n - 1` (dữ liệu là một *mẫu*), `pstdev` chia cho `n` (dữ liệu là *toàn bộ*). Với 122 ngày thì hai kết quả gần như nhau, nhưng với 5 ngày thì không. **Tứ phân vị** cho một góc nhìn không phụ thuộc giá trị cực đoan: một nửa số ngày nằm giữa Q1 và Q3.

Hệ số tương quan 0,45 giữa "là cuối tuần" và doanh thu nói rằng có liên hệ vừa phải. Nó không nói cuối tuần *gây ra* doanh thu, và cũng không nói liên hệ yếu: mùa vụ lớn tới mức làm mờ hiệu ứng cuối tuần. Độ dốc của tháng 10 và 11 là khoảng âm 5.400 đồng mỗi ngày, trên nền hơn mười triệu. Với một cửa hàng bán lẻ thì đó là đi ngang. Một con số khác 0 chưa chắc là một xu hướng.

### 2. Nhóm theo khóa bằng Python thuần

Câu hỏi của chị Hà cần doanh thu theo *cửa hàng và tháng*. Phép nhóm này có một khuôn quen thuộc từ Chương 6: một `dict` mà khóa là tuple.

{{py:chapter-25/phan_tich_nhom_cua_hang_thang}}

{{out:chapter-25/phan_tich_nhom_cua_hang_thang}}

`defaultdict(int)` tự tạo giá trị 0 cho khóa mới, nên vòng lặp chỉ còn một dòng cộng. `Counter.most_common(5)` trả về năm mục lớn nhất mà không phải sắp xếp toàn bộ. Khóa tuple `(store, day.month)` gọn hơn `dict` lồng `dict`, và dễ đổi khi câu hỏi thay đổi.

Đây chính là bảng của Minh: HM23 tăng 25,3%, HM17 giảm 10%. Mọi phép tính đều đúng. Hãy giữ con số âm 10% trong đầu, ta sẽ quay lại ở Mục 4.

Hai dòng cuối là một bẫy có thật. `itertools.groupby` nghe như `GROUP BY` của SQL nhưng làm việc khác: nó chỉ gom các phần tử **đứng liền nhau** có cùng khóa. Trên dữ liệu sắp theo ngày, nó cho 4.636 "nhóm", mỗi dòng một nhóm, thay vì 38. Không có lỗi nào được ném ra. Đổi lại, nó không cần giữ gì trong bộ nhớ, nên rất hợp với luồng dữ liệu *đã sắp sẵn*. Quy tắc: hoặc `sorted` theo đúng khóa đó trước, hoặc dùng `defaultdict`.

Một chi tiết nhỏ về trình bày: hàm `trieu` đổi dấu phẩy và dấu chấm bằng `str.translate` để in `16.290,2` theo cách viết của người Việt. Cách này không phụ thuộc thiết lập locale của máy, nên kết quả giống nhau ở mọi nơi.

### 3. Cùng bài toán trên ma trận

Vòng lặp Python với 4.636 dòng chạy tức thì. Với vài triệu dòng thì Chương 21 đã cho thấy chuyện gì xảy ra. Nhưng tốc độ không phải lý do duy nhất để dùng numpy. Dữ liệu của ta có hình dạng tự nhiên là một **bảng hai chiều**: 38 hàng là cửa hàng, 122 cột là ngày. Đặt nó vào ma trận, nhiều câu hỏi trở thành một dòng.

{{py:chapter-25/phan_tich_numpy_ma_tran}}

{{out:chapter-25/phan_tich_numpy_ma_tran}}

Ba ý tưởng gánh gần hết công việc.

**Mặt nạ boolean.** `months == m` so cả mảng 122 phần tử với một số và trả về một mảng `True`/`False`. Đưa nó vào `sales[:, months == m]` là chọn những cột thuộc tháng đó. Cùng cách ấy, `weekday >= 5` chọn cuối tuần.

**`axis` là chiều bị gộp lại.** Đây là chỗ người mới hay nhầm. `sum(axis=1)` trên ma trận (38, 122) cộng *dọc theo* các ngày và làm chiều ngày biến mất, còn lại 38 số, mỗi cửa hàng một số. `sum(axis=0)` làm chiều cửa hàng biến mất, còn lại mỗi cột một số. Khi phân vân, hãy in `.shape`.

**Broadcasting.** `sales.mean(axis=1, keepdims=True)` có hình dạng (38, 1). Chia ma trận (38, 122) cho nó, numpy "kéo giãn" cột đơn ra 122 cột, mà không thật sự sao chép dữ liệu. Kết quả là mỗi ngày được tính theo tỉ lệ với trung bình của chính cửa hàng đó. Quên `keepdims=True` thì hình dạng là (38,), và numpy báo lỗi vì 38 không khớp 122. Đó là trường hợp may mắn. Với một ma trận *vuông*, phép chia vẫn chạy và chia nhầm theo cột, không một lời cảnh báo.

Ví dụ cũng đối chiếu kết quả với cách làm bằng Python thuần và in `True`. Đây là một thói quen đáng giữ: lần đầu chuyển một phép tính sang vector hóa, hãy giữ bản chậm mà rõ ràng làm trọng tài.

Dòng cuối cùng hé ra manh mối. Giá trị tương đối lớn nhất trong toàn bộ ma trận là 8,6, ở HM17: có một ngày cửa hàng này bán gấp 8,6 lần mức trung bình của chính nó.

### 4. Tìm ngày bất thường

Cách hay được dạy nhất là **z-score**: lấy giá trị trừ trung bình, chia cho độ lệch chuẩn, rồi gắn cờ những điểm có trị tuyệt đối lớn hơn 3. Nó có một điểm yếu gần như mỉa mai: trung bình và độ lệch chuẩn đều bị *chính điểm bất thường* kéo đi. Kẻ gian được ngồi trong ban giám khảo.

Thống kê **bền vững** (robust) thay hai đại lượng đó bằng trung vị và **MAD** (median absolute deviation): trung vị của khoảng cách từ mỗi điểm tới trung vị. Một con số gõ sai to tới đâu cũng chỉ là *một* phần tử đứng ở cuối hàng, nên hầu như không dịch chuyển được trung vị. Hệ số 0,6745 đưa thang đo về tương đương độ lệch chuẩn khi dữ liệu có phân phối chuẩn, và ngưỡng 3,5 theo gợi ý của Iglewicz và Hoaglin, được [sổ tay thống kê của NIST](https://www.itl.nist.gov/div898/handbook/eda/section3/eda35h.htm) trích lại.

{{py:chapter-25/phan_tich_bat_thuong}}

{{out:chapter-25/phan_tich_bat_thuong}}

Kết quả này không giống cái mà sách giáo khoa hay kể, nên hãy đọc chậm.

Hai phương pháp đầu *đều* bắt được hai lỗi cài sẵn. Vấn đề của chúng là những thứ bắt kèm theo: z-score cổ điển gắn cờ 69 ngày, bản bền vững còn tệ hơn với 240 ngày. Không ai đọc một danh sách 240 cảnh báo. Sau ba ngày, người nhận sẽ lập một quy tắc chuyển thư vào mục rác, và lỗi thật nằm chết trong đó.

Thủ phạm là mùa tựu trường. Nửa đầu tháng 9 bán gấp gần hai lần bình thường ở *mọi* cửa hàng, và cả hai phương pháp đều trung thành báo rằng đó là những ngày khác thường. Chúng nói đúng. Chỉ là ta đã hỏi sai. Bản bền vững báo nhiều hơn chính vì nó tốt hơn ở việc nó làm: độ lệch chuẩn bị mùa vụ thổi phồng nên vô tình che bớt, còn MAD thì không.

Cách sửa không phải là chỉnh ngưỡng lên 5 rồi lên 8 cho tới khi danh sách ngắn lại. Cách sửa là đổi câu hỏi. Thay vì "hôm nay HM17 có bán khác mọi ngày không?", hãy hỏi "hôm nay HM17 có chiếm **tỉ trọng** khác thường trong cả chuỗi không?". Mùa tựu trường nâng cả 38 cửa hàng cùng lúc nên tỉ trọng gần như đứng yên. Một lỗi gõ ở một cửa hàng thì không được ai nâng cùng. Chỉ một phép chia cho tổng theo cột, và danh sách từ 240 còn 6 ngày, với hai lỗi thật nằm ở hai vị trí đầu: HM17 với z = +58,5 và HM05 với z = -8,1. Bốn ngày còn lại nằm sát ngưỡng và là dao động ngẫu nhiên. Một người đọc sáu dòng mỗi tháng là chuyện khả thi.

Dòng "độ lệch chuẩn" cho thấy rõ kẻ gian trong ban giám khảo: chỉ một ngày sai đẩy độ lệch chuẩn của HM17 từ 2,9 lên 8,2 triệu. Mọi ngày lạ khác của cửa hàng này, nếu có, sẽ núp được sau con số ấy. Với ít dữ liệu, chuyện còn tệ hơn. Người ta chứng minh được rằng trong một mẫu `n` điểm, z-score không bao giờ vượt quá `(n - 1) / √n`. Với 10 điểm, trần đó là khoảng 2,85. Ngưỡng 3 sẽ *không bao giờ* báo động, kể cả khi có người gõ thừa sáu số 0.

Và hai dòng cuối là câu trả lời cho cuộc họp. Trước khi sửa, HM17 giảm 10,0%. Sau khi sửa đúng một ô dữ liệu, HM17 **tăng 18,1%**, ngang với phần lớn chuỗi. Chị Hà gọi cho ban giám đốc Hoa Mai ngay chiều hôm đó. Cửa hàng trưởng ở Hà Đông có lẽ không bao giờ biết mình từng ở cách việc mất chức bao xa.

> **Lưu ý:** Phương pháp này *chỉ ra* chỗ cần nhìn, nó không có quyền sửa. Một ngày có z = +58 vẫn có thể là thật: một trường học đặt mua vở cho cả khối. Quy trình của Sổ nhỏ là gắn cờ, gọi cho cửa hàng, rồi sửa bằng một thao tác có ghi lại người sửa và lý do (bài tập 6 của Chương 22). Tự động xóa điểm lạ là cách chắc chắn nhất để không bao giờ phát hiện ra điều gì mới.

### 5. pandas và polars: khi nào cần tới

Nếu đã thấy pandas, có lẽ bạn tự hỏi vì sao chương này đi lâu thế mới nhắc tên nó. Vì ba phép ở trên, nhóm, chọn, broadcasting, chính là thứ nằm bên dưới. Đây là bảng tăng trưởng của Minh viết bằng pandas, để bạn nhận ra hình dạng (đoạn này chỉ minh họa, pandas không có trong môi trường ví dụ của sách):

```python
df["thang"] = df["ngay"].dt.month
bang = df.pivot_table(index="cua_hang", columns="thang", values="doanh_thu", aggfunc="sum")
tang_truong = (bang[12] / bang[11] - 1).sort_values(ascending=False)
```

| Công cụ | Dữ liệu nằm ở đâu | Hợp với |
|---|---|---|
| `statistics`, `collections` | đối tượng Python | vài nghìn tới vài trăm nghìn dòng, không muốn thêm phụ thuộc |
| SQL trong SQLite | trên đĩa, có chỉ mục | lọc và tổng hợp trước khi đưa về Python |
| numpy | khối số liền, một kiểu | ma trận, tính toán số, nền cho thứ khác |
| [pandas](https://pandas.pydata.org/docs/) | cột có nhãn, trong RAM | khám phá, dữ liệu hỗn hợp, chuỗi thời gian, hệ sinh thái rất rộng |
| [polars](https://docs.pola.rs/) | cột theo định dạng Arrow, chạy đa luồng | bảng lớn, kế hoạch truy vấn lười được tối ưu trước khi chạy |

Hai lời khuyên thực dụng. Một: để database làm phần nó giỏi. `SELECT store_id, sold_on, SUM(amount_vnd) ... GROUP BY` trả về vài nghìn dòng thay vì kéo vài triệu dòng về Python rồi mới cộng. Hai: chọn công cụ theo nơi code sẽ sống. Trong một notebook khám phá, pandas tiết kiệm hàng giờ. Trong gói `so_nho` giao cho chị Thủy, hàm phát hiện bất thường chưa tới ba mươi dòng với `statistics.median`, và không kéo thêm hàng chục megabyte thư viện về máy chị.

## Góc chuyên sâu: numpy nhanh vì sao, và sai ở đâu

Ở Chương 21 ta thấy numpy thắng vòng lặp Python rất xa. Giờ nhìn kỹ hơn vào bộ nhớ, và vào cái giá phải trả.

{{py:chapter-25/phan_tich_bo_nho_toc_do}}

{{out:chapter-25/phan_tich_bo_nho_toc_do}}

**Bố cục bộ nhớ.** Một list một triệu số gồm hai phần: lớp vỏ 8 MB chứa một triệu con trỏ, và một triệu đối tượng `int` rải trên heap, mỗi cái 28 byte (refcount, con trỏ kiểu, độ dài, rồi mới tới giá trị). Tổng cộng 36 MB. Mảng `int64` chỉ là 8 MB số đặt sát nhau cộng một phần đầu 112 byte. Chênh lệch 4,5 lần về dung lượng mới là nửa câu chuyện. Nửa còn lại là CPU đọc bộ nhớ theo từng dòng cache 64 byte: với mảng liền, một lần đọc mang về 8 số dùng được ngay. Với list, mỗi phần tử là một lần đi theo con trỏ tới một địa chỉ khác.

**Strides.** Ma trận 38 × 122 thật ra vẫn là một khối một chiều. numpy chỉ nhớ thêm *bước nhảy*: `strides == (976, 8)`, nghĩa là xuống một hàng thì nhảy 976 byte (122 × 8), sang một cột thì nhảy 8 byte. Nhờ vậy chuyển vị `sales.T` hay cắt `sales[:, 10:20]` gần như miễn phí: chỉ tạo phần đầu mới trỏ vào *cùng* khối dữ liệu. Đó gọi là một **view**. Sửa view là sửa mảng gốc. Ngược lại, chọn bằng mặt nạ boolean luôn tạo bản sao. Đây là nguồn của nhiều lỗi khó hiểu: cùng là cặp ngoặc vuông, cách này thì sửa được mảng gốc, cách kia thì không. Khi nghi ngờ, gọi `np.shares_memory(a, b)`.

Giờ tới ba cách numpy cho kết quả sai mà không báo.

**Tràn số.** `int` của Python lớn tùy ý. `int64` thì dừng ở khoảng 9,2 tỷ tỷ, và vượt qua là quay vòng sang số âm, *không báo lỗi*, như output cho thấy. Với tiền VND, `int64` là thừa thãi: cả chuỗi Hoa Mai cần hàng chục triệu năm mới chạm trần. Nhưng `int32` thì tràn ở khoảng 2,1 tỷ, tức chưa tới một tuần doanh thu của chuỗi. Dữ liệu đọc từ file nhị phân hay từ thư viện khác rất hay mang `int32`. Hãy kiểm tra `.dtype` trước khi cộng tiền.

**Cộng số thực.** Cộng 0,1 một triệu lần bằng vòng lặp `+=` cho 100000.00000133288, vì sai số làm tròn (Chương 3) tích lại theo một hướng. `np.sum` cộng **theo cặp**: chia đôi mảng, cộng từng nửa, nên sai số lớn chậm hơn nhiều. Hàm `sum()` của Python, từ bản 3.12, dùng tổng bù Neumaier: nó giữ riêng phần bị làm tròn mất rồi cộng trả lại ở cuối. `math.fsum` chính xác tới lần làm tròn cuối cùng. Hệ quả thực tế là hai chương trình đều đúng có thể cho hai tổng khác nhau ở chữ số cuối. Đừng so số thực bằng `==`, hãy dùng `math.isclose` hoặc `np.isclose`. Và đừng lưu tiền bằng số thực.

**`nan` lan truyền.** Một giá trị thiếu (`nan`) trong mảng làm cả `sum`, `mean`, `max` thành `nan`. Nghe khó chịu, nhưng đó là hành vi *trung thực*: có ô trống thì tổng là không biết. Nguy hiểm nằm ở cách chữa nhanh, `np.nansum`, vốn coi ô trống là 0. Một cửa hàng quên gửi file ba ngày sẽ trông như bán kém. Hãy đếm `np.isnan(x).sum()` và báo con số đó *cùng với* kết quả. Cũng vì lý do này, HM05 bán được 0 đồng và HM05 *không có dữ liệu* phải được lưu thành hai thứ khác nhau.

## Lỗi thường gặp

**Tính trước, nhìn sau.** Báo cáo tăng trưởng trước khi kiểm tra dữ liệu. Tối thiểu hãy xem giá trị nhỏ nhất, lớn nhất, trung vị và số ô thiếu của từng cột.

**Dùng trung bình cho dữ liệu lệch.** Thu nhập, giá trị đơn hàng, thời gian phản hồi đều có đuôi dài. Báo trung vị, hoặc báo cả hai.

**`groupby` trên dữ liệu chưa sắp.** Không lỗi, chỉ sai. Xem Mục 2.

**Nhầm `axis`.** Đọc `axis` là "chiều sẽ biến mất", và in `.shape` sau mỗi bước khi đang viết.

**Chỉnh ngưỡng cho tới khi kết quả trông hợp lý.** Đó là bắt dữ liệu nói điều mình muốn. Hãy tự cài vài lỗi đã biết vào dữ liệu thử, như chương này làm, rồi đo xem phương pháp bắt được bao nhiêu và báo nhầm bao nhiêu.

**So tháng 2 với tháng 3 mà quên số ngày.** 28 so với 31 ngày đã chênh hơn 10%, chưa kể số ngày cuối tuần. Chia cho số ngày trước khi so.

**Coi tương quan là nguyên nhân.** Cửa hàng nhiều nhân viên bán nhiều hơn. Chưa chắc thuê thêm người thì bán được thêm: có thể người ta thuê thêm *vì* bán được.

## Bài tập

1. **(Dễ)** Với từng cửa hàng, tính trung bình và trung vị doanh thu ngày. Xếp hạng theo tỉ số trung bình trên trung vị. Cửa hàng nào đứng đầu, và vì sao?
2. **(Dễ)** Viết lại phép tính `by_store_month` bằng một câu SQL `GROUP BY` trên SQLite trong bộ nhớ. Kiểm tra hai cách cho cùng kết quả.
3. **(Trung bình)** Vẽ biểu đồ doanh thu ngày của HM17 bằng ký tự, mỗi tuần một dòng, dùng các ký tự `▁▂▃▄▅▆▇█`. Ngày 14/11 trông thế nào? Nó làm gì với các ngày còn lại trên cùng thang đo?
4. **(Trung bình)** Thay vì so tỉ trọng, hãy so mỗi ngày với *cùng thứ trong tuần* của cửa hàng đó. Đếm số báo động và so với cách tỉ trọng. Mùa tựu trường còn gây nhiễu không?
5. **(Khó)** Viết hàm `thu_phuong_phap(phat_hien, so_lan)` cài ngẫu nhiên một lỗi (nhân 10, chia 10, hoặc bằng 0) vào một ô bất kỳ, rồi đo tỉ lệ bắt được và số báo nhầm trung bình. Loại lỗi nào khó bắt nhất?
6. **(Thử thách)** Phương pháp tỉ trọng có một lỗ hổng: khi HM17 tăng vọt, tỉ trọng của 37 cửa hàng kia *giảm* trong cùng ngày. Chỉ ra bằng số mức giảm này. Sau đó thay tổng của chuỗi bằng một mốc bền vững hơn, chẳng hạn trung vị của tỉ số giữa doanh thu ngày và trung vị riêng từng cửa hàng, rồi so số báo động.

**Gợi ý.** (1) Mùa tựu trường ảnh hưởng như nhau tới mọi cửa hàng, nên sự khác biệt nằm ở ngày lỗi. (4) Với 17 hoặc 18 quan sát cho mỗi thứ, MAD vẫn dùng được, nhưng mùa vụ vẫn còn nguyên trong dữ liệu. (5) Dùng `random.Random(seed)` để lặp lại được; lỗi "chia 10" và "bằng 0" chỉ có thể lệch tối đa bằng một lần tỉ trọng, còn "nhân 10" thì không có trần. (6) Đây là ý tưởng "mức chung của ngày" ước lượng bằng trung vị thay vì tổng.

## Tóm tắt

- Nhìn hình dạng dữ liệu trước khi tính kết luận. Một ô sai làm cửa hàng tăng 18% trông như giảm 10%.
- Trung bình và trung vị trả lời hai câu hỏi khác nhau. Lệch nhau nhiều nghĩa là có đuôi dài hoặc có điểm lạ.
- Nhóm bằng `defaultdict` với khóa tuple. `itertools.groupby` chỉ gom phần tử liền nhau.
- numpy: mặt nạ boolean để chọn, `axis` là chiều bị gộp, broadcasting để so mỗi hàng với chính nó.
- Median và MAD không bị điểm lạ kéo đi như trung bình và độ lệch chuẩn. Nhưng chọn đúng *phép so sánh* còn quan trọng hơn chọn đúng công thức: so tỉ trọng trong chuỗi đưa 240 báo động xuống còn 6.
- Mảng numpy gọn hơn list 4,5 lần trong ví dụ và thân thiện với cache, đổi lại là số nguyên có thể tràn âm thầm, thứ tự cộng số thực ảnh hưởng kết quả, và view chia sẻ bộ nhớ.
- Phát hiện bất thường để con người xem xét, không phải để máy tự xóa.

Bốn yêu cầu trên bảng trắng đã có lời giải riêng: kho dữ liệu, dòng lệnh, trang web, và bộ phát hiện bất thường. Chúng đang nằm ở bốn thư mục, với bốn kiểu viết khác nhau. Chương 26 ghép chúng thành một sản phẩm.
