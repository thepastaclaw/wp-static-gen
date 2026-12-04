# Parent handoff: persist the converted-download default in Skill Workshop

**State: pending parent application. No workshop-owned file was edited.**

This worker has Bash/Read/Edit tools, but no `skill_workshop` tool. The available
`openclaw skills workshop` CLI supports list/show/changes/archive/restore only,
not a proposal/create/apply operation. Raw editing would bypass the expressly
required ownership workflow. Brian explicitly authorized this policy correction
in Slack messages `1796406241.038269` and `1796407030.577239`, in thread `1796398431.858219`, channel
`C0AMSAUV3UZ`.

Parent: use **skill_workshop** to propose/apply the changes below to
`/Users/claw/.openclaw/agents/main/agent/workshop-skills/wp-static-site-deploy/`.
Report the proposal/application id and read back the durable procedure. Do not
claim that the workspace default has changed until application succeeds. The
repository implementation/docs/tests are independently delivered by this PR.

A ready unified diff is [wp-static-site-deploy-workshop.patch](wp-static-site-deploy-workshop.patch).
Apply it through **skill_workshop**, not a raw patch command against managed files.

## Exact proposed reference addition

In `references/response-verification.md`, insert this section immediately after
`# Public response verification`, before the generic rules:

> ## Default for authorized converted download releases (Brian, 2026-12-04)
>
> For owner-supplied dash.dev-converted download HTML, use the v24.0.3
> served-response rule by default, not hostname-only equality. Canonical,
> staging, repository and live filesystem bytes must remain exactly the
> approved source (with only an explicitly necessary staging-to-live host
> rewrite in a separate live candidate). Never regenerate these pages from WP.
>
> Recheck current nginx configuration and effective behavior read-only. Permit
> only `sub_filter_once off; sub_filter "index.html" "";` with the established
> nine removals in one Yoast JSON-LD block: `@id` #website (2), `item` (1),
> `url` (2), `@id` #organization (2), `@id` #/schema/logo/image/ (2). Zero
> substitutions is valid for historical source with no triggers. A different
> trigger context/count or config is a stop condition, not permission to
> change source or nginx.
>
> In saved response comparison copies only, account for at most one complete
> fixed Cloudflare script from the retained v24.0.3 template in
> `tools/cloudflare-v24.0.3-template.html` in wp-static-gen. Only request ray
> and encoded timestamp may vary; both ray occurrences must agree. Verify
> the established document-suffix placement. Require one occurrence when
> present; accept zero only when the response equals the expected body with
> no injection. Never strip arbitrary scripts, HTML, URLs or whitespace.
>
> Use `python3 tools/verify_converted_download.py SOURCE RESPONSE` from the
> reviewed repository revision. The converted-download live profile is the
> default. Use `--profile exact` for staging, supplied images, unrelated pages
> and explicit exact-byte contracts. Opt into `--rewrite-staging-host` only
> when needed. Retain raw bodies, headers/status/final URL, raw/comparison
> hashes and exact differences. Independently verify all download/signature
> URLs, release versions, displayed hashes/checksums and artifact identities;
> complete remaining-byte equality is mandatory.
>
> Keep TWO DISTINCT comparisons: (1) FULL served pages versus supplied ZIP,
> allowing only the established nginx filter and exact pinned Cloudflare script
> (plus necessary authorized host handling). Every other difference, including
> menus/footer, URLs, version and hashes, stops publication. Never remove page
> regions here. (2) MAIN PAGE CONTENT ONLY versus actual current dash.dev locale
> counterparts: release version/date, all main text, all download/signature links
> and images. Exclude site-specific headers/footers/menus ONLY for dash.dev parity;
> Calendar, Event Chats and other dash.dev menu differences are expected. Preserve
> the ZIP's dash.org header/footer. Use compare_download_main.py independently of
> the strict response verifier; validate boundaries and explicit image mappings,
> actual locale routes and image bytes/decoded content separately.
>
> Validate canonical/og URLs and locale switchers against dash.org, all required
> assets/real wallet images, no staging leaks and upstream artifacts/signatures.
> Report browser limits separately. Any unapproved served difference or main-content
> mismatch visible in preflight means no writes. After partial publication stop
> promotion, report exact partial state and use each environment's own verified
> backup for scoped rollback. Never change nginx/Cloudflare configuration.
>
> Brian explicitly approved this narrow converted-download rule in Slack
> `1796406241.038269`. It supersedes today's hostname-only interpretation,
> not unrelated exact-file requirements or a subsequent explicitly stricter
> user criterion. An explained transformation is not automatically accepted
> outside this specifically authorized default.

Keep the existing generic rules (especially the untouched-page parameter-only
comparison and the warning against expanding a user's stricter criterion).

## Exact proposed skill addition

In `SKILL.md`, after the first paragraph under `### Publish an allowlisted set of
pages`, add:

> For authorized owner-supplied converted **download** releases, use the
> default v24.0.3 served-response policy in
> [response verification](references/response-verification.md#default-for-authorized-converted-download-releases-brian-2026-12-04).
> Brian authorized the established nginx metadata filter plus the exact known
> Cloudflare injection on 2026-12-04. Keep source/at-rest hashes and staging/
> image checks exact. This narrow default supersedes hostname-only response
> checks for converted downloads only; it does not relax other page contracts
> or authorize configuration changes. Compare MAIN content against actual
> dash.dev locale routes; exclude site-specific headers/footers/menus ONLY there.
> FULL served-vs-ZIP comparison retains every region. Any unapproved served or
> main-content difference stops publication before writes when visible in preflight.

## Evidence supporting application

- Prior publication job: `cj-20261204-171352-0677` (finished, blocked, no writes).
- Historical investigation: `cj-20261204-172632-f323` (finished, read-only).
- Exact historical verification commands:
  `/tmp/dash-investigate-cj-20261204-172632-f323/session-nov24.json`.
- Retained v24.0.3 template/responses:
  `/Users/claw/.openclaw/workspace/artifacts/brian-download-20261124/`.
- All 23 retained v24.0.3 files pass this PR's verifier; current staging/live
  preflight passes 46/46 file/response checks under the appropriate profiles.
- Focused tests reject changes to download URL, signature URL, version, checksum,
  unrelated text, Cloudflare fixed body/placement/count, and nginx contexts.
- Brian corrected the dash.dev acceptance scope at Slack `1796407030.577239`
  (11:57 CST): exclude site-specific navigation only for main-content parity.
  The continuation receipt records all 21 locale main-content checks and the
  actual publication state. This correction does not relax FULL served-vs-ZIP checks.
