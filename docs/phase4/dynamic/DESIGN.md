# M-Endorphin Dynamic Positions + Ring Awareness + Video Mocap — DESIGN

Boss order 2026-12-15 20:35 CST. **Design only — no proof claims, no substitute
videos, nothing hand-tooled shown as working.** Innovation layer ON TOP of the
commercial base. Order is law (boss 20:32): pulled base first and proven
(WWE 2K26 base + Endorphin/Euphoria/GTA pulled systems), then position
variants, then video-mocap intake. Hand-built ideas never replace a base that
exists and never pose as proof of the base.

Reference correct move: **Clothesline 14 (motion 42556)** — boss-confirmed
20:34: rebound + running move in the files/data, connects correctly, does
everything correct. It is the calibration standard for every gate below.
Boss question that started this: can it also be a standing strike? Answer in
this design: yes as a *position variant* (§2), altered the way a wrestler
actually alters it, gated until it looks right — and the same generalization
runs both ways across the whole move library.

---

## 1. Source-first: what 2K already does (build on it, don't reinvent)

2K's move system is already position-contextual. Create-a-Moveset sections in
the commercial games: Standing (strikes, combos, chain/groggy grapple), Ground
(facing up/down), Corner (strike, groggy, grapple, seated, tree-of-woe),
Ropes (groggy against ropes), Apron (strike/springboard/grapple vs in-ring,
apron, ringside opponents), Diving, Running (running strikes/grapples +
Irish-whip rebound grapples), plus carry/drag, whip, springboard, finisher
contexts (announce table etc.). Directional stick input alters strikes and
grapples; running + strike/grapple button selects the running variant;
apron moves change with opponent position. The held 2K26 data reflects the
same structure in family counts (§6).

What 2K does NOT do, and is therefore our innovation layer:
- A move authored for one context is locked to that context. A running
  clothesline cannot be thrown standing; a standing strike cannot be thrown
  at a run unless a separate running version was authored and assigned.
- Context is discrete (standing / running / corner...), not continuous
  (approach speed, angle, distance, ring zone, opponent state are thresholds,
  not inputs that reshape the move).
- No ring-awareness model beyond trigger volumes: wrestlers don't choose
  position for the hard camera, feed/cut-off, or work a zone on purpose.

Design rule: **variants are generated from the pulled source move, never
authored from scratch.** The source clip pair (attacker + defender guides,
contact frame, grip points, sell, end state) is the invariant core. A variant
changes only the entry conditions and the physics dressing around that core,
then must pass the same gates the source move passes (§2.4). If a variant
cannot pass, it does not ship — the move stays in its source positions only,
and that is recorded per move, not hidden.

No improvised limiters (standing law): every character can attempt every
variant; stats decide how WELL (speed, balance recovery, sell absorbed,
damage), never WHETHER. A variant that looks wrong for physical reasons
(too far, wrong height, no footing) fails the look-right gate for that
attempt and resolves as whiff/stumble through the Endorphin layer — it is
not greyed out in a menu.

## 2. Position-variant system

### 2.1 Position/context axes (entry conditions, generalized)

A move's entry condition becomes a point in a context space instead of a
single menu slot:

| Axis | Values (continuous where marked *) |
|---|---|
| Attacker locomotion | standing, walking*, running*, rebounding (rope velocity*), springboard, diving (height*), apron, corner-seated/top, ground |
| Defender state | standing, groggy, running toward*, rebounding*, cornered, ropes-leaning, apron, seated, downed prone/supine, kneeling, carried |
| Relative geometry | distance*, approach angle* (front/side/behind), height delta* (apron/mat/floor/top rope) |
| Ring zone | center, ropes (which side), corner (which), apron, outside, announce table / barricade vicinity |
| Momentum | attacker speed*, defender speed*, combined closing speed* |

Source move occupies its authored point(s). Variant generation explores
neighbouring points: standing↔running↔rebound first (boss's example), then
apron↔mat, corner↔ropes, ground↔kneeling, dive height steps.

### 2.2 What alters (and how — the way wrestlers actually do it)

Studied from real matches (§4 protocol) and from 2K's own authored variant
pairs (same move name, standing vs running versions in the library are
ground truth for how the alteration should look — mine those pairs first,
they are pulled commercial examples of exactly this transformation):

- **Approach velocity / root motion:** running variant keeps run-in root
  motion, contact happens at closing speed; standing variant replaces run-in
  with a step-in / plant foot, shorter travel, weight shift instead of
  momentum. Rebound variant adds rope-return velocity and the defender's
  rebound feed timing.
- **Windup:** standing strike gets a visible load (shoulder turn, arm cock)
  the running version doesn't need; running version of a standing strike
  drops the windup, arm extends earlier, body lean increases.
- **Contact point & timing:** contact frame stays the anchor; everything
  before it retimes, everything after (sell, fall, end state) is source.
  Contact height adjusts to defender state (groggy slump, kneeling) via
  guide-IK on the striking limb only, within joint limits.
- **Sell scaling:** defender sell impulse scales with closing speed and
  attacker mass/stats — a standing clothesline rocks him, a rebound
  clothesline flips him. Sell *shape* (rotation direction, landing, end
  state) stays source; magnitude scales. 2K end state preserved (reaction
  principle, boss 20:14): spear still ends face-up back-down.
- **Recovery/balance:** attacker follow-through differs — running variant
  carries past, needs balance recovery steps (Endorphin layer); standing
  variant recovers in place. Whiff behaviour differs the same way.
- **Grip moves:** grapple variants alter entry grip acquisition (reach,
  pull-in distance) but grip points and hold phases are source.

### 2.3 What must NEVER alter

- Grip points, contact part pair, contact frame relative to sell start.
- Rotation integrity: defender/attacker yaw+roll trajectory shape through
  the move (Triple Clotheslines getup rotations lesson, boss 20:33).
- End state and down-state identity.
- Bone names / rig: variants live in guide+physics space; retarget bridge
  maps to the 175-joint 2K rig, model bones never renamed.
- The source move itself: variants are new entries beside it, source entry
  untouched, boss-confirmed moves (Clothesline 14) never modified.

### 2.4 Look-right gate (measured, permanent, all variants)

Every variant passes the full gate stack before it exists in game. Fail =
variant quarantined with numbers, move keeps source positions only.

1. **Facing gate** (existing, facing_gate.py): facing recomputed frame-0 +
   contact, both bodies, class tolerance (face-to-face ≤65° after
   deterministic correction; behind/side classes labelled).
2. **Positioning gate** (existing): contact ≤0.35 m, grip hand-to-hand
   ≤0.35 m in hold phases, separation sane, pelvis heights sane for zone.
3. **Interaction gate** (facing lane, boss 20:33): grip continuity, pull-in
   separation must decrease into strike range, strike contact before/at
   defender fall, no phantom sells, no separation teleports.
4. **Rotation gate** (boss 20:33): yaw/roll trajectory vs source shape,
   getup/pickup rotations present and continuous, no orientation snaps.
5. **Contact-timing gate** (boss 20:24): reaction starts within 1 sim frame
   (1/60 s) of measured contact; no hardcoded reaction times.
6. **No-slide gate** (boss 20:26): pelvis travel matches limb drive (crawl,
   roll, run-in foot plants); sliding = fail.
7. **Variant-specific:** closing speed at contact within the band real
   matches show for that variant class (§4 data); foot plant before
   standing-variant contact (no floating strike); balance recovery steps
   present after running-variant whiff/contact; sell magnitude monotonic
   in closing speed (faster approach never sells less).
8. **Eye check:** per-variant full-length video, name+variant on screen,
   side+top views, checked before boss sees it. Rendered frames == guide
   frames + end hold (no chopped proof).

Calibration: Clothesline 14 source numbers define the passing band; its
standing variant must land in the same contact/facing/rotation bands with
only the §2.2 alterations differing.

### 2.5 Worked example — Clothesline 14 standing variant

Source: rebound/running, defender feeds off ropes, attacker running,
arm contact at closing speed, defender flips/sells, attacker carries past.
Standing variant: attacker planted, defender walking in or groggy-standing;
step-in + shoulder load replaces run-in; contact same arm-to-chest pair,
same contact frame anchor; sell scaled down (rock back / stagger / fall
without flip, by stats+closing speed); attacker recovers in place, arm
follow-through across body. Reverse example: standing strike (e.g. a
standing lariat from strike_stand family) at a run: drop windup, add
run-in root motion + lean, sell scaled up, carry-past + balance steps.
Both directions generated from the same machinery; 2K's own standing/running
name-pairs validate the transformation parameters before we generalize to
moves 2K never paired.

## 3. Video mocap pipeline (industry-standard, free/open first)

Goal in boss's words: watch wrestling video, mocap it, understand what's
happening in the ring, map it right in game no matter the camera angle.
That decomposes into four standard problems, each with a proven stack.
**Licence honesty first:** the best 3D body-recovery methods sit on SMPL /
SMPL-X body models, whose licence is non-commercial research/education/art
only (commercial via Meshcapade). Code around them is often MIT, but the
body model is the blocker for shipping derived data commercially. Design
therefore has two tracks: (A) fully permissive 2D-keypoint + ring-geometry
track that we can ship, (B) SMPL track for internal study/reference only
unless/until licensed. Never present track-B output as shippable.

### 3.1 Stack

| Stage | Tool | Licence | Role |
|---|---|---|---|
| Person detection + 2D pose | RTMPose / RTMW (MMPose, OpenMMLab) | Apache-2.0 code; check checkpoint terms before shipping weights | 17 COCO or 133 whole-body keypoints (body+feet+hands+face), top-down, real-time CPU |
| Lightweight pose (browser/phone, single) | MediaPipe Pose Landmarker (BlazePose GHUM) | Apache-2.0 | 33 landmarks, hip-centred 3D world landmarks in metres; quick checks, live preview |
| Multi-wrestler tracking | BoT-SORT (MIT) / ByteTrack (MIT) | MIT | Tracking-by-detection; BoT-SORT adds camera-motion compensation for panning broadcast cams + optional ReID appearance; ByteTrack low-confidence second pass keeps occluded tracks alive |
| 3D body recovery (study track) | 4D-Humans / HMR2.0 (MIT code), WHAM, GVHMR | Code MIT/research; **SMPL/SMPL-X body model NC** | World-grounded SMPL motion, global trajectory, foot-contact; GVHMR gravity-view coordinates; WHAM camera-motion fusion |
| Camera/ring calibration | Homography + PnP from ring landmarks (OpenCV, Apache-2.0) | Apache-2.0 | §3.3 |
| Retarget | Mapping bridge (ours, glue) | — | Keypoint/SMPL joints → guide joints → 175-joint 2K rig; model bone names never renamed |

Avoid: OpenPose (non-commercial), YOLO-pose via Ultralytics (AGPL) unless
licence accepted deliberately, StrongSORT (GPL-3.0).

### 3.2 Multi-wrestler tracking through contact/occlusion

Wrestling is worst-case tracking: two bodies in sustained contact, grapples
merge silhouettes, lifts invert bodies, ropes occlude, broadcast cuts.
Standard mitigations, layered:
- BoT-SORT with camera-motion compensation (broadcast pan/zoom) + ReID
  appearance gallery (gear colours are strong identity cues).
- Pose-keypoint association, not just boxes: when boxes merge in a grapple,
  keypoint sets + predicted joint motion keep identities separated.
- Track stitching across cuts: identity re-acquired by appearance + ring
  position continuity (§3.3 coordinates make "same place in ring" a cue
  independent of camera).
- Contact-aware handling: during a held grapple, identities are locked by
  grip points; identity swap during contact = pipeline failure, flagged
  for manual correction, never silently accepted.
- Referee/manager/valet are extra tracks, classed separately; crowd is
  background, masked out by ring-zone polygon.

### 3.3 Ring coordinate mapping (angle invariance)

The ring is a known calibration object — better than a soccer pitch because
it's small, rigid, and always in frame:
- **Known geometry:** WWE/major-promotion ring 20 ft × 20 ft (6.10 m) inside
  ropes; apron ~1–2 ft beyond ropes each side; mat ~3.5–4 ft above floor;
  three ropes, top rope ~40–52 in above mat (sources vary — measure per
  promotion/era, store per-source ring spec, never assume); posts ~8 ft.
  Indie rings 16/18 ft — ring size is a per-video parameter, estimated from
  wrestler height vs rope spacing when unknown.
- **Landmarks:** 4 corner posts/turnbuckles × 3 rope heights, rope lines
  (4 sides × 3), apron edges, mat corners. Detect lines/corners per frame
  (classical CV + learned keypoints), solve homography for the mat plane +
  full camera pose (PnP) using post/rope heights as 3D points.
- **Output:** every wrestler joint mapped to ring coordinates (origin ring
  centre, axes to corners, metres). Same spot from hard cam, ringside cam,
  or crane = same ring coordinates. Camera angle becomes metadata, not a
  variable in the data. This is the sports-analytics standard (field
  homography / camera calibration vs known template) applied to a ring.
- **Broadcast reality:** cuts every few seconds, zooms, replays. Pipeline
  segments by shot, calibrates per shot, stitches in ring coordinates.
  Replay/slow-mo detected and excluded from timing data.
- **Arena mapping:** entrance ramp, stage, barricade, announce table placed
  in the same coordinate frame per venue (hard-camera side = reference
  direction, §4), so outside-ring spots map too.

### 3.4 From video to game data (three products, in order of value)

1. **Ring-awareness data (ship-safe, track A):** positions, zones, facing,
   speeds, distances, timing of spots — feeds §4 model and AI. No body
   model licence involved; keypoints + geometry only.
2. **Move reference data:** contact timing, closing speeds, separation
   curves, sell magnitudes for real moves — calibrates §2.4 gate bands and
   variant parameters against reality.
3. **Animation intake (track B, licence-gated):** SMPL motion → guide
   joints → retarget bridge → 175-joint rig, for moves missing from 2K
   library. Quality gates vs source mocap: joint-angle error, foot-slide
   (no-slide gate), contact-frame accuracy, identity-swap count = 0,
   ring-coordinate trajectory error. Video-derived clips are labelled
   VIDEO-MOCAP source in registry, never passed off as commercial mocap;
   they enter only where no pulled commercial clip exists (ready-made
   first), and are replaced if a commercial source lands.

### 3.5 Quality gates (video mocap)

- Calibration reprojection error per shot (pixels + cm on mat); shot
  rejected if ring landmarks insufficient — no guessing coordinates.
- Keypoint confidence floor per joint; low-confidence joints marked, not
  interpolated silently across contact.
- Identity swaps = 0 per spot; track fragmentation reported.
- Foot-slide and contact-timing gates identical to §2.4 — video data meets
  the same bar as extracted guides or it's study-only.

## 4. Ring psychology / awareness model

### 4.1 Ring zones and awareness state

Zones: centre, ropes N/E/S/W (hard-cam side marked), corners ×4, apron ×4,
outside ×4, ramp, announce table, barricade, steps. Per wrestler, per
tick: zone, facing (vs opponent, vs hard camera, vs ropes/corner), distance
to ropes/corner (escape/feed options), opponent zone+facing, referee
position, crowd-facing orientation. Hard camera is a fixed arena direction;
"working to hard camera" = choosing facing/position so the spot reads on
the main broadcast angle — real wrestlers do this constantly, AI must too.

### 4.2 Positioning rules wrestlers actually use (model inputs)

- **Feed / base:** defender positions to receive (centre ring, facing hard
  cam, correct distance for the move's travel); attacker cuts off escape
  routes (between opponent and ropes/tag corner).
- **Cut-off:** heel intercepts comeback, drags babyface back to heel corner
  / centre, keeps him from tag/ropes.
- **Zone control:** corner = trap (limited escape, corner moves open);
  ropes = rebound/feed resource and escape; apron = danger (apron moves,
  falls to floor); outside = brawl/dive landing zone, count-out pressure.
- **Camera awareness:** big spots oriented to hard cam; selling faces
  hard cam/crowd; wrestlers reposition (roll, crawl — prone crawl to
  ropes, boss 20:26) toward ropes/camera rather than sliding.
- **Match structure at move-selection level:** shine (babyface offence,
  centre, fast variants) → heat (heel control, corner/ground, holds,
  cut-offs) → hope spots → comeback (running/rebound variants, crowd
  facing) → finish (signature/finisher contexts). AI move selection
  weights by phase, zone, opponent state, stamina/damage, crowd heat —
  not random from the whole list.
- **Referee awareness:** ref position occludes/permits heel tactics
  (low blow, leverage pins); ref count drives downed-state urgency.

### 4.3 Match-study protocol (how we extract this from real matches)

Per match: shot segmentation → calibration → tracking → ring-coordinate
trajectories (§3). Per spot, tagged record: timestamp, wrestlers, move
(named in 2K move-list terms where possible), attacker/defender zones,
facing vs hard cam, entry context (standing/running/rebound/corner/apron/
ground — the §2.1 axes), closing speed, contact timing, sell, end state,
phase (shine/heat/comeback/finish), crowd reaction marker. Aggregates:
zone occupancy heatmaps, variant frequency (how often real wrestlers throw
running moves standing etc. — direct evidence for §2), closing-speed bands
per variant class, feed distances, time-in-zone by phase. Study set:
start with matches featuring moves already in our library (Clothesline 14
class first) so video data calibrates against held commercial clips.
Rights note: study/analysis of broadcast video for internal design data;
no broadcast footage or derived body-model data ships in game (track A/B
split, §3).

## 5. Sequence (base first — boss order)

1. **Base proven:** full 2K26 base bound + Endorphin base wired, gates
   green (facing/positioning/interaction/rotation/contact/no-slide).
   Nothing in this doc blocks or jumps that queue.
2. **Variant parameter mining:** extract 2K standing↔running name-pairs
   from held library; measure alteration parameters (§2.2) from pulled
   pairs. Then Clothesline 14 standing variant as first generated variant,
   full gate stack + eye-checked video.
3. **Variant rollout by family** (§6 matrix), counts vs denominator each
   wave, quarantines named.
4. **Ring-awareness model** into AI/opponent positioning (zones, hard-cam
   facing, feed/cut-off, phase weights) — data from §4.3 study, starting
   with manual tagging before pipeline automation.
5. **Video-mocap pipeline** track A (keypoints+ring mapping) → study data
   at scale; track B animation intake only where commercial library has
   no clip and licence position is explicit.

## 6. Counts / denominators (held family counts, 8,321 library moves)

| Family | Moves | Variant axes that apply first |
|---|---:|---|
| grapple_front | 3,306 | entry distance/angle, corner/ropes/apron context, defender state |
| strike_stand | 1,333 | → running, → rebound |
| taunt | 1,125 | zone/facing only (hard-cam) |
| ground | 654 | defender prone/supine/kneeling, attacker standing/running entry |
| corner | 652 | → ropes, → centre with cornered defender state |
| dive | 489 | height steps, apron/springboard/top, target zone |
| rope | 186 | rebound speed, which ropes, apron side |
| grapple_back | 154 | entry angle, corner context |
| strike_run | 144 | → standing, → rebound (Clothesline 14 class) |
| system | 83 | context only |
| carry | 65 | carry position, destination zone |
| apron | 55 | → mat edge, → outside |
| springboard | 50 | rope height, entry speed |
| whip | 25 | destination (ropes/corner), rebound follow-up |
| **Total** | **8,321** | +292 non-move, 2,353 reversal clips (reversals get variant treatment as defender-state entries) |

Matrix denominator: 8,321 moves × applicable variant axes per family —
reported per wave as variants generated / gate-passed / quarantined, never
as a single inflated number. Standing↔running↔rebound axis alone covers
strike_stand 1,333 + strike_run 144 + rope 186 = 1,663 moves first wave
candidate pool (before per-move applicability/gate results).

## 7. Open questions for boss (real game decisions only)

- Variant availability in controls: same button, context decides (2K way),
  or player chooses standing vs running version? Design assumes context
  decides + stick direction alters, matching 2K.
- Sell scaling ceiling: standing variant of a finisher-class running move —
  full sell or scaled? Design assumes scaled by closing speed, stats
  decide how well.
- Match-study set: which promotions/eras first for ring-psychology data?
  Design assumes matches using moves already in library first.

## Boss correction 2026-12-15 20:38 — position-applicability, animation unchanged
Standing clotheslines already exist multiple in 2K. Point is NOT authoring a new variant animation: SAME animation made applicable/working from other positions (Clothesline 14 from standing; dive it from middle rope; from top rope if wanted — not just a diving move). Animation core unchanged; entry/approach/height/launch/closing-speed context adapts around it; gates prove look-right per position. Mining 2K pairs = learn context adaptation, not copy separate animations as ours.
