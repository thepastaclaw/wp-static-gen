#!/usr/bin/env python3
"""Fail-closed response verification for dash.dev-converted download releases only.

Never changes source, deployed files or response evidence. See docs/converted-download-verification.md.
"""
import argparse
from collections import Counter
import difflib
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

TEMPLATE = Path(__file__).with_name('cloudflare-v24.0.3-template.html').read_bytes()
# The two ray occurrences must agree; only the request ray and encoded timestamp vary.
CF_PATTERN = re.compile(re.escape(TEMPLATE).replace(re.escape(b'<RAY>'), rb'(?P<ray>[0-9a-f]{16})', 1)
                        .replace(re.escape(b'<RAY>'), rb'(?P=ray)', 1)
                        .replace(re.escape(b'<TIME>'), rb'(?P<time>[A-Za-z0-9+/]+={0,2})', 1))
LD_PATTERN = re.compile(rb'<script type="application/ld\+json" class="yoast-schema-graph">.*?</script>', re.DOTALL)
APPROVED_LD_VALUES = Counter({
    b'"@id":"index.html#website"': 2,
    b'"item":"index.html"': 1,
    b'"url":"index.html"': 2,
    b'"@id":"index.html#organization"': 2,
    b'"@id":"index.html#/schema/logo/image/"': 2,
})


def sha256(data):
    return hashlib.sha256(data).hexdigest()


class Links(HTMLParser):
    def __init__(self, data):
        super().__init__(convert_charrefs=True)
        self.hrefs = []
        self.feed(data.decode('utf-8'))

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.hrefs.extend(v for k, v in attrs if k == 'href')


def release_inventory(data):
    """Explicit checks, in addition to full-byte equality; preserve order and duplicates."""
    return {
        'all_anchor_urls': Links(data).hrefs,
        'versions': [x.decode() for x in re.findall(rb'(?<![\w.])v?\d+\.\d+\.\d+(?![\w.])', data)],
        'hashes_checksums': [x.decode() for x in re.findall(rb'(?<![0-9a-fA-F])(?:[0-9a-fA-F]{128}|[0-9a-fA-F]{64}|[0-9a-fA-F]{40}|[0-9a-fA-F]{32})(?![0-9a-fA-F])', data)],
    }


def nginx_expected(source):
    """Allow the observed filter only in its established JSON-LD contexts.

    Zero matches is valid for a historical rollback. A changed trigger set needs investigation,
    not a broader blanket replacement (especially not inside artifact/signature URLs).
    """
    if b'index.html' not in source:
        return source, 0
    blocks = list(LD_PATTERN.finditer(source))
    if len(blocks) != 1:
        raise ValueError('Expected one established Yoast JSON-LD block')
    block = blocks[0]
    values = Counter(re.findall(rb'"(?:@id|item|url)":"index\.html[^"\r\n]*"', block.group()))
    if values != APPROVED_LD_VALUES or source.count(b'index.html') != 9:
        raise ValueError('Unexpected nginx trigger count or JSON-LD contexts; stop')
    if b'index.html' in source[:block.start()] + source[block.end():]:
        raise ValueError('nginx would modify content outside approved JSON-LD; stop')
    return source.replace(b'index.html', b''), 9


def verify(source, response, *, profile='converted-download-live', rewrite_staging_host=False):
    """Default is Brian's v24.0.3 rule, exclusively for converted download HTML.

    Use profile='exact' for staging, images, unrelated files, and literal-byte contracts.
    Host rewrite is directional, explicit, and only affects the source comparison copy.
    """
    if profile not in ('converted-download-live', 'exact'):
        raise ValueError('Unknown verification profile')
    expected = source
    if rewrite_staging_host:
        if profile == 'exact':
            raise ValueError('Exact profile does not normalize hostnames')
        expected = re.sub(rb"((?:https?:)?//)crash\.dash\.org(?=[:/?#\"'\s<>]|$)",
                          rb'\1www.dash.org', expected)
    actual = response
    cf_count = 0
    nginx_count = 0
    if profile == 'converted-download-live':
        if b'window.__CF$cv$params' in source:
            raise ValueError('Candidate unexpectedly contains Cloudflare injection')
        expected, nginx_count = nginx_expected(expected)
        matches = list(CF_PATTERN.finditer(actual))
        if len(matches) > 1:
            raise ValueError('More than one approved Cloudflare script; stop')
        if matches:
            match = matches[0]
            # Verify the injection location as well as its complete fixed body.
            closing_body = expected.rfind(b'</body>')
            if closing_body < 0 or actual[match.end():] != expected[closing_body:]:
                raise ValueError('Cloudflare script not at the established document suffix')
            actual = actual[:match.start()] + actual[match.end():]
            cf_count = 1
    try:
        expected_inventory = release_inventory(expected)
        actual_inventory = release_inventory(actual)
    except UnicodeDecodeError:
        if profile != 'exact':
            raise ValueError('Converted download HTML must be UTF-8') from None
        expected_inventory = {'binary_sha256': sha256(expected)}
        actual_inventory = {'binary_sha256': sha256(actual)}
    changed = [key for key in expected_inventory if expected_inventory[key] != actual_inventory[key]]
    equal = actual == expected
    result = {
        'ok': equal, 'profile': profile,
        'source_sha256': sha256(source), 'raw_response_sha256': sha256(response),
        'expected_comparison_sha256': sha256(expected), 'response_comparison_sha256': sha256(actual),
        'nginx_substitutions': nginx_count, 'known_cloudflare_scripts': cf_count,
        'staging_to_live_host_rewrite': rewrite_staging_host,
        'changed_release_inventory_fields': changed,
        'release_inventory': expected_inventory,
    }
    if not equal:
        result['first_differing_byte'] = next((i for i, (a, b) in enumerate(zip(expected, actual)) if a != b), min(len(expected), len(actual)))
        result['diff'] = '\n'.join(difflib.unified_diff(expected.decode('utf-8', errors='backslashreplace').splitlines(), actual.decode('utf-8', errors='backslashreplace').splitlines(), fromfile='expected', tofile='served'))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('response', type=Path)
    parser.add_argument('--profile', choices=['converted-download-live', 'exact'], default='converted-download-live')
    parser.add_argument('--rewrite-staging-host', action='store_true')
    args = parser.parse_args()
    try:
        result = verify(args.source.read_bytes(), args.response.read_bytes(), profile=args.profile,
                        rewrite_staging_host=args.rewrite_staging_host)
    except ValueError as exc:
        parser.exit(1, str(exc) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['ok'] else 1)


if __name__ == '__main__':
    main()
