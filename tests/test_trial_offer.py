import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class TrialOfferTest(unittest.TestCase):
    def test_homepage_trial_duration_in_all_languages(self):
        labels = {
            '': '32 giorni',
            'en': '32 days',
            'es': '32 días',
            'pt': '32 dias',
            'de': '32 Tage',
            'fr': '32 jours',
        }
        for language, label in labels.items():
            page = (ROOT / language / 'index.html').read_text(encoding='utf-8')
            self.assertIn(label, page)
            scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
            offers = [item for script in scripts for item in json.loads(script).get('@graph', [])
                      if item.get('@type') == 'Offer']
            if offers:
                self.assertEqual(offers[0]['eligibleDuration']['value'], 32)

    def test_renewal_notice_stays_thirty_days(self):
        for language, expected in {
            '': '30 giorni prima',
            'en': '30 days before',
            'de': '30 Tage vor',
        }.items():
            page = (ROOT / language / 'paga.html').read_text(encoding='utf-8')
            self.assertIn(expected, page)


if __name__ == '__main__':
    unittest.main()
