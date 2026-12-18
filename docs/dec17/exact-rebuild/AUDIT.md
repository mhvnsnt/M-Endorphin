# Exact paired rebuild wave (Dec 17, owner 13:31 CST)

Owner verbatim: "Yeah pair all the moves like the exact source but stop
bullshitting and shooting in the dark and stop making me have to correct you"
Prior spec (13:09-13:10): paired WWE animation itself directs both bodies;
reorientation/twist/repositioning during the move comes from the source
pairing; exact paired transform through whole move, no heuristic.

## Method (file data only, no toggles/guessing)
Heuristic set = paired guides not already J_Opponent-exact identity.
For each, source clips located (anim26 bundles held; 379 missing clip IDs
fetched from owner repos mhvnsnt/Bannon-game + mhvnsnt/Bannon, hash-verified,
0 still missing). Rebuild mode chosen by file data:
1. Attacker clip has J_Opponent track -> defender placed at attacker
   J_Opponent frame-0 position+yaw, rigid whole trajectory.
2. Else -> per-frame _root yaw about origin applied to both bodies
   (source root trajectory = turn/twist; validated Scoop Slam 7).
Cached local poses (clip_poses FK) are pre-correction; no facing-gate
correction, rot180 toggle, or mirror applied anywhere in rebuild.
Move without exact data = labelled not-exact, never shown as paired proof.

## Counts (2,480 registry)
- Before: exact 582, heuristic paired 869, singles 1,029.
- Rebuilt exact: 868 of 869 (843 per-frame root-yaw, 25 J_Opponent frame0).
- Not exact: 1 — key `spear4` (Spear 4 duplicate entry, no source_clips
  recorded; the source-clipped Spear 4 entry motion_42596_9136324C_457A6A64
  is already J_Opponent exact in the 582). Quarantined, not shown as proof
  from this entry.
- After: exact 1,450, heuristic 1, singles 1,029.
- Clean gate (contact min<=0.35m, contact median<=0.45m, joint speed
  <=16m/s, floor>=-0.12m): 335 of 868 rebuilt pass. Exact transform does
  not fix segment problems: 350 joint-speed spikes, 308 contact-median
  failures, 23 below-floor, 21 no-contact (overlap). Those are exact-paired
  but NOT clean; not shown as proof until segment/role issues resolved.
- Per-guide validation in rebuild_registry.json: face0 both bodies,
  contact median/min, sep0, lift frame/separation, pelvis Y ranges,
  landing direction dot, max joint speed, floor min.

## Proof reel
10 NEW exact-rebuilt moves not shown before, clean-gate pass, start
standing both, names on screen, same procedural bodies:
2K26 Oklahoma Stampede, Body Blow & Uppercut, School Boy 1, Leg Drop 5,
Low-Angle Crossbody, Facebuster 2, Running Knee Strike 6,
Hangman's Neckbreaker 4, Kick Reversal - Holding Foot, Drag Lean on Ropes.
Families: grapple/throw, strike, pin, aerial, reversal, rope.

## Staging / landing
Staged in ~/workspace/m-endorphin-exact-rebuild-dec17/:
guides_exact_rebuilt.js (868 guides), rebuild_registry.json, summary.json,
rebuild.py, render_rebuilt.py, fetch/ (379 source clips), AUDIT.md, reel.
Repo landing pending routine yes-check — staged, NOT claimed landed.
