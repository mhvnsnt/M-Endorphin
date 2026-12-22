# Lane 4 — CI activation (M-Endorphin)

## (a) Workflow verification
Source `lanes/dec22-all-lanes/ci-workflow.yml.txt` was functionally correct for a
full checkout: `actions/checkout@v4` (full working tree; no root `.gitattributes`/LFS,
verified remotely — `playable3d/guides.js` is real content), Python 3.12,
`python3 tools/gate_check.py` (stdlib-only, exists on remote main).
Fixes applied in the staged `.github/workflows/gate.yml`:
- quoted `"on":` (unquoted `on` parses as boolean `True` in YAML 1.1 — confirmed locally);
- added `workflow_dispatch` (manual activation check), `permissions: contents: read`,
  `timeout-minutes: 10`.
Remote state at attempt: main head `e87c7e1809258eea3a782b56bbd6ae98cc454fc6`,
`tools/gate_check.py` present, `.github/workflows/gate.yml` absent.

## (b) Push attempt — BLOCKED (403), one attempt only
`github push-files` (snapshot, ONLY `.github/workflows/gate.yml`, branch main) failed:
`failed to create tree: POST https://api.github.com/repos/mhvnsnt/M-Endorphin/git/trees: 403 Resource not accessible by integration`
No other files were pushed; nothing landed.

Exact permission needed: the Muse GitHub App installation must be granted the
repository permission **Workflows: Read and write** ("Update GitHub Action workflows"),
in addition to Contents write. GitHub requires this separate permission to create/update
files under `.github/workflows/`; the connector's user token has no OAuth scopes to
upgrade, so this must be changed in the GitHub App's permissions and accepted on the
installation (Settings → GitHub Apps → Muse → Configure / review new permissions),
or bypassed by committing as the repo owner in the browser.

Browser-upload steps (parent/live-browser agent — this subagent cannot use the live browser):
1. Signed in as mhvnsnt, open https://github.com/mhvnsnt/M-Endorphin
2. Add file → Create new file; filename exactly `.github/workflows/gate.yml`
   (typing the slashes creates the folders).
3. Paste the staged file content (`.github/workflows/gate.yml` in this lane4 folder).
4. Commit directly to `main` ("CI: activate M-Endorphin gate workflow (lane4)").
5. Open the Actions tab; confirm run `m-endorphin-gates` starts (push trigger) and
   read its result — expect possible red on `adapter:sha256:client.lua` (see below).

## (c) Local gate run (partial copy — denominators)
`python3 tools/gate_check.py` in `~/workspace/m-endorphin-lanes/repo`: exit 1,
**35/72 checks pass, 37 hard failures, 0 warnings**. Full log:
`gate-check-local-partial.txt` beside this doc.
- §1 entry points 2/4; script refs 4/35
- §2 registry wiring 1/2 (no-orphans vacuous: 0 registry files locally; no-dangling FAIL, 29 dangling)
- §3 census 0/1 (total=0 move_id — no guides*.js in partial copy)
- §4 adapter pack 10/11
- §5 license boundary 0/1
- §6 private vendor wiring 11/11
- §7 working mechanics 7/7

Partial-copy artifacts (36 of 37 failures): missing locally but verified present on
remote main where checked (`playable3d/demo.html`, `prototype/index.html`,
`vendor/VENDOR_MANIFEST.json`, `playable3d/guides.js`): 31 script-ref failures
(guides*.js ×30 incl. playable/guides.js, playable3d/vendor/three.global.js),
2 entry failures, registry-dangling, census-empty, vendor-manifest-missing.
These should resolve on a full CI checkout.

Genuine failure (1/37, will likely fail CI too): `adapter:sha256:client.lua` —
manifest records sha256 ad594864… / 663 bytes; local client.lua hashes ee2880e2…
(manifest stale after the FiveM bone-driving edit). Fix = regenerate manifest hash
in a separate lane; not pushed here per lane4 scope.

— Muse Cape (lane4 CI)
