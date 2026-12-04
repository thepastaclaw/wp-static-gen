import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

m = load('compare_download_main')
v = load('verify_converted_download')


class MainParityTests(unittest.TestCase):
    def setUp(self):
        self.source = b'''<html><body><header>Dash.org menu</header>
<h1>Download Dash</h1><p>2026-12-04 v24.0.5</p>
<a href="https://example.org/wallet.tar.gz">Download</a>
<a href="https://example.org/SHA256SUMS.asc">Signature</a>
<img src="https://media.dash.org/wp-content/uploads/dash.png" alt="Dash">
<svg><path d="M0 0h1"/></svg>
<footer>Dash.org footer</footer></body></html>'''
        self.dev = self.source.replace(b'Dash.org menu', b'Calendar Event Chats').replace(
            b'Dash.org footer', b'Dash.dev footer').replace(
            b'https://media.dash.org/wp-content/uploads/dash.png', b'../assets/images/dash.webp')

    def compare(self, source, dev):
        return m.compare(source, dev, dashdev_url='https://dash.dev/de/download.html')

    def test_only_dashdev_parity_excludes_site_navigation(self):
        self.assertTrue(self.compare(self.source, self.dev)['ok'])
        # The FULL served-vs-ZIP check must reject exactly the same menu/footer edits.
        served = self.source.replace(b'Dash.org menu', b'Calendar Event Chats')
        self.assertFalse(v.verify(self.source, served)['ok'])
        served = self.source.replace(b'Dash.org footer', b'Dash.dev footer')
        self.assertFalse(v.verify(self.source, served)['ok'])

    def test_main_changes_are_not_menu_exceptions(self):
        for old, new in [
            (b'2026-12-04', b'2026-12-05'), (b'v24.0.5', b'v24.0.6'),
            (b'wallet.tar.gz', b'wrong.tar.gz'), (b'SHA256SUMS.asc', b'wrong.asc'),
            (b'Download Dash', b'Download other'), (b'alt="Dash"', b'alt="Other"'),
            (b'dash.webp', b'wrong.webp'), (b'M0 0h1', b'M0 0h2'),
        ]:
            with self.subTest(old=old):
                self.assertFalse(self.compare(self.source, self.dev.replace(old, new))['ok'])

    def test_unknown_image_route_cannot_be_normalized(self):
        self.assertFalse(self.compare(self.source.replace(b'/dash.png', b'/wrong.png'), self.dev)['ok'])

    def test_missing_ambiguous_or_reversed_boundaries_stop(self):
        for source in [self.source.replace(b'</header>', b''),
                       self.source.replace(b'<footer>', b'<header></header><footer>'),
                       b'<footer></footer><header></header>']:
            with self.assertRaises(ValueError):
                self.compare(source, self.dev)

    def test_relative_image_paths_resolve_against_actual_locale(self):
        self.assertTrue(self.compare(self.source, self.dev)['ok'])
        self.assertFalse(m.compare(self.source, self.dev,
                                  dashdev_url='https://dash.dev/extra/de/download.html')['ok'])


if __name__ == '__main__':
    unittest.main()
