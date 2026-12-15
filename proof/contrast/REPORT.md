# Lane C — Spear-wrap vs shoulder-block contrast proof (M-Endorphin phase 3)

Date: 2026-12-15. Lane dir: `~/workspace/m-endorphin-phase3/contrast/`.
Not pushed to repo; coordinator lands.

## Owner corrections applied (2026-12-15 13:22 / 13:23 CST + facing detail)

- Motion 938 "Spear opp on Apron" is the **opponent REVERSAL branch of
  Spear opp on Apron** (owner-identified reversal segment, file name
  kept). It is reversal/interrupt data only, **never the spear itself**,
  and is not presented or used as the spear anywhere in this proof.
  It is referenced only in the on-video footnote and here, with that
  exact label.
- The spear side reads as a **full takedown spear**: charge, arms fork
  forward and wrap, grab, drive through, **both bodies to the mat**,
  then catch/push-up recovery.
- **Defender facing verified by eye and by numbers**: defender faces
  the attacker, knees and hands toward him (guard pose facing=-1;
  at t=0.5 s knees 0.15 m and hands 0.38 m toward the attacker from
  his pelvis), with an on-video FACING arrow in the entry window.
  Orientation is set explicitly — position alone (e.g. a J_Opponent
  point without its rotation) is not enough, which is how a defender
  can wrongly render back-to-attacker. In the shoulder-block run the
  attacker bounces back off the facing, braced defender.

## Real guide data vs placeholder (honest)

**No real plain-Spear guide data is in this proof, because none is
extractable from the locally held converted clips yet:**

- Plain named "Spear" exists in the held name/linkage data: motion
  **33965** ("Spear" / "Spear 17", CAM records 7634/13885, clip file
  `Animation/Acts/Basic/MotionArea_33901_34000.clips`, status
  file-known, `top-rope-savi-batch1/move-clip-linkage.json`).
- The locally converted bundles (anim26_22..25 record indexes) contain
  only spear **variants**: 938 "Spear opp on Apron" (the reversal
  branch above) and 1284 "Spear vs Double Stacked Opp in Corner".
  No plain "Spear" / "Spear 2..18" clips are in those bundles, so
  there was no plain-Spear pair to extract with the phase-2 extractor.
- Therefore the spear side is a **labelled placeholder takedown**:
  phase-1 prototype poses (runPose / divePose wrap signature /
  guardPose, adapted in `scripts/drive_contrast.mjs`) driving the
  unmodified prototype verlet active ragdoll (`src/ragdoll.js`,
  byte-identical copy, sha256
  `ead289c1dd6f3d04fe4da0a3c508ad475ef8da62c184f1f8b662064d6010e849`).
  Outcomes are produced by physics + grab/brace constraints, not
  canned clips, but the pose targets are placeholder, not mocap IK.
  **Replacement owed:** extract motion 33965 (or Spear 2..18) guide
  IK once those clips are converted/landed, and re-drive.
- Also placeholder, labelled on video: shoulder-block arm signature
  (arms back/down at sides), defender brace/grab shove, whiff
  sidestep test offset, stumble continuation, and catch/push-up/
  get-up recovery targets (no extracted CatchFall/push-up guide yet).
- Real/reused as-is: prototype physics body, capsule contact +
  impulse, ground friction, gravity -12.5 (prototype TUNE).

## Runs shown (`proof/contrast.mp4`, contact sheet checked by eye)

Part 1 is synchronised split-screen, same charge/entry/root
trajectory, entry/contact window in 0.5x slow-mo. Yellow = attacker
arms so the signature reads instantly. Stiffness `s` bars +
behaviour labels are live per body (stiff-dynamic / dynamic-active /
ragdoll-dynamic).

1. **SPEAR (placeholder takedown)** — arms fork forward around the
   defender, grab engages at contact (t=0.65 s), drive-through,
   defender yields (s 0.55 -> 0.12 ragdoll-dynamic) and both go to
   the mat (defender pelvis 0.26 m, attacker pelvis 0.45 m at
   t=2.0 s; defender min pelvis 0.22 m). Attacker then catch
   (palms plant, hand min y 0.08 m) -> push-up -> get-up, stiffness
   ramping 0.35 -> 0.65 -> 0.95. Defender sells down, then
   catch/push-up/get-up. Both standing at end.
2. **SHOULDER BLOCK** — identical entry, arms back/down at sides,
   no wrap/grab. Defender braces stiff (s=0.95), grabs and shoves;
   defender never leaves his feet (pelvis min 0.90 m, ends standing
   at x=+0.38 m) and the **attacker bounces back** to x=-1.36 m,
   stumbles, catches himself and push-up recovers to standing.
   Visibly a different move with a different outcome.
3. **WHIFF + STUMBLE** — same spear wrap, defender sidesteps
   (labelled test offset) and braces/guards clear; **zero contact**
   (max penetration 0.0 cm), attacker wraps air, momentum carries
   him past to x=+1.53 m, stumble -> crash -> catch -> push-up ->
   get-up. Defender untouched, facing/guard throughout.

Signature numbers (same t=0.80 s, entry/contact window): attacker
hands vs chest **+0.22 m forward (spear wrap)** vs **-0.45 m
(shoulder block, back/down)** — a 0.67 m signature gap from the arm
IK alone, entry otherwise identical. Contact penetration max
4.5 cm spear / 2.6 cm shoulder / 0 cm whiff.

## Limits

- Placeholder spear pose targets (above); wrap shape is the
  prototype's, not motion-33965 mocap. Do not cite this as real
  Spear guide data.
- Grab/brace are force-limited positional constraints, not a full
  HFF grab system; defender down-sell and both recoveries are
  placeholder behaviour targets holding what physics produced.
- Skeleton/capsule oblique render for exact side-by-side reading,
  not the Three.js scene; no ropes/apron/mat geometry beyond ground.
- One entry speed/angle; no variation sweep yet.

## Files

- `proof/contrast.mp4` — proof video (split-screen contrast + whiff)
- `proof/contact-sheet.jpg` — checked by eye (see below)
- `proof/drive-output.json` — per-frame physics, behaviour, stiffness,
  hand-signature readout, per-run metrics
- `scripts/drive_contrast.mjs` — sim (poses, grab/brace, stiffness,
  behaviour labels, metrics)
- `scripts/render_video.py` — video + contact sheet render
- `src/ragdoll.js` — unmodified prototype physics body (copy)
- `REPORT.md` — this file

Reproduce: `node scripts/drive_contrast.mjs && python3 scripts/render_video.py`

## Ranked next steps

1. **Extract plain "Spear" motion 33965 guide** (convert/land
   MotionArea_33901_34000 clips, phase-2 extractor, J_Opponent
   position **and rotation** so defender facing is source-true) and
   re-drive run 1 with real wrap IK. Why first: removes the
   placeholder from the headline move.
2. **Extract a real shoulder-block/tackle + CatchFall/push-up
   guides** to replace the placeholder signatures/behaviours.
3. **Variation sweep** on the contrast (entry speed/angle, defender
   brace timing, fatigue) once real guides are in.

## Pull-animations-correctly checklist (standing rule, applied)

- [x] **Right segment/branch:** headline spear is NOT motion 938;
  938 labelled exactly "opponent REVERSAL branch of Spear opp on
  Apron (owner-identified reversal segment, file name kept)",
  reversal/interrupt data only. Plain named "Spear" (motion 33965)
  identified as the correct headline source; its clips are not in
  the locally converted bundles, so the spear shown is labelled
  placeholder, never passed off as the real segment. Variants
  (938 apron reversal, 1284 corner) labelled as variants.
- [x] **Right pairing:** placeholder attacker/defender pair is one
  consistent pair across all three runs; no mismatched source clips
  are paired or claimed. Real pairing check owed when 33965 lands.
- [x] **Right facing/orientation:** defender facing attacker, knees
  (0.15 m) and hands (0.38 m) toward him at t=0.5 s, verified by eye
  on the contact sheet with on-video FACING arrow; orientation set
  explicitly, not inferred from position (J_Opponent rotation
  matters, not just its point).
- [x] **Right alignment:** same entry/root trajectory both contrast
  runs; contact t=0.65 s both; hand-signature readout at same
  t=0.80 s (+0.22 m wrap vs -0.45 m back/down).
- [x] **Verified by eye side by side before presenting:** split-screen
  spear vs shoulder in one frame, contact sheet inspected: wrap vs
  arms-back, both-to-mat vs bounce-back, whiff wraps air, catch/
  push-up after impact, defender facing throughout entry.
- [ ] **Source side-by-side (owed):** cannot pass until plain
  "Spear" 33965 clips are converted/extracted; placeholder must then
  be re-driven and re-checked against source before any real-data
  claim. This is the ranked next step 1 above.
