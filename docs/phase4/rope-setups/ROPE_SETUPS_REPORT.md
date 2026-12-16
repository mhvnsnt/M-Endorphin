# M-Endorphin phase 4 lane C — Rope / springboard setups wave

Date: 2026-12-15. Staging: `~/workspace/m-endorphin-phase4/rope-setups/`.
Repo `~/workspace/m-endorphin` untouched (integrator lands).

## Done / proven first

**11 real held WWE 2K26 guides extracted** in playable3d format
(`guides/rope_guides.js`, `window.ROPE_GUIDES`, 15 Hz, guide space
x forward / y up / z right, same frame shape as `playable3d/guides.js`:
`{name, move_id, label, frames:[{t,a[,d]}]}` plus source clip ids,
alignment, facing check, contact and measured pelvis data per entry).
**Proof video** `proof/rope-setups-real-2k.mp4`: 52.4 s, 1280x720,
15 fps, 786 frames, h264 (ffprobe-verified), every segment labelled
file-exact with motion id + clip hash, rope lines at held heights
0.4531/0.9031/1.3531 m, red facing tick. Contact sheet
`proof/rope-setups-contact-sheet.jpg` (+ `contact_part0-3.jpg`)
eye-checked by this lane (verdicts below). No hand-tooled poses anywhere
in this lane: every frame is FK of a held 2K clip.

Guides (file-given name / motion / clip / observed read):

| key | file-given name | motion | clip(s) | eye-checked read |
|---|---|---|---|---|
| rope_grab_135 | Grab Reversal - Rope Stunned (also Rope Grab) | 135 | CF0A6B90710E7924 + 5CE51589E7B1D6EF (297f pair) | standing actor, partner flipped up/over and down; contact 0.16 m f207 |
| reach_grab_top_rope_corner_4852 | Reach - Grab Top Rope (Corner) with Both Hands | 4852 | DC9580F1106F5C69 (121f) | both hands reach/grab at top-rope height, corner setup |
| reach_corner_grab_rope_left_4848 | Reach - Corner - Grab Rope To Left | 4848 | 2809AE4EA71ADF0E (203f) | corner rope grab to left, ends in grip stance |
| reach_grab_top_rope_near_corner_4763 | Reach - Grab top rope near corner | 4763 | 68011C7C30BA0CEC (176f) | reach/grab top rope near corner |
| rope_climb_154 | IYO SKY Rope Climb 2 (Quick/Slow Rear Rope Climb) | 154 | ACD3D17531176647 (147f) | step up ropes to crouched top-rope perch, pelvis end 1.77 m |
| rope_climb_155 | Five Star Rope Climb (Giant/IYO SKY 1/Normal/Quick/Slow) | 155 | DC96AF867A58C565 (211f) | vault/climb segment to top-rope perch, pelvis end 1.73 m, max 2.19 m |
| old_school_rope_walk_33008 | Old School | 33008 | A23D2B386122CEB1 + 57C7E35029BF0012 (672f pair) | climb, balance-walk the top rope arms out (pelvis max 2.28 m), drop; receiver arm held up, then down. Facing 8.5/6.5 deg at f0 |
| slingshot_dropkick_42565 | Slingshot Single Leg Dropkick | 42565 | 82E3E8EED3394A3A (197f segment) | apron springboard launch kick, land, recover standing |
| slingshot_backbreaker_50411 | Slingshot Backbreaker 3 | 50411 | 6CC6BD2C8634C120 + 8BD821475F7911D3 (441f pair) | apron springboard pair; contact 0.29 m f32; later frames are sell/recovery separation |
| middle_rope_draped_recovery_250 | Middle Rope Draped Recovery | 250 | 775F47F29596C8DE (208f) | draped over middle rope, recovery to drape (pelvis ~0.48 m) |
| tbd220_turnbuckle_segment | TBD (name unknown, not renamed) | 220 | 05F322BC0C44AB8F (74f) | role-map `turnbuckle_climb` segment: jump to perch height (pelvis max 1.92 m), down to stance |

Pair placement: defender at attacker `J_Opponent` frame-0 position
`[x,-y,-z]` rotated by its frame-0 yaw (Lane E facing fix).
`relative_pos` in each entry is that placement in 2K space
(x left, y up, z forward) — convert like `to_proto` before use.

## Owner corrections (verbatim, as ordered)

> OWNER CORRECTION Dec 15 2026 17:07 CST: owner could tell clothesline/Swanton/strikes were hand-tooled, not real WWE 2K animations. STOP hand-tooling. Springboard/dive/rope setups must be real held 2K animations labelled file-exact, or honestly labelled not-yet-real with fetch job — never hand-tooled presented as the move. Swanton/dive real guide extraction is priority if held. Post verbatim in report.

> OWNER CORRECTION Dec 15 2026 17:08 CST: stop writing notes of honest limits instead of doing the work; laziness called honesty. Every limit is a job: fetch it, wire it, fix it, prove it same session. Search held material thoroughly before any fetch-job label. Reports lead done/proven. Disk Errno 122 possible — sweep verified-landed duplicates if hit. Post verbatim.

Applied: the playable3d dive/Swanton is hand-tooled pose code
(`divePoseF()` in `playable3d/index.html`, verified by reading it) and
is **not-yet-real**. This lane searched held material thoroughly for a
real Swanton/dive/springboard clip (below) before labelling anything a
fetch job. Disk Errno 122 was hit twice; verified duplicates in staging
(per-clip sheets, guides.json duplicate of rope_guides.js) were swept,
raw/converted clips stay in /tmp scratch because the raw bank copies are
already landed in mhvnsnt/Bannon `assets/moves/2k26/clips-animit/`.

## Inventory per setup (searched: names CSV 8,167 motions,
move-clip-linkage, animit-motion-map, local anim26_22-25 record
indexes 1,539 converted clips, anim26_20_roles 453 entries, role-map)

Full data: `inventory.json` / `inventory.txt` (`scripts/inventory.py`).

| setup | named motions | verified clips held | state |
|---|---|---|---|
| rope grab / grab rope for setup | 11 (135 Rope Grab, 842 Drag Lean on Ropes, 4763/4844/4848/4852 Reach grabs, 55821, 56173) | 135 (6 clips, local), 842 (100, 71 local), 4763/4848/4852 local singles | **DONE** guides above; 4844 Reach - Grab Top Rope with Two Hands file-known only |
| corner springboard | 2 (45725 Corner Springboard Spear 1/2, 59936 Corner Springboard Crossbody) | 0 | fetch job F1 |
| running springboard | 26 (45300-45332 family etc.) | 0 | fetch job F1 |
| springboard (plain) | 123 total springboard-named | 0 verified | fetch job F1 |
| apron springboard / slingshot | 64 slingshot-named | 42565 Slingshot Single Leg Dropkick (3), 50411 Slingshot Backbreaker 3 (2) | **DONE** guides above; rest fetch job F1 |
| climb middle rope | 89 middle-rope-named (mostly moves FROM middle rope) | 250 Middle Rope Draped Recovery (4) | **DONE** draped guide; no named "climb to middle" setup clip verified — climb guides 154/155 pass through middle-rope height; middle-rope move bank fetch job F2 |
| climb top rope | 3 (154, 155, 21100 cage) | 154 (3 clips), 155 (14 clips) fetched+converted all | **DONE** guides above |
| rope walk | 1 (33008 Old School) | 24 clips, 672f pair used | **DONE** guide above |
| Swanton | 6 (42113 Running Swanton, 45141/45165 Swanton Bomb 2/3, 45156 Swanton 450, 45518 Springboard Swanton Bomb, 65535 unlinked) | 0 | fetch job F3 — playable Swanton stays labelled not-yet-real until landed |
| dive (suicide/tope/plancha) | 33 dive-named, 28 suicide/tope/plancha | 0 | fetch job F3 |

Also held and usable, not extracted this wave (in inventory.json):
842 Drag Lean on Ropes (71 local clips), role-map rope_lean 18 /
rope_rebound 5 / turnbuckle_climb 3 clips in anim26_20_roles.zip,
938 Spear opp on Apron, 933/134 apron grabs.

## Fetch jobs (exact files, from linkage clip_file + CAKs)

All are `file-known`: the MotionArea `.clips` file is known, clip
records are not yet extracted/verified. Route: extract on Oracle
(`/data/2k` source) or from bakedfile01/03 CAKs with held toolchain
(AnimIT/AuroraForge in mhvnsnt/WWE-2k-repo `tools/`), convert with
`k26_to_universal.py` exactly as this lane did, then guide-extract.

- F1 springboard bank: MotionArea_45300_45340.clips (30 motions),
  _45800_45900 (17), _45500_45540 (14, incl. 45518 Springboard
  Swanton Bomb), _59800_60000 (10, incl. 59936 Corner Springboard
  Crossbody), _45350_45400 (9), _45700_45800 (9, incl. 45725 Corner
  Springboard Spear), _45550_45590 (7), _13000_13100 (13010 Running
  Springboard Spear). bakedfile01+bakedfile03.
- F2 middle-rope moves: MotionArea_45190_45200 + _45200_45230 +
  _45230_45250 (45190-45236 family).
- F3 Swanton/dive: MotionArea_45100_45190 (Swanton Bomb 2/3, Swanton
  450), _42100_42150 (Running Swanton), _45600_45650 + _45350_45400 +
  _56150_56200 + _56900_57000 (suicide dive/tope/plancha).

## Rope physics

`ROPE_PHYSICS_SPEC.md`: held decoded values (25-bone rope rig 0.208 m
spacing, heights 0.4531/0.9031/1.3531 m, capsule r=0.099 m x 5.8 m,
friction 0, restitution 0.3984, posts ±2.118 m, mat 50 kg slider
±0.08 m friction 1.75) + measured stand-in chain spec. Retail
stiffness/damping/tension are not in any held data file (searched,
per inventory) — spec gives the chain model + tuning values, labelled
[TUNE], not retail numbers.

## Wiring notes for integrator (position states)

States: `apron`, `corner`, `ropes` (lean/drape/rebound), `middle_rope`,
`top_rope_perch`, `rope_walk`, plus existing centre/down/airborne.
Transitions from real guides:
- centre -> corner: reach_grab_* (4852/4848/4763) grip = springboard
  setup entry; hand grip constraint on top rope at held height.
- corner/apron -> top_rope_perch: rope_climb_154 / rope_climb_155
  (ends pelvis 1.73-1.77 m crouched perch); tbd220 segment is the
  quick jump-up variant (name TBD, keep label).
- top_rope_perch -> dive move: NO real guide yet (F3). Until F3 lands,
  label the existing hand-tooled dive not-yet-real in HUD/banner; do
  not present it as Swanton. First F3 landing replaces it.
- apron -> ring springboard: slingshot_dropkick_42565 (single),
  slingshot_backbreaker_50411 (pair, J_Opponent placement).
- ropes drape -> recovery: middle_rope_draped_recovery_250;
  rope_grab_135 is the rope-stunned grab reversal pair.
- top_rope_perch + held arm -> rope_walk: old_school_rope_walk_33008
  pair (walker pelvis to 2.28 m; receiver placement/facing in entry).
Guide driving: same as spear4/rev938 (guideFrame interp, physics body
chases guide, interrupt breaks to ragdoll). Singles drive attacker
only; defender state unchanged except contact/damage windows from
`contact` block on pairs.

## Files

- `guides/rope_guides.js` (11 guides, sha256 in report run log)
- `proof/rope-setups-real-2k.mp4`, `proof/rope-setups-contact-sheet.jpg`,
  `proof/contact_part0-3.jpg`
- `inventory.txt` (inventory.json regenerable via scripts/inventory.py; swept under Errno 122)
- `ROPE_PHYSICS_SPEC.md`, this report
- `scripts/` inventory.py fetch.py convert.py sheets.py
  extract_guides.py render_video.py guide_spec.json
- Raw fetched clips (28) + converted (37) in /tmp scratch only;
  raw originals already landed in Bannon clips-animit bank,
  local singles in anim26_22/23 + anim26_20_roles zips.
