# Owner verdict + orders — Dec 17, 2026 00:03 CST (demo rejection)

Relayed verbatim into the lane task; logged here so no agent repeats it.

## Verdict on the demo video sent Dec 16 night
- Only ONE animation in the demo was at WWE 2K level; the rest was
  hand-tooled, clunky, sliding.
- Facing / head direction flipping erratically.
- Not 2K26 animations with our physics on top; ~90% hand-tooled.
- Never re-present that mannequin demo as playable proof.

## Orders (same message + add)
- Rebuild the playable demo ONLY on real 2K26 guides: the 556 wired in
  the playable3d registry (main 257bf3a).
- Locomotion/facing locked to source / J_Opponent alignment.
- No sliding: root motion + foot-plant from source.
- Strike / grapple / clothesline / Swanton: real named guides or removed.
- Physics variation on top; real models preferred (Bannon base), else
  clearly-labelled mannequins but animations real.
- Eye-check facing continuity frame-by-frame with a contact sheet;
  ffprobe-verified video in ~/workspace/your_files/; land M-Endorphin
  main verified; verbatim verdict log (this file).
- No hand-tooled poses anywhere.
- ADD: all wired + our physics/Endorphin/Euphoria/GTA/FiveM dynamic on
  top, stop canned. Demo must show the same real-guide move multiple
  runs landing different (speed/angle/mass/contact),
  whiff/stumble/brace/grab/recover, stiffness spectrum labelled.
  Source core recognizable every run.

## Response landed with this file
- playable3d/demo.html — new demo, zero pose functions. Every joint =
  real guide frame (name + motion on banner), J_Opponent placement, no
  added root translation except labelled physics carry after contact.
  Physics layer: per-joint spring-damper offsets from capsule contact
  impulse + ground, stiffness spectrum STIFF/MID/LOOSE/RAGDOLL-DYNAMIC,
  momentum carry/deflect. Spear 4 (motion 42596) x4 runs: baseline,
  heavy+fast loose receiver, brace vs heavy, whiff+stumble+recover.
  Locomotion/facing/recover from Triple Clotheslines motion 50723
  source segment (run-around + defender get-up inside the clip).
  Strike Running Forearm Smash 3 motion 42583; Clothesline 14 motion
  42556; grab Waist Lock Grab & Lockup motion 100; throw Hip Toss 1
  motion 50254; reversal motion 938 knee branch. Dive/Swanton REMOVED
  (0 real guides held).
- playable3d/scripts/render_demo.py — deterministic proof renderer
  (headless Chrome blocked on this VM: Hatch WebGL policy; same guide
  files, same beat sheet/physics formulas as demo.html) + audit JSON.
- Proof video + contact sheet + audit summary in playable3d/proof/ and
  ~/workspace/your_files/.
- Still owed, named: Bannon base model wired to these joints (mannequins
  clearly labelled until then); movement/locomotion guide family
  (439/453 PASS in whole-bank batch, registry-only) wired as playable
  locomotion; Swanton/dive real guide extraction (fetch job F3);
  free-play index.html still carries guard/run pose-motor states for
  locomotion/idle/get-up — demo no longer uses them, replacement is the
  movement-family wiring above.
