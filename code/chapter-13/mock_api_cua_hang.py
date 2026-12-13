"""unittest.mock: Mock, return_value, side_effect, kiểm tra lời gọi, autospec và patch."""
from unittest import mock

import _bao_cao_ch13 as bc


class ClientThat:
    """Client HTTP thật (ở đây chỉ là khung) — test không được gọi mạng thật."""
    def get_json(self, url: str) -> dict:
        raise RuntimeError("không có mạng trong lúc test!")


# 1) Mock trơn: thuộc tính nào cũng "có", lời gọi nào cũng được ghi lại.
m = mock.Mock()
m.get_json.return_value = {"total": 45000}
print("1.", bc.tong_cac_cua_hang(m, [1, 2, 3]))
print("   số lần gọi:", m.get_json.call_count)
print("   các lời gọi:", ", ".join(str(c) for c in m.get_json.call_args_list))

# 2) side_effect: danh sách giá trị lần lượt, hoặc một ngoại lệ.
m.get_json.side_effect = [{"total": 1}, TimeoutError("cửa hàng 17 không trả lời")]
try:
    bc.tong_cac_cua_hang(m, [1, 17])
except TimeoutError as e:
    print("2. bắt được:", e)

# 3) Mock trơn quá dễ dãi: gõ sai tên phương thức vẫn "chạy".
print("3. gọi tên sai trên Mock trơn:", type(m.get_jsn("x")).__name__)

# 4) create_autospec: mock theo đúng chữ ký lớp thật -> tên sai, sai tham số đều lỗi.
spec = mock.create_autospec(ClientThat, instance=True)
for thu in (lambda: spec.get_jsn("x"), lambda: spec.get_json()):
    try:
        thu()
    except (AttributeError, TypeError) as e:
        print("4.", type(e).__name__ + ":", str(e).splitlines()[0])

# 5) patch: tạm thay một tên trong module, tự trả lại khi ra khỏi khối with.
import datetime as dt
with mock.patch.object(bc, "_hom_nay", return_value=dt.date(2026, 9, 1)):
    print("5.", bc.bao_cao([]).strip())
print("   sau with, _hom_nay là hàm thật:", bc._hom_nay.__name__ == "_hom_nay")
