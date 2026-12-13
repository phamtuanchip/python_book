"""logging cho lượt nhập 38 cửa hàng: logger theo module, mức độ,
handler/formatter, logger.exception kèm traceback, và extra.

Formatter cố ý không in thời gian để output tất định; trong production
hãy thêm %(asctime)s.
"""
import logging
import logging.config
import sys
from datetime import date

logging.config.dictConfig({
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "ngan": {"format": "%(levelname)-7s %(name)s [CH%(cua_hang)s] %(message)s",
                 "defaults": {"cua_hang": "--"}},
    },
    "handlers": {
        "man_hinh": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout",
                     "formatter": "ngan", "level": "INFO"},
    },
    "loggers": {"sonho": {"level": "DEBUG", "handlers": ["man_hinh"]}},
})

log = logging.getLogger("sonho.nhap")  # thường viết getLogger(__name__)

CUA_HANG = {3: ["2026-02-10"], 17: ["2026-02-11", "2026-02-31"], 21: []}


def nhap_cua_hang(ma: int, ngay_list: list[str]) -> int:
    ngu_canh = {"cua_hang": ma}
    log.debug("bắt đầu, %d dòng", len(ngay_list), extra=ngu_canh)  # dưới INFO: không in
    if not ngay_list:
        log.warning("file rỗng, bỏ qua", extra=ngu_canh)
        return 0
    for i, ngay in enumerate(ngay_list, start=2):
        try:
            date.fromisoformat(ngay)
        except ValueError:
            log.exception("dòng %d: ngày %r không hợp lệ", i, ngay, extra=ngu_canh)
            raise
    log.info("đã nhập %d giao dịch", len(ngay_list), extra=ngu_canh)
    return len(ngay_list)


that_bai = []
for ma, ds in CUA_HANG.items():
    try:
        nhap_cua_hang(ma, ds)
    except ValueError:
        that_bai.append(ma)
log.info("xong: %d/%d cửa hàng, lỗi: %s", len(CUA_HANG) - len(that_bai), len(CUA_HANG), that_bai)

# Tham số %-style được định dạng LƯỜI: chỉ khi bản ghi thật sự được in.
class Dat:
    def __str__(self):
        print("  (Dat.__str__ bị gọi)")
        return "dat"

log.debug("không in nên không định dạng: %s", Dat())
log.info("có in nên định dạng: %s", Dat())
print("logger cha của sonho.nhap:", log.parent.name, "| hiệu lực:", logging.getLevelName(log.getEffectiveLevel()))
