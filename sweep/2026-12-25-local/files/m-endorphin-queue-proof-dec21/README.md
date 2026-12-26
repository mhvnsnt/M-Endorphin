# M-Endorphin queue proof renderer + gates (Dec 21, staged dec18/19 only)

Not used: `~/workspace/m-endorphin-modtools-dec20` (flagged clone, untouched).
Nothing rendered yet. Ready for sibling guide JSON:
`python3 render_guide.py GUIDE.json [--key K|--all] [--check-only] [--allow-fail]`
Gate FAIL blocks render (exit 2); `--check-only` writes `out/gate_report.json` only.

## Files
- `render_guide.py` — adapter CLI/reel (new). 1280x720, hold0 15f / hold1 20f,
  step guide->30fps out, camera base dist 3.3 pelvis-midpoint follow
  (0.35 frame0 + 0.65 current XZ; Dec21 queue53 framing fix: target_y =
  21f-smoothed pelvis-midpoint height floored at 0.82m, dist adapts up
  (31f max-dilate + 31f smooth) to keep joints+0.16m inside y126..712 /
  x20..1260, i.e. below the 118px header and above the bottom),
  header name+gate metrics, frames JPG +
  contact-sheet + ffmpeg libx264 mp4. Full segment frame 0..last inclusive.
- `guide_io.py` — adapter loader (new, format-flexible, see below).
- `gates.py` — adapter consolidated gates (new code, staged thresholds).
- `render_lib.py` — `m-endorphin-tired-dec18/render_lib.py`
  (JOINTS, Cam, draw_body, draw_ring, bg, orange/blue identity), one
  Dec21 queue53 patch: `Cam(..., target_y=0.82)` (height defaults to
  target_y+1.03, the original 1.85/0.82 offset) for vertical follow.
- `render_lib2.py` — `m-endorphin-bodyupgrade-dec18/render_lib2.py`, one line
  patched: imports sibling `render_lib` instead of the staged tired dir.
  `draw_body2` = muscle-belly tapered procedural body, same 15 joints/camera/
  colours, joint positions bit-identical to draw_body. Best body in dec18/19;
  note no staged reel actually called it (extremes-dec18 imported it, drew
  old draw_body; facing-rebuild-dec19 reel also old draw_body).
- `facing_gate.py` — verbatim `m-endorphin-facing-gate-dec19/facing_gate.py`.
- `originals/` — verbatim staged sources for every threshold used.

## Input format expected
Canonical staged guide (facing-rebuild-dec19/build_guides.py; arena-dec18
build_beats.py `frames_to_array`): dict keyed by move key ->
`{name, frames:[{t, a:{joint:[x,y,z]}, d:{joint:[x,y,z]}}]}`, as `.json`
or JS `window.GUIDES...={...};`. 15 joints, metres, Y up:
`pelvis chest head shL elL haL shR elR haR hipL kneeL footL hipR kneeR footR`.
Rebuilt overlay t step = 1/30 (every 2nd 60Hz frame, origin = attacker
pelvis frame0 XZ). Also accepted: single entry, list, `{beats|entries|
guides|moves:[...]}`, raw `{a|atk|attacker|PA:[[[x,y,z]x15]...], d|...,
fps|hz}`, per-frame `[[a15,d15],...]`. fps from field, else 1/median(t
step) snapped to 24/30/60, else 30. Optional per entry: `key/move_id`,
`sub`, `raw_between` (or `facing_fix.raw_between`), `source_behind`,
`expected_frames`. Single-actor (no `d`) renders; facing/contact skipped
and labelled in warns.

## Gate thresholds (all FAIL unless marked WARN)
Facing — facing-gate-dec19/facing_gate.py `check_beat` + facing-rebuild-dec19/
rebuild.py `judge` (AUDIT_REBUILD_ALL1450: all three criteria together):
- standing start (sep0_xz>=0.30m and both pelvis_y0>0.6) and not
  source-behind: face0 <=90deg each body (angle facing->opponent, XZ).
  `raw_between<=120` counts as source side/behind evidence (rebuild audit);
  no raw_between supplied = strict facing_gate, no exemption.
- raw_between>120 and between-facings <60deg: FAIL (collapse).
- |between - raw_between| >45deg: FAIL (only if raw_between supplied).
  Sell-trajectory traj_ang>60deg (rebuild) needs raw defender clip, not in
  guide JSON: NOT checked here, named gap.
Setup/contact — midair-setup-dec18/SETUP_GATE.md 1-3 + setup-audit-dec18/
classify_setup.py `broken/warn`:
- sep0_xz <0.05m FAIL coincident; 0.05-0.30 WARN close start.
- contact_min (min joint-joint distance, named pair+frame) >0.35m FAIL.
- pelvis_sep_min <0.10m sustained >=12f@60Hz FAIL (scaled: >=6f@30Hz);
  pelvis_sep_min <0.18 WARN. face0 both >65 standing WARN.
- Strict standing setup (groundbranch-dec19/build_proof.py: sep0>=0.3,
  both pelvis_y0>0.6, contact_min<0.35) reported as
  `strict_standing_setup_pass`, not a universal FAIL (down-start segments).
Down-orbit — pinorbit-dec18/gate.py `fails` (= fixbroken-dec19/fixlib.py
`down_fails`), applied only when both end down (pelvis_y_end<0.45 both):
- both start up and sep0<0.30 FAIL; sep_end>1.15 FAIL;
  contact_down_med>0.45 FAIL; orbit_down>90deg FAIL only without pin
  arrival (sep_end>0.85 or contact_down_med>0.30);
  sep0<0.30 and orbit_all>180 both-up FAIL.
Evidence/quality — fixbroken-dec19/fixlib.py `evidence_metrics` FAIL,
tired-dec18/pair_gate.py stricter values WARN:
- max_joint_speed >32 m/s FAIL (>20 WARN); pelvis_y_min<-0.15 or
  min_y<-0.30 FAIL (min_y<-0.10 WARN); end pelvis speed >3 m/s FAIL.
Full-segment (adapter-added, no staged threshold): shape (F,15,3), finite,
t monotonic, expected_frames match if supplied, time gap >2.5x median dt
WARN; renderer always covers frame 0..last.
FPS adaptation: staged gates ran 60Hz exact poses; frame-count and speed
metrics here use guide fps (reported in gate_report.json).

## Verified (no render)
py_compile all modules; synthetic 31f@30Hz guide JSON and JS-wrapper form
`--check-only` PASS (face0 [0,0], contact 0.122m haR->chest); same guide
with defender flipped FAIL `facing_def_away`, render blocked. No frames/mp4
produced in this directory.
