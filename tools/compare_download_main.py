#!/usr/bin/env python3
"""dash.dev MAIN-content parity only; never a served-response acceptance check.

The converted layout has one site header and footer, not a <main> element.
Require those boundaries, then inventory all visible text, anchors and images
between them. No header/footer exception is applied by the response verifier.
"""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin

# Existing conversion's explicit image routes, not a general URL normalizer.
MEDIA_IMAGES = (
    'download-mobile', 'dash', 'edge', 'zypto', 'unstoppable-1', 'vultisig',
    'stack-wallet', 'stack-wallet-1', 'guarda', 'exodus', 'dash-electrum',
    'tangem', 'ledger', 'keepkey-1', 'dcent', 'ellipal-titan', 'ngrave-1',
    'secux', 'bcvault',
)
IMAGE_ROUTES = {'https://media.dash.org/wp-content/uploads/' + name + '.png':
                'assets/images/' + name + '.webp' for name in MEDIA_IMAGES}
IMAGE_ROUTES.update({
    'https://media.dash.org/wp-content/uploads/safepal.svg': 'assets/images/safepal.svg',
    '/wp-content/uploads/dwt/dash-dev/assets/images/cwallet.webp': 'assets/images/cwallet.webp',
    '/wp-content/uploads/dwt/dash-dev/assets/images/download-mobile.webp': 'assets/images/download-mobile.webp',
})


def main_region(data):
    text = data.decode('utf-8')
    # Comments must not supply fake layout boundaries.
    text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
    starts = list(re.finditer(r'<header\b[^>]*>', text, flags=re.I))
    ends = list(re.finditer(r'</header\s*>', text, flags=re.I))
    footers = list(re.finditer(r'<footer\b[^>]*>', text, flags=re.I))
    if len(starts) != 1 or len(ends) != 1 or len(footers) != 1:
        raise ValueError('Expected exactly one site header/end and footer boundary')
    if not starts[0].start() < ends[0].start() < footers[0].start():
        raise ValueError('Invalid site header/footer order')
    return text[ends[0].end():footers[0].start()]


class Main(HTMLParser):
    def __init__(self, data, *, converted, dashdev_url):
        super().__init__(convert_charrefs=True)
        self.text, self.links, self.images, self.svg = [], [], [], []
        self.excluded = 0
        self.svg_depth = 0
        self.converted = converted
        self.dashdev_url = dashdev_url
        self.feed(main_region(data))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('script', 'style'):
            self.excluded += 1
        if tag == 'a':
            self.links.append(attrs.get('href'))
        if tag in ('img', 'source'):
            image = {key: value for key, value in attrs.items()
                     if key not in ('loading', 'decoding', 'class')}
            if self.converted and image.get('src') in IMAGE_ROUTES:
                image['src'] = 'https://dash.dev/' + IMAGE_ROUTES[image['src']]
            elif not self.converted and image.get('src'):
                image['src'] = urljoin(self.dashdev_url, image['src'])
            self.images.append((tag, image))
        if tag == 'svg':
            self.svg_depth += 1
        if self.svg_depth:
            self.svg.append(('start', tag, sorted(attrs.items())))

    def handle_endtag(self, tag):
        if self.svg_depth:
            self.svg.append(('end', tag))
        if tag == 'svg':
            self.svg_depth -= 1
        if tag in ('script', 'style'):
            self.excluded -= 1

    def handle_data(self, data):
        if not self.excluded and data.strip():
            self.text.append(' '.join(data.split()))

    def inventory(self):
        return dict(visible_text=self.text, all_anchor_urls=self.links,
                    images=self.images, inline_svg=self.svg)


def compare(source, dashdev, *, dashdev_url):
    expected = Main(source, converted=True, dashdev_url=dashdev_url).inventory()
    actual = Main(dashdev, converted=False, dashdev_url=dashdev_url).inventory()
    changed = [key for key in expected if expected[key] != actual[key]]
    return dict(ok=not changed, comparison='dash.dev-main-content-only',
                source_sha256=hashlib.sha256(source).hexdigest(),
                dashdev_sha256=hashlib.sha256(dashdev).hexdigest(),
                changed_fields=changed, expected=expected, actual=actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('dashdev', type=Path)
    parser.add_argument('--dashdev-url', required=True)
    args = parser.parse_args()
    result = compare(args.source.read_bytes(), args.dashdev.read_bytes(), dashdev_url=args.dashdev_url)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['ok'] else 1)


if __name__ == '__main__':
    main()
