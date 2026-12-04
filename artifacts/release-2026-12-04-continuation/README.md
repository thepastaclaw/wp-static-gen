# v24.0.5 publication receipt — December 4 continuation

**Published and verified.** This supersedes the publication state (not the
historical observations) in `../release-2026-12-04/`.

## Authority and single writer

Brian's [11:57 CST correction](https://app.slack.com/archives/C0AMSAUV3UZ/p1796407030577239?thread_ts=1796398431.858219)
explicitly accepts site-specific dash.dev navigation differences and authorizes
publication. This continuation first observed predecessor
`cj-20261204-174431-417f` **running**, made no repository/deployment writes, and
waited with bounded `claw-job show` checks. It then observed **pr_open**, PID and
child PID null, no published paths and policy PR #1. The failed earlier followup
**did not** deliver the correction. This work reused PR #1 in its own worktree;
`gh pr checkout 1` could not attach the predecessor's already-attached branch, so
the current worktree tracks that remote head and pushes to the same PR branch.
No other worktree was edited and no duplicate PR was created.

## Exact scope and order

The allowlist is all **23 paths** in `manifest.json`: 21 localized download HTML
pages and the two supplied image assets. Every source SHA-256/MD5 and size is
recorded there; ZIP SHA-256 is
`c77dffee5dfd44d09a213ea2852fb6074928b02b8bc7587c3cd12e9cffe7f03c`.
Unicode paths, duplicates, traversal, symlinks and exact membership were checked;
archive HTML/scripts were treated as data, never executed.

1. Reinspected the effective generator's canonical overlay and live deploy
   destinations, plus the readable live nginx filter. The only actual live
   destination is `wpstatic@www2021.internal:/var/www/html/` through wp.dash.org.
   The full-site deploy/generation scripts were **not executed**.
2. Re-read all 69 canonical/staging/live precondition hashes and required equality
   with the predecessor's unchanged snapshots. Current public staging/live
   responses passed all 46 preflight checks against their **old** canonical bytes.
3. Captured complete out-of-scope path/SHA-256 inventories. Backed up all existing
   targets separately and verified all 69 backup hashes before replacements.
4. Mirrored the exact 23 ZIP files to `overrides/` in existing PR #1, commit
   `240e9b122d7d9a752aa1d03802c2b70e262b3612`. Pushed and fetched the remote head;
   all 23 remote blob hashes match the ZIP. This is an **open PR**, not a claim
   that develop/main has merged. Prior source repo provenance remains
   `origin/main` commit `135506706d1a636e1d47a6003e51674c44383848`.
5. Uploaded candidates only under the job backup root; verified all candidate
   hashes. Rechecked each destination immediately before replacement. Replaced
   21 HTMLs in canonical `/root/static-overrides/` and staging `/var/www/crash/`;
   left both already-identical supplied assets untouched. Used per-file atomic
   replacements, preserving permissions. Read back exact hashes.
6. **All 23 staging responses matched raw ZIP bytes before any live promotion**;
   all live precondition hashes were still unchanged at that gate. Reverified
   staging immediately before live promotion.
7. Promoted the 21 HTMLs with individual file rsyncs, no directory sync or
   `--delete`. Rechecked each live precondition immediately before its transfer,
   read back each destination hash, and strictly verified its public response
   before proceeding to the next file. Already-identical assets were not rewritten.
8. Final exact hashes match across source, canonical, staging, live and pushed
   repo (92 comparisons to source). All 46 final staging/live responses pass.
   Rehashed every backup and repeated the full out-of-scope inventories.

No hostname rewriting was needed; no supplied byte was changed. The 21 HTML
paths were replaced in each environment; both image paths were verified and
retained unchanged. No WordPress/core/plugin, nginx/Cloudflare config, generator,
full-site deployment or unrelated page change was made. Regeneration was **not**
rerun; persistence is established by the inspected existing canonical overlay
and exact canonical/repository readbacks, not a new full-generation test.

## TWO independent acceptance comparisons

### FULL served pages versus supplied ZIP

- Staging: **23/23 raw-byte matches**.
- Live HTML: **21/21 full-page matches** after exactly nine historical nginx
  `index.html` removals per page in the approved Yoast JSON-LD contexts, plus
  exactly one complete pinned v24.0.3 Cloudflare script at the established suffix.
  Only its request ray/time parameters vary. No other byte differs.
- Live supplied images: **2/2 raw-byte matches**.
- Header/footer/menu content was **not excluded** here. All anchor URLs,
  download/signature URLs, versions, metadata, scripts and remaining bytes are
  protected by the complete-byte comparison. No displayed hexadecimal checksum
  tokens exist in these pages; none were invented or normalized away.

Raw response and comparison hashes/counts are in `published-served.json`;
source/at-rest hashes are in the manifest and environment snapshots.

### MAIN page content versus actual current dash.dev locale routes

**21/21 locales passed**, including actual `/download.html` and `/pt/download.html`.
The entire region after the one site header and before the one site footer was
compared: every visible text node (including release date **2026-12-04** and
**v24.0.5**), every main anchor in order/with duplicates, image attributes/identity
and inline SVG. Headers/footers/menus are excluded **only here**, as Brian
explicitly directed. Final served staging/live main content also passes **42/42**
comparisons with those dash.dev counterparts.

`image-parity.json` records all **22 mapped image pairs**, not just URL names:
- Both supplied WebPs are byte-identical to dash.dev.
- Existing media.dash.org PNGs use the same wallet artwork as dash.dev's
  optimized WebPs; size/format differences and decoded pixel metrics are recorded.
  Where sizes differ, aspect ratio agrees (difference <0.01) and the comparison
  resizes only a local decoded-image copy. Maximum channel mean absolute pixel
  error is <2.81 on a 0–255 scale. This is image-content evidence, not a browser
  rendering claim or permission to alter the ZIP/served comparison.
- The optimized SafePal SVG differs in source syntax, but independently rasterized
  350×350 RGBA pixels match exactly. No SVG script was executed.

All locale canonical/og URLs match dash.org routes; every other locale switcher
route is present, Ukrainian Unicode preserved, and no staging/WP/dash.dev-host
leaks occur in supplied HTML. See `locale-metadata.json`. Required direct
resources were checked across staging/live and image counterparts fetched.
**342 fresh preflight HTTP requests** passed (some repeated resource URLs).

All **10 Core download/signature targets** belong to GitHub's authoritative
v24.0.5 release. Complete downloaded bytes, sizes and SHA-256 hashes match GitHub
asset digests for all ten. See `upstream-artifacts.json`. This does **not** claim
OpenPGP verification against an independently trusted signer key.

## Backups, scope and rollback safety

On wp.dash.org:

```
/root/backups/download-v24.0.5-cj-20261204-175757-e061/
  canonical/<each of the 23 paths>
  staging/<each of the 23 paths>
  live/<each of the 23 paths>
  before.json
  candidate/<each of the 23 exact ZIP paths>
  evidence.tar.gz
```

All 69 original files existed; none requires an absence restore branch. The three
sets are separate, verified against `before-environment-hashes.json`, and rehashed
after publication. No rollback was needed. For an authorized scoped rollback,
first snapshot/recheck the current candidate hashes, then use **each environment's
own** matching backup, stage and verify before restoring live, and restore exact
prior canonical bytes. Never use a staging backup as live rollback or alter
configuration. The prior repo commit above preserves mirror provenance; reverse
only these authorized override paths through the normal PR workflow.

Out-of-scope complete path/hash inventories remain identical: **2 canonical,
6,162 staging, 6,197 live files**. `out-of-scope-summary.json` records counts and
inventory hashes; complete inventories, raw headers/bodies, main inventories and
verification scripts are retained in local evidence
`/tmp/dash-publish-cj-20261204-175757-e061/` and the verified remote evidence archive.

## Policy delivery and limits

Existing [PR #1](https://github.com/thepastaclaw/wp-static-gen/pull/1) now includes
the exact source mirror, corrected two-comparison docs, a separate main-content
checker, and **17 passing tests**. Regression tests explicitly prove dash.dev menu
changes pass main-content parity **but fail FULL served-vs-ZIP acceptance**;
main date/version/link/text/image/SVG changes still fail. The original pinned
filter/script tests remain intact. CI passed the source/policy commit.

The repository policy is delivered in this **open PR**, not merged. The
workspace-owned skill default is **NOT changed**: `skill_workshop` is unavailable
and the CLI exposes no proposal/apply operation. Parent must apply
[`docs/wp-static-site-deploy-workshop.patch`](../../docs/wp-static-site-deploy-workshop.patch)
through **skill_workshop**, then read back and report its application ID. No managed
skill file was raw-edited.

Browser rendering was unavailable: both Air nodes were checked again and remain
disconnected. HTTP, hashes, decoded-image comparisons and SVG rasterization do
not establish page layout, interactive behavior or transitive runtime execution.
