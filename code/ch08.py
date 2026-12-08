# ch08.py
def parse_count(raw: str, line: int) -> int:
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Dòng {line}: cần số nguyên") from exc

try:
    parse_count("", 3)
except ValueError as exc:
    print(exc)
