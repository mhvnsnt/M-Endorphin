# WWE 2K variant system — labelled from held decoded material (Dec 18, lane 2)

How WWE 2K creates animation variants, as far as the held files prove it.
Every claim is tagged **[FILE]** (directly in held data), **[MEASURED]**
(computed from held clips by us), or **[INFERRED]** (our reading; no file
states it). No invented internals: where the trigger logic is not held, it
says so.

Material inspected: decoded clip JSON (`m-endorphin-tired-dec18/fetch/`,
29 clips), bank maps in `~/workspace/bannon/work/Bannon-game/assets/moves/2k26/`
(animit-move-map 8,321 rows, animit-motion-map 8,459, animit-clip-map 11,372,
move-clip-linkage 8,167 motions, k26-clip-roles, k26-opponent-tracks,
role-map, k26-strike-pools), registry guides + gate_all_results.json (2,480),
tired census (1,449 paired branches).

## 1) The unit of variation is the MOTION, and variants are extra CLIP PAIRS inside it [FILE]

```
library move (name, cat)                animit-move-map: 8,321 rows
        │  motion_id
        ▼
MOTION (CAMMoveData record)             animit-motion-map: 8,459 rows
        │  clip_file = MotionArea_<lo>_<hi>.clips in bakedfile01/03
        ▼
CLIP RECORDS under that motion          animit-clip-map: 11,372 rows
   each clip = ONE performer, 60fps, bone tracks (hash,t,q), no labels
        │
        ▼
BRANCHES = attacker clip + defender clip of EQUAL frame count [MEASURED pairing]
   fresh / tired / pin / get-up / reversal / segment branches
```

- A motion holds 1–100 clip records (mean 4.49 over 1,884 motions with
  clips; 798 motions hold exactly 2 = one pair, 280 hold 4 = two pairs,
  144 hold 10) **[MEASURED from animit-clip-map]**.
- Clips carry **no branch label, no role, no condition**: decoded clip JSON
  fields are only `clip_hash, motion_id, frames, fps, duration_s, tracks,
  bones[{hash,t,q}], move_name, source_file, source_archive` **[FILE]**.
  Attacker/defender identity and branch type are recovered by pairing
  equal-length clips and measuring end states — they are not stored.
- Pairing space is shared: both clips' FK (root + hipsLocal + tracks) lands
  in one world space, or the attacker clip carries a `J_Opponent` track
  placing the defender (k26-opponent-tracks: 28 held tracks; convention
  documented there) **[FILE]**.

## 2) Branch types seen inside one motion [MEASURED, examples FILE-verified]

| Branch | What it is | Example (motion, frames) |
|---|---|---|
| Fresh full | both start up, attacker ends up, defender down | Pedigree 2 (50334) 444f; SCM2 (50051) 182f |
| **Tired full** | both start up, **both end down** — attacker stays down with opponent | Pedigree 2 418f; SCM2 192f collapse-prone + 315f both-down |
| Pin segment | short pair starting from down state, cover/count | Pedigree 2 144f; Pedigree 4 193f; SCM2 71f |
| Down / get-up segment | starts down, one or both rise | SCM2 330f + 418f |
| Reversal | separate `reversals.clips` bank, defender escapes/counters | SCM2 145f (also in reversals bank) |
| Segment halves | move split into chained sub-pairs | Rocket Kick 1 (33029): 214f full + 107/107 + 46/61 segment clips |

Census over the 1,449 paired registry branches (end pelvis height
down<0.45 / low<0.75 / up) **[MEASURED, tired lane]**:
A-up/D-down 495 · **A-down/D-down 222** · A-down/D-up 267 (reversal/pin-type)
· A-up/D-up 376 · low variants 89. Of 715 motion+name groups, 246 are
multi-branch; **86 groups have any fresh+tired pairing; only 6 have both a
fresh-full and a tired-full branch** (2 gate-pass both sides: Corkscrew Axe
Kick 33033, Float-Over Neckbreaker 2 50715); 80 more have fresh-full +
tired segment-branch only. So the tired variant is **rare and authored per
move**, not generated for every move **[INFERRED from the counts]**.

## 3) What selects the branch at runtime — NOT in held data [FILE-negative]

Searched move-map / motion-map / clip-map / move-clip-linkage / clip-roles /
role-map raw text for condition fields:
`stamina 0 · fatigue 0 · tired 0 · damage 0 · health 0 · condition 0 ·
branch 0` hits in every map; `exhaust` appears only in one move NAME
("Move Start - Cradle Lift - Exhausted", motion 65535 sentinel, 0 clips).
**No stamina/damage/position trigger field exists in any held clip, map, or
held code.** The maps store identity and linkage only: names, category,
motion_id, clip_file/caks, clip hashes/frames/tracks, moveset slots,
signature users **[FILE]**.

Honest label: the branch-selection condition (presumably attacker stamina /
match state in the retail engine) is **[INFERRED]** from the branch shapes
themselves — a tired branch is the same move with a stay-down aftermath —
and from owner observation (tired SCM + Pedigrees correct in game). The
retail condition values are not held and are not guessed here.

## 4) How a tired branch differs from its fresh branch [MEASURED]

Same motion, same entry/core choreography family, different aftermath and
usually different total length (Pedigree 2: fresh 444f vs tired 418f;
SCM2: fresh 182f vs tired 192f/315f). The tired attacker does not get up:
end pelvis ≈0.09–0.21m (down) vs fresh ≈1.0m (up). It is a **separately
authored full pair**, not the fresh pair with frames cut — frame counts and
defender clips differ too. Defender-tired vs both-tired cannot be separated
from held data (no labels).

## 5) Our created-variant system (this lane) — CREATED, not source

For moves with no tired branch, following the same shape the files show
(same core, stay-down aftermath, stamina decides — trigger is **our**
system, labelled as such):

1. Source pair intact through impact/landing (attacker pelvis minimum,
   the matched down-state both branches share).
2. Aftermath = a real donor tired-branch attacker segment (Pedigree 2 /
   SCM2 tired clips), yaw-aligned to the landing body axis, pelvis-anchored
   in XZ at the landing spot, natural donor pelvis height kept.
3. 50-frame smoothstep blend from the frozen landing pose into the donor
   segment, bone lengths re-enforced pelvis-outward, floor clamp −0.05m on
   the created aftermath only.
4. Defender = full source branch, untouched, full length.
5. Donor segment time-stretched to fill the source branch length
   (×1.68–2.21 — tired settle reads slower; labelled per move).

Created this lane (all gate-pass fresh, no tired branch in census or
clip-map; German/Brainbuster hold exactly 2 clips = one pair total):

| Move | Motion | Fresh | Landing f | Donor tired segment | Stretch | Atk pelvis end fresh → created |
|---|---|---|---|---|---|---|
| German Suplex 6 | 50984 | 343f A2715F09/03BD1301 | 151 (0.084m) | SCM2 collapse-prone D6FDDA5C seg@105, 87f | ×2.21 | 1.01 → 0.21m |
| Rocket Kick 1 | 33029 | 214f EDA3F8A7/4E1770AD | 51 (0.076m) | SCM2 both-down CF83355C seg@225, 90f | ×1.81 | 1.01 → 0.089m |
| Brainbuster 5 | 50870 | 442f 89045097/E89C848F | 286 (0.065m) | Pedigree 2 stay-down 5AE7C62D seg@325, 93f | ×1.68 | 1.01 → 0.089m |

Metrics (created_variants.json): pelvis separation min in aftermath
1.05–1.49m (no penetration), blend max joint speed 6.3–13.0 m/s (gate ≤20),
limb-length deviation in blend ≤0.095m (German, floor-clamp interaction;
others ≤0.038m), created min_y ≥ −0.05m.

Known defects, named: blend is a pose morph, not authored motion — limbs
re-lengthened but joint paths are interpolated; donor aftermath is another
move's stay-down, so hand placement vs defender is generic; donor
time-stretch slows the settle; Rocket Kick also holds segment-half clips
(107/46/61f) whose branch role is unlabelled. These are CREATED-VARIANT,
never to be presented as source branches.

Proof: `m-endorphin-created-tired-variants.mp4` (fresh vs created-tired ×3,
full branches, phase labels on screen). Scripts: create_variants.py,
render_reel.py, probe.py. Poses: created_<motion>.npz.
