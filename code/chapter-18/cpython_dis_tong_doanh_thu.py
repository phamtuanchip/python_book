"""Đọc bytecode của một hàm thật bằng dis, và xem code object chứa gì.

Hàm tong_doanh_thu là phiên bản rút gọn của script đầu tiên của Lan.
"""
import dis


def tong_doanh_thu(dong: list[tuple[str, int]], nguong: int) -> int:
    tong = 0
    for ma, tien in dong:
        if tien >= nguong:
            tong += tien
    return tong


print(f"Python biên dịch hàm thành code object: {type(tong_doanh_thu.__code__).__name__}")
co = tong_doanh_thu.__code__
print("co_varnames  :", co.co_varnames)      # biến cục bộ (tham số đứng đầu)
print("co_argcount  :", co.co_argcount)
print("co_consts    :", co.co_consts)        # hằng số dùng trong thân hàm
print("co_stacksize :", co.co_stacksize)     # độ sâu tối đa của stack giá trị
print("số byte trong co_code:", len(co.co_code), "(mỗi lệnh 2 byte + ô cache)")
print()
dis.dis(tong_doanh_thu)

# Đếm opcode: vòng for dùng FOR_ITER, phép so sánh COMPARE_OP, += là BINARY_OP.
ten = [ins.opname for ins in dis.get_instructions(tong_doanh_thu)]
print()
print("tổng số lệnh:", len(ten))
for op in ("FOR_ITER", "UNPACK_SEQUENCE", "COMPARE_OP", "BINARY_OP"):
    print(f"  {op:<16} xuất hiện {ten.count(op)} lần")
