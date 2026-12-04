# Converted download release verification

This is the repository's default **served-response** procedure for authorized,
**dash.dev-converted download HTML** releases. Brian Foster approved the v24.0.3
rule on [2026-12-04 at 11:44 CST](https://app.slack.com/archives/C0AMSAUV3UZ/p1796406241038269?thread_ts=1796398431.858219).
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

Before writes, compare **all** locale content and relevant assets with current
actual dash.dev counterpart routes (including `/download.html` and
`/pt/download.html`), not guessed production routes. Check canonical/og URLs,
locale navigation/language switchers, real wallet images, required assets and
absence of staging-host leaks. Only expected host/transport differences may be
documented as such: do not silently exclude header/footer navigation to claim
full-content parity. Check release artifact identity and every signature link
against the authoritative upstream release; distinguish HTTP/metadata checks from
binary hashing and cryptographic signature verification. Browser rendering is a
separate check; report unavailability separately from HTTP/hash evidence.

Any other source/served or dash.dev content mismatch means **stop**. If visible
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

[December 4 preflight evidence](../artifacts/release-2026-12-04/README.md) records
a separate full-content dash.dev parity blocker, **not** a failure of this approved
response policy. No release files were published during that preflight.

The workspace-owned `wp-static-site-deploy` skill must be updated through
`skill_workshop`, never raw edits. Its exact pending update and evidence are in
[the parent handoff](workshop-verification-policy-handoff.md). A repository PR is
not evidence that the workspace skill has been updated or that this policy has
been merged. Keep those completion states separate.
