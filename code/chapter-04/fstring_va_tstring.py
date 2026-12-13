"""f-string để hiển thị; t-string (từ Python 3.14, PEP 750) để xử lý trước khi ghép.

f-string ghép ngay thành str. t-string trả về đối tượng Template giữ riêng
phần chữ và phần giá trị, để hàm xử lý (escape HTML, tham số SQL...) quyết định.
"""
from html import escape
from string.templatelib import Interpolation, Template

store, total, rate = "Hoa Mai #17", 70_000, 0.0825

print(f"{store}: {total:,} VND")
print(f"{total:>12,}|{total:<12_}|{total:^12}|")
print(f"{rate:.1%} | {rate:.3f} | {1234.5:e}")
print(f"{total=} {store!r}")                      # dấu = để gỡ lỗi
print(f"{'tháng ' + str(12):*^20}")
items = {"Sách": 45_000}
print(f"Sách: {items["Sách"]:,}")                 # cùng loại nháy lồng nhau: từ 3.12 (PEP 701)


def vnd(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + " ₫"


print(vnd(total))

# t-string: giá trị người dùng nhập có thể chứa HTML độc hại.
note = "<script>alert('hack')</script>"
template = t"<p>Ghi chú của {store}: {note}</p>"
print(type(template).__name__, template.strings)


def render_html(tpl: Template) -> str:
    parts = []
    for part in tpl:                       # duyệt xen kẽ: str và Interpolation
        if isinstance(part, Interpolation):
            parts.append(escape(str(part.value)))
        else:
            parts.append(part)
    return "".join(parts)


print(render_html(template))
print([(i.expression, i.conversion, i.format_spec) for i in template.interpolations])
