"""Recipients in a short Arabic amount phrase can follow the amount."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check import compare, linkedin, PROTECTED  # noqa: E402
from context_ar import associations  # noqa: E402


class AmountOrder(unittest.TestCase):
    names = ["سمر", "نور"]

    def test_recipient_swapped(self):
        for a, b in [
            (
                "دفعت ٢٥ دينار لسمر، و٣٠ دينار لنور.",
                "دفعت ٢٥ دينار لنور، و٣٠ دينار لسمر.",
            ),
            ("٢٥ لسمر و٣٠ لنور", "٢٥ لنور و٣٠ لسمر"),
            ("٣٫٥ دنانير لسمر. ٤ دنانير لنور.", "٣٫٥ دنانير لنور. ٤ دنانير لسمر."),
            ("25 JOD إلى سمر، 30 JOD إلى نور", "25 JOD إلى نور، 30 JOD إلى سمر"),
            (
                "٢٥ دولاراً لصالح سمر، ٣٠ دولاراً لصالح نور",
                "٢٥ دولاراً لصالح نور، ٣٠ دولاراً لصالح سمر",
            ),
            ("دفعت ٢٥ لـ@demo.a، و٣٠ لـ@demo.b", "دفعت ٢٥ لـ@demo.b، و٣٠ لـ@demo.a"),
        ]:
            with self.subTest(text=a):
                locks = [] if "@" in a else self.names
                self.assertIn("association", [c["kind"] for c in compare(a, b, locks)])

    def test_same_meaning(self):
        for a, b in [
            ("سمر ٢٥ دينار، نور ٣٠ دينار", "٢٥ دينار لسمر، ٣٠ دينار لنور"),
            ("سمر ٢٥ دينار، نور ٣٠ دينار", "٢٥ دينار لسمر و٣٠ دينار لنور"),
            ("دفعت لسمر ٢٥ دينار ولنور ٣٠ دينار", "دفعت ٢٥ دينار لسمر و٣٠ دينار لنور"),
            ("سمر ٢٥، نور ٣٠", "٢٥ لسمر، ٣٠ لنور"),
        ]:
            with self.subTest(text=a):
                self.assertEqual(compare(a, b, self.names), [])

    def test_no_crossing_or_stealing(self):
        for phrase in [
            "٢٥ دينار. لسمر ٣٠ دينار",
            "٢٥ دينار\nلسمر ٣٠ دينار",
            "٢٥ دينار، ولسمر ٣٠ دينار",
            "٢٥ صورة لسمر ٣٠ دينار",
            "تواصل https://example.org/25 لسمر ٣٠ دينار",
            "سنة ٢٠٢٥. لسمر ٣٠ دينار",
        ]:
            with self.subTest(phrase=phrase):
                self.assertEqual(
                    associations(phrase, ["سمر"], PROTECTED), {"سمر ٣٠": 1}
                )

    def test_fields(self):
        a = {"post": {"body": "٢٥ دينار لسمر، ٣٠ دينار لنور"}}
        b = {"post": {"body": "٢٥ دينار لنور، ٣٠ دينار لسمر"}}
        self.assertTrue(
            any(
                x["kind"] == "association" and x["path"] == "$.post.body"
                for x in linkedin(a, b, self.names)
            )
        )
