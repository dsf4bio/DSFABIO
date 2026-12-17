import importlib.util
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('i18n', ROOT / 'tools/i18n.py')
i18n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(i18n)


class MenuLocalizationTest(unittest.TestCase):
    def test_links_and_animated_previews_use_the_site_language(self):
        source = (ROOT / 'modelli.html').read_text(encoding='utf-8')
        for lang in ('en', 'es', 'pt', 'de', 'fr'):
            translations = json.loads((ROOT / 'tools/i18n' / (lang + '.json')).read_text(encoding='utf-8'))
            result, _ = i18n.translate_page(source, 'modelli', lang, translations)
            self.assertIn(f'href="/{lang}/mdc-101"', result)
            self.assertIn(f'data-src="/{lang}/mdc-101"', result)
            self.assertIn(f'https://dsfabio.com/{lang}/mdc-101', result)

    def test_every_model_has_sharing_in_all_site_languages(self):
        models = sorted(ROOT.glob('mdc-[0-9][0-9][0-9].html'))
        self.assertEqual(len(models), 29)
        for lang in ('it', 'en', 'es', 'pt', 'de', 'fr'):
            for model in models:
                page = (model if lang == 'it' else ROOT / lang / model.name).read_text(encoding='utf-8')
                self.assertIn('data-share-open', page, (lang, model.name))
                dialog = re.search(r'<dialog class="sheet" id="share".*?</dialog>', page, re.S).group()
                self.assertEqual(re.findall(r'data-share-(facebook|whatsapp|copy)(?:\s|>)', dialog),
                                 ['facebook', 'whatsapp', 'copy'])
                if lang == 'de':
                    self.assertIn('Speisekarte teilen', dialog)
                if lang == 'pt':
                    self.assertIn('Partilhar o menu', dialog)

    def test_picks_have_no_prices_but_dishes_still_do(self):
        models = sorted(ROOT.glob('mdc-[0-9][0-9][0-9].html'))
        self.assertEqual(len(models), 29)
        for lang in ('it', 'en', 'es', 'pt', 'de', 'fr'):
            for model in models:
                page = (model if lang == 'it' else ROOT / lang / model.name).read_text(encoding='utf-8')
                dialog = re.search(r'<dialog class="sheet" id="picks".*?</dialog>', page, re.S).group()
                bar = re.search(r'<button type="button" class="picks-bar".*?</button>', page, re.S).group()
                self.assertIn('data-picks-list', dialog)
                self.assertNotIn('data-picks-total', dialog)
                self.assertNotIn('data-picks-sum', bar)
                self.assertRegex(page, r'<p class="dish-p"><data value="[^"]+">')


if __name__ == '__main__':
    unittest.main()
