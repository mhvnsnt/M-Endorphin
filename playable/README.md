# M-Endorphin — Playable Match

Open it (no build step):

```
xdg-open ~/workspace/m-endorphin-phase3/playable/index.html
```

or serve it: `cd ~/workspace/m-endorphin-phase3/playable && python3 -m http.server 8765`
then open http://localhost:8765/ . Add `?demo=1` to watch the scripted demo match.

## Controls (also labelled on screen, with touch buttons)

| Key | Move |
|---|---|
| WASD / arrows | move (lock-on facing) |
| Shift | run |
| Space | jump |
| J | strike |
| K | grapple / grab (throw after the struggle) |
| L | Spear charge |
| I | clothesline |
| O | dive — near the ropes: climb + Swanton off the top rope |
| R | reversal (when the prompt flashes) |
| B | bail (ragdoll) |
| T | reset match |

## What's in it

- Two active-ragdoll wrestlers (prototype verlet core) in a ring, health +
  stamina HUD, names always on, stiffness bar over each head
  (green stiff-dynamic → red ragdoll-dynamic).
- AI opponent: approaches, circles, strikes, grapples, clotheslines, spears,
  reverses sometimes, sells, gets up (catch → push-up → stand).
- **Spear**: real guide — "Spear 4", motion 42596 (arms fork forward, wrap,
  drive through, both to the mat, attacker recovers, defender stays down).
  Defender placed by the guide's J_Opponent position + yaw, facing corrected.
- **Apron knee reversal**: motion 938, the opponent REVERSAL branch of
  "Spear opp on Apron" (owner-identified) — press R as the CPU spears you
  (or the CPU may do it to you). Never shown as the spear itself.
- Clothesline with dynamic flip/sell, whiff + stumble on missed moves,
  grapple struggle with reversal window + throw, bail, jump, dive/Swanton,
  get-up transitions, KO + match reset.
- OpenDMS behaviours are live in spirit in this build (catch-fall recovery,
  hit-reaction sell, reach-hold arm wrap, grab coupling, proximity tackle
  trigger). The OpenDMS Three/WASM stack itself is not imported into this
  one-file build; the wiring entry point for that is
  `../opendms-wiring/src/playable.mjs` (9/20 wired, 6 partial, 5 vendored-only).

## Honest limits

- Bodies are capsule ragdolls, not skinned models; strike/clothesline/dive
  poses are prototype pose targets (physics outcomes), only Spear + the 938
  reversal are real guide data.
- One ring, one opponent, no pin/submission yet — KO by health bar.

Proof: `proof/playable-demo.mp4` + `proof/contact-sheet.jpg`, captured from
this build in demo mode (`scripts/capture.mjs`).
