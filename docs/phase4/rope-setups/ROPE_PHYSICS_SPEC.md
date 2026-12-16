# Rope physics spec (held data + measured stand-in)

Held decoded (170 2K26 Havok .hkt, inventory Lane E;
docs/phase2/move-ik/ROPE_ZONING_SYSTEMS.md):
- Rope rig: 25 bones/rope, 0.208 m apart; 12 ropes / 12 turnbuckles.
- Rope heights: bottom 0.4531 m, middle 0.9031 m, top 1.3531 m.
- Rope collision capsule: r=0.099 m x 5.8 m, friction 0,
  restitution 0.3984 (2K22 ring_break value).
- Posts ±2.118 m. Mat: 50 kg slider, ±0.08 m travel, friction 1.75.
- Broken-rope droop: measured in decoded set.
- NOT in any held data file: rope stiffness/damping/tension
  (compiled-code behaviour in retail; searched list in
  rope_physics_summary.json per inventory).

Chain model to wire (stand-in values [TUNE], BANNON measured kit):
- 17 nodes/rope (visual skinning follows 25-bone rig), distance
  constraints + bending stiffness, endpoints anchored at turnbuckles.
- Unloaded sag 0.056 m, loaded bow up to 0.2 m [TUNE].
- Capsule r=0.099 m swept along chain; restitution init 0.3984.
- Foot plant (springboard): toe <3 cm from rope line, relative
  speed <0.15 m/s (held foot rule adapted); foot constrained to
  chain node, follows deflection. Grip from constraint model
  (capsule friction is 0 held).
- Hand grip (rope grab guides 4852/4848/4763): constraint to top
  rope line at 1.3531 m; release required before springboard launch.
- Rope shake: impulse to chain breaks foot plant / unbalances perch.
- Perch balance: feet on top rope at corner, chain stiffer near
  anchor falls out of the solver; rope-walk (Old School guide,
  pelvis to 2.28 m) = moving perch with hand-hold constraint on
  receiver arm.
- Tuning knobs: rope_stiffness, rope_damping, rope_restitution
  (init 0.3984), rope_sag (init 0.056), rope_break_force.
