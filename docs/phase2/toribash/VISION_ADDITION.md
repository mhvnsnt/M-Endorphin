# VISION Addition — Playable, Not Posing (Toribash, Lane N, 2026-12-15)

Owner design point (Dec 15, 2026, substance): he doesn't like that
Endorphin/Toribash aren't actually playable games. You spend all your time
posing and setting up IK/joint states for moves just to make a video —
animating. It's satisfying, but you're not making/playing a game.
M-Endorphin takes that depth and makes a playable game in real time.

## The contrast, stated plainly

- **Endorphin / Toribash**: freeze time → pose every joint → run a few
  frames → freeze → re-pose. The output is a video/replay. Depth is real
  (per-joint contract/extend/relax/hold, grab hands, fracture/dismemberment,
  total move freedom) but there is no moment-to-moment game: no opponent
  reacting live, no match flowing, nothing to win by playing well in real
  time.
- **M-Endorphin**: the same depth, live. The joint-control layer runs under
  a real-time wrestling/combat game — moves, grapples, IK, dynamic reactions,
  ropes/weapons/arenas, AI opponents — where posing depth becomes how bodies
  actually behave while you play. A spear, clothesline or suplex is played,
  not posed; the unpredictability (whiff, stumble, brace, grab, recover,
  Rube-Goldberg setups landing by skill/planning/luck) happens during the
  match, not in an editor.

## What we keep from the posing tools

- Per-joint states as the control layer under animation/IK and reactions.
- Grab hands, fracture/dismemberment damage options, mod rules + Lua.
- An optional posing/turn-based sandbox mode (ghost preview, frame stepping,
  replay export) for move creation, video making and AI training — a mode,
  never the main loop.
- Replay determinism: fixed frames + recorded joint/grip inputs.

## Success test

If a player must stop the game and pose joints to make something happen,
we have rebuilt Toribash, not M-Endorphin. If the depth shows up while
playing — bodies folding, bracing, grabbing ropes, limbs giving out —
in real time, with video proof, the vision is met. Benchmark remains:
at least Endorphin Wrestling level, plus everything else the owner has
ordered, as a game you actually play.
