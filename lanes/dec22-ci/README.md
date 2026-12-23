# Lane C — CI workflow (Dec 22)

Target: `.github/workflows/gate.yml` on mhvnsnt/M-Endorphin `main`,
content = staged `lanes/dec22-all-lanes/ci-workflow.yml.txt`
(name: m-endorphin-gates; push + pull_request; ubuntu-latest;
actions/checkout@v4, actions/setup-python@v5 py3.12,
`python3 tools/gate_check.py`).

## Validation
- YAML: parses OK (PyYAML; keys name/on/jobs, job `gates`).
  Note: PyYAML reads unquoted `on:` as boolean True — valid for
  GitHub Actions, which parses it as the trigger key.
- Local `python3 tools/gate_check.py` in this partial snapshot:
  exit 1, 37 hard failures — all from files absent in the local
  snapshot (guides*.js, vendor/three.global.js, playable3d/demo.html,
  prototype/index.html, vendor manifest, census total=0,
  adapter client.lua sha). Not a verdict on the full remote repo;
  CI on a full checkout is the real test.
- Remote check before push: main head 6bba3347dbda77ef0f1e6c86e7ad3bc86126a54f;
  `.github/workflows/gate.yml` absent; only vendor/*/.github/workflows exist.
  `tools/gate_check.py` present remotely.

## Landing attempt (once, per instructions)
- `github push-files` (connector, single file) dispatched once;
  service restarted mid-call, no result returned.
- Verified after: head still 6bba3347…, gate.yml still absent — push did NOT land.
- No retry made (once-only). Prior known blocker: connector 403,
  GitHub App lacks Workflows permission for .github/workflows/* writes.
- Next step: parent agent browser upload as mhvnsnt (generic subagent
  cannot use live browser), or grant Workflows permission to the app.

— Muse Cape (lane C CI)

## Red first run chase (2026-12-22, main 469593b failed 33s)
- Actions log not readable via connector (no Actions tool in MCP
  catalog); root-caused by reproduction instead.
- Built a simulation tree from actual remote files at 469593b:
  playable/playable3d/demo/prototype entry HTMLs (script refs all
  resolve), playable3d registry 29 files 0 orphans 0 dangling,
  adapter manifest hashes all match remote content (split guides
  a-e git-blob-identical to local, b/e/singles/fxmanifest/
  PRIVATE_VENDOR/client.lua sha256-verified), guides_proven.json
  spear4+rev938 finite+pelvis, vendor manifest licenses declared,
  GPL PhySim/PhoriaSandbox named in boundary doc, private registry
  basis+components OK, mechanics wired both entries.
  Result: ALL HARD GATES PASS (0 failures, 0 warnings).
- Conclusion: red run is checkout/setup side (full checkout pulls
  entire vendor trees + ~90MB guide bank + proof media), not a
  failing gate check. No check weakened or removed.
- Fix: sparse checkout (non-cone patterns, locally git-tested)
  scoped to exactly the paths gate_check.py reads, runner python3
  instead of setup-python download, 15min timeout.
- Landing: one signed-in browser upload batch (allow-card kill
  switch). Verify Actions run green on landing commit; if still
  red, read the log in browser before any further change.
— Muse Cape (CI chase lane)
