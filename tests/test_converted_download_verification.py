import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('verifier', ROOT / 'tools/verify_converted_download.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


class ConvertedDownloadVerificationTests(unittest.TestCase):
    def setUp(self):
        self.source = (ROOT / 'tests/fixtures/converted-download.html').read_bytes()
        self.script = v.TEMPLATE.replace(b'<RAY>', b'a64c78a2bc9c7818').replace(b'<TIME>', b'MTc5NjQwNDcxNQ==')
        self.filtered = self.source.replace(b'index.html', b'')
        self.served = self.filtered.replace(b'</body>', self.script + b'</body>')

    def test_template_is_the_retained_v2403_template(self):
        self.assertEqual(v.sha256(v.TEMPLATE), '94bfedc62ddc47d259f486dd6118ec7729241c031175a6fb90fc7a79dcd5459b')

    def test_default_accepts_only_established_filter_and_script(self):
        result = v.verify(self.source, self.served)
        self.assertTrue(result['ok'])
        self.assertEqual(result['nginx_substitutions'], 9)
        self.assertEqual(result['known_cloudflare_scripts'], 1)
        self.assertEqual(result['changed_release_inventory_fields'], [])
        self.assertNotEqual(result['raw_response_sha256'], result['source_sha256'])
        self.assertEqual(result['expected_comparison_sha256'], result['response_comparison_sha256'])

    def test_only_ray_and_time_vary(self):
        served = self.served.replace(b'a64c78a2bc9c7818', b'0123456789abcdef').replace(b'MTc5NjQwNDcxNQ==', b'MTc5NjQwNTQ3NA==')
        self.assertTrue(v.verify(self.source, served)['ok'])
        # Both occurrences of the request ray must agree.
        served = self.served.replace(b'main.js?ray=a64c78a2bc9c7818', b'main.js?ray=0123456789abcdef')
        self.assertFalse(v.verify(self.source, served)['ok'])

    def test_missing_injection_is_not_required_when_truly_absent(self):
        self.assertTrue(v.verify(self.source, self.filtered)['ok'])

    def test_download_signature_version_checksum_and_content_mutations_fail(self):
        mutations = [
            (b'dashcore-24.0.3-x86_64-linux-gnu.tar.gz', b'dashcore-24.0.3-aarch64-linux-gnu.tar.gz', 'all_anchor_urls'),
            (b'SHA256SUMS.asc', b'SHA256SUMS.asc?wrong=1', 'all_anchor_urls'),
            (b'<p>v24.0.3</p>', b'<p>v24.0.5</p>', 'versions'),
            (b'0123456789abcdef' * 4, b'1123456789abcdef' + b'0123456789abcdef' * 3, 'hashes_checksums'),
            (b'<h1>Download Dash</h1>', b'<h1>Download something else</h1>', None),
        ]
        for old, new, inventory_field in mutations:
            with self.subTest(old=old):
                result = v.verify(self.source, self.served.replace(old, new))
                self.assertFalse(result['ok'])
                self.assertIn('first_differing_byte', result)
                if inventory_field:
                    self.assertIn(inventory_field, result['changed_release_inventory_fields'])

    def test_arbitrary_or_changed_scripts_fail(self):
        for changed in [
            self.served.replace(b'main.js?ray=', b'other.js?ray='),
            self.served.replace(b"a.height=1", b"a.height=2"),
            self.served.replace(b'</body>', b'<script>alert(1)</script></body>'),
            self.served.replace(b'</head>', self.script + b'</head>').replace(self.script + b'</body>', b'</body>'),
            self.served.replace(self.script, self.script + self.script),
        ]:
            with self.subTest(changed=changed):
                try:
                    self.assertFalse(v.verify(self.source, changed)['ok'])
                except ValueError:
                    pass

    def test_nginx_cannot_modify_artifact_or_other_unapproved_context(self):
        source = self.source.replace(b'gnu.tar.gz', b'gnu-index.html.tar.gz')
        with self.assertRaises(ValueError):
            v.verify(source, source.replace(b'index.html', b''))
        source = self.source.replace(b'index.html#website', b'index.html#different', 1)
        with self.assertRaises(ValueError):
            v.verify(source, source.replace(b'index.html', b''))

    def test_exact_rules_are_unchanged(self):
        self.assertTrue(v.verify(self.source, self.source, profile='exact')['ok'])
        self.assertFalse(v.verify(self.source, self.served, profile='exact')['ok'])
        image = b'RIFF\x8f\xffWEBP'
        self.assertTrue(v.verify(image, image, profile='exact')['ok'])
        self.assertFalse(v.verify(image, image + b'!', profile='exact')['ok'])
        with self.assertRaises(ValueError):
            v.verify(self.source, self.source, profile='exact', rewrite_staging_host=True)

    def test_only_explicit_directional_hostname_rewrite(self):
        source = self.source.replace(b'<h1>', b'<a href="https://crash.dash.org/download/">Download</a><h1>')
        served = source.replace(b'crash.dash.org', b'www.dash.org').replace(b'index.html', b'')
        self.assertFalse(v.verify(source, served)['ok'])
        self.assertTrue(v.verify(source, served, rewrite_staging_host=True)['ok'])
        self.assertFalse(v.verify(source, served.replace(b'www.dash.org', b'other.example'), rewrite_staging_host=True)['ok'])

    def test_hostname_rewrite_does_not_change_text_or_other_hostnames(self):
        source = self.source.replace(b'<h1>', b'<p>crash.dash.org</p><a href="https://crash.dash.org.example/download/">Other</a><h1>')
        served = source.replace(b'index.html', b'')
        self.assertTrue(v.verify(source, served, rewrite_staging_host=True)['ok'])
        self.assertFalse(v.verify(source, served.replace(b'<p>crash.dash.org</p>', b'<p>www.dash.org</p>'), rewrite_staging_host=True)['ok'])

    def test_unknown_profile_and_source_injection_refused(self):
        with self.assertRaises(ValueError):
            v.verify(self.source, self.source, profile='allow-everything')
        with self.assertRaises(ValueError):
            v.verify(self.served, self.served)

    def test_zero_filter_substitutions_for_old_source(self):
        self.assertTrue(v.verify(self.filtered, self.filtered)['ok'])


if __name__ == '__main__':
    unittest.main()
