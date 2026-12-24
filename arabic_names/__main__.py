"""سطر الأوامر: python -m arabic_names"""

import argparse
import json
import sys

from . import format_name, parse_name, unique_names


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="arabic_names",
        description="تحليل الأسماء العربية: لقب، اسم أول، اسم أب، اسم عائلة",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("parse", help="تحليل اسم أو أكتر")
    p.add_argument("names", nargs="+")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("key", help="المفتاح الموحّد للاسم (للمقارنة ومنع التكرار)")
    p.add_argument("names", nargs="+")

    p = sub.add_parser("sort", help="ترتيب أسماء أبجديًا باسم العائلة")
    p.add_argument("names", nargs="*", help="لو مفيش أسماء، بيقرأ من المدخلات سطر لكل اسم")

    p = sub.add_parser("unique", help="إزالة الأسماء المكررة")
    p.add_argument("names", nargs="*")

    p = sub.add_parser("short", help="اسم مختصر: الأول + العائلة")
    p.add_argument("names", nargs="+")

    args = parser.parse_args(argv)

    def read_names(given):
        if given:
            return list(given)
        return [line.strip() for line in sys.stdin if line.strip()]

    if args.command == "parse":
        if args.json:
            print(json.dumps([parse_name(name).as_dict() for name in args.names],
                             ensure_ascii=False, indent=2))
            return 0
        for name in args.names:
            parts = parse_name(name)
            print(f"الاسم      : {parts.full}")
            print(f"اللقب      : {parts.honorific or '-'}")
            print(f"الاسم الأول: {parts.first or '-'}{'  (مركب)' if parts.compound else ''}")
            print(f"اسم الأب   : {parts.father or '-'}")
            print(f"العائلة    : {parts.family or '-'}")
            if parts.extra:
                print(f"أسماء زيادة: {'، '.join(parts.extra)}")
            print(f"مفتاح      : {parts.key}")
            print()
        return 0

    if args.command == "key":
        for name in args.names:
            print(parse_name(name).key)
        return 0

    if args.command == "sort":
        names = read_names(args.names)
        for name in sorted(names, key=lambda item: parse_name(item).sort_key):
            print(name)
        return 0

    if args.command == "unique":
        for name in unique_names(read_names(args.names)):
            print(name)
        return 0

    if args.command == "short":
        for name in args.names:
            print(format_name(parse_name(name), "short"))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
