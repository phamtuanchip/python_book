# so-nho

Gói hoàn chỉnh của Chương 26 (sách *Lập trình Python — Từ cơ bản đến chuyên sâu*).
Dữ liệu, công ty và nhân vật đều hư cấu.

```bash
uv run pytest                       # chạy test
uv build                            # ra dist/so_nho-1.0.0-py3-none-any.whl và .tar.gz
so-nho --db so_nho.sqlite3 nhap --cua-hang HM01 sales.csv
so-nho --db so_nho.sqlite3 bao-cao 2026-12
so-nho --db so_nho.sqlite3 phuc-vu --cong 8000   # API chỉ đọc trên 127.0.0.1
```
