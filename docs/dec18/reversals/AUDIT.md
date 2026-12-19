# Reversal census + any-to-any proof — Dec 18 (lane B)

## Census (registry 2,480; source-exact 2,471; paired 1,449; gate-pass 1,717, paired gate-pass 816)
Source: gate_all_results.json + guides_source_all_part1..12.js. Full data: census.json.
- Explicit "Reversal" in file-given name: **90 entries** (87 distinct source-clip pairs,
  84 distinct a-clips, 37 distinct d-clips), 28 distinct names.
  Paired 40 / singles 50. **Gate-pass 75** (paired 29, singles 46).
  Fails: pelvis_penetration 6, end_unsettled 5, joint_speed 3, no_contact 1.
- Families (by file-given name): punch 34 ("Reversal - punch - trent seven" 26,
  "Punch reversal - Hogan" 7, +1 combined-name entry), kick-catch
  "Kick Reversal - Holding Foot" 11, "Hogan Leg Drop - reversal" 8,
  ground-attack reversal 8 (motions 24-31), "Knee Trembler - Reversal" 5,
  running 8 (Running Spear apron 2, Running Knee Lift 4 x3, Shotgun Dropkick x3),
  Bro-Ton 4, Venom Strike 3, grab/rope 3, Body Slam & Splash 2, Reach 2,
  Double Palm Strike (Corner) 1, Double Chop reversal 1 (combined name).
- Motion ids: 40 (34), 825 (11), 33002 (8), 33007 (5), 18164 (4),
  42555/42592/135/41 (3 each), 50539/4832 (2), 938/4793/4794/24/25/26/27/28/29/30/31 (1).
  Example paired gate-pass: rev938 "Reversal - Running Spear to Opp on Apron"
  (clips 4F392BDEDBD4853C/AF7623E55AE2556F, sep0 3.252 m);
  motion_825_08DB847A_FE2DB860 Kick Reversal - Holding Foot;
  motion_42555_3F91DDF6_F48C55FF Reversal - Running Knee Lift 4 (sep0 2.997 m).
- Branch types held: reversal-hit paired branches and single-actor reversal
  segments only. **No** Counter/Dodge/Evade/Duck/Catch/Escape/Denial/Whiff/Parry
  named entries (0 each); 1 "miss - left jab" single (gate-pass). No held
  reversal-miss or generic counter state library.
- Roles: a/d in reversal guides is NOT consistently reverser/victim
  (Bro-Ton exists role-swapped both ways; punch pairs end either body down).
  Roles must be outcome-derived. Alignment modes: single_actor 39,
  as_is_own_root 29, single_actor_world_root 11, shared-space 4,
  J_Opponent frame0-yaw variants 7.
- Excluded: "Reverse DDT/Gutbuster" 4 entries = move names, not branches.
  1 "REV - Choking Headbutt" noted, not counted.

## Design
DESIGN.md: phase windows (approach / entry-first-contact / lift-peak /
ground / impact), state-class compatibility rule (B start class must match
A state at interrupt — standing entry opens all 816 gate-pass paired guides),
one fixed rigid alignment (yaw+XZ, Y untouched) with roles swapped,
0.45 s smoothstep crossfade with both timelines advancing, full source B,
physics post-contact decides connect/land, stamina/timing success with no
dice roll, re-reversal falls out of the same state machine.

## Proof reel
m-endorphin-reversal-chains.mp4 (also ~/workspace/your_files/), 25.1 s,
1280x720, 30 fps, 753 frames, h264 (ffprobe verified). Orange attempts A,
blue interrupts at t=0.45 s (entry window), 0.45 s blend, blue's B plays
full source segment to end pose. All 6 guides paired gate-pass source-exact.
Chains chosen from 112 standing gate-pass candidates by measured pose
discontinuity (not hand-picked names):
1. Face-Plant (motion 50713) -> Powerbomb 4 (50871): discontinuity mean
   0.059 m / max joint 0.166 m; max joint step/frame in blend 0.242 m vs
   0.455 m outside blend (source motion itself is faster); pelvis sep min
   0.536 m; end orange pelvis y 0.089 (down), blue 1.002 (standing).
2. KTFO (50983) -> Natural Selection 2 (50536): mean 0.096 / max 0.531 m
   (one hand joint — worst of the three, reported honestly); blend step
   0.199 vs 0.552 outside; pelvis sep min 0.707; end 0.070 / 1.016.
3. Snapmare & Soccerball Kick (50402) -> Samoan Spike 1 (50023): mean
   0.103 / max 0.234 m; blend step 0.172 vs 0.433 outside; pelvis sep min
   0.955; end 0.089 / 1.010.
Min joint Y -0.018/-0.058/-0.018 m (source guide floor dip, gate-pass
tolerance, not introduced by blend). Window-closing measurement: same
chains interrupted at 0.7 s would start from mean offset 0.15-0.27 m
(max joint 0.6-1.5 m) — entry window is early, as designed.
Eye-checked contact-sheet.jpg: labels readable every beat, role swap
visible (blue lifts/strikes, orange down at each end), no facing snap,
orbit, slide or pelvis phasing visible; camera follows midpoint only.
Blend is joint-space crossfade — the only non-source motion; everything
before interrupt and after blend is untouched source-exact guide.

## Gaps
- A is shown only to the interrupt (by definition of a reversal); B is full.
- No whiff/evade/struggle branch proof — no held branch library (see census);
  design covers them, proof does not claim them.
- Per-guide window extraction + state-class compatibility matrix across all
  816 paired gate-pass guides not yet built; 3-chain measurement only.
- Reversal-guide role labelling (29 paired gate-pass) still outcome-derivation work.
- Not landed in repo, per task.
