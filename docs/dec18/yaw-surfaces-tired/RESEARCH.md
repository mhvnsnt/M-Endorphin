# Yaw/spin physics + surfaces research (Dec 18, 2026)

Owner orders 21:10-21:18 CST: Rocket Kick spin yawed wrong direction;
real physics reasons for yaw/rotation in right direction; 360 needs extreme
velocity/torque, no random trigger (glitch not feature); all surfaces/
friction/sound/zoning from 2K26 files held; tired+velocity variants all
families; source tired lay-outs (dropkicks etc) pulled and shown.

## Provenance rule
No WWE 2K friction, sound, stamina-trigger or spin values are held in any
repo searched (SURFACES_INVENTORY.md). Engine facts below are doc-given;
friction numbers are labelled literature estimates; thresholds are labelled
design values. Nothing here is a 2K file value.

## Angular impulse — direction is computed
Impulse J at point p, r = p - COM:
- delta_v = J/m; delta_L = r x J; delta_omega = I^-1 (r x J)
- tau = r x F; point velocity v_p = v_COM + omega x r
- Coulomb cone |j_t| <= mu*j_n (stick inside, slip on boundary);
  slide decel mu_k*g, slide distance v^2/(2 mu_k g)
- Rapier apply_impulse_at_point: torque_impulse = (point - world_com) x impulse
  https://rapier.rs/docs/user_guides/templates/rigid_body_forces_and_impulses/
- Jolt Body::AddImpulse(impulse, position), AddAngularImpulse; friction 0-1
  https://jrouwe.github.io/JoltPhysicsDocs/5.7.0/class_body.html
- PhysX PxRigidBodyExt::addForceAtPos: off-COM force adds torque
  https://nvidia-omniverse.github.io/PhysX/physx/5.5.1/_api_build/classPxRigidBodyExt.html

Yaw = vertical-axis component only: delta_L_yaw = (r x J)_y.
Pure downward stomp gives zero direct yaw (pitch/roll only); horizontal
glancing strike offset from COM gives yaw, sign = sign((r x J)_y);
through COM = no spin however hard. Sign convention in code:
phi = atan2(z,x) body axis, d(phi)/dt = -omega_y, so
sign(delta_phi) = -sign((r x J)_y). GATE checks this every beat.

Rocket Kick MEASURED (source joints f23): right foot contact,
r=(0.82,0.33,0.15) m from pelvis, foot velocity xz=(5.34,1.51) m/s.
Reaction J opposite foot travel => L_y=+3.1 N m s => delta_phi NEGATIVE.
Previous reel spun phi positive: wrong direction, exactly as owner saw.
Normal Rocket Kick predicted yaw only -6 deg (below spin threshold):
correct direction, small settle, no random spin. Fast+glancing contact
(foot catches side, velocity more lateral) => -70 deg, triggered.

German Suplex: direction from which arm releases late. Late right-arm
release drags right hand forward at r=(0,0,-offset), J=(+Jx,0,0),
L_y=-offset*Jx, delta_phi positive. Left-arm late = opposite. Symmetric
release offset~0 = no trigger, stays perpendicular (default).

## Why 360 supine needs extreme inputs
Supine plate I_yaw = M(L^2+W^2)/12 ~ 26 kg m^2 (90-100 kg).
Flat supine friction torque ~ mu_k*M*g*L/4 ~ 200 N m at mu_k=0.5,
alpha ~7.7 rad/s^2; 360 from rest-on-mat alone needs omega0 ~9.8 rad/s.
Realistic route: angular momentum built during throw (airborne phase,
L conserved, tuck raises omega), bridging on shoulders/head (small
contact patch r_eff 0.10-0.16 m, alpha 2-3.3), extreme entry velocity +
heavy defender + late one-arm release. Model in yaw_physics.py:
theta = omega*t_air + omega^2/(2 alpha), alpha = mu_k*g*r_eff/k^2.
Extreme beat inputs (140 kg, 7.8 m/s, coupling 0.27, offset 0.38 m)
predict 355 deg. Normal inputs predict 0-60 deg. That gap is the feature:
spin magnitude is earned, never rolled.

Trigger (design values, gated): |omega_phi| >= 0.35 rad/s AND predicted
|theta| >= 15 deg, else settle only. Direction always sign(delta_phi).

## Euphoria/Endorphin, GTA, active ragdoll principles
DMS: authored move = target, muscle/behaviour torques resist deviation
until overwhelmed (brace, protect, grab, balance). GTA/FiveM ragdoll is
named NaturalMotion behaviour tasks (relax/balance), not one limp mode
(community native docs). Gang Beasts/Human Fall Flat: PD motor joints
toward target pose while simulated. M-Endorphin stack: source-exact
animation core + impulse/contact physics deviation + behaviour layer.
Suplex biomechanics literature (Hoffmann et al. 2023) gives phases/speed,
no universal torque constant — none invented here.

## Friction estimates (labelled, pair+condition dependent)
Boot on wrestling canvas mu ~0.60-0.70 dry (manufacturer target);
skin/clothing on cotton canvas static 0.31-0.90 by region (Tribology
Letters 2022); rubber/concrete 1.0/0.7 textbook; clothing/steel ~0.4/0.3;
wood ~0.5/0.38. Game table in yaw_physics.py SURFACES with zones.
Restitution estimates: mat 0.10, apron 0.14, floor 0.16, concrete 0.20,
post/steel 0.35, ropes 0.55 elastic, table 0.28 breakable.

## Surface audio (Wwise/FMOD principle)
Discrete surface switch + continuous RTPC intensity. Trigger from contact
physics (normal impulse j_n threshold + cooldown), never animation frame
alone. Parameters: surface pair, j_n -> volume/lowpass, slip speed x load
-> scrape, body part -> thud weight. Canvas dull thump+rustle, apron
hollow wood thud, concrete slap+grit, post metal clang, table hollow
knock/break, ropes twang. Footsteps: foot-plant detection (foot_y<0.08,
downward velocity crossing), surface switch per zone, intensity from
plant speed. Proof reel audio is labelled synthesis demonstrating
timing/timbre difference; held 2K audio assets: none found (inventory).

## Tired + velocity variants
Census (tired_census_by_family.json, 1,449 paired): both-down source
lay-outs 222 total (grapple_front 154, corner 18, ground 10,
strike_stand 9, dive 3...); gate-pass both-down 132; full lay-out
(attacker starts up, ends down with defender, gate-pass) only 14 —
2K tired is mostly branch segments inside motions, several ways:
both-down finish, collapse-prone stay-down (SCM2), pin-cover stay-down,
get-up delayed. Created-tired candidates gate-pass (fresh up/down):
227 (grapple 158, strike 21, corner 15, ground 5, dive 1...).
Velocity variants: delivery time-warp + impulse scaling J ~ v (faster
character/running entry), same source core; impact/yaw/slide recomputed.
Diversity rule: some moves one tired anim, some several (fresh/tired/
pin/get-up branches), some looser/more dynamic via spin/slide physics.
