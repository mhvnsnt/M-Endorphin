<!-- Snippet ready to append to VISION.md and AGENT_COMMS.md in mhvnsnt/M-Endorphin.
     Append as-is; do not paraphrase the owner expansion. -->

## Owner expansion — dynamic moves (2026-12-15 10:12 CST)

Owner direction, in substance, verbatim in meaning:

> Somewhere throughout all my games and repos I should already have
> part or a lot of what those games have, already decoded, decrypted
> and extracted. What I don't have, go get it from the browser /
> internet. Find all the move animations and all the ways GTA / FiveM
> do combat, wrestling, movement and physics, and how WWE 2K does it.
> Look at the move animations and make dynamic versions of them with
> the exact IK and targeting of those animations, but with real
> physics on top, so it is not canned: it can be interrupted, stopped,
> changed and varied throughout, it almost never looks the same
> unless it is intentionally done the same, and even then it stays
> dynamic.

### What this means for M-Endorphin

- **Held material first.** Before pulling anything new, search across
  all the owner's games and repos for material already held decoded /
  decrypted / extracted. Only what is genuinely missing gets pulled
  from the internet / modding communities, top-level decoded /
  extracted versions, with top-level tools. A missing file is a fetch
  job with a named source, never a stopping point, and never reported
  as "not on this machine."
- **Full move/combat inventory.** All move animations, and all the
  ways GTA / FiveM do combat, wrestling, movement and physics, and
  how WWE 2K does it, get found and catalogued from the actual files
  and code — not guessed from broad searching. File-given names only;
  unknown motions stay hash-identified until watched and labelled.
- **Dynamic versions, exact targeting.** Every move animation gets a
  dynamic version: the retail clip becomes a guide carrying the exact
  IK targets (where hands and feet aim), contact points, paired-actor
  alignment, root motion and timing windows extracted from the real
  animation data. A live physics body with per-joint muscle strength
  follows the guide. Contact, momentum, weight, fatigue, surface,
  ropes, player steering, counters and third parties bend, stop or
  break the move at any phase — approach, contact/grab, lift/carry,
  peak, impact, recovery.
- **Never canned, never identical.** The same move done five times
  looks five visibly different ways and is still clearly the same
  move. Done intentionally the exact same way, it still stays dynamic
  in the details, because physics never repeats exactly. Variation
  comes from the situation (entry speed/angle, grab quality, weight
  and strength, fatigue, defender sell state, surface, ropes), not
  from random noise.
- **Base stays retail.** M-Endorphin remains a mod Chimera built on
  top of the actual retail/commercial systems and decoded files
  (GTA/Euphoria behaviours and bail, WWE 2K move mechanics, Human
  Fall Flat grabbing) combined with OpenDMS / ReEndorphin / PhySim /
  PhoriaSandbox. This expansion adds the dynamic layer on top of that
  base; it does not replace the base with a from-scratch rebuild.
- **Benchmark, honestly stated.** The physics/animation feel target
  is the GTA 6 / UFC 6 class of game. That is a quality benchmark
  only: those games' internals are not known and not held, and no
  agent claims otherwise.
- **Proof standard.** Dynamic claims are proven on video, checked by
  eye, conditions stated: same move five times visibly different, one
  interrupted mid-move, one countered. Percentages move only on that
  proof.

Full design: `DYNAMIC_MOVE_LAYER.md` (guide data schema, muscle
model, variation parameters, per-phase interrupt windows, data
pipeline from held decoded files, runtime adapters for OpenDMS /
Godot XXXSL / Three.js Bannon / GTA-FiveM mod / WWE mod, tuning and
test criteria, implementation order).
