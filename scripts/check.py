#!/usr/bin/env python3
"""Offline, read-only comparison for Arabic drafts. Python 3.9+."""

import argparse
from collections import Counter
import json
from decimal import Decimal
from pathlib import Path
from context_ar import associations, fact_hints, lock_hits, scope_changed
import re
import sys
import unicodedata

# Extract protected spans before scanning digits. An ID inside a URL belongs to the URL.
PROTECTED = re.compile(
    r"(?P<url>(?:https?://|www\.)[^\s<>\"«»،؛؟]+)"
    r"|(?P<email>(?<![\w.!#$%&\x27*+/=?^`{|}~-])[\w.!#$%&'*+/=?^`{|}~-]+@[\w-]+(?:\.[\w-]+)+)"
    r"|(?P<placeholder>\{\{[^{}\n]+\}\}|\$\{[^{}\n]+\})"
    r"|(?P<code>`[^`\n]+`)"
    r"|(?P<tag>[#@][\w\u064b-\u065f]+(?:\.[\w\u064b-\u065f]+)*)"
    r"|(?P<number>[$€£¥]?[+−-]?\d+(?:[.,٫٬:/–-]\d+)*(?:[%٪])?)",
    re.IGNORECASE,
)
QUOTED = re.compile(r'«[^»\n]+»|“[^”\n]+”|"[^"\n]+"')
UNITS = {
    "استفسار": "inquiry",
    "استفسارات": "inquiry",
    "طلبات": "order",
    "طلب": "order",
    "عملية بيع": "sale",
    "عمليات بيع": "sale",
    "مبيعات": "sale",
    "مبيعة": "sale",
    "بيعة": "sale",
    "متابع": "follower",
    "متابعين": "follower",
    "عميل": "customer",
    "عملاء": "customer",
    "زبائن": "customer",
    "زبون": "customer",
    "مشاهدة": "view",
    "مشاهدات": "view",
    "تعليق": "comment",
    "تعليقات": "comment",
    "إعجاب": "like",
    "إعجابات": "like",
    "يوم": "day",
    "أيام": "day",
    "ساعة": "hour",
    "ساعات": "hour",
    "دقيقة": "minute",
    "دقائق": "minute",
    "شهر": "month",
    "أشهر": "month",
    "سنة": "year",
    "سنوات": "year",
    "أسبوع": "week",
    "أسابيع": "week",
    "دينار": "dinar",
    "دنانير": "dinar",
    "درهم": "dirham",
    "دراهم": "dirham",
    "ريال": "riyal",
    "ريالات": "riyal",
    "جنيه": "pound",
    "دولار": "dollar",
    "دولارات": "dollar",
    "يورو": "euro",
    "usd": "usd",
    "jod": "jod",
    "sar": "sar",
    "aed": "aed",
    "eur": "eur",
    "egp": "egp",
    "%": "percent",
    "٪": "percent",
    "كيلو": "kilo",
    "كغ": "kg",
    "غرام": "gram",
    "كم": "km",
    "متر": "meter",
    "سم": "cm",
    "€": "EUR",
    "$": "dollar-sign",
    "£": "GBP",
    "¥": "yen",
    "ثانية": "second",
    "ثوان": "second",
    "ثواني": "second",
    "سنين": "year",
    "ليلة": "night",
    "ليالي": "night",
    "مليون": "million",
    "مليار": "billion",
    "ألف": "thousand",
    "آلاف": "thousand",
    "مشترك": "subscriber",
    "مشتركين": "subscriber",
}
UNIT = re.compile(
    r"\s*("
    + "|".join(map(re.escape, sorted(UNITS, key=len, reverse=True)))
    + r")(?:ا)?(?!\w)"
)
SIGNALS = {
    "negation": r"لا|لم|لن|ليس|ليست|مش|مو|ما|بدون|بلا|غير|ولا|مفيش|مافيش|ما\w+ش",
    "limited": r"لأول|للأول|للجدد|حصريا|للمرة الأولى|لأول مرة|لمرة واحدة",
    "universal": r"لكل|للجميع|دون استثناء|جميع|لجميع|لكافة|بلا استثناء|لكلّ",
    "dialect_negative": r"(?:اشتريت|دفعت|وصلت|حصلت|جربت|طلبت|عرفت|شفت|عملت|فهمت|لقيت|قدرت|رحت|بعت|قلت|كتبت|سمعت|أخدت|اخدت|اتأكدت)ش",
    "uncertainty": r"قد|ربما|ممكن|محتمل|يحتمل|تقريبا|غالبا|يمكن|بتوقع|أعتقد|أتوقع|تقديري",
    "minimum": r"يبدأ من|تبدأ من|بيبدأ من|بيبتدي من|ببدأ من|بتبدأ من|ببلش من|بتبلش من|ابتداء من|على الأقل|عالأقل|كحد أدنى",
    "maximum": r"حتى(?=\s*\d)|بحد أقصى|كحد أقصى|على الأكثر|لغاية|بحدود",
    "guarantee": r"مضمون\w*|نضمن|بضمن|يضمن|تضمن|أكيد|حتما|دائما|بالضرورة|تلقائيا|للأبد",
    "cause": r"بسبب|سبب|السبب|السبب الوحيد|نتيجة ل\w+|ضاعف\w*|أدى إلى|أدت إلى|بفضل|لأنه|لأنها",
    "after": r"بعد|بعدها",
    "during": r"خلال",
    "condition": r"إذا|بشرط|ما لم|إلا إذا|فقط|حصرا|باستثناء|إلا",
    "before": r"قبل|قبلها",
}
DIRECTION = re.compile("[\u061c\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
NAME = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z][A-Za-z0-9]*(?:[._-][A-Za-z0-9]+)*")


def clean(s):
    return "".join(
        c
        for c in unicodedata.normalize("NFC", s.lower())
        if unicodedata.category(c) != "Mn" and c != "ـ"
    )


def signal_text(text):
    # In temporal conjunctions such as قبل ما the particle does not negate.
    return re.sub(r"(?<!\w)([وف]?(?:قبل|بعد))\s+ما(?=\s)", r"\1", clean(text))


def inventory(text):
    bag = Counter()

    def extract(m):
        k, v = m.lastgroup, m.group()
        if k == "url":
            v = v.rstrip(".,;!?…")
            for start, end in [("(", ")"), ("[", "]"), ("{", "}")]:
                while v.endswith(end) and v.count(end) > v.count(start):
                    v = v[:-1]
        bag[k, v] += 1
        if k == "number":
            unit = UNIT.match(clean(text[m.end() : m.end() + 48]))
            if unit:
                bag["number_unit", v + " " + UNITS[unit[1]]] += 1
        # Retain a numeric sentinel for context such as an upper limit.
        return " 0 " if k == "number" else " "

    plain = PROTECTED.sub(extract, text)
    for k, pattern in [("quote", QUOTED), ("latin", NAME), ("direction", DIRECTION)]:
        for item in pattern.findall(text if k != "latin" else plain):
            bag[k, ascii(item) if k == "direction" else item] += 1
    bag.update(fact_hints(text, PROTECTED, clean))
    plain = signal_text(plain)
    for k, pattern in SIGNALS.items():
        # A hint only. Arabic clitics and context need a human reading.
        n = len(re.findall(r"(?<!\w)[وف]?(?:" + pattern + r")(?!\w)", plain))
        if n:
            bag["signal", k] = n
    return bag


def compare(before, after, locks=(), path="$"):
    if any(not phrase.strip() for phrase in locks):
        raise ValueError("empty lock")
    left, right = inventory(before), inventory(after)
    changes = []

    def note(kind, token, old, new):
        changes.append(dict(path=path, kind=kind, token=token, before=old, after=new))

    for key in sorted(set(left) | set(right)):
        if left[key] != right[key]:
            note(*key, left[key], right[key])

    def numbers(s):
        return [m.group() for m in PROTECTED.finditer(s) if m.lastgroup == "number"]

    if scope_changed(
        signal_text(PROTECTED.sub(" ", before)), signal_text(PROTECTED.sub(" ", after))
    ):
        changes.append(dict(path=path, kind="polarity"))
    binds = [associations(t, locks, PROTECTED) for t in (before, after)]
    for key in sorted(set(binds[0]) | set(binds[1])):
        if binds[0][key] != binds[1][key]:
            note("association", key, binds[0][key], binds[1][key])
    x, y = numbers(before), numbers(after)
    if x != y and Counter(x) == Counter(y):
        note("order", "numbers", x, y)
    if before.strip() and not after.strip():
        note("empty", "text", 1, 0)
    for phrase in locks:
        a, b = len(lock_hits(before, phrase)), len(lock_hits(after, phrase))
        if a != b or not a:
            note("lock", phrase, a, b)
    return changes


EDITABLE = re.compile(
    r"\$\.(?:post\.(?:body|hooks\[\d+\]\.text)|carousel\.(?:caption|slides\[\d+\]\.(?:title|body)))"
)


def linkedin(before, after, locks=()):
    """Only ordinary string leaves at explicit tuple paths can be edited."""
    if not isinstance(before, dict) or not isinstance(after, dict):
        raise ValueError("expected two JSON objects")
    issues = []
    pairs = []

    def visit(a, b, parts=()):
        path = "$" + "".join(
            f"[{p}]"
            if isinstance(p, int)
            else "." + p
            if re.fullmatch("[a-zA-Z_]+", p)
            else "[" + json.dumps(p, ensure_ascii=False) + "]"
            for p in parts
        )

        def diff(kind):
            issues.append(dict(path=path, kind=kind))

        if type(a) is not type(b):
            diff("type")
        elif isinstance(a, dict):
            for key in sorted(set(a) | set(b)):
                if key not in a or key not in b:
                    issues.append(dict(path=path, kind="field", token=key))
                else:
                    visit(a[key], b[key], parts + (key,))
        elif isinstance(a, list):
            if len(a) != len(b):
                diff("count")
            for i, (one, two) in enumerate(zip(a, b)):
                visit(one, two, parts + (i,))
        elif isinstance(a, str) and EDITABLE.fullmatch(path):
            pairs.append((path, a, b))
            issues.extend(
                compare(
                    a, b, [x for x in locks if lock_hits(a, x) or lock_hits(b, x)], path
                )
            )
        elif a != b:
            diff("protected")

    visit(before, after)
    if not pairs and not issues:
        raise ValueError("no supported draft text fields")
    for phrase in locks:
        if not any(lock_hits(a, phrase) for _, a, _ in pairs):
            issues.append(dict(path="$", kind="unknown_lock", token=phrase))
    if not issues and not any(a.strip() for _, a, _ in pairs):
        raise ValueError("empty source draft")
    # Flag exact moves, even when two unnumbered items have identical metadata.
    prior = {a for _, a, _ in pairs if a.strip()}
    for path, a, b in pairs:
        if a != b and b in prior:
            issues.append(dict(path=path, kind="possible_move"))
    return issues


def unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate JSON key")
        obj[k] = v
    return obj


def invalid(_):
    raise ValueError("non-standard JSON number")


LABELS = {
    "negation": "النفي",
    "detail": "وصف الرقم أو توقيته",
    "polarity": "تغيّر موضع النفي المحتمل",
    "association": "ربط الاسم بالرقم",
    "limited": "تقييد العرض",
    "universal": "تعميم العرض",
    "dialect_negative": "نفي محكي",
    "context": "سياق الرقم",
    "uncertainty": "الاحتمال",
    "minimum": "الحد الأدنى",
    "maximum": "الحد الأعلى",
    "guarantee": "وعد أو ضمان",
    "cause": "تفسير السبب",
    "condition": "شرط",
    "before": "قبل",
    "after": "بعد",
    "during": "خلال",
    "field": "حقل تغيّر",
    "type": "تغيّر نوع القيمة",
    "protected": "قيمة محمية",
    "count": "عدد العناصر",
    "order": "ترتيب",
    "numbers": "الأرقام",
    "empty": "نص محذوف",
    "lock": "عبارة محمية",
    "unknown_lock": "عبارة مفقودة بالأصل",
    "signal": "إشارة لغوية",
    "quote": "اقتباس",
    "code": "رمز برمجي",
    "possible_move": "احتمال تبديل نصوص",
    "number_unit": "رقم ووحدته",
    "number": "رقم",
    "direction": "تنسيق خفي",
    "latin": "لفظ لاتيني",
    "url": "رابط",
    "email": "بريد",
    "tag": "وسم أو معرّف",
    "placeholder": "حقل مؤقت",
}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("--lock", action="append", default=[])
    ap.add_argument("--linkedin", action="store_true")
    ap.add_argument("--json", action="store_true")
    opt = ap.parse_args()
    try:
        if any(not s.strip() for s in opt.lock):
            raise ValueError("empty lock")
        a, b = [p.read_text(encoding="utf-8") for p in (opt.before, opt.after)]
        if not a.strip():
            raise ValueError("empty source")
        if opt.linkedin:
            docs = [
                json.loads(
                    s,
                    object_pairs_hook=unique,
                    parse_constant=invalid,
                    parse_float=Decimal,
                )
                for s in (a, b)
            ]
            issues = linkedin(*docs, locks=opt.lock)
        else:
            issues = compare(a, b, opt.lock)
    except (OSError, ValueError, RecursionError) as exc:
        print("Cannot compare:", exc, file=sys.stderr)
        return 2
    if opt.json:
        print(
            json.dumps(
                dict(review=bool(issues), changes=issues), ensure_ascii=False, indent=2
            )
        )
    else:
        print(
            "في فروق بدها مراجعة"
            if issues
            else "ما ظهر فرق بالفحوص الآلية. راجع المعنى يدوياً."
        )
        for entry in issues:
            print(
                entry["path"],
                LABELS.get(entry["kind"], entry["kind"]),
                LABELS.get(entry.get("token"), entry.get("token"))
                if entry["kind"] in ("signal", "order")
                else json.dumps(entry.get("token", ""), ensure_ascii=False),
                str(entry["before"]) + " → " + str(entry["after"])
                if "before" in entry
                else "",
            )
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
