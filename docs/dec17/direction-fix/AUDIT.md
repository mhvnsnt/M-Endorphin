# Direction audit + fix (Dec 17, owner verdict 12:05 CST)

Owner right: slam lifts faced/went wrong way, defender floated, clipped through, landed behind on forward throws.

## Root causes (measured)
1. Renderer facing sign reversed: facing_vec used cross(up, hipSide); anatomical facing is cross(hipSide, up)
   (facing_gate.py had it right). Nose/facing marker sat on back of head, every body read facing backwards.
2. Guide alignment correction (defender rot180 about frame0 pelvis) was chosen at build time by frame-0
   facing + minimum contact only, never landing direction or contact-phase proximity. For turn moves
   (scoop slam etc.) that choice put defender root path mirrored: held ~0.95m away at lift (float),
   path crossing attacker, landing behind attacker facing (endRelDot -0.99 Scoop Slam 7).

## Generic fix (pipeline)
Direction re-gate every paired guide: candidates identity vs defender-trajectory rot180 about frame0
defender pelvis; score contact-phase median closest-joint distance (until defender down) + end relative
position vs attacker facing (dot>0 = in front) + lift separation. Toggle only on clear contact
improvement (>=0.03m) without wrecking landing direction. Renderer facing sign fixed.
Gate for showing forward throws: endRelDot>0.2, liftSep small when lifted, contact-phase median low.
Run-through strikes (clothesline/lariat/spear) legitimately end defender behind attacker; class-aware.

## 70 gate-pass moves before -> after
- Landing in front (dot>0.2): 42 -> 48; side: 6 -> 4; behind: 22 -> 18 (remaining behind are mostly
  run-through strikes/reversals where attacker passes defender, plus quarantined direction fails).
- Contact-phase median closest-joint avg: 0.310m -> 0.283m.
- 11/70 toggled: Hogan Leg Drop reversal, Rocket Kick 1, Running Knee Lift 3, Left Arm Clothesline 4,
  Facelock Knee Smash, KO 1, Rebound Elbow Strike 3, Scoop Slam 7, One-Handed Backbreaker,
  Scoop Slam 2, Drag Lean on Ropes.
- Scoop Slam 7: liftSep 0.95->0.21m, contactMed 0.263->0.160m, endRelDot -0.99->+0.82.
- Scoop Slam 2: liftSep 1.16->0.25m, contactMed 0.380->0.122m, endRelDot +0.85->+0.84.
- One-Handed Backbreaker: liftSep 1.08->0.37m. Hogan reversal: liftSep 0.79->0.23m.
- Spear 4 / Clothesline 14 reference: identity correct, unchanged (contactMed spear 0.092 vs rot 0.242).

## Reel (52.5s, ffprobe-verified)
10 moves, same procedural bodies, names on screen, eye-checked direction each:
Scoop Slam 7 (fixed), Scoop Slam 2 (fixed), Monster Plex 1, Spinebuster 15,
One-Handed Backbreaker (fixed), Clothesline 18, Samoan Spike 1, Snapmare & Big Boot,
Running Lariat, Hogan Leg Drop - reversal (fixed).
Dropped from previous 10: Rocket Kick 1 (contact-phase median 0.63m, start sep 2.0m, direction fail),
619 (performer/defender roles swapped in guide), Hip Toss 1 (defender end sep 3.26m, path not clean).
Staged in ~/workspace/m-endorphin-direction-fix-dec17/ ; repo landing pending earlier routine yes-check, not claimed landed.
