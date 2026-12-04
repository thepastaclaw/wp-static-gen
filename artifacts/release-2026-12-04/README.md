> **Historical preflight only.** Brian corrected the dash.dev menu acceptance rule at 11:57 CST.
> Publication subsequently completed; see the [continuation receipt](../release-2026-12-04-continuation/README.md).

# December 4 converted-download preflight — publication stopped before writes

Brian lifted the publication hold and approved the v24.0.3 response policy at
11:44 CST, Slack `1796406241.038269`. This run inspected both prior finished jobs
and independently reran the relevant checks. **This is not a deployment receipt.**

## Concrete blocker

All **21 actual current dash.dev counterparts** differ in visible content from
the supplied pages, beyond host/transport changes. English `/download.html`
contains **Calendar** and **Event Chats** in both navigation areas; the supplied
`/download/` omits them. German `/de/download.html` also contains labels/links
including **Dash Wallet**, **Dokumentation**, and **DashPay Datenschutzrichtlinie**
that the supplied `/de/downloads/` omits. All-locale exact visible-text diffs and
hashes are in `dashdev-parity.json`. No HTML is ignored to force parity.

The earlier preflight reported substantive download-section and external-link
parity while excluding these header/footer differences. This run does not equate
that with the requested full-content parity. The owner must provide matching
converted output or explicitly accept these particular differences; no page was
silently edited or regenerated.

**Published paths: none.** Canonical, staging and live target hashes were read
before and after and remain identical for all 23 files in all three environments
(69 hashes). No destination overwrites were attempted, so no deployment backups
were made; rollback is not needed. No protected or unrelated page was written.
The only writes are this isolated worktree's policy/code/tests/evidence changes
and local verification evidence. Nothing was written to the deployment servers.

## What passed

- Safe ZIP inspection: exact 23-member allowlist, Unicode Ukrainian slug
  preserved, no traversal/symlinks/duplicates, exact prior candidate manifest
  hashes. Candidate HTML differs from canonical v24.0.3 only by release
  `24.0.3` → `24.0.5` and date `2026-11-23` → `2026-12-04`; images unchanged.
- **Current staging**: 23/23 raw response bodies equal current canonical source.
- **Current live**: 21 HTML responses equal current source after the nine approved
  nginx removals and one complete approved Cloudflare script; two images raw
  equal. These are current v24.0.3 pages, **not a v24.0.5 staging/live test**.
- This PR's verifier independently passes all 23 retained v24.0.3 and all 23
  retained v24.0.2 live responses. Script template and placement are fixed;
  request ray/time values alone vary. Current readable nginx config still
  contains the same filter. Neither config nor any server script was changed.
- Candidate canonical/og URLs, locale navigation/switchers and absence of
  staging/wp/dash.dev host leaks checked across all 21 pages. Full artifact and
  signature URLs and version inventories are retained per locale. No displayed
  hexadecimal checksum values were present; none were invented or claimed
  cryptographically verified.
- All 10 distinct Core v24.0.5 artifact/signature URLs return HTTP 200 and are
  present in the current authoritative GitHub release asset list. Exact asset
  identity follows those versioned URLs, not a filename-only match. Full
  binaries were not downloaded/hashed; signatures were not cryptographically
  validated.
- Both supplied WebP assets equal their actual dash.dev counterparts byte for
  byte. Static image inspection confirms a Cake Wallet icon and Dash phone/wallet
  illustration, not placeholders. Earlier job evidence retains successful
  directly referenced resource checks; those 293 requests were **not** all rerun
  here. This run made 80 HTTP requests recorded in `http-results.json`.
- Effective generator inspected: preservation runs before cleanup, then
  restoration and canonical Step 6b overlay. Actual live deploy script has one
  destination, `wpstatic@www2021.internal:/var/www/html`. Neither full script
  was run, and regeneration was not run or freshly persistence-tested.
- `origin/main` at `135506706d1a636e1d47a6003e51674c44383848` mirrors the current
  23 canonical files exactly. The isolated PR targets `develop` as requested;
  it does not replace the existing main mirror with an unpublished candidate.

## Limits / policy follow-through

Both Air browser nodes were disconnected. No browser rendering check was
performed; HTTP and hash evidence are reported separately. The prior
investigation also documents that privileged `nginx -T` was unavailable and
that there is no complete intervening configuration/reload audit. This run read
the current live vhost config without modifying it.

The repository procedure/default verifier/tests are delivered by the associated
PR; merge state is separate from publication. The workshop-owned deployment
skill was **not** edited: worker lacks `skill_workshop`. Parent must apply the
[exact proposed update](../../docs/workshop-verification-policy-handoff.md) using
that tool and read it back before claiming the workspace default is corrected.

## Evidence index

- `RESULT.json`: explicit publication/backup state, scope and limits.
- `manifest.json`: all intended paths, supplied sizes/SHA-256/MD5.
- `before-environment-hashes.json`, `after-environment-hashes.json`: all target
  source/staging/live hashes, unchanged.
- `preflight-served-verification.json`: every current served raw/comparison hash
  and counted approved transformation.
- `historical-v24.0.3-recheck.json`, `historical-v24.0.2-recheck.json`: independent
  retained-response checks using this implementation.
- `dashdev-parity.json`: all locale full-visible-content diffs, hashes, external
  anchor comparison and both asset hashes. These diffs alone disprove the full
  parity gate; byte-level HTML stripping is not an alternative acceptance rule.
- `candidate-release-checks.json`: all artifact/signature URLs, versions and
  expected filtered hashes; analytic candidate checks, not publication evidence.
- `repository-mirror.json`: current canonical-to-main mirror confirmation.
- `http-results.json`: status/effective URL/content type/raw hashes for 80 checks.

Raw response bodies, headers, candidate bytes and readable effective scripts/config
are retained at `/tmp/dash-publish-cj-20261204-174431-417f/`. Prior investigation
and preflight roots are `/tmp/dash-investigate-cj-20261204-172632-f323/` and
`/tmp/dash-download-cj-20261204-171352-0677/`. The concrete blocker was delivered
in the originating Slack thread as message `1796406749.371129`.

Committed HTTP summaries omit the transient signed query on upstream artifact
redirect URLs. Full final URLs remain in local raw evidence. HEAD-check hashes
are hashes of the saved HEAD headers, **not** hashes of release binaries.
The fixed historical Cloudflare template's SHA-256 is
`94bfedc62ddc47d259f486dd6118ec7729241c031175a6fb90fc7a79dcd5459b`.
