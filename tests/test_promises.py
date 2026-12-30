"""Checks on the list itself, and that the built site matches it. Run: python3 -m unittest discover -s tests"""
import csv
import filecmp
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
from data import P  # noqa: E402

CHECKED = date(2026, 12, 30)
day = date.fromisoformat


class TheList(unittest.TestCase):
    def test_counts_match_the_headline(self):
        self.assertEqual(Counter(p['status'] for p in P), {'on': 6, 'late': 6, 'wait': 10, 'drop': 4})

    def test_every_promise_appears_once(self):
        self.assertEqual(len({p['id'] for p in P}), len(P))

    def test_every_promise_and_result_has_a_source(self):
        for p in P:
            with self.subTest(p['id']):
                self.assertTrue(p['s2'])
                for name, url in [p['s1'], *p['s2']]:
                    self.assertTrue(name)
                    self.assertTrue(url.startswith('https://'), url)

    def test_promises_were_made_before_they_were_due(self):
        for p in P:
            with self.subTest(p['id']):
                self.assertLess(day(p['said']), day(p['due']))
                self.assertLessEqual(day(p['due']), date(2026, 12, 31))

    def test_on_time_means_open_by_the_date(self):
        for p in (p for p in P if p['status'] == 'on'):
            with self.subTest(p['id']):
                self.assertLessEqual(day(p['open']), day(p['due']))

    def test_late_means_open_after_the_date(self):
        for p in (p for p in P if p['status'] == 'late'):
            with self.subTest(p['id']):
                self.assertGreater(day(p['open']), day(p['due']))

    def test_waiting_ones_have_no_opening_date(self):
        for p in (p for p in P if p['status'] == 'wait'):
            with self.subTest(p['id']):
                self.assertFalse(p['open'])

    def test_nothing_is_dated_after_the_last_check(self):
        for p in P:
            with self.subTest(p['id']):
                self.assertLessEqual(day(p['said']), CHECKED)
                if p['open']:
                    self.assertLessEqual(day(p['open']), CHECKED)


class TheSite(unittest.TestCase):
    def test_the_saved_site_is_what_the_build_makes(self):
        with tempfile.TemporaryDirectory() as out:
            subprocess.run([sys.executable, str(ROOT / 'src/build.py'), out], check=True)
            made = sorted(f.name for f in Path(out).iterdir())
            self.assertEqual(made, sorted(f.name for f in (ROOT / 'site').iterdir()))
            _, different, errors = filecmp.cmpfiles(out, ROOT / 'site', made, shallow=False)
            self.assertEqual((different, errors), ([], []))

    def test_the_spreadsheet_holds_every_promise(self):
        with open(ROOT / 'site/promises.csv', newline='', encoding='utf-8') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r['name'] for r in rows}, {p['name'] for p in P})
        self.assertEqual(len(rows), len(P))


if __name__ == '__main__':
    unittest.main()
