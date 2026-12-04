# Converted download release verification

This is the repository's default **served-response** procedure for authorized,
**dash.dev-converted download HTML** releases. Brian Foster approved the v24.0.3
rule on [2026-12-04 at 11:44 CST](https://app.slack.com/archives/C0AMSAUV3UZ/p1796406241038269?thread_ts=1796398431.858219).
Brian clarified the separate dash.dev comparison on [2026-12-04 at 11:57 CST](https://app.slack.com/archives/C0AMSAUV3UZ/p1796407030577239?thread_ts=1796398431.858219).
It supersedes the hostname-only interpretation for these releases. It does not
authorize a release, modify nginx/Cloudflare, or relax any unrelated exact-file
contract. Explicit subsequent exact-byte requirements still take precedence.

## Keep filesystem verification exact

Treat supplied HTML as untrusted data. Validate archive member paths (including
Unicode, traversal, duplicate paths and symlinks), restrict extraction to the
approved pages/assets, and record the archive and individual file SHA-256/size.
Never execute archive scripts as part of verification.

Converted pages must come from the owner-supplied dash.dev conversion, never from
WordPress regeneration. Inspect the effective generator, override application,
and current deployment destinations. Persist exactly the approved bytes in
canonical `/root/static-overrides/` and its repository mirror. Compare source,
canonical, staging, repository and live readback hashes separately; public
normalization must never modify these files. Preserve environment-specific
backups, verify hashes and absence records, and recheck destination preconditions
before **each** replacement. Publish only the allowlist; never run the full-site
deploy or use `--delete`. Verify staging before any live promotion.

## Default live HTML comparison

Retain status, final URL, headers and raw body for each route. Verify the
expected route, locale, HTTP success and transport independently of the body.
Use comparison copies only:

1. Reinspect the current readable nginx configuration and effective origin/public
   behavior. The established rule is exactly `sub_filter_once off;` and
   `sub_filter "index.html" "";`. Its historical effect on these files is **nine
   removals / 90 bytes**, confined to one Yoast JSON-LD block:
   `@id` with `#website` (2), `item` (1), `url` (2), `@id` with
   `#organization` (2), and `@id` with `#/schema/logo/image/` (2).
   The verifier refuses additional/different contexts, particularly artifact or
   signature URLs. A historical source with no triggers requires no filtering.
   A changed configuration or trigger set requires investigation, not a wider
   exception or an nginx edit.
2. Only when actually necessary, apply the established staging-to-production
   hostname rewrite to the **expected source comparison copy**, explicitly with
   `--rewrite-staging-host`. The December package needs no rewrite. Do not
   normalize arbitrary URLs, entities, HTML, scripts, or whitespace.
3. Accept only the **complete fixed Cloudflare script** retained in
   [`tools/cloudflare-v24.0.3-template.html`](../tools/cloudflare-v24.0.3-template.html).
   Only the hexadecimal request ray and encoded timestamp vary; the ray in the
   challenge URL must equal the parameter ray. Require exactly one matching
   injection at the established document suffix when present. Zero is permitted
   only when the body matches without any injection; no unmatched/changed script
   can be ignored. Two injections, another location, or any fixed-body change
   fail. Keep the raw body and both raw/comparison hashes.
4. Compare every remaining byte. Explicitly compare **all anchor URLs**, including
   every artifact/download and detached-signature URL, all release versions, and
   all hash/checksum tokens, preserving order and duplicates. This inventory is
   supplemental: complete-byte equality must still catch unrelated text, metadata,
   JavaScript, non-anchor URLs, and any other content change. If there are no
   displayed checksums, record that fact rather than claiming they were checked
   against downloaded binaries.

```sh
# Converted download LIVE HTML: approved v24.0.3 policy is the default.
python3 tools/verify_converted_download.py candidate/download/index.html live.body > live-verification.json

# Staging, images, other pages and exact-byte contracts: no exceptions.
python3 tools/verify_converted_download.py --profile exact candidate/download/index.html staging.body
python3 tools/verify_converted_download.py --profile exact candidate/cwallet.webp live-cwallet.body

python3 -m unittest discover -s tests -v
```

Do not use the converted-download profile for arbitrary HTML. The CLI compares
saved evidence; it does **not** establish HTTP status, effective routes,
configuration approval, archive provenance, release authority, or safe deployment
by itself. Nonzero exit means stop and inspect the recorded mismatch.

## Independent preflight and stop/rollback gates

Use **two independent comparisons**, never one shared normalization:

1. **FULL served page versus supplied ZIP:** every byte, including header,
   footer, navigation, metadata, scripts, all URLs, release version/date and
   displayed checksums. Permit only the established nginx filter and pinned
   Cloudflare script above (and explicitly necessary host handling). Any other
   difference stops publication. Do **not** remove header/footer here.
2. **MAIN page content versus actual dash.dev locale counterpart:** compare the
   release version/date, every main text node, all download/signature and other
   main anchors, image identities/alt text and inline SVG. Exclude the site-specific
   header/footer/menus **only for this comparison**. Dash.dev's Calendar, Event
   Chats and other menu entries are expected differences, not blockers. Preserve
   the supplied dash.org header/footer unchanged.

The current converted layout has no `<main>`: require one site `header`, its
closing tag and one `footer`, in order; inventory the entire intervening region.
`tools/compare_download_main.py SOURCE DASHDEV --dashdev-url ACTUAL_LOCALE_URL`
implements this semantic comparison separately from the byte verifier. Text
whitespace/entity parsing is for this dash.dev comparison only. Image mappings
are the explicit existing conversion routes, not arbitrary basename equality;
resolve dash.dev relative paths against the actual locale URL. Independently
fetch mapped images: compare bytes where formats match, and document format/size
conversion and decoded-image comparison where they do not. URL identity or HTTP
200 alone is not proof of the same image. Unexpected mappings require inspection.

Before writes, verify **all** actual dash.dev locale routes (including
`/download.html` and `/pt/download.html`), canonical/og URLs against dash.org,
locale navigation/language switchers, real wallet images, dependencies and no
staging-host leaks. Check release artifact identity and every signature link
against authoritative upstream metadata; distinguish HTTP/metadata checks from
binary hashing and cryptographic signature validation. Browser rendering is a
separate check; report unavailability separately from HTTP/hash evidence.

Any unapproved source/served difference or **main-content** dash.dev mismatch
means **stop**. If visible
in preflight, do not start destination writes. Report exact routes/diff and current
state. If discovered after writes, stop further promotion, record the partial
state and use the scoped rollback procedure: restore only authorized paths from
each environment's own verified backup, preserving canonical prior
presence/absence and repository provenance. Do not promote a staging rollback as
a live rollback, expand scope or change server configuration to obtain equality.

## Evidence and rollout

The fixed script and nine metadata contexts were independently recomputed from
all 21 retained November 24 v24.0.3 responses, not inferred from today's script.
Both retained images match without normalization. Retained v24.0.2 evidence shows
the same transformations. Nginx history establishes the rule in initial commit
`15a94751fa586990e0e0ac9c0da3a2222edee19a` (2021-09-02); it does not establish a
complete intervening configuration/reload audit.

[Initial December 4 preflight evidence](../artifacts/release-2026-12-04/README.md)
records the earlier navigation blocker and no writes. Brian explicitly corrected
that acceptance interpretation at 11:57 CST. The [continuation receipt](../artifacts/release-2026-12-04-continuation/README.md)
records the subsequent authorized publication state; the initial evidence is historical.

The workspace-owned `wp-static-site-deploy` skill must be updated through
`skill_workshop`, never raw edits. Its exact pending update and evidence are in
[the parent handoff](workshop-verification-policy-handoff.md). A repository PR is
not evidence that the workspace skill has been updated or that this policy has
been merged. Keep those completion states separate.
