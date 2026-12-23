#!/usr/bin/env python3
"""Small offline writing-sample summary. No raw sentences, open vocabulary or identity scores."""

import argparse
import json
import re
import statistics
import sys
from pathlib import Path
from collections import Counter
from check import PROTECTED, clean

# Evidence of wording, never a dialect classifier. Do not export free-form names.
TERMS = frozenset(
    """أنا إحنا احنا نحنا نحن حنا انت إنت أنت أنتم إنتو انتوا شو شنو وش إيش ايش إيه ايه
ليش كيف ليه إمتى متى وين فين هسا هلق هلأ الحين دلوقتي الآن لسه لسا لسّا مش مو مشان
عشان علشان لأن بس لكن برضه كمان كذلك أيضا هيك كده كذا جدا كتير كثير مرة هاي هاد هذي هيدا هذا هذه
اللي يلي الذي التي قبل بعد لو إذا اذا لما عندما يعني جرب جرّب جربوا شوف شوفوا خلينا بدي بدك
عايز عايزة أبغى أبي ابغى أريد سوف رح راح يمكن ممكن صار طلع حطيت مباشرة فعلا""".split()
)
TERMS = frozenset(clean(x) for x in TERMS)
ARABIC = re.compile(r"[ء-يٱ-ۓ]+")
TOKEN = re.compile(r"[ء-يٱ-ۓ]+|[A-Za-z]+|\d+")


def summary(text):
    text = clean(PROTECTED.sub(" ", text))
    if not ARABIC.search(text):
        raise ValueError("provide Arabic writing in each sample")
    units = [
        TOKEN.findall(part) for part in re.split(r"[؟?!…\n]+|(?<!\d)\.|\.(?!\d)", text)
    ]
    sizes = [len(words) for words in units if words]
    words = Counter(w for w in ARABIC.findall(text) if w in TERMS)
    return dict(
        words=sum(sizes),
        segments=len(sizes),
        median_segment_words=statistics.median(sizes),
        questions=len(re.findall(r"[؟?]+", text)),
        latin_terms=len(re.findall("[a-z]+", text)),
        markers=dict(sorted(words.items())),
    )


def sample_overlap(samples, source, draft):
    """Report counts only. The writer must decide whether a match is intentional."""

    def features(text):
        # Keep literal identifiers private. A repeated digit from the source is not new.
        protected = {(m.lastgroup, m.group()) for m in PROTECTED.finditer(text)}
        words = ARABIC.findall(clean(PROTECTED.sub(" ", text)))
        runs = {tuple(words[i : i + 5]) for i in range(len(words) - 4)}
        return protected, runs

    old_ids, old_runs = features(source)
    new_ids, new_runs = features(draft)
    matches = []
    for i, s in enumerate(samples, 1):
        ids, runs = features(s)
        copied = (new_ids - old_ids) & ids
        windows = (new_runs - old_runs) & runs
        if copied or windows:
            matches.append(
                dict(
                    sample=i,
                    protected_counts=dict(Counter(k for k, _ in sorted(copied))),
                    five_word_windows=len(windows),
                )
            )
    return matches


def profile(samples, draft=None, source=None):
    if not samples:
        raise ValueError("no samples")
    if source is not None and (not source.strip() or draft is None):
        raise ValueError("provide a nonempty source and draft together")
    distinct = list(dict.fromkeys(" ".join(s.split()) for s in samples))
    rows = [summary(s) for s in distinct]
    shared = Counter(k for r in rows for k in r["markers"])
    medians = [r["median_segment_words"] for r in rows]
    common = {k: shared[k] for k in sorted(shared) if shared[k] >= 2}
    result = dict(
        samples=len(rows),
        duplicates_ignored=len(samples) - len(rows),
        segments=sum(r["segments"] for r in rows),
        sample_median_range=[min(medians), max(medians)],
        repeated_in_samples=common,
        samples_with_questions=sum(bool(r["questions"]) for r in rows),
        samples_with_latin_terms=sum(bool(r["latin_terms"]) for r in rows),
    )
    if draft is not None:
        row = summary(draft)
        result["draft"] = row
        result["shared_markers"] = sorted(set(common) & set(row["markers"]))
    if source is not None:
        result["review_overlap"] = sample_overlap(samples, source, draft)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path, nargs="+")
    parser.add_argument("--draft", type=Path)
    parser.add_argument(
        "--source", type=Path, help="Original draft before editing. Requires --draft."
    )
    parser.add_argument("--json", action="store_true")
    opts = parser.parse_args()
    try:
        texts = [p.read_text(encoding="utf-8") for p in opts.samples]
        draft = opts.draft.read_text(encoding="utf-8") if opts.draft else None
        src = opts.source.read_text(encoding="utf-8") if opts.source else None
        info = profile(texts, draft, src)
    except (OSError, ValueError) as ex:
        print("Cannot build profile:", ex, file=sys.stderr)
        return 2
    if opts.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print("عدد العيّنات المختلفة", info["samples"])
        if info["duplicates_ignored"]:
            print("تجاهلنا نسخاً متكررة", info["duplicates_ignored"])
        print("مدى الوسيط التقريبي لطول الجملة بالكلمات", *info["sample_median_range"])
        print("عيّنات فيها سؤال", info["samples_with_questions"])
        print("عيّنات فيها كلمات لاتينية", info["samples_with_latin_terms"])
        print("كلمات من القائمة تكرّرت بأكثر من عيّنة")
        for k, v in info["repeated_in_samples"].items():
            print(k, v)
        if draft is not None:
            print("وسيط الطول بالمسودة", info["draft"]["median_segment_words"])
            print(
                "كلمات مشتركة مع المسودة",
                "، ".join(info["shared_markers"]) or "لا يوجد",
            )
        if not info["repeated_in_samples"]:
            print("ما ظهرت مفردات مشتركة من القائمة. لا تفترض بصمة ثابتة.")
        if src is not None:
            for match in info["review_overlap"]:
                print(
                    "راجع التشابه مع العينة",
                    match["sample"],
                    "مقاطع من خمس كلمات",
                    match["five_word_windows"],
                    "عناصر محمية",
                    sum(match["protected_counts"].values()),
                )
            if not info["review_overlap"]:
                print("ما ظهر نقل حرفي ضمن الفحص. راجع أسماء الأشخاص والوقائع يدوياً.")
        print("اقرأ الكلمات بسياقها. الأرقام وصف للعينة فقط.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
