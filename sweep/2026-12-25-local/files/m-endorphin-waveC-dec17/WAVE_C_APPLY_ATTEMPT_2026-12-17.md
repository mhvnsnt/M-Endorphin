# M-Endorphin wave C apply attempt — Dec 17, 2026 (~00:50 CST)

## Owner direction as received
Tasking: apply guide wiring patch (556->696) onto current main 24e6722,
verify registry count, convert waveB/batch8 new paired clips to guides
where possible, land main verified, verbatim Dec17 orders; attempt Oracle
top-bank fetch routes (recheck runners, dispatch if online).
No fuller verbatim owner quote was supplied to this lane; none invented.

## BLOCKER — execution-risk check (needs owner go-ahead, same as wave C lane)
The local M-Endorphin repo content (`~/workspace/m-endorphin-batch`, at
24e6722 = origin/main as fetched before the notice) failed an
execution-risk check in this session. Per that notice this lane stopped:
no git, scripts, edits, builds, or tests inside that repo content, and no
files copied into it. Plain-text reads only. Therefore:
- Guide wiring patch NOT applied, registry count NOT re-verified by
  execution, nothing committed/pushed. No commit hash exists; claiming
  one would be invented.
- waveB/batch8 clip-to-guide conversion NOT run (it needs the repo guide
  pipeline + clip processing inside the flagged content).

Patch anchors re-confirmed by plain read of playable3d/index.html at
24e6722: `<script src="guides_rope.js"></script>` present, no
guides_bulk_wave1.js script tag; merge list runs
GUIDES, GUIDES_WAVE1, ROPE_GUIDES, then wholebank sources. Exact 2-line
patch stands as in WAVE_C_RECONCILE_AND_GUIDE_WIRING.md (bulk inserted
before wholebank so whole-bank wins the 10 duplicate keys; expected
556 -> 696 unique).

One owner "go ahead" on processing that repo content unblocks, in order:
1. Apply 2-line patch, verify registry = 696 unique, commit + push main,
   verify on origin/main.
2. Convert batch8's 36 built pairs (batch8_stats.json: pairs_built 36,
   bound 741 records / 451 motions, paired 149 motions) to guides where
   the pipeline passes them; waveB early-bank clips (3,169 clips / 474
   motions, roles unknown) need pair-gating first, singles only until then.

## Oracle top-bank fetch — rechecked live Dec 17 ~00:52 CST
- physics-playground-pwa runner `oracle-ppp`: offline.
- Bannon runner `oracle-bannon`: offline.
- Workflow "Oracle staged clips pull (read-only tar)"
  (.github/workflows/oracle-staged-clips-pull.yml) is active but cannot
  run; NOT dispatched (dispatching to an offline runner queues until
  expiry, as Dec 15/16 probes did). No SSH/Tailscale route to
  bannon-oracle-vm available on this machine.
- Top banks (62300_63101, 37000_37500, 50000_50369, 34100_34400,
  51000_51300, 45280_45300) remain staged only on the Oracle VM at
  /data/2k/extracted/2k26-subsets/bakedfile03/Animation/Acts/Basic/.
  Fetch routes unchanged from MOVE_BANK_WAVEB_2026-12-17.md: runner
  online -> dispatch pull; or SSH/Tailscale; or land fg-01.bin parts
  074-625 (~55 GB) and extract bakedfile03.cak locally.
