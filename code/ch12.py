# ch12.py
import argparse

def main(argv=None):
    parser = argparse.ArgumentParser(description="Minh họa CLI tổng hợp")
    parser.add_argument("--head", type=int, default=10, help="Số mục tối đa")
    args = parser.parse_args(argv)
    if args.head < 1:
        parser.error("--head phải lớn hơn 0")
    print(f"Hiển thị tối đa {args.head} mục")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
