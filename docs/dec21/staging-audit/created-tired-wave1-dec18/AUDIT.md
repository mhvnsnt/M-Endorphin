# Created-tired batch wave 1 (Dec 18, 2026 late)

Owner orders 21:15–21:18 CST: tired variations/deliveries/impacts + velocity
versions across strikes, grapples, dives, submissions and every animation with
a tired-capable ending; one-tired moves get diverse/looser tired variations;
Rocket Kick created-tired liked; source tired lay-outs confirm 2K ways.

## Labelling correction (owner 21:49 CST)
Slapjack was labelled standing strike, wrong — it is a standing front
grapple. Every move label must come exactly from WWE 2K26 files, no guessing.
Our family counts below use `cat` from animit-move-map.json, which is
map-derived (Slapjack motion 50788 sits there as strike_stand, proved wrong),
so they are UNVERIFIED family labels, not file labels. Registry entries carry
cat_map_derived + file_label=null +
label_status=unverified_map_derived_pending_file_label_gate; proof video
titles carry no family label and subs mark map-cat UNVERIFIED. File-true
labels come from the parallel every-move labelling lane (coordinate via
AGENT_COMMS; not duplicated here).

## Result: 212 / 227 created-tired PASS, 15 FAIL quarantined
Candidates = gate-pass fresh attacker-up/defender-down branches from the
1,449-branch census (tired_census.csv). Verified sum: grapple_front 158,
unknown 22, strike_stand 21, corner 15, ground 5, carry 2, taunt 2, dive 1,
system 1 = 227. No submission branch and no named dropkick branch exists in
the 227 (checked by name); Rocket Kick 1 / Leg Drop 5 / Enzu Lariat are the
lay-out strike types present. Submission tired variants need candidates from
outside this census set (next wave).

| Map-cat (UNVERIFIED) | Candidates | Created PASS | FAIL |
|---|---|---|---|
| grapple_front | 158 | 150 | 8 |
| unknown | 22 | 20 | 2 |
| strike_stand | 21 | 19 | 2 |
| corner | 15 | 12 | 3 |
| ground | 5 | 5 | 0 |
| carry | 2 | 2 | 0 |
| taunt | 2 | 2 | 0 |
| dive | 1 | 1 | 0 |
| system | 1 | 1 | 0 |
| **total** | **227** | **212** | **15** |

FAIL reasons (quarantined, not shown as proof): pelvis penetration in
aftermath 11, below floor 4, aftermath too short 1 (one entry has two
reasons). Named fails are in created_tired_registry.json (status FAIL).

## Method (CREATED-VARIANT, labelled; not source branches)
- Source pair intact through splice frame: attacker landing (pelvis minimum)
  for moves where attacker lands down; defender impact +14f for stay-up
  strikes. Defender = full source branch untouched.
- Donor tired segment from a real source tired branch, four 2K ways matched
  and rotated for diversity: both-down lay-out 51, pin-cover 51,
  delayed get-up 53, collapse stay-down 57 (of 212 PASS). 128 unique donor
  clips used; donor pool 192 (both-down 65, collapse 69, delayed 31,
  pin-cover 27). Donor segment yaw-aligned, pelvis-anchored at splice,
  50f smoothstep blend from frozen splice pose, bone lengths re-enforced,
  floor clamp −0.05m on created aftermath only.
- Orientation lock: per-frame counter-rotation locks aftermath body yaw to
  source landing yaw (default stays perpendicular, no rotation on back).
- Yaw/spin: evaluated per entry with yaw_physics.predict_spin from measured
  supine on-back source yaw rate; spin applied ONLY where trigger fires
  (|omega|≥0.35 rad/s and predicted ≥15°). 20/212 triggered, applied
  −88.9°…+55.7° (median ~31°); 192 no-trigger stay put. Direction/magnitude
  from measured geometry, friction-decelerated profile, never random.
- Velocity: 36 velocity_fast_1.3x variants across families
  (velocity_variants.json): core time-warp ×0.77, impulse ×1.3, yaw
  recomputed. Estimates labelled — no 2K friction/stamina values held.
- Gates per entry: created attacker down (pelvis ≤0.40m), defender down,
  pelvis separation floor (0.38m; 0.22m pin-cover), blend joint speed
  ≤20 m/s, limb-length deviation ≤0.13m, min_y ≥−0.06m, aftermath ≥60f,
  orientation-lock end error ≤25°. Up to 5 donors tried per type before
  quarantine; attempts recorded per entry.

## Proof video
m-endorphin-created-tired-wave1.mp4: fresh SOURCE vs CREATED tired for
grapple (German Suplex 8), strike (Rocket Kick 1), corner
(Belly-to-Belly Suplex 3), ground (Victory Roll Jumping Foot Stomp 2),
dive (Corkscrew Axe Kick), carry (GTK), plus German velocity 1.3x beat.
Full branches, phase labels, donor type/name, yaw trigger/degrees labelled,
end holds. Procedural bodies only (M-Endorphin law; no Bannon models).

## Honest defects / limits
- Blend is a pose morph, not authored motion; donor aftermath is another
  move's stay-down, hand placement vs defender generic; donor time-stretch
  labelled per entry.
- One triggered entry applies −88.9° (Gutwrench Suplex 4): measured supine
  yaw rate high; eye-check in next wave, may need cap/review.
- Stamina trigger is our system; no 2K stamina/friction values held.
- 15 fails quarantined: mostly pelvis penetration where attacker lands
  on/through defender spot; need pin-cover donor matching by landing
  separation or splice repositioning (next wave).
- Registry poses: proof_poses.npz holds PASS created/fresh/defender poses;
  registry JSON is the durable index (donor clip hashes + splice frames
  regenerate any entry deterministically via build_wave1.py).

## Next wave (ranked)
1. Fix 15 quarantined (penetration-first donor matching, splice offset).
2. Submission + dropkick candidates from outside the 227 census set;
   tired variants for moves already holding one tired branch (diversity).
3. Velocity variants for remaining PASS entries + slow/tired delivery.
4. Eye-check triggered-spin entries; cap or re-measure −88.9° case.
5. Wire registry into playable branch selection (stamina decides).
