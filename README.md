# Lập trình Python — Từ cơ bản đến chuyên sâu

Sách tiếng Việt dạy Python từ dòng lệnh đầu tiên tới cấp chuyên gia: mô hình dữ liệu, decorator, descriptor và metaclass, **bên trong CPython** (bytecode, đếm tham chiếu, GC, interpreter chuyên biệt hóa, JIT), **đồng thời** (thread, process, free-threading, subinterpreter, asyncio), **tối ưu hiệu năng** có đo đạc, đóng gói và phát hành, dịch vụ web, phân tích dữ liệu, và **Python trong kỷ nguyên AI**, gồm cả cách một AI agent sinh và chạy code Python an toàn.

Sách viết theo lối kể chuyện. Một nhóm kỹ sư (hư cấu) ở startup "Sổ nhỏ" đưa một script cộng doanh thu từ file CSV thành sản phẩm chạy cho 38 cửa hàng. Trên đường đi, họ gặp lỗi tiếng Việt NFC/NFD, tiền tính sai vì `float`, báo cáo chạy mất 40 phút, và một trợ lý AI tự viết code.

**Tác giả**: Tommy Pham.

- **Đọc online**: https://phamtuanchip.github.io/python_book/
- **Tải PDF** (sinh lại mỗi lần phát hành): https://github.com/phamtuanchip/python_book/releases/latest/download/lap-trinh-python.pdf
- **Phiên bản Python**: 3.15.2 (3.15.0 phát hành ngày 09/10/2026), khóa trong [`code/.python-version`](code/.python-version) và [`code/uv.lock`](code/uv.lock)

## Nội dung (30 chương, 6 phần)

| Phần | Chương |
|------|--------|
| 1. Nền tảng | 1 Vì sao Python · 2 Cài đặt, uv, môi trường · 3 Tên, đối tượng và kiểu · 4 Chuỗi, Unicode, bytes, f-string/t-string · 5 Điều khiển luồng & `match` · 6 Cấu trúc dữ liệu & `frozendict` · 7 Hàm, scope, closure |
| 2. Trung cấp | 8 Module, package, `lazy import` · 9 Lớp và đối tượng · 10 Ngoại lệ & logging · 11 Iterator & generator · 12 Tệp và dữ liệu (pathlib, CSV, JSON, TOML, zstd) · 13 Kiểm thử với pytest · 14 Type hints |
| 3. Chuyên sâu | 15 Mô hình dữ liệu Python · 16 Decorator & context manager · 17 Descriptor & metaclass · 18 Bên trong CPython · 19 Thread, process, free-threading · 20 asyncio · 21 Hiệu năng |
| 4. Thực chiến | 22 SQLite & giao dịch · 23 CLI & đóng gói · 24 Dịch vụ web · 25 Phân tích dữ liệu · 26 Dự án Sổ nhỏ hoàn chỉnh |
| 5. Python và AI | 27 Python trong kỷ nguyên AI · 28 AI agent sinh và chạy code Python · 29 Chất lượng mã & CI |
| 6. Một năm sau | 30 Một năm sau, lộ trình & cheat sheet Python 3.15 |

Mỗi chương gồm: **Mục tiêu → Câu chuyện → Kiến thức → Ví dụ chạy được → Góc chuyên sâu → Lỗi thường gặp → Bài tập → Tóm tắt**.

## Code mẫu

`code/` là một project uv. Mỗi chương có thư mục `code/chapter-NN/`, mỗi ví dụ là một file `.py`. Tất cả ví dụ:
- chạy được trên Python 3.15 và chỉ cần thư viện chuẩn, numpy và pytest;
- được chèn nguyên văn vào sách bằng placeholder, không dán tay;
- có **output thật** trong `code/chapter-NN/out/*.txt`, sinh bởi `tools/verify.py`. Output được ghi trên máy tác giả (Windows 11). Số đo hiệu năng được in dưới dạng tỉ lệ.

```bash
cd code
uv sync                                   # cài Python 3.15 + numpy + pytest vào code/.venv
uv run python chapter-04/<ten_vi_du>.py   # chạy một ví dụ
uv run pytest                             # chạy toàn bộ test
```

## Cấu trúc repo

```
python_book/
├── manuscript/              # nguồn sách (Markdown + front-matter), mỗi phần một thư mục
├── code/                    # project uv: chapter-NN/ (ví dụ + out/), data/, pyproject.toml, uv.lock
├── assets/images/           # sơ đồ SVG
├── templates/               # book.css (HTML), print.css (PDF)
├── tools/build.js           # node tools/build.js check|html|pdf|all
├── tools/verify.py          # chạy mọi ví dụ + pytest, ghi output thật
├── prompts/                 # system prompt (phiên bản, dàn ý, mạch truyện) + khung chương
├── blog/                    # bài giới thiệu tiếng Anh
├── .claude/                 # agent "tac-gia-sach-python" + skill "viet-sach-lap-trinh"
└── .github/workflows/
    ├── ci.yml               # chạy mọi ví dụ + pytest trên Python 3.15
    ├── pages.yml            # push main -> build HTML -> GitHub Pages
    └── release.yml          # push tag v* -> build PDF -> gắn vào GitHub Release
```

## Build sách

Yêu cầu: Node 18+, [uv](https://docs.astral.sh/uv/), Chrome hoặc Edge (hoặc đặt `CHROME_PATH`).

```bash
npm install
npm run verify        # chạy mọi ví dụ + pytest, cập nhật code/chapter-*/out/
npm run check         # kiểm tra nguồn: số chương liên tục, file code tồn tại, fence có ngôn ngữ
npm run build:html    # -> dist/
npm run build:pdf     # -> formats/lap-trinh-python.pdf
```

## Phát hành

```bash
git tag v0.2.0 && git push origin v0.2.0
```
Workflow `release.yml` dựng lại PDF, ghi số phiên bản lên bìa, rồi gắn file vào GitHub Release. Link "Tải PDF" trên site luôn trỏ tới bản mới nhất.

## Viết tiếp cùng AI

Repo có agent Claude Code `tac-gia-sach-python` (`.claude/agents/`) và skill `viet-sach-lap-trinh` (`.claude/skills/`). Quy trình: tra tính năng Python mới nhất, viết và chạy code trước bằng `npm run verify`, viết chương với placeholder `{{py:...}}`/`{{out:...}}`, rồi chạy `npm run check && npm run build:html`.

## Tiến độ

- [x] v0.1 (12/2026): 16 chương ngắn, một file Markdown.
- [x] v0.2.0: viết lại toàn bộ thành 30 chương, lời tựa và 6 trang mở đầu phần, theo lối kể chuyện, cho Python 3.15; mọi ví dụ chạy thật, có output đã lưu; HTML + PDF.
- [x] v0.2.1: sửa chữ `<tmp>` bị nuốt trong thông báo lỗi ở Chương 8.
- [ ] Rà soát số liệu, mốc thời gian ở Chương 1 và Phần 5 với nguồn gốc trước mỗi lần phát hành lớn.
- [ ] Chạy lại phần free-threading/JIT trên bản build có hỗ trợ (`python3.15t`, bản có JIT).
- [ ] EPUB.

## Giấy phép

Code: MIT (xem [LICENSE](LICENSE)). Nội dung sách: © Tommy Pham, đọc miễn phí online; vui lòng ghi nguồn khi trích dẫn.
