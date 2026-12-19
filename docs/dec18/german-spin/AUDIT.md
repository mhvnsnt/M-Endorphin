# German Suplex tired orientation fix + coded spin variants (Dec 18, 2026)

## Owner verdict (Dec 18, 2026 20:48 CST, verbatim substance)
Liked the tired German Suplex variant, but attacker rotated a little on his
back when he should have stayed perpendicular. Pull how WWE 2K does
rotation/orientation from sources. Force/velocity could spin 45/90/180/360+
after landing/release if torque enough, realistic coded variants, but that
one lacked torque. Show default again with no rotation once back hits, then
each named degree with reason/force giving that rotation, labelled degrees.
Default must not rotate.

## Root cause (MEASURED)
Created-tired aftermath donor (Sweet Chin Music 2 collapse segment) itself
yaws **+101.0°** during the aftermath; `create_variants.py` aligned donor
yaw only at segment start. Attacker body long-axis yaw at source landing
frame 151 = 6.0°, created end = 107.0°. Donor pelvis also drifted 0.212 m.

## Fix — default
Per-frame counter-rotation of aftermath about attacker pelvis vertical axis,
locking body long-axis yaw to the **source landing-frame yaw** (orientation
from source file, not guessed), pelvis XZ anchored at landing (mat stiction,
downed body stays where source puts it). Source core frames <151 untouched
(asserted byte-equal). Result: post-landing yaw change **0.59°**, pelvis
slide **0.0 m**, stays perpendicular.

## Spin physics (coded, same for every variant)
Angular momentum about vertical axis through pelvis, applied only after back
contact. Coulomb mat friction: constant angular deceleration
alpha = 1.10 rad/s², moment of inertia I = 26 kg·m² (supine body about
vertical axis), friction torque I·alpha = 28.6 Nm. Release angular velocity
omega0 = sqrt(2·alpha·theta); stop time T = omega0/alpha. Only the release
angular impulse differs between variants — friction is identical, so bigger
spin requires proportionally more entry velocity / defender mass / torque,
exactly as owner described.

| Variant | Entry | Defender | Stamina | omega0 | Angular impulse | Spin time | Measured yaw |
|---|---|---|---|---|---|---|---|
| Default no spin | 3.2 m/s | 102 kg | 32 | 8.6°/s | 3.9 N·m·s | 0.14 s | **0.59°** |
| 45° | 4.0 m/s | 108 kg | 48 | 75.3°/s | 34.2 N·m·s | 1.19 s | **45.0°** |
| 90° | 4.8 m/s | 115 kg | 55 | 106.5°/s | 48.3 N·m·s | 1.69 s | **90.0°** |
| 180° | 5.7 m/s | 122 kg | 62 | 150.6°/s | 68.4 N·m·s | 2.39 s | **180.0°** |
| 360° | 6.8 m/s | 130 kg | 70 | 213.0°/s | 96.7 N·m·s | 3.38 s | **360.0°** |

Second animation, same system: Rocket Kick 1 tired default 0.59°,
180° variant measured 180.0°.

## Gate (permanent, SPIN_ORIENTATION_GATE.md)
Default post-landing yaw change ≤3° vs source landing yaw; spin variant
measured yaw within ±3° of labelled target; pelvis slide ≤0.05 m;
min joint distance aftermath ≥0.15 m (no phasing); min Y ≥-0.06 m.
All 7 beats PASS: min joint distance 0.48-0.56 m, pelvis slide 0.0 m.

## Honest labels
German/Rocket tired = CREATED-VARIANT (donor aftermath), spin layer = ours
coded physics on top, parameters labelled on screen. Source throw/landing
orientation = file-given. No 2K stamina/trigger values held (0 hits, prior
variant audit) — entry/mass/stamina values are our system parameters giving
the stated angular impulse, not claimed as retail values.
