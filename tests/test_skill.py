import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check import compare, linkedin  # noqa: E402
from voice import profile  # noqa: E402


class Check(unittest.TestCase):
    def test_equivalent(self):
        for a, b in [
            ("وصلني ٢٤ استفساراً.", "وصلني ٢٤ استفسار."),
            ("التكلفة تبدأ من ٨ دنانير", "السعر ببلّش من ٨ دنانير"),
            ("ابعتلي عالخاص", "احكي معي عالخاص"),
            ("قارن ١٢٫٥٪ و10%", "قارِن ١٢٫٥٪ و10%"),
            (
                "راجع https://example.org/a_(b).",
                "رابط التجربة\nhttps://example.org/a_(b)",
            ),
            ("التوصيل ليس مجانياً", "التوصيل مش مجاني"),
            ("النسخة ChatGPT 4", "جرّب ChatGPT 4"),
        ]:
            with self.subTest(a=a):
                self.assertFalse(compare(a, b))

    def test_review(self):
        cases = [
            ("٢٤ استفساراً", "٢٤ عملية بيع", "number_unit"),
            ("١٠ عملاء و٢ طلب", "٢ عملاء و١٠ طلب", "number_unit"),
            ("ارتفع من ١٢ إلى ٢٤", "ارتفع من ٢٤ إلى ١٢", "order"),
            ("السعر ٤٩ دينار", "السعر ٤٩ دولار", "number_unit"),
            ("بـ 12 JOD", "بـ 12 USD", "number_unit"),
            ("خصم ٣٪", "خصم ٣", "number"),
            ("١٠٠", "100", "number"),
            ("من 10:30", "من 10:03", "number"),
            ("1,200.50", "1,200.05", "number"),
            ("2026-10-01", "2026-01-10", "number"),
            ("−٣", "٣", "number"),
            ("٣ أيام", "٣ ساعات", "number_unit"),
            ("٩٩ €", "٩٩ جنيه", "number_unit"),
            (
                "(https://example.org/a?b=1&c=2)",
                "(https://example.org/a?b=1&c=3)",
                "url",
            ),
            ("name@example.org", "name2@example.org", "email"),
            ("#صوت_الكاتب", "صوت الكاتب", "tag"),
            ("@my.page", "@my_page", "tag"),
            ("@my.page و @my.page", "@my.page", "tag"),
            ("بعرف {{name}}", "بعرف {{user}}", "placeholder"),
            ("كتب «لا تغير»", "كتب «لا تغيّر»", "quote"),
            ("إصدار ChatGPT", "إصدار GPT", "latin"),
            ("اكتب `test.sh`", "اكتب `demo.sh`", "code"),
            ("بيبدأ من ٣٥ جنيه", "٣٥ جنيه", "signal"),
            ("ما رح أنشر", "رح أنشر", "signal"),
            ("ممكن تنجح", "أكيد تنجح", "signal"),
            ("بعض الحالات", "النتيجة مضمونة", "signal"),
            ("قبل الشراء", "بعد الشراء", "signal"),
            ("جاهز", "جاهز\u202e", "direction"),
            ("مهم", " ", "empty"),
        ]
        for a, b, kind in cases:
            with self.subTest(a=a):
                self.assertIn(kind, [x["kind"] for x in compare(a, b)])

    def test_edge_cases(self):
        self.assertTrue(compare("التوصيل حتى ٣ أيام", "التوصيل ٣ أيام"))
        self.assertFalse(compare("سند لي حتى يبين", "سند لي كي يبين"))
        self.assertTrue(compare("سعره ٢٠ €", "سعره ٢٠ £"))
        self.assertTrue(compare("من ٢٠ ريال إلى ٢٥ ريال", "من ٢٥ ريال إلى ٢٠ ريال"))
        self.assertTrue(compare("الصفحة @my.name", "الصفحة @my.team"))
        self.assertFalse(compare("👩‍👧", "👩‍👧"))
        self.assertTrue(compare("السعر 9.99%", "السعر 9.99‰"))
        self.assertTrue(compare("دائماً متوفر", "متوفر"))
        self.assertTrue(compare("المدة ٣٠ ثانية", "المدة ٣٠ دقيقة"))
        self.assertTrue(compare("لم نحصل على بيانات", "حصلنا على بيانات"))
        self.assertTrue(compare("المعدل ٨٪", "المعدل ٨٪، ٨٪"))

    def test_arabic_lock(self):
        self.assertTrue(compare("زار رائد عمّان", "زار أحمد عمّان", ["رائد"]))
        self.assertTrue(compare("طلب", "طلب", ["غير موجود"]))
        self.assertFalse(compare("زار رائد عمّان", "رائد زار عمّان", ["رائد"]))

    def test_file(self):
        orig = {
            "plan": {"data": 12},
            "post": {
                "body": "جاهز",
                "hooks": [
                    {"text": "أول", "formula": 2},
                    {"text": "ثاني", "formula": 3},
                ],
            },
            "carousel": {
                "slides": [{"title": "عنوان", "body": "متن"}],
                "caption": "لطيف",
            },
        }
        edited = copy.deepcopy(orig)
        edited["post"]["body"] = "صار جاهز"
        edited["carousel"]["slides"][0]["title"] = "عنوان حلو"
        self.assertFalse(linkedin(orig, edited))
        for path, value in [
            (("plan", "data"), 13),
            (("plan", "data"), 12.0),
            (("post", "hooks"), []),
            (("post", "hooks", 0, "formula"), 1),
            (("carousel", "slides", 0, "body"), "١٠ ساعات"),
            (("post", "body"), None),
            (("post", "body"), ""),
        ]:
            one = copy.deepcopy(orig)
            dest = one
            for part in path[:-1]:
                dest = dest[part]
            dest[path[-1]] = value
            with self.subTest(path=path):
                self.assertTrue(linkedin(orig, one))
        pre = {"post": {"hooks": [{"text": "أ"}, {"text": "ب"}]}}
        self.assertTrue(
            linkedin(pre, {"post": {"hooks": list(reversed(pre["post"]["hooks"]))}})
        )
        self.assertTrue(linkedin(orig, dict(orig, extra=4)))
        self.assertTrue(linkedin(orig, dict(orig, **{"post.body": "نص"})))
        self.assertRaises(ValueError, linkedin, {}, {})

    def test_voice(self):
        pro = profile(
            [
                "بتعرف شو صار؟ عميلنا زيد اشترى ٣",
                "شو بتحب؟ https://example.org/x",
                "شو الخطوة؟",
            ],
            "شو رأيك؟",
        )
        self.assertEqual(pro["repeated_in_samples"]["شو"], 3)
        self.assertEqual(pro["shared_markers"], ["شو"])
        self.assertEqual(pro["samples_with_questions"], 3)
        self.assertNotIn("زيد", str(pro))
        self.assertNotIn("example", str(pro))
        self.assertEqual(profile(["شو شو شو"])["repeated_in_samples"], {})
        self.assertRaises(ValueError, profile, ["English only."])

    def test_cli(self):
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td) / "a", Path(td) / "b"

            def run(*flags):
                return subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(ROOT / "scripts/check.py"),
                        str(a),
                        str(b),
                        "--json",
                        *flags,
                    ],
                    capture_output=True,
                )

            self.assertEqual(run().returncode, 2)
            for s, t, code in [("حلو", "جميل", 0), ("٥", "٦", 1)]:
                a.write_text(s, encoding="utf-8")
                b.write_text(t, encoding="utf-8")
                r = run()
                self.assertEqual(r.returncode, code)
                self.assertEqual(json.loads(r.stdout)["review"], bool(code))
                self.assertEqual(b.read_text(encoding="utf-8"), t)
            a.write_text('{"post":{"body":"a","body":"b"}}', encoding="utf-8")
            b.write_text("{}", encoding="utf-8")
            self.assertEqual(run("--linkedin").returncode, 2)


if __name__ == "__main__":
    unittest.main()
