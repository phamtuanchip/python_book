---
chapter: 24
title: "Dịch vụ web"
part: 4
code: code/chapter-24
---

# Chương 24. Dịch vụ web

## Mục tiêu

Phần lớn sách dạy web bằng Python bắt đầu bằng một framework. Mười dòng code, một trang chào mừng, và rất nhiều thứ chạy bên dưới mà người đọc không thấy. Chương này đi ngược lại: bắt đầu từ các byte trên đường dây, leo dần lên từng tầng, và chỉ gặp framework ở cuối, khi bạn đã biết nó đang làm hộ mình việc gì.

Đọc xong chương này, bạn sẽ:

- đọc được một request và một response HTTP ở dạng thô, và biết mỗi dòng để làm gì;
- hiểu **WSGI** (PEP 3333): một ứng dụng web Python chỉ là một hàm nhận `dict` và trả về các khối `bytes`;
- viết một JSON API nhỏ bằng thư viện chuẩn, với mã trạng thái đúng nghĩa, kiểm tra đầu vào và xác thực bằng token;
- test API theo hai cách: gọi hàm trực tiếp và qua một máy chủ thật trên cổng tạm;
- hiểu **ASGI**, phiên bản bất đồng bộ của WSGI, và khi nào cần tới nó;
- chọn được giữa Flask, FastAPI và Django theo nhu cầu, và biết những điều tối thiểu phải có trước khi mở một cổng mạng;
- và trong Góc chuyên sâu, đo xem một request tốn thời gian ở tầng nào.

## Câu chuyện: cánh cửa thứ ba

Sau kỳ nghỉ Tết, chị Hà họp với ban giám đốc Hoa Mai và mang về một câu nói: "Tôi không cài gì cả. Cho tôi một đường link."

Minh hào hứng. Cậu đã học một khóa về web ở trường, và trước giờ ăn trưa đã có bản chạy được: một trang nội bộ, gõ tháng vào ô, số hiện ra. Cậu gọi Lan sang xem, rồi gọi cả anh Bảo.

Anh Bảo nhìn thanh địa chỉ, sửa `thang=2026-12` thành `thang=abc`. Trang trả về một màn hình vàng khè với toàn bộ traceback: đường dẫn thư mục trên máy Minh, tên bảng, và câu SQL.

— Cảm ơn cậu đã gửi tôi sơ đồ nhà, — anh nói. Rồi anh rút điện thoại ra, gõ địa chỉ IP máy Minh vào trình duyệt. Trang báo cáo hiện lên trên điện thoại.

— Ơ, sao anh vào được? — Minh hỏi. — Em chạy trên máy em mà.

— Cậu bảo nó nghe ở địa chỉ nào?

Minh kéo lại dòng lệnh. Cậu đã chép từ một bài viết trên mạng: `--host 0.0.0.0`.

— Nghĩa là nghe ở *mọi* card mạng, — Lan giải thích. — Cả văn phòng mình, và khách ngồi ở quán cà phê tầng một đang dùng chung wifi, đều vào được.

Minh đỏ mặt gập máy lại. Anh Bảo, lần đầu tiên trong tuần, có vẻ gần như thông cảm:

— Không sao. Ai cũng một lần như vậy. Nhưng trước khi dựng lại, cậu nói tôi nghe: lúc tôi bấm Enter thì cái gì chạy qua dây?

Minh im lặng khá lâu. Cậu biết tên của bốn framework. Cậu không biết cái gì chạy qua dây.

Anh Quân đẩy ghế lại gần bảng:

— Thế thì hôm nay mình không cài framework nào cả. Chỉ thư viện chuẩn. Chiều nay em sẽ thấy framework làm hộ em những gì, và những gì nó *không* làm hộ.

## Kiến thức

### 1. HTTP là văn bản đi trên TCP

HTTP là một giao thức hỏi đáp. Bên hỏi (client) mở một kết nối TCP, gửi một đoạn văn bản. Bên trả lời (server) gửi lại một đoạn văn bản. Với HTTP/1.1, "văn bản" là nghĩa đen: ta viết request bằng tay và gửi nó qua một socket được. (HTTP/2 và HTTP/3 đóng gói cùng ý nghĩa đó ở dạng nhị phân.)

{{py:chapter-24/web_http_tho_socket}}

{{out:chapter-24/web_http_tho_socket}}

Dòng đầu của request có ba phần: **phương thức** (`GET`), **đường dẫn** kèm chuỗi truy vấn sau dấu `?`, và phiên bản giao thức. Sau đó là các **header**, mỗi dòng một cặp tên và giá trị. Một **dòng trống** báo hết phần header. Mọi dòng kết thúc bằng `\r\n`, không phải `\n`.

Response có cùng hình dạng. Dòng đầu chứa **mã trạng thái** `200 OK`, sau đó là header, dòng trống, rồi **body**. Header `Content-Length: 56` rất quan trọng: TCP là một dòng byte liên tục, không có ranh giới giữa các thông điệp, nên người nhận cần biết phải đọc bao nhiêu byte thì hết body. Con số này tính bằng *byte*, không phải ký tự. Chữ "Sách" có 4 ký tự nhưng 5 byte trong UTF-8 (Chương 4). Đếm nhầm thì phía bên kia nhận thiếu chữ, hoặc ngồi đợi một byte không bao giờ tới.

Mã trạng thái là mã thoát của web. Nhóm 2xx là thành công. Nhóm 4xx là *lỗi của người hỏi*: sửa request rồi thử lại. Nhóm 5xx là *lỗi của máy chủ*: người hỏi không làm gì sai. Đây đúng là sự phân biệt "gọi cho cửa hàng" và "gọi cho người viết lịch" ở Chương 23, và nó quan trọng vì cùng một lý do: hệ thống giám sát, bộ đệm và thư viện phía client đều đọc con số, không đọc lời văn.

Phương thức cũng mang lời hứa. `GET` là **an toàn**: nó chỉ đọc, gọi bao nhiêu lần cũng không đổi dữ liệu. Vì tin lời hứa đó, trình duyệt tự tải trước các liên kết, công cụ tìm kiếm đi theo mọi link, proxy lưu lại kết quả. Một đường dẫn kiểu `GET /xoa?id=5` sẽ bị một con bot bấm hộ vào một đêm nào đó. Thao tác ghi đi qua `POST`, `PUT`, `DELETE`. `PUT` và `DELETE` được định nghĩa là idempotent, `POST` thì không, nên nếu muốn một `POST` gửi lại được an toàn, ta phải tự thiết kế, đúng như đã làm với việc nhập file ở Chương 22.

### 2. WSGI: ứng dụng web là một hàm

Máy chủ ở Mục 1 trộn lẫn hai việc: nói chuyện HTTP (đọc socket, tách header) và nghiệp vụ (tính doanh thu). Đầu những năm 2000, mỗi framework Python trộn theo cách riêng, nên chọn framework là bị buộc chọn luôn máy chủ. **WSGI** (Web Server Gateway Interface, [PEP 3333](https://peps.python.org/pep-3333/)) cắt đôi chỗ đó bằng một giao diện nhỏ đến ngạc nhiên:

```python
def app(environ, start_response):
    start_response("200 OK", [("Content-Type", "text/plain; charset=utf-8")])
    return ["Xin chào".encode("utf-8")]
```

Máy chủ đọc HTTP, dựng một `dict` tên `environ` chứa mọi thông tin về request, rồi **gọi hàm**. Ứng dụng gọi ngược `start_response` để báo trạng thái và header, sau đó trả về một iterable các khối `bytes` làm body. Chỉ có vậy. Flask và Django (ở chế độ đồng bộ) khi nhìn từ phía máy chủ cũng là một đối tượng gọi được theo đúng chữ ký này.

Đây là ứng dụng của Sổ nhỏ cho chương này, viết bằng thư viện chuẩn, có ba đường dẫn:

{{code:chapter-24/_bao_cao_app.py}}

Nó dài hơn mười dòng của một ví dụ framework, vì nó làm rõ những quyết định mà ví dụ thường bỏ qua. Ta đi qua từng quyết định.

**Kiểm tra đầu vào trước khi dùng.** Tham số `thang` phải khớp toàn bộ biểu thức `\d{4}-(0[1-9]|1[0-2])`. Dùng `fullmatch` chứ không phải `match`: `match` chỉ neo ở đầu chuỗi, nên `2026-12' OR 1=1` sẽ lọt qua. Sai thì trả 400 kèm câu giải thích mà người gọi sửa theo được.

**Lỗi dự kiến và lỗi không dự kiến đi hai đường.** `HttpError` mang mã trạng thái và một câu viết cho người ngoài đọc. Mọi ngoại lệ khác rơi vào `except Exception` và trở thành đúng một câu "lỗi máy chủ" với mã 500. Traceback là thứ dành cho ta, không dành cho người gọi. Trong code thật, nhánh này phải gọi `logging.exception(...)` để ghi traceback vào log của máy chủ; giấu với người ngoài không có nghĩa là giấu với chính mình.

**Đọc hết body, nhưng có giới hạn.** `CONTENT_LENGTH` do người gọi khai, nên không thể tin: ai đó khai 10 GB và gửi thật thì `read(length)` sẽ nuốt hết bộ nhớ. Ứng dụng từ chối ngay mọi body quá 4.096 byte bằng mã 413. Hàm `_discard` đọc bỏ phần dữ liệu còn lại, tối đa 1 MiB, để client kịp nhận câu trả lời thay vì bị ngắt kết nối giữa lúc đang gửi.

**So token bằng `hmac.compare_digest`.** Toán tử `==` trên chuỗi dừng ở ký tự khác nhau đầu tiên, nên về lý thuyết thời gian trả lời tiết lộ đoán đúng được bao nhiêu ký tự. `compare_digest` làm cho thời gian không phụ thuộc vị trí sai. Còn token viết thẳng trong file như ở đây chỉ chấp nhận được trong ví dụ của sách, và tên của nó cũng nói vậy.

**Gửi lại không nhân đôi.** `POST /api/giao-dich` với một mã đã có trả về `them_moi: False` và mã 200 thay vì 201. Client mất mạng giữa chừng có thể gửi lại mà không sợ.

### 3. Gọi ứng dụng không cần mạng

Nếu ứng dụng chỉ là một hàm, ta gọi nó như gọi hàm. Không cổng, không trình duyệt:

{{py:chapter-24/web_wsgi_goi_truc_tiep}}

{{out:chapter-24/web_wsgi_goi_truc_tiep}}

Output là bảng tóm tắt hành vi của cả API. Tháng 12 trả về 70.000 đồng. Tháng 13 trả 400. Dùng `POST` cho đường dẫn chỉ đọc thì nhận 405 (kèm header `Allow` cho biết được dùng gì). Ghi mà không có token thì 401. Ghi lần đầu 201, lần sau 200 với `them_moi: False`, và tổng tháng 12 chỉ tăng đúng một lần 15.000 đồng.

Ví dụ bọc ứng dụng trong `wsgiref.validate.validator`. Đây là một lớp kiểm tra nằm giữa, ném `AssertionError` nếu ứng dụng phạm chuẩn: header không phải chuỗi, body không phải `bytes`, quên gọi `start_response`. Nó minh họa luôn khái niệm **middleware**: vì máy chủ và ứng dụng nói chuyện qua một chữ ký hàm, ta chèn được một hàm vào giữa mà không bên nào biết. Ghi log, nén gzip, kiểm tra đăng nhập đều có thể là middleware. Bạn đã biết cấu trúc này từ Chương 16: nó là một decorator cho ứng dụng.

Dòng cuối output nhắc rằng `environ` là một `dict` hoàn toàn bình thường. Header `Authorization` của request nằm ở khóa `HTTP_AUTHORIZATION`: viết hoa, gạch ngang thành gạch dưới, thêm tiền tố `HTTP_`. Quy tắc đặt tên kỳ lạ này là di sản của CGI từ những năm 1990, khi thông tin được truyền qua biến môi trường.

Test của chương dùng đúng cách gọi trực tiếp đó:

{{code:chapter-24/test_bao_cao_wsgi_app.py}}

Bốn test này kiểm *những thứ phải bị từ chối* nhiều hơn những thứ phải chạy được. Với một cánh cửa mở ra ngoài, đó là tỉ lệ đúng. Test cuối cùng khẳng định rằng không có chữ `Traceback` nào lọt ra ngoài, chính là lỗi đầu tiên anh Bảo tìm thấy trong bản của Minh.

### 4. Một máy chủ thật, trên cổng tạm

Gọi trực tiếp bỏ qua tầng HTTP, nên cần thêm vài phép thử đi trọn đường: qua socket, qua bộ phân tích header, qua `environ` do máy chủ thật dựng. Thư viện chuẩn có sẵn cả hai đầu: `wsgiref.simple_server` làm máy chủ và `urllib.request` làm client.

{{py:chapter-24/web_wsgi_server_urllib}}

{{out:chapter-24/web_wsgi_server_urllib}}

Hai chi tiết nhỏ giúp test loại này không chập chờn. Cổng `0` yêu cầu hệ điều hành chọn một cổng trống; đọc số thật từ `httpd.server_port`. Ghi cứng cổng 8000 thì test hỏng vào đúng ngày có người đang chạy thứ khác ở cổng 8000. Và địa chỉ nghe là `127.0.0.1`, tức chỉ chính máy này vào được. Đó cũng là giá trị mặc định mà mọi máy chủ phát triển nên có.

Request thứ ba trong output là một phép thử chèn lệnh: `thang=2026-12%27%20OR%201=1`. Ký hiệu `%27` là dấu nháy đơn đã mã hóa URL. `parse_qs` giải mã nó, regex từ chối nó, và người gọi nhận 400. Ngay cả khi regex có sót, câu SQL tham số hóa ở Chương 22 vẫn là lớp chặn thứ hai. Hai lớp không thừa: mỗi lớp được viết bởi một người vào một ngày khác nhau, và người ta không quên cùng một thứ vào cùng một ngày.

`urllib` ném `HTTPError` với mọi mã 4xx và 5xx, nhưng đối tượng ngoại lệ đó *đồng thời* là một response: vẫn đọc được mã, header và body. Nhiều người không biết điều này và vứt mất câu giải thích lỗi mà máy chủ đã cất công gửi về.

> **Lưu ý:** `wsgiref` là bản cài đặt tham khảo, hợp để học và test. Nó không dành cho môi trường thật. Để phục vụ người dùng, hãy chạy cùng ứng dụng đó dưới một máy chủ WSGI chuyên dụng như Gunicorn hoặc uWSGI (Linux), Waitress (cả Windows), và đặt sau một reverse proxy như Nginx hoặc Caddy để lo TLS. Vì đã theo chuẩn, bạn không phải sửa dòng nào trong `app`.

### 5. ASGI: khi một request phải đợi lâu

WSGI là một lời gọi hàm đồng bộ: trong lúc `app` chưa trả về, thread phục vụ nó bị chiếm. Muốn phục vụ 100 request cùng lúc thì cần khoảng 100 thread, dù phần lớn chúng chỉ ngồi đợi database. Với Sổ nhỏ, vài người xem báo cáo, điều này không thành vấn đề. Với một dịch vụ giữ hàng nghìn kết nối mở (chat, thông báo đẩy, hay gọi một mô hình ngôn ngữ và đợi câu trả lời nhả ra từng chữ), nó là vấn đề chính.

**ASGI** ([đặc tả ASGI](https://asgi.readthedocs.io/en/latest/)) giữ ý tưởng "ứng dụng là một hàm" và đổi hàm đó thành coroutine (Chương 20): `async def app(scope, receive, send)`. `scope` đóng vai `environ`. Thay vì trả về body, ứng dụng *nhận* và *gửi* các thông điệp dạng `dict`. Nhờ vậy, một kết nối có thể gửi nhiều lần theo thời gian, và WebSocket cũng khớp vào cùng khuôn đó.

{{py:chapter-24/web_asgi_toi_gian}}

{{out:chapter-24/web_asgi_toi_gian}}

Ví dụ tự đóng vai máy chủ để bạn thấy các thông điệp thật. Một response gồm hai thông điệp: `http.response.start` mang trạng thái và header, `http.response.body` mang nội dung. Hai request, mỗi cái đợi 0,2 giây, hoàn tất trong chưa đầy 0,35 giây trên *một* thread: lúc request này `await`, vòng lặp sự kiện chạy request kia.

Nhưng hãy nhớ bài học của Chương 20. Lợi ích đó chỉ có khi mọi chỗ đợi đều là `await`. Gọi `sqlite3` trực tiếp trong một ứng dụng ASGI sẽ chặn cả vòng lặp, và *mọi* người dùng cùng đứng hình. Một ứng dụng ASGI với driver đồng bộ bên trong có thể tệ hơn một ứng dụng WSGI bình thường. Đừng chuyển sang async chỉ vì nghe nói nó nhanh.

### 6. Framework làm hộ ta điều gì

Giờ ta biết phải hỏi gì ở một framework. Đây là đường dẫn báo cáo viết bằng FastAPI. File này sách chỉ kiểm tra cú pháp chứ không chạy, vì FastAPI không nằm trong môi trường ví dụ:

{{py:chapter-24/web_fastapi_minh_hoa}}

Toàn bộ phần định tuyến, đọc chuỗi truy vấn, kiểm tra regex, đổi lỗi thành JSON và đặt header đã biến mất khỏi code của ta. FastAPI đọc **type hint** lúc chương trình khởi động (cơ chế ở Chương 14), sinh ra bộ kiểm tra đầu vào, và sinh luôn trang tài liệu tương tác ở `/docs`. Hàm `report`, phần nghiệp vụ, không đổi một chữ. Đó là lợi ích của việc tách nó khỏi HTTP ngay từ đầu.

| | Flask | FastAPI | Django |
|---|---|---|---|
| Giao diện gốc | WSGI | ASGI | cả WSGI và ASGI |
| Có sẵn | định tuyến, template, phiên làm việc | định tuyến, kiểm tra kiểu, tài liệu OpenAPI | gần như mọi thứ: ORM, migration, đăng nhập, trang quản trị |
| Hợp với | ứng dụng nhỏ, muốn tự chọn từng mảnh | API JSON, dịch vụ cho máy gọi | sản phẩm web đầy đủ, nhiều người dùng, nhiều form |
| Cái giá | tự ghép và tự bảo trì phần còn lại | phụ thuộc Pydantic; phải hiểu async để không tự chặn mình | nhiều quy ước phải học; nặng với một API ba đường dẫn |

Và đây là những thứ *không* framework nào quyết định hộ bạn: ai được xem dữ liệu của ai, giới hạn kích thước hợp lý là bao nhiêu, lỗi nào được kể ra ngoài, và cổng mở ở địa chỉ nào.

### 7. Trước khi mở cổng: danh sách của anh Bảo

Anh Bảo dán danh sách này cạnh màn hình của Minh. Nó không đầy đủ, nhưng thiếu mục nào là chưa được mở cổng.

1. **Nghe ở `127.0.0.1`** cho tới khi có lý do khác. `0.0.0.0` là một quyết định, không phải giá trị mặc định.
2. **HTTPS cho mọi thứ ra khỏi máy.** Không có TLS, token trong header `Authorization` là một tấm bưu thiếp. Để reverse proxy lo.
3. **Xác thực và phân quyền là hai câu hỏi khác nhau.** Xác thực: bạn là ai (sai thì 401). Phân quyền: bạn có được xem thứ này không (không thì 403). Lỗi hay gặp nhất của API nội bộ là chỉ hỏi câu đầu: cửa hàng 17 đăng nhập đúng, rồi đổi `cua_hang=HM18` trên thanh địa chỉ. Câu bút đỏ trên bảng trắng nói đúng chuyện đó.
4. **Bí mật không nằm trong code.** Đọc từ biến môi trường hoặc kho bí mật. Đã lỡ commit một token thì phải *đổi* token, vì xóa ở commit sau không xóa khỏi lịch sử git.
5. **Giới hạn mọi thứ người ngoài điều khiển được**: kích thước body, thời gian chờ, số dòng trả về, số lần thử sai.
6. **Không lộ chi tiết lỗi ra ngoài**, và ghi đầy đủ vào log bên trong. Chế độ debug của framework phải tắt ở môi trường thật: có framework cho chạy code Python ngay trên trang lỗi.
7. **`X-Content-Type-Options: nosniff`** và `Content-Type` đúng, để trình duyệt không tự đoán một file JSON là HTML rồi chạy script trong đó.

Muốn đi sâu hơn, [OWASP API Security Top 10](https://owasp.org/API-Security/) là nơi bắt đầu tốt. Mục đứng đầu danh sách của họ, Broken Object Level Authorization, chính là chuyện `cua_hang=HM18` vừa kể.

## Góc chuyên sâu: một request tốn thời gian ở đâu?

Lan hỏi Minh một câu mà chính cô từng bị hỏi: nếu báo cáo chậm, em nghi tầng nào? Minh đoán là JSON. Thay vì đoán, hãy so cùng một ứng dụng theo hai đường: gọi hàm trực tiếp, và đi qua HTTP thật.

{{py:chapter-24/web_do_chi_phi_http}}

{{out:chapter-24/web_do_chi_phi_http}}

Gọi trực tiếp mất dưới 1 mili giây, đã gồm kiểm tra regex, cộng dồn và `json.dumps`. Đi qua HTTP chậm hơn ít nhất mười lần, dù cả hai đầu nằm trên cùng một máy và không có mạng thật nào ở giữa. Phần chênh lệch không phải code của ta. Nó gồm:

- **Bắt tay TCP.** Client trong ví dụ mở kết nối mới cho mỗi request. Với mạng thật, riêng bước này đã mất trọn một vòng đi về, và TLS cộng thêm ít nhất một vòng nữa. Header `Connection: keep-alive`, mặc định trong HTTP/1.1, tồn tại để dùng lại kết nối. Trong client Python, đó là lý do nên giữ một phiên (`httpx.Client`, `requests.Session`) thay vì gọi hàm rời từng lần.
- **Tạo thread.** Output ghi rõ: 300 request được phục vụ bởi 300 thread khác nhau. `ThreadingMixIn` tạo một thread mới cho mỗi kết nối rồi bỏ đi. Máy chủ thật giữ sẵn một nhóm thread hoặc tiến trình, vừa tránh chi phí tạo, vừa đặt được *trần*: quá tải thì request xếp hàng, thay vì máy chủ tạo mười nghìn thread rồi gục.
- **Phân tích header bằng Python thuần.** `http.server` dùng lại bộ phân tích của package `email`, vì header HTTP có cùng hình dạng với header thư. Nó đúng và kỹ, nhưng không nhanh. Các máy chủ chuyên dụng thường dùng bộ phân tích viết bằng C.
- **Dựng `environ`.** Sao chép biến môi trường của tiến trình, rồi thêm khóa cho từng header, cho mỗi request.

Từ đây rút ra hai điều. Một là với API nhỏ, tốc độ của framework hiếm khi là thứ đáng lo: một truy vấn thiếu chỉ mục (Chương 22) tốn hơn mọi khác biệt giữa các framework cộng lại. Hai là con số benchmark kiểu "hello world mỗi giây" chủ yếu đo bốn mục ở trên, và không nói gì về ứng dụng của bạn.

Vậy GIL ảnh hưởng thế nào? Với WSGI nhiều thread trên bản Python thường, lúc một thread đợi socket hay đợi SQLite, GIL được nhả ra và thread khác chạy (Chương 19). Phần tính toán thuần Python thì lần lượt. Vì vậy máy chủ WSGI thường chạy *vài tiến trình, mỗi tiến trình vài thread*. Và từ đó có một hệ quả mà người mới hay vấp: biến toàn cục trong ứng dụng **không được chia sẻ** giữa các tiến trình. Danh sách `SALES` trong `_bao_cao_app.py` ổn cho ví dụ một tiến trình. Chạy với bốn tiến trình, một giao dịch `POST` vào tiến trình này sẽ vô hình với ba tiến trình kia, và người dùng bấm tải lại sẽ thấy con số nhảy qua nhảy lại. Ngay cả trong một tiến trình, đoạn "kiểm tra mã đã có chưa rồi thêm" cũng có khe hở giữa hai thread. Trạng thái phải nằm ở nơi có transaction. Đó là lý do ở Chương 26 API đọc từ SQLite và mở kết nối cho từng request.

## Lỗi thường gặp

**Trả 200 kèm `{"loi": ...}`.** Giống in "Lỗi!" rồi thoát với mã 0. Hệ thống giám sát báo xanh trong khi mọi request đều hỏng. Dùng đúng 4xx và 5xx.

**Tính `Content-Length` bằng `len(chuỗi)`.** Phải là `len(bytes)`. Với tiếng Việt hai số này khác nhau, và lỗi chỉ lộ ra khi dữ liệu có dấu.

**Dùng `GET` cho thao tác ghi.** Bot, bộ tải trước của trình duyệt và cả chức năng xem trước link trong ứng dụng chat sẽ thực hiện thao tác đó hộ bạn.

**Giữ trạng thái trong biến toàn cục.** Đúng khi chạy thử một tiến trình, sai khi triển khai nhiều tiến trình.

**Dùng chung một kết nối `sqlite3` giữa các thread.** Mặc định Python ném `ProgrammingError` khi kết nối bị dùng ở thread khác với thread tạo ra nó. Đừng vội tắt kiểm tra bằng `check_same_thread=False`; mở kết nối riêng cho mỗi request.

**Kiểm tra quyền ở giao diện thay vì ở API.** Ẩn nút bấm không chặn được ai gõ thẳng URL.

**Gọi dịch vụ khác mà không đặt `timeout`.** `urlopen(url)` không có thời hạn có thể đợi mãi, và mỗi lần đợi giữ luôn một thread. Luôn truyền `timeout=`.

## Bài tập

1. **(Dễ)** Thêm đường dẫn `GET /api/hang-muc` trả về danh sách các hạng mục, không trùng, đã sắp xếp. Viết hai test: trường hợp bình thường, và `POST` vào đường dẫn đó phải nhận 405.
2. **(Dễ)** Dùng socket thô như ở Mục 1 để gửi một request *thiếu* header `Host` tới máy chủ trong ví dụ. Máy chủ trả lời gì? Chuẩn HTTP/1.1 yêu cầu gì?
3. **(Trung bình)** Viết middleware `ghi_log(app)` bọc quanh một ứng dụng WSGI và in phương thức, đường dẫn, mã trạng thái, thời gian xử lý ra `stderr`. Chú ý bắt được mã trạng thái bằng cách bọc cả `start_response`.
4. **(Trung bình)** Cho báo cáo trả về CSV khi client gửi `Accept: text/csv`, ngược lại trả JSON. Nhớ `Content-Type` và dấu phẩy trong tên hạng mục "Vở, bút".
5. **(Khó)** Thay token duy nhất bằng token riêng cho từng cửa hàng, và sửa API để mỗi token chỉ xem được cửa hàng của mình. Viết test chứng minh token của HM17 không đọc được số liệu HM18, và quyết định nên trả 403 hay 404.
6. **(Thử thách)** Viết một máy chủ ASGI tối giản bằng `asyncio.start_server`: đọc request, dựng `scope`, gọi `app`, ghi response. Chạy ứng dụng ở Mục 5 trên nó và mở bằng trình duyệt. Chỉ cần hỗ trợ `GET` và `Connection: close`.

**Gợi ý.** (2) `BaseHTTPRequestHandler` khá dễ tính; chuẩn thì yêu cầu máy chủ trả 400. (3) Khuôn là `def ghi_log(app): def boc(environ, start_response): ...; return boc`. (5) Cả hai đều bảo vệ được. Trả 404 còn giấu luôn việc cửa hàng đó có tồn tại hay không. (6) `await reader.readuntil(b"\r\n\r\n")` đọc trọn phần header; nhớ đặt giới hạn và thời hạn.

## Tóm tắt

- HTTP/1.1 là văn bản: dòng đầu, header, dòng trống, body. Mã trạng thái dành cho máy đọc; `Content-Length` tính bằng byte.
- `GET` hứa chỉ đọc. Thao tác ghi dùng phương thức khác, và nên thiết kế để gửi lại được.
- WSGI: `app(environ, start_response)` trả về các khối `bytes`. Vì là hàm, nó test được không cần mạng và bọc được bằng middleware.
- ASGI là phiên bản async với `scope`, `receive`, `send`. Đáng dùng khi có nhiều kết nối phải đợi lâu, và chỉ khi mọi chỗ đợi đều là `await`.
- Framework lo định tuyến, kiểm tra đầu vào và tài liệu. Phân quyền, giới hạn và địa chỉ nghe là việc của bạn.
- Chi phí HTTP (kết nối, thread, phân tích header) thường lớn hơn phần nghiệp vụ nhỏ. Đo trước khi đổ lỗi cho framework.
- Trạng thái nằm trong database, không nằm trong biến toàn cục của ứng dụng.

Trang báo cáo mới chạy được ba ngày thì chị Hà nhắn: "Tháng 11 của Hà Đông cao bất thường. Có thật không, hay lại lỗi nữa?" Trang web trả lời được "bao nhiêu". Nó chưa trả lời được "có lạ không". Đó là việc của Chương 25.
