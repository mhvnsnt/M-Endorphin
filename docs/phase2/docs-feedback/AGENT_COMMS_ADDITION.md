<!-- Ready to append to AGENT_COMMS.md in mhvnsnt/M-Endorphin. Append as-is. -->

## Owner feedback on spear proof + stiffness spectrum direction (2026-12-15 11:19 CST)

Owner verdict on the Lane D spear proof video (`proof/chimera-spear.mp4`,
4 labelled runs: clean, fast/high, glancing, interrupted duck), in
substance, verbatim in meaning:

> That's pretty close, but we need more mechanics, systems and physics
> from WWE 2K, FiveM, GTA 5, UFC 6 mainly, and other ragdoll-combat /
> ragdoll-movement games. There is ragdoll in how people move at times,
> but also dynamics and stiffness: times where it is stiff and dynamic,
> and times where it is ragdoll and dynamic. When you actually pull
> those games' code in decoded / decrypted / extracted and wire it up
> and use it, you'll see it in their code, and in the Human Fall Flat
> code, the Gang Beasts code, and maybe MDickie does something like it
> too.

### What this changes

- **Spear proof accepted as "pretty close", not done.** The prototype
  direction (live physics body following a guide, varied/interrupted
  runs) is right; the depth of mechanics/systems/physics underneath it
  is not yet enough. No percentage moves on this verdict alone.
- **STIFFNESS SPECTRUM is now a named core system** of the Dynamic Move
  Layer: per-joint / per-body muscle stiffness sliding between
  stiff-authored (mocap IK guide followed hard), dynamic-active (guide
  followed with give; contact bends it), and ragdoll (guide released;
  behaviours / bail take over), driven by impact force, grabs,
  fatigue/damage, player input (bail), and move phase. Design:
  `docs/DYNAMIC_MOVE_LAYER.md` stiffness-spectrum section.
- **Source expansion, ranked:** main four first — WWE 2K, FiveM,
  GTA 5, UFC-class — then Gang Beasts, Human Fall Flat,
  MDickie / Wrestling Empire, then research-ranked ragdoll-combat /
  ragdoll-movement references (Exanima, Overgrowth, Toribash,
  Stick Fight, Party Animals). Jobs with legit source routes:
  `docs/FETCH_JOBS.md` source-expansion section. Held material first,
  always; no pirated retail dumps, no cracked anything.
- **Unchanged standards:** no hand-tooled moves (IK/targeting from real
  mocap-authored data, checked side by side against source files);
  file-given names only; GTA 6 / UFC 6 class is a feel benchmark only,
  their internals are not held and not claimed; movement proof is
  video, checked by eye, conditions stated; percentages move only on
  proof, denominators stated.
- **Next proof:** same spear with visible, labelled stiffness states —
  stiff drive through contact, dynamic give on the glancing hit, full
  ragdoll bail on miss/knockout — after the vendor/run lane lands.
