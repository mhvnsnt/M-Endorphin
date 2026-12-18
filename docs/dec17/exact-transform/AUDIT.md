# Exact paired transform audit (Dec 17, owner 13:09-13:10 CST)

Owner verbatim spec:
- "why can't you just pull it just how the animations do it from WWE ... when he grabs him for the scoop slam at first they are facing towards each other it's the animation the move that turns him and twists him. Why are you making it like the animation doesn't do all the directing of the body on its own... All the moves come with that scoop slam comes with the direction that the opponent should go in and so does every other move. Why are you getting it wrong? And why are you starting it wrong and then ending it correct or starting them correct or ending them wrong"
- Addendum: moves reorient/twist/reposition receiver or own body during move; animations come with how they're paired; we pair incorrectly in animation. Exact paired transform through whole move, reorientation from source, no heuristic.

Owner is right. Heuristic rot180 toggle is a bandaid and is retired for proof.

## Root cause, traced Scoop Slam 7 (motion 50024)
Source clips D97DBDBFEEF55D37 (attacker, stands) + CEC1F9A5B1F7AAE4 (defender, falls),
anim26_22_base, 276f/60fps, 62 tracks, NO J_Opponent track in either clip.
- Each clip is local-space pose + hips_p world offset + _root rotation trajectory.
  Attacker _root yaw frame0 -183.3deg, defender 0deg; defender root yaw evolves
  0 -> 80 (f68) -> 162 (lift, f92) -> 207 (landing): the source turn/twist.
  Attacker root yaw -183 -> -243 through the move.
- Guide conversion (guide_lib.pose_at) used hips_p for pelvis position but NEVER
  applied _root rotation to joint orientations. Local facing of both bodies stayed
  parallel (~24deg proto yaw frame0): face0 attacker->defender 55deg,
  defender->attacker 125deg. Trajectory/contact were source-true, orientation was not.
- Facing gate then "corrected" defender rot180 about FRAME-0 pelvis: facing fixed
  (55/55) but defender root path mirrored -> float, clip-through, land behind.
- Direction re-gate toggled rot180 again: trajectory restored, start facing wrong.
  That is exactly owner's "starting wrong ending correct / starting correct ending wrong".
- Registry guide grapple_throw_motion50024_D97DBDBF carries gate correction
  defender_rot180_own_pelvis baked in; renderer toggle undid it. Double heuristic.
- Whole-bank duplicate motion_50024_CEC1F9A5_D97DBDBF also swaps roles
  (a=falling clip) with corr=defender_rot180_attacker_pelvis. Quarantine.

## Exact transform (no heuristic)
Two source pairing modes, both exact, distinguished by file data:
1. J_Opponent present (Spear 4 reference): defender local clip placed at attacker
   J_Opponent frame-0 position + yaw, rigid whole-trajectory transform.
   Spear 4: placement 1.111m, yaw -180, face0 17.5/16.6deg, contact 0.044m. Correct already.
   Heuristic toggle corrupted some of these (Scoop Slam 2 is J_Opponent identity
   exact and was toggled in direction reel).
2. No J_Opponent, shared hips_p (Scoop Slam 7): apply each clip's _root yaw
   per frame about origin (proto sign -1): world pose = R_y(-root_yaw(frame)) * local pose.
   Reorientation/twist comes from source root trajectory every frame.
   Scoop Slam 7 validated: face0 55.0/58.3deg (facing each other diagonally at grab),
   closest-joint median 0.235m, lift frame closest 0.158m, slam frame 0.046m,
   defender held close, lands source-true. Compare as-is 55/125, gate-mirrored
   landing behind (endRelDot -0.99), toggle start-facing wrong.

## Registry counts (2,480 guides)
- Single actor: 1,022 (880 single_actor + 130 single_actor_world_root + 12 identity)
- Paired J_Opponent exact identity: 582 (574 frame0_yaw + 8 frame0_yaw_rotated identity)
- Paired as_is_own_root: 849 (843 + 6) — heuristic correction in label, NOT exact;
  rebuildable exact only where source clips/_root held or fetched.
- Paired as_is_shared_space_no_j_opponent: 10 (6+2+1 heuristic corrections, 1 identity)
- attacker_at_defender_j_opponent + translate-mirror: 5 heuristic, quarantine/rebuild.
- per_frame_rootfix: 4.
Exact-transform proof set = J_Opponent identity + root-yaw rebuilt. Heuristic-corrected
guides must not be shown as paired proof until rebuilt from source clips.

## Reel
10 exact only: Scoop Slam 7 (root-yaw rebuilt), Scoop Slam 2, Monster Plex 1,
Spear 4, Clothesline 14, Clothesline 18, Snapmare & Big Boot, Running Lariat,
Terminating Knee Smash, Jumping DDT 2 (all J_Opponent identity, no toggle).
Side-by-side Scoop Slam 7: exact root-yaw vs heuristic gate+toggle.
Repo landing pending earlier routine yes-check; staged, not claimed landed.
