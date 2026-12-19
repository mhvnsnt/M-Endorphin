# Spin / orientation gate (permanent standard, Dec 18, 2026)

Owner rule: a downed attacker stays at source orientation (perpendicular)
by default. Rotation on the back happens ONLY when coded force/torque/
velocity gives enough angular impulse to overcome mat friction, and then
by the labelled amount with realistic friction deceleration.

FAIL (not proof-shown) if any:
1. Default variant post-landing body-axis yaw change > 3° vs source
   landing-frame yaw.
2. Spin variant measured yaw change differs from labelled target by > 3°.
3. Pelvis XZ slide after landing > 0.05 m (spin is about pelvis axis,
   not orbit/slide).
4. Min attacker-defender joint distance in aftermath < 0.15 m (phasing).
5. Any joint below -0.06 m.
6. Spin applied before back contact, or source core frames altered.

Physics standard: angular momentum about vertical pelvis axis, Coulomb
friction constant angular deceleration, identical friction across variants;
only release angular impulse (entry velocity × defender mass × release
torque, stamina-scaled) varies. Donor/aftermath segments must be
orientation-locked per-frame to source landing yaw before any spin layer —
aligning only at segment start is the Dec 18 defect, banned.
