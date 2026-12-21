# General yaw direction — research notes (Dec 18, 2026, lane 1/3)

Owner direction: compute yaw direction generally. Rocket Kick sometimes
yaws the other way depending on the foot hit; kicks/dropkicks/midair/
coming down/sliding; opponent yaw may or may not follow the thrower
depending on angle/velocity; directional-input throw direction. No random
spin, source core intact, procedural bodies only, no Bannon models.

## Provenance rule (honest held vs estimate)

HELD (measured from source material in this workspace):
- Source-exact guides `guides_source_all_part*.js` (30 Hz, a/d joint dicts,
  15 joints). Dropkick 11 extracted by name from part 8:
  `motion_50583_3EB55F8E_1FA3FB74`, exact_source_fk_root_hierarchy,
  clips a `3EB55F8EF1C64013` / d `1FA3FB741881EF60`, 104 frames.
  Measured at contact (30 Hz f52, max foot extension): footL
  r=(0.963,0.045,0.067) m, footR r=(0.962,0.123,0.026) m from attacker
  pelvis; approach foot velocities xz (2.25,-0.03) and (2.46,0.22) m/s.
  Attacker pelvis landing f63 (y≈0.12). Source pelvis slide speed after
  landing is only ~0.7 m/s, and the source guide itself dips to
  min_y=-0.116 m (inherited, not introduced by this lane; yaw rotation
  about a vertical axis cannot change y).
- Created variants Rocket Kick 1 (33029), Brainbuster 5 (50870),
  German Suplex 6 (50984) from `m-endorphin-variant-dec18`, with the
  orientation-lock helper from `m-endorphin-german-spin-dec18/build_spin.py`.
- Rocket Kick measured contact f23 from the prior lane
  (r=(0.82,0.33,0.15), foot vel xz=(5.34,1.51)); the centred beat uses it
  directly, the left/right beats are labelled fast+glancing variants.

NOT HELD — labelled estimates/design values, never 2K file values:
- No WWE 2K friction, inertia, coupling, stamina or input-authority values
  are held in any repo searched (prior lane SURFACES_INVENTORY.md).
  mu_k mat=0.55 etc. are the prior lane's literature estimates.
- Yaw inertias (supine 26, extended 18, tucked 11, standing 12 kg·m²),
  effective strike masses/transfers, patch loads/mu, slide variant speed
  (-3.4,0.3) m/s, thrower release phi_dot (1.4/1.5 rad/s), kappa shape
  grip·cos²(angle)·min(1,v/6), input authority 0.65, and trigger
  thresholds (|phi_dot|≥0.35 rad/s and |theta|≥15°) are labelled
  design/estimate values in `yaw_general.py`. Tune them against video
  verdicts; the signs do not depend on them.

## Industry method

Impulse at a point (every rigid-body engine: Rapier/Jolt/PhysX/Box2D):
Δv = J/m, Δω = I⁻¹(r × J), r measured from COM, Newton pair ±J applied to
both bodies at their own arms. Yaw is the vertical component only:
ΔL_yaw = (r × J)_y. A strike whose line of action passes through the COM
gives zero yaw however hard; offset to one side gives one sign, the other
side the opposite — this is the whole Rocket Kick left/right answer.
Simultaneous contacts sum: two symmetric feet cancel (Dropkick 11 measured
per-foot L_y -0.81/+0.69, sum -0.1), one offset foot does not.
Refs: https://learn.sharebox.app/simulating-physics/3-2/ ·
https://calculator-toolbox.com/apps/learn/game-physics/impulses/ ·
prior lane RESEARCH.md (Rapier/Jolt/PhysX doc links).

Midair: no external torque about the COM (gravity acts at the COM), so
angular momentum L is conserved in flight; tucking lowers I and ω rises by
the same factor, opening out coming down slows it before landing.
Biomechanics standard (diving/gymnastics): L = Iω fixed after takeoff,
tuck I roughly halves vs layout, ω roughly doubles.
Refs: https://fiveable.me/sports-biomechanics/unit-5/rotational-movements-sports-eg-gymnastics-diving/study-guide/ByhOkVbnXjKLFHOb ·
https://vofti.com/learn/aqa-a-level-pe/angular-projectile-motion-and-fluid-mechanics/
Our tuck profile (I 18→11→20) raises Rocket phi_dot 1.52→2.48 tucked →
1.36 at landing: the tuck speeds the yaw, opening out brakes it, and
nothing new is created in the air.

Sliding: Coulomb friction per contact patch, F_i = -mu_i·N_i·slip̂_i with
slip velocity v_COM + ω × r_i (each patch slips differently once yawing),
torque_y = Σ(r_i × F_i)_y, integrated at 480 Hz with patches rotating with
the body. Symmetric loads cancel exactly (measured tau_y0≈0.3 N·m, yaw
+0.3°); one shoulder catching (load 0.55, mu 0.85 vs clothing 0.45) gives
tau_y0≈118 N·m and -16.7° slide yaw. Sign follows the loaded/catching
side and slide direction; mirror either and the yaw mirrors.

Opponent coupling: in Euphoria/Endorphin (Dynamic Motion Synthesis) the
authored move is the target and muscle/behaviour controllers (brace,
protect, grab, balance) resist deviation until overwhelmed — a held
opponent is dragged with the thrower's rotation, a released/cross-angle
one is not. Refs: https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-6-June-2007-/Mind-Expansion.aspx
We model that as kappa(grip, angle, velocity) ∈ [0,1] multiplying the
thrower's release phi_dot, plus the opponent's own r × J term (signed, so
he can yaw against the thrower). kappa≥0.35 follows, 0.10–0.35 partial,
below that no follow. This is a labelled shape standing in for the
behaviour layer, not a held Euphoria/2K parameter.

Directional input: release velocity direction rotates toward the input by
authority × signed angle (0.65 keeps the source move recognisable), speed
preserved; defender trajectory rotates about the thrower pelvis ramped
release→landing. Landing side is the signed lateral offset from the throw
line. Same source animation both ways; only the vector changes.

Sign convention (gated every beat): phi = atan2(z,x) body axis,
d(phi)/dt = -omega_y, so sign(delta_phi) = -sign((r × J)_y).

## Beats built (60 Hz, PA/PB in beats.npz, metrics in gate_results.json)

| beat | atk pred/meas° | def pred/meas° | gate |
|---|---|---|---|
| rocket_foot_right_of_com | -65.3 / -65.3 | -0.4 / -0.4 | PASS |
| rocket_foot_left_of_com | +65.3 / +65.3 | +0.4 / +0.4 | PASS |
| rocket_centred_no_trigger | -0.1 / -0.1 | -2.1 / -2.1 | PASS no-trigger |
| dropkick_both_feet_slide_catch | -16.5 / -16.5 | -1.0 / -1.0 | PASS |
| dropkick_symmetric_slide | +0.3 / +0.3 | -1.0 / -1.0 | PASS no-trigger |
| german_opponent_follows (kappa 0.829) | 0 / 0 | +27.9 / +27.9 | PASS |
| german_opponent_no_yaw (kappa 0.005) | 0 / 0 | +0.2 / +0.2 | PASS no-trigger |
| brainbuster_opponent_partial (kappa 0.469) | 0 / 0 | +16.2 / +16.2 | PASS |
| directional_throw_left | 0 / 0 | +35.8 / +35.7, lands left | PASS |
| directional_throw_right | 0 / 0 | -35.8 / -35.7, lands right | PASS |

Gate: triggered ⇒ sign = -sign(L_y) and |measured| within 6° of predicted;
no-trigger ⇒ |measured| ≤ 8°. Source core before each physics start frame
asserted byte-identical to baseline (both bodies, every beat). Measured
yaw is deviation vs baseline body-axis change, so source rotation is never
counted as physics yaw. Note the gate proves sign/magnitude consistency of
the applied profile vs the computed prediction; visual verdict is the
parent's video pass (not rendered here, per task).

## Integration notes for parent

- `yaw_general.py` is standalone (math only): contact_yaw (multi-contact
  sum), strike_impulses (Newton pair), com_line_offset, midair_yaw
  (L conserved + tuck profile), predict_air_to_rest, sliding_yaw
  (asymmetric patches), opponent_coupling/opponent_yaw,
  directional_throw/landing_side, gate_verdict.
- `build_beats.py` regenerates beats.npz/beats.json/gate_results.json
  (~30 s; part-8 registry parse dominates). Keys `<beat>_atk/_def`,
  float32 (frames,15,3) at 60 Hz; beats.json carries title/lines/blend/
  contact/vectors/metrics per beat for the renderer.
- Generalisation path: feed real contact points/velocities from the
  source guides (as Dropkick does) instead of variant inputs; kappa and
  patch loads are the two labelled knobs most worth tuning by eye.
