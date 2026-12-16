# Organization plan — ALL WWE 2K animations working, labelled, organized

Date: 2026-12-15. Staging only; repo not edited.
Companions: HANDTOOLED_AUDIT.md (what must be replaced),
FULL_CATALOGUE.md + catalogue.json (every enumerable row).

## Owner corrections (verbatim, as given to this lane)

> Owner correction Dec 15 2026 17:07 CST: he could tell clothesline, Swanton, strikes in the playable3d video were hand-tooled animations, not actual WWE 2K animations. STOP hand-tooling animations. Use ALL WWE 2K animations first, get them ALL working, labelled, organized, every single one. Replace every hand-tooled move in playable3d with real guide data or label honestly not-yet-real; never present hand-tooled as the move. Dynamic variations only after base animations all working.

> OWNER CORRECTION Dec 15 2026 17:08 CST: stop writing notes of honest limits instead of doing the work; laziness called honesty. Every limit is a job: fetch it, wire it, fix it, prove it same session. If catalogue index seems missing, hunt disk/repos thoroughly before declaring it missing. Reports lead done/proven. Disk Errno 122 possible despite 48G free — sweep verified-landed duplicates if hit. Post verbatim.

## Measured pipeline throughput (this session, this VM)

Guide extraction FK step measured on the existing 22-clip bulk set
(`guide_lib.py` Rig + pose_at, all frames, single core):
**22 clips / 4,818 frames in 29.96 s = 44 clips/min, 161 frames/s.**
Extrapolated FK-only at the same average clip length:
1,990 local converted clips ≈ 45 min single-core (≈6 min on
8 parallel workers); 9,837 converted ≈ 3.7 h single-core;
31,521 raw ≈ 11.9 h single-core. FK is not the bottleneck —
pairing, branch identification and eye-check video are. So the
pipeline runs in two lanes per wave: (a) machine lane extracts
every clip to guide schema + auto-pairing by same motion + same
frames + measured alignment (bulk_extract method, J_Opponent
frame-0 placement + yaw, facing check); (b) proof lane renders
contact sheets/video per family and eye-checks branch/pairing/
facing before anything is called working. Percentages move only
on eye-checked, wired, video-proven animations, denominators from
catalogue.json.

## Wiring into playable3d (the move system change)

Current: `guides.js` hard-codes 2 guides; every other move is a
pose function. Target, same shape, generalized:

1. **Guide registry**: `guides.js` becomes a generated bundle from
   guide JSONs (downsampled 15 Hz as now, or streamed per move);
   key = motion_id + segment label. `startGuide(kind)` generalizes
   to `startGuide(motionId, segment)` with the existing
   J_Opponent alignment + base-exact motor strengths.
2. **Move table**: one row per input/context → motion_id, segment
   (hit/reversal/miss), file-given banner name, status
   (real / not-yet-real). Banner text comes from the table, so a
   placeholder can never wear a real move's name.
3. **State machine**: pose-function states (`strike`, `clothes`,
   `grappleAtk/Def`, `dive`, `climb`, `sell`, `stumble`, `getup`,
   `down`, locomotion) are replaced one by one by guide states
   (single-actor guides for locomotion/reactions, paired guides
   for moves). Physics (contact, bail, knockdown impulses) stays
   as the variation layer on top, per base-exact law.
4. **Gate per move**: pull checklist (branch, pairing, facing,
   alignment, eye-check video both bodies) recorded in the
   catalogue row (`guide_extracted`, `wired_playable3d`) before
   the banner drops NOT-YET-REAL.

## Waves (family order; hand-tooled replacements first)

**Wave 0 — kill every hand-tooled move in playable3d.**
Order: clothesline (Triple Clotheslines guide in hand; convert
Clothesline 14 pair by hash for plain headline) → locomotion/
idle/get-up/sell/stumble/down/climb/tie-up (451 role clips local)
→ strike (Fury Punch pair by hash; Jab bank fetch) → grapple
lockup + throw (motion 100 + Belly-to-Belly Suplex pairs by hash)
→ reversals (duck motion 6540 + grapple reversal segment) →
Swanton (bank fetch). Exit proof: demo video where every named
move is real guide data or banner-labelled not-yet-real; zero
pose functions reachable from inputs. Denominator: 18 states,
2 real today → 18/18.

**Wave 1 — every local converted clip guide-extracted.**
1,990 clips on this machine (roles 451 + bundles 22–25 1,539).
Machine lane ≈45 min FK single-core; auto-pair; catalogue rows
gain guide_file/paired_single/has_j_opponent. Proof lane
eye-checks by family. Denominator: 1,990.

**Wave 2 — all converted clips.** Pull anim26_01–21 bundles
(8,298 sent-set stems) from Bannon-game/Savi or re-convert from
raw by hash; guide-extract to 9,837/9,837 converted. Family
order inside the wave: locomotion/reactions → strike_stand (1,333
library) → grapple_front (3,306) → strike_run (144) →
corner/rope (838) → dive/springboard (539) → ground (654) →
grapple_back/carry/whip/apron (289) → taunt/system (1,208) →
nonmove (292 motions).

**Wave 3 — convert the raw remainder.** ≈21,684 raw clips
(31,521 − 9,837) through the same k26 converter, ranked named +
in-moveset motions first, landed chunked with manifests/hashes;
guide-extract as they land. Denominator: 31,521 raw clips.
Prerequisite job: raw stem census from old Bannon (FULL_CATALOGUE
fetch job 2) so every clip has a row before conversion starts.

**Wave 4 — file-known banks.** 7,224 motions / 11,727 records:
extract the 393 MotionArea + 41 animbank files from
bakedfile01/03 (Oracle /data/2k + WWE-2k-repo partial), ranked by
named/in-moveset motions per bank and by Wave-0 needs first
(Swanton, Jab, plain Spear, duck reversal banks jump the queue).
This turns the 73,986–84,138 estimate into a real count and is
where "every single one" completes. Denominator: 8,459 motions
with parsed clips (1,224 verified today).

**Wave 5 — sentinel/reversals + unknowns.** 2,353 reversal clips
(221 identified), 1,571 sentinel records, 1,284 TBD + 91 unnamed
motions: hash-match, eye-check video waves, owner labelling for
what agents cannot identify. Unknown stays unknown until looked
at — labelled by motion/clip id in the catalogue meanwhile.

**Only after Waves 0–2 base animations are working** does dynamic
variation work resume (owner order): grab constraints, entry
speed/angle/stiffness variation, interrupts — measured against
the base-exact guide, never replacing it.

## Organization / labelling standard (every animation, no exceptions)

- One catalogue row per motion (8,459), library move (8,321) and
  clip (11,372 parsed, growing per wave); file-given name only,
  unknown = motion/clip id.
- Every guide JSON carries: motion_id, file-given name, segment/
  branch label (hit/reversal/miss/reach/sync or unknown), pairing
  (partner clip ids or single), alignment mode + measured closest
  distance + contact frame, facing check angles, pull checklist.
- Status ladder per clip/motion, in the catalogue:
  file-known → parsed → converted → guide-extracted →
  eye-checked → wired → video-proven. A move is "working" only
  at the last rung; percentages quote the rung and denominator.
- Land each wave in the repo main same session (guides chunked
  with manifest/hash where big), verified, local duplicates swept
  (Errno 122 hit this session on a write despite 48G free;
  exec-route writes worked — sweep verified-landed duplicates if
  it recurs, never delete unverified work).

## Ranked next actions

1. Wave 0 clothesline + role-clip wiring (guides/clips already in
   hand) with demo video proof and NOT-YET-REAL banners on the rest.
2. Bank-fetch queue jumpers: MotionArea_45100_45190 (Swanton),
   _41000_41050 (Jab), _33901_34000 (plain Spear), _06502_06801
   (duck reversal) from bakedfile01/03.
3. Raw stem census (31,521) + anim26_01–21 bundle pull, so Waves
   2–3 denominators are rows, not records.
4. Wave 1 machine-lane extraction run over the 1,990 local clips
   (parallel workers), catalogue updated by script.
