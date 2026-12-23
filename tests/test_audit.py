"""Regression tests for meaning, source separation and protected fields."""

from pathlib import Path
import unittest
import json
import sys
import copy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check import compare, linkedin  # noqa: E402
from voice import profile  # noqa: E402


class ReviewCases(unittest.TestCase):
    def test_paired_drafts(self):
        data = json.loads((ROOT / "tests" / "cases.json").read_text(encoding="utf-8"))
        for row in data:
            with self.subTest(name=row["name"]):
                found = compare(row["src"], row["out"], row["locks"])
                self.assertEqual(bool(found), row["expected"], found)

    def test_protected_context(self):
        pairs = [
            ("@lina ٢ طلبات. @leen ٣ طلبات", "@leen ٢ طلبات. @lina ٣ طلبات", []),
            (
                "لينا عليها ٢٢ دينار، فرح عليها ٧",
                "فرح عليها ٢٢ دينار، لينا عليها ٧",
                ["لينا", "فرح"],
            ),
            ("حجز الاثنين ٨ مساءً", "حجز الاثنين ٨ صباحاً", []),
            ("البضاعة وصلت. الطلب ما اكتمل.", "البضاعة ما وصلت. الطلب اكتمل.", []),
            (
                "الخدمة غير متاحة. التجربة متاحة.",
                "الخدمة متاحة. التجربة غير متاحة.",
                [],
            ),
            ("التجربة مجانية للجدد", "التجربة مجانية للجميع", []),
            ("سعر ١٠٠ دينار كويتي", "سعر ١٠٠ دينار أردني", []),
            ("عدد الطلبات ٧", "عدد العملاء ٧", []),
            ("ملاحظة على فاتورة ٣", "ملاحظة على فاتورة ٣\u202d", []),
        ]
        for src, draft, locks in pairs:
            with self.subTest(src=src):
                self.assertTrue(compare(src, draft, locks))

    def test_unchanged(self):
        for text in [
            "لم أجرّب",
            "شكرا 🙏",
            "الأحد ١٢ م",
            "https://example.org/q?x=10",
            "لم تصل بعد، وما حددنا موعداً",
        ]:
            with self.subTest(text=text):
                self.assertEqual(compare(text, text), [])

    def test_arabic_clitics(self):
        src = {"post": {"body": "بصوّر بعمّان وعمّان بيتي", "hooks": [{"text": "منور"}]}}
        self.assertFalse(linkedin(src, src, ["عمّان"]))
        self.assertFalse(compare("شفتها وبعمّان", "شفتها بعمّان", ["عمّان"]))
        self.assertTrue(compare("بعمّان", "بالعقبة", ["عمّان"]))
        self.assertTrue(linkedin(src, src, ["نور"]))
        self.assertFalse(compare("عمّان", "بعمّان", ["عمّان"]))

    def test_non_substrings(self):
        self.assertFalse(compare("رنا جاهزة", "بكرا رنا جاهزة", ["رنا"]))
        self.assertTrue(compare("نور", "منور", ["نور"]))
        self.assertRaises(ValueError, compare, "اسم", "الاسم", [""])

    def test_overlap_privacy(self):
        samples = [
            "أخذنا صورة على مدخل سوق الحميدية مع سامي ٤٥ https://example.org/secret",
            "ليش مستعجل؟",
        ]
        r = profile(
            samples,
            "أخذنا صورة على مدخل سوق الحميدية مع سامي ٤٥ https://example.org/secret",
            "جهزت اليوم",
        )
        m = r["review_overlap"][0]
        self.assertEqual(m["sample"], 1)
        self.assertEqual(m["protected_counts"], {"number": 1, "url": 1})
        self.assertGreater(m["five_word_windows"], 0)
        for p in ("سامي", "الحميدية", "٤٥", "secret"):
            self.assertNotIn(p, json.dumps(r, ensure_ascii=False))
        self.assertEqual(profile(samples, samples[0], samples[0])["review_overlap"], [])
        self.assertRaises(ValueError, profile, samples, None, "النص")

    def test_no_fake_style(self):
        r = profile(["شو بتقرأ؟", "شو  بتقرأ؟", "شو بتقرأ؟\n"])
        self.assertEqual(r["samples"], 1)
        self.assertEqual(r["duplicates_ignored"], 2)
        self.assertEqual(r["repeated_in_samples"], {})

    def test_record_boundaries(self):
        original = {
            "plan": {"rate": 7},
            "post": {"body": "بكرا بنحكي", "hooks": [{"text": "أول", "formula": 3}]},
            "carousel": {
                "slides": [{"title": "مرحباً", "body": "إحنا بنحكي عن الورشة"}]
            },
        }
        after = copy.deepcopy(original)
        after["post"]["body"] = "بنحكي بكرا"
        self.assertFalse(linkedin(original, after))
        after["plan"]["rate"] = 8
        after["post"]["hooks"][0]["formula"] = 9
        after["carousel"]["slides"].clear()
        issues = linkedin(original, after)
        self.assertEqual(
            {r["path"] for r in issues},
            {"$.plan.rate", "$.post.hooks[0].formula", "$.carousel.slides"},
        )

    def test_disclosed_limits(self):
        # Human judgement required. Changed Arabic names are not detected without a lock.
        self.assertFalse(compare("زار سامر المعرض", "زار سليم المعرض"))
        self.assertTrue(compare("زار سامر المعرض", "زار سليم المعرض", ["سامر"]))
        # Quantities spelled in words require an explicit lock.
        self.assertTrue(
            compare("تكلفة عشرة دنانير", "تكلفة عشرين دينار", ["عشرة دنانير"])
        )
