"""Context-sensitive review hints. No external data and no prediction of truth."""

import re
from collections import Counter, defaultdict

# Multiword currencies, symbols and periods can carry scope beyond the first unit.
DETAIL = re.compile(
    r"\s*((?:ريال|دينار|درهم|جنيه|دولار|ليرة|دنانير|ريالات|دولارات)\s+"
    r"(?:سعودي|قطري|يمني|عماني|أردني|اردني|كويتي|إماراتي|مغربي|عراقي|بحريني|مصري|سوري|لبناني|أمريكي|كندي|أسترالي|تونسي|جزائري|ليبي)\w*"
    r"|د\.[أاكإبع]|ر\.[سقع]|ج\.م|صباحا?|مساءا?|ظهرا?|عصرا?|ليلا?|ص|م|am|pm)(?!\w)"
)
PERIODS = set(
    "السبت الأحد الاحد الاثنين الإثنين الثلاثاء الأربعاء الاربعاء الخميس الجمعة اليوم أمس غدا".split()
)
MEASURES = set(
    "المبيعات الإيرادات الأرباح المتابعين المشاهدات الإعجابات الطلبات العملاء الاستفسارات التفاعل الزيارات الرسائل التعليقات المبلغ السعر الخصم المدة التكلفة".split()
)
NEGATIVE = re.compile(
    r"(?<!\w)[وف]?(?:لا|لم|لن|ليس|ليست|مش|مو|ما|بدون|بلا|غير|ولا|مفيش|مافيش|ما\w+ش)(?!\w)"
)
PART = re.compile(r"[،؛,.؟!\n]+|\s+(?=و(?:ال|لم\s|ما\s|لا\s|مش\s)|لكن\s|بس\s)")
WORD = re.compile(r"[ء-يٱ-ۓ]{3,}")
PREFIX = re.compile(r"(?:^|\s)([ء-يٱ-ۓ]+)\s*[:=]?\s*$")
SUFFIX = re.compile(r"\s*(?:ل(?:ل|ـ)|من\s+ال)([ء-يٱ-ۓ]{2,})")
SKIP = set("التي الذي كانت كان فقط ولا مش غير ممكن منها هذا هاي كل".split())


def fact_hints(text, number_re, clean):
    # Compare nearby stable anchors only. Free-form nearby words can be rephrased.
    bag = Counter()
    for match in number_re.finditer(text):
        if match.lastgroup != "number":
            continue
        n = match.group()
        tail = clean(text[match.end() : match.end() + 52])
        head = clean(text[max(0, match.start() - 52) : match.start()])
        detail = DETAIL.match(tail)
        if detail:
            bag["detail", n + " " + detail[1]] += 1
        prefix = PREFIX.search(head)
        if prefix:
            label = re.sub("^و(?=ال)", "", prefix[1])
            if label in PERIODS or label in MEASURES:
                bag["context", label + " " + n] += 1
        if n.endswith(("٪", "%")):
            label = SUFFIX.match(tail)
            if label:
                bag["context", n + " " + label[1]] += 1
    return bag


def scoped_words(text):
    """Track stable words on either side of a polarity change within short clauses."""
    buckets = defaultdict(set)
    for piece in PART.split(text):
        negative = bool(NEGATIVE.search(piece))
        for word in WORD.findall(piece):
            word = re.sub("^و(?=ال)", "", word)
            if word not in SKIP and not NEGATIVE.fullmatch(word):
                buckets[word].add(negative)
    return buckets


def scope_changed(source, draft):
    if not NEGATIVE.search(source) or not NEGATIVE.search(draft):
        return False
    a, b = scoped_words(source), scoped_words(draft)
    return any(a[k].isdisjoint(b[k]) for k in a.keys() & b.keys())


def lock_hits(text, phrase):
    # Reject accidental substring matches such as a first name inside a longer name.
    left = r"(?<!\w)" if re.match(r"\w", phrase[0]) else ""
    right = r"(?!\w)" if re.match(r"\w", phrase[-1]) else ""
    if re.match("[ء-يٱ-ۓ]", phrase[0]):
        # Arabic clitics are written next to the name, e.g. بعمّان or وبعمّان.
        left += r"[وف]?[بكل]?"
    return [
        m.start(1)
        for m in re.finditer(left + "(" + re.escape(phrase) + ")" + right, text)
    ]


def associations(text, locks, number_re):
    # An explicitly locked name or handle followed by a value is a review anchor.
    # Only one nearby value within the same clause is assigned here.
    hits = [(pos, term) for term in locks for pos in lock_hits(text, term)]
    hits.extend(
        (m.start(), m.group())
        for m in number_re.finditer(text)
        if m.lastgroup == "tag" and m.group().startswith("@")
    )
    hits.sort()
    pairs = Counter()
    for i, (start, term) in enumerate(hits):
        begin = start + len(term)
        limit = min(begin + 85, hits[i + 1][0]) if i + 1 < len(hits) else begin + 85
        span = text[begin:limit]
        for m in number_re.finditer(span):
            if re.search(r"[،؛.!?؟\n]", span[: m.start()]):
                break
            if m.lastgroup == "number":
                pairs[term + " " + m.group()] += 1
                break
    return pairs
