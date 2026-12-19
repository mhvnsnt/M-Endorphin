# Any-to-any reversal blending — design (Dec 18, grounded in held data)

Plain version: in the held WWE 2K26 material a reversal is mostly a fixed
paired branch for one specific incoming move (90 entries named "Reversal",
see AUDIT.md). MDickie/Wrestling Empire style — any move reversed into any
other move — is NOT in the held 2K data as a system; it is built here on top
of the source-exact guides: the defender interrupts the attacker's guide
inside an early window, roles swap, and the defender's chosen paired guide
takes over. Both guides stay source-exact; only a short crossfade and one
rigid alignment sit between them. No invented 2K internals: every name,
motion id and count below is file-given; everything else is labelled OURS.

## 1. What the held data actually gives us
- 2,471 source-exact guides (1,449 paired, 816 paired gate-pass).
- 90 explicit "Reversal" entries: 40 paired / 50 singles, 75 gate-pass
  (29 paired). Families by file-given name: punch 34, kick-catch
  ("Kick Reversal - Holding Foot") 11, Hogan Leg Drop 8, ground-attack 8,
  Knee Trembler 5, running (Spear/Knee Lift/Shotgun Dropkick) 8, Bro-Ton 4,
  Venom Strike 3, grab/rope 3, Body Slam & Splash 2, Reach 2, corner
  Double Palm Strike 1. Motion ids: 40 (34), 825 (11), 33002 (8),
  33007 (5), 18164 (4), 42555/42592/135/41 (3 each), 24-31, 938, 4793,
  4794, 4832, 50539.
- 0 entries named Counter/Dodge/Evade/Duck/Catch/Escape/Denial/Whiff/Parry;
  1 "miss - left jab" single. So there is no held miss/whiff branch library
  and no held generic counter state to copy — those must be system-built.
- Role labels are NOT reliable in reversal guides: a/d is not consistently
  reverser/victim (e.g. "Reversal - Bro-Ton" exists role-swapped both ways;
  punch-reversal pairs end with either body down). Any system must derive
  roles from outcome/pose, never assume a = reverser.
- "Reverse DDT / Reverse Gutbuster" (4 entries) are move names, not
  reversal branches — excluded from the census.

## 2. Interrupt windows (where a reversal can trigger)
Windows are defined on the SOURCE timeline of move A, by phase, measured
from guide data (separation, contact distance, pelvis height), not by
invented 2K frame data. OURS, tuned per family:
- APPROACH (before contact, separation closing): reversal = evade/whiff
  class. Defender leaves the line; attacker guide continues past (momentum
  carries him), defender guide B starts from standing. Cheapest, cleanest
  blend — poses are both standing. Held support: running reversal entries
  (Spear apron motion 938, Running Knee Lift 42555, Shotgun Dropkick
  42592) start at separation 3.0-3.25 m.
- ENTRY / FIRST CONTACT (grab or strike landing, both feet planted):
  the main any-to-any window, and the one proven in the reel. Interrupt
  at ~0.4-0.6 s into a standing grapple/strike guide, before lift/peak.
  Measured on the 3 proof chains: pose discontinuity vs an arbitrary
  standing guide B is small at 0.4 s (mean joint offset 0.06-0.07 m) and
  roughly triples by 0.7 s once A's grab/lift pose forms (0.15-0.27 m,
  max joint 0.6-1.5 m). The window closing is a measured fact of the
  guides, not a design preference.
- LIFT / CARRY / PEAK: reversal only into guides whose start pose is
  compatible (defender airborne/held: slip-out-behind, twist-out,
  land-on-feet class). Arbitrary B is NOT allowed here — discontinuity is
  metres, not centimetres. Held support: Body Slam & Splash - Reversal
  (50539), Bro-Ton reversal (18164, defender already down/seated).
- GROUND: defender-down reversals are their own family in the data
  (Ground Attack Reversal motions 24-31, Hogan Leg Drop reversal 33002);
  B must be a ground-start guide. Standing B from ground A is a get-up,
  not a reversal.
- IMPACT/RECOVERY: no reversal; scramble/get-up race (existing dynamic
  layer), follow-up move starts from wherever bodies settled.

Rule: B's guide start-state class (standing / held / airborne / ground /
rope / corner, from frame-0 pelvis heights + separation in the registry)
must match A's state at the interrupt instant. That one compatibility
rule is what makes "any-to-any" honest: any A into any B *within the
state class*, which in standing entry is 816 gate-pass paired guides wide.

## 3. How A -> B works mechanically
1. Play A source-exact (orange = A.a, blue = A.d).
2. Reversal input inside the window: freeze the alignment, not the bodies.
   Compute ONE rigid transform (yaw + XZ translation, Y untouched) that
   best-fits B's frame-0 pelvis pair onto the current pelvis pair with
   roles swapped (B.a = blue the reverser, B.d = orange). B's internal
   geometry, facing relationship and root motion are preserved exactly;
   the transform is fixed for the whole of B, so there is no per-frame
   re-aiming, orbiting or sliding correction.
3. Crossfade 0.35-0.5 s (proof uses 0.45 s) with smoothstep weights while
   BOTH timelines advance: A keeps playing under fading weight, B plays
   from its frame 0. No pose is held, no body teleports; the blend is the
   only non-source motion in the chain and its discontinuity is measured
   and reported per chain (blend_metrics.json).
4. From blend end to B's final frame: pure source-exact B, full segment,
   end pose and sell included. Downed body stays where B puts him.
5. Physics on top (existing Dec 17 layer) acts post-contact exactly as in
   a normal move: entry angle/velocity/mass/stamina/torque decide carry,
   landing and aftermath of B; it never rewrites B's core. Whether B
   *connects* is physical: if the interrupt happened at long separation
   or the defender is driven off-line during the blend, B whiffs into its
   own recovery instead of snapping to contact — contact is checked from
   capsule distance during B, not assumed.

## 4. State machine (OURS)
NEUTRAL -> A_ENTRY (window: approach+entry) -> [reversal input + state
class match + stamina check] -> REVERSAL_BLEND (0.45 s, roles swap) ->
B_CORE (source-exact, physics post-contact) -> B_RECOVERY -> NEUTRAL.
Branches: input too early = evade/whiff (A continues past); input in
lift/peak = only held/airborne-class B or struggle (defender strength
spike inside A, A may still complete — the DYNAMIC_MOVE_LAYER counter
model); input too late/after impact = no reversal, get-up race.
Re-reversal: B itself has an entry window, so chains A->B->C fall out of
the same machine with no extra code; each link re-derives alignment.

## 5. Stamina / timing / success (OURS, on held parameter schema)
No success dice roll. Success = timing quality x physical state:
- Timing: input inside the measured low-discontinuity part of the window
  = clean reversal; late-in-window = blend starts from a worse pose,
  defender enters B off-balance (stiffness drops a class, B's carry is
  reduced); outside = struggle/whiff branches above.
- Stamina (GTA VI schema held: stamina vs melee-stamina pools, focus):
  reversal costs melee stamina; a tired defender's window is narrower
  (interrupt must land earlier) and his B is looser/slower to recover;
  a tired attacker is easier to reverse (window wider, grip weaker).
  Focus gates the tightest (peak/lift) reversal class.
- Mass/strength: reversing a heavier attacker into a lift-class B can
  fail physically mid-B (stall/set-down) even when the blend succeeded —
  reversal success and move success are separate checks.
- Grapple advantage (UFC layer design already in repo): recent whiffs,
  denials and chains widen/narrow the next window; shown to the player,
  never hidden.

## 6. Gates for every chain (same standard as Dec 17)
Source joint error 0 outside the blend; blend discontinuity mean/max
reported; max per-frame joint step in blend vs outside; pelvis separation
minimum (no phasing through); min joint Y (no floor sink); facing from
source hip axis, no snap; downed body no inward slide; full B segment.
A chain that fails is listed with its numbers, not shown as proof.

## 7. Gaps / next
- No held whiff/miss branch library (1 single) and no held generic
  counter/denial states: evade and struggle branches need guide mining
  from the 7,224 archive-bank motions or behaviour-layer construction.
- Reversal-guide a/d roles need outcome-derived labelling before the 29
  gate-pass paired reversal guides can be used as B-class exemplars.
- Window boundaries are measured on 3 chains + family start-states;
  per-guide window extraction (contact time, lift time from pelvis
  height/separation curves) across all 816 gate-pass paired guides is
  the next mechanical step, then a compatibility matrix by state class.
- Blend is joint-space crossfade on procedural bodies; on real rigs the
  same weights drive FK pose blending + IK grip targets, grips forming
  for real during the blend (DYNAMIC_MOVE_LAYER counter model).
