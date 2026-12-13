---
name: viet-sach-lap-trinh
description: Viết sách lập trình tiếng Việt (Python, Rust, C, C++, Java, Node, Go...) theo pipeline chuẩn của anh Tuân — manuscript Markdown theo chương, code mẫu chạy thật và output ghi tự động, HTML lên GitHub Pages, PDF sinh lại mỗi khi tag release. Dùng khi viết/sửa/duyệt một chương, thêm ví dụ code, dựng repo sách mới, hoặc cập nhật sách theo phiên bản ngôn ngữ mới.
---

# Skill: viết sách lập trình

Áp dụng cho mọi repo `*_book` của anh Tuân (python_book, rust_book, cpp_book, java_book...). Mẫu chuẩn: `rust_book` và `python_book`. Tác giả ghi trên sách: **Tommy Pham**.

## 1. Cấu trúc repo chuẩn

```
<lang>_book/
├── manuscript/00-front-matter/00-loi-tua.md
├── manuscript/partN-<ten>/00-mo-dau.md        # trang mở đầu phần (front-matter: intro: true)
├── manuscript/partN-<ten>/chNN-<slug>.md      # chương, front-matter: chapter, title, part, code
├── code/chapter-NN/...                        # ví dụ CHẠY ĐƯỢC; output thật ở code/chapter-NN/out/<ten>.txt
├── assets/images/*.svg                        # hình minh họa (SVG tự vẽ, có chữ tiếng Việt)
├── templates/book.css, print.css              # CSS HTML + riêng PDF
├── tools/build.js                             # node tools/build.js check|html|pdf|all
├── tools/verify.(js|py)                       # chạy mọi ví dụ, ghi output thật
├── prompts/system.md                          # phiên bản ngôn ngữ, dàn ý, mạch truyện, quy ước riêng của sách
├── blog/medium-intro-en.md                    # bài giới thiệu tiếng Anh
├── metadata.yaml                              # title, subtitle, author, language: vi, version
└── .github/workflows/ ci.yml, pages.yml (push main → Pages), release.yml (tag v* → PDF → GitHub Release)
```

Số chương liên tục; `npm run check` bắt lỗi số chương, file code thiếu, code fence không khai báo ngôn ngữ.

## 2. Khung một chương

**Mục tiêu → Câu chuyện → Kiến thức (mục đánh số `### 1.`, `### 2.`...) → Ví dụ chạy được (xen trong Kiến thức) → Góc chuyên sâu → Lỗi thường gặp → Bài tập → Tóm tắt.**

- Mỗi khái niệm: *vì sao cần* → *cách dùng* → *điều gì xảy ra bên dưới* → *khi nào không nên dùng*.
- **Lối viết kể chuyện, không phải tài liệu tra cứu**: mỗi chương **3.000–5.000 từ** văn xuôi liền mạch. Phần "Câu chuyện" là một cảnh cụ thể (nhân vật, thời điểm, sự cố, đối thoại ngắn) nối với mạch truyện xuyên suốt trong `prompts/system.md`. Phần Kiến thức giải thích bằng đoạn văn; gạch đầu dòng chỉ dùng cho liệt kê thật sự. Nhân vật hư cấu được tuyên bố hư cấu ở lời tựa; không gán lời nói hư cấu cho người thật.
- **Góc chuyên sâu** là thứ làm sách khác tài liệu mạng: đi xuống một tầng (bytecode, cấu trúc dữ liệu trong runtime, chi phí bộ nhớ, độ phức tạp, đường đi của một lời gọi), kèm ví dụ đo được.
- Bài tập: 4–6 bài, tăng dần độ khó, có ít nhất một bài "thử thách"; gợi ý lời giải ngắn ở cuối chương hoặc phụ lục.
- Hình: khi một khái niệm có cấu trúc không gian (bộ nhớ, luồng, kiến trúc), vẽ sơ đồ ASCII trong ```` ```text ```` hoặc SVG trong `assets/images/` và chèn bằng `![mô tả](assets/images/x.svg)`.
- Bảng so sánh khi có ≥3 lựa chọn (vd. thread vs process vs asyncio).
- Callout bằng blockquote: `> **Lưu ý:** ...`, `> **Mới trong Python 3.15:** ...`, `> **Góc AI:** ...`.

## 3. Quy tắc nội dung

- Tiếng Việt tự nhiên, xưng "chúng ta", câu ngắn; giữ thuật ngữ tiếng Anh (closure, decorator, GIL, event loop...) và giải thích lần đầu xuất hiện.
- Không văn sáo rỗng ("trong thế giới công nghệ ngày nay...", "hãy cùng khám phá...").
- **Không bịa**: API, tên hàm, phiên bản, PEP, số liệu benchmark, tên công ty/dự án. Số liệu phải kèm nguồn (link) và ghi rõ "theo X công bố". Không chắc → kiểm tra bằng cách chạy code / tra tài liệu chính thức, hoặc bỏ. Tính năng mới phải ghi "(từ Python 3.xx)" / "(PEP NNN)".
- Phiên bản ngôn ngữ mới nhất: tra trang chính thức trước khi viết (Python: https://docs.python.org/3/whatsnew/ ; Rust: https://blog.rust-lang.org/releases/latest).
- Mọi code fence khai báo ngôn ngữ (`python`, `pycon`, `bash`, `powershell`, `toml`, `text`, `json`, `sql`).
- Không lộ thông tin cá nhân ngoài tên tác giả trong metadata.

## 4. Quy tắc code mẫu

- **Không dán code/output chạy được bằng tay**: dùng placeholder, build chèn file thật.
  - Python: `{{py:chapter-NN/<ten>}}` (→ `code/chapter-NN/<ten>.py`), `{{out:chapter-NN/<ten>}}`, file khác `{{code:chapter-NN/<duong-dan>}}`.
  - Rust: `{{bin:chapter-NN/<ten>}}`, `{{out:...}}`, `{{code:...}}`.
- Đoạn code ngắn minh họa cú pháp (≤ 8 dòng) hoặc phiên REPL (` ```pycon `) được viết trực tiếp, nhưng phải đúng — tự chạy thử trước.
- Mỗi ví dụ một ý, 15–80 dòng, có docstring đầu file nói ví dụ minh họa điều gì; chú thích tiếng Việt có dấu.
- Output tất định: seed cố định cho random, không in thời gian/đường dẫn tuyệt đối/địa chỉ bộ nhớ (`id()`); số đo hiệu năng thì in **tỉ lệ** hoặc làm tròn, và văn bản nói rõ "trên máy tác giả".
- Ví dụ cần phần cứng/dịch vụ ngoài (GPU, API key, mạng): code minh họa chỉ kiểm cú pháp (`# verify: skip-run`), ghi rõ yêu cầu; không đưa output tự bịa vào sách.
- Sau khi viết code: chạy verify cho chương đó tới khi sạch.

## 5. Quy trình

1. Đọc `prompts/system.md` + chương trước/sau để giữ mạch truyện và tránh lặp.
2. Viết code mẫu trước → verify chương đó.
3. Viết chương, chèn code bằng placeholder; đọc lại output thật và viết lời bình khớp với output.
4. `npm run check && npm run build:html` → xem `dist/`; `npm run build:pdf` khi cần.
5. Cập nhật mục Tiến độ trong README.
6. Phát hành: `git tag vX.Y.Z && git push origin vX.Y.Z` → release.yml sinh PDF gắn vào GitHub Release; Pages tự deploy khi push main.

## 6. Checklist duyệt chương

- [ ] Đúng kỹ thuật với phiên bản đã nêu; mọi API tồn tại (đã chạy thử).
- [ ] Ví dụ chạy được, output thật, lời bình khớp output.
- [ ] Đủ 8 mục khung; 3.000–5.000 từ; có Góc chuyên sâu thật sự "chuyên sâu".
- [ ] Số liệu có nguồn; có nêu mặt trái/giới hạn.
- [ ] Bài tập + tóm tắt; liên kết sang chương liên quan ("xem Chương N").
- [ ] Mạch truyện nhất quán với `prompts/system.md`.
