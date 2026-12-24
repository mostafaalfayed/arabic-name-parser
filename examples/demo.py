"""أمثلة سريعة على تحليل الأسماء العربية."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from arabic_names import format_name, parse_name, unique_names

names = [
    "د. عبد الرحمن محمد علي",
    "أحمد محمد علي",
    "م. نور الدين حسن",
    "أبو بكر الصديق",
    "سارة فؤاد",
    "أحمد بن محمد علي",
]

print(f"{'الاسم':<26} {'اللقب':<8} {'الأول':<12} {'الأب':<8} {'العائلة':<10}")
for name in names:
    parts = parse_name(name)
    print(f"{name:<26} {parts.honorific or '-':<8} {parts.first or '-':<12} "
          f"{parts.father or '-':<8} {parts.family or '-':<10}")

print()
print("مفاتيح المقارنة:")
for name in ("أحمد محمد علي", "احمد محمد علي", "أحمد  محمد  علي"):
    print(f"  {name:<20} -> {parse_name(name).key}")

print()
print("اسم مختصر:", format_name(parse_name("د. أحمد محمد علي"), "short"))
print("ترتيب أبجدي:", [format_name(parse_name(n), "short") for n in
                       sorted(["أحمد محمد", "سارة فؤاد", "أحمد الحسن"],
                              key=lambda item: parse_name(item).sort_key)])
print("بدون تكرار:", unique_names(["أحمد محمد علي", "احمد محمد علي", "سارة فؤاد"]))
