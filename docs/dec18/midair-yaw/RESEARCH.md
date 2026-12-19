# Midair yaw — research + wiring (Dec 18, 2026)

Owner: yaw is computed DURING impact / off impact / midair, not only at
landing. This lane proves yaw visibly BEGINNING in the air: 87–90% of the
total yaw accumulates before landing in the triggered beats; landing
friction only arrests what the air already did. Source core pre-contact
byte-identical (asserted per beat), procedural bodies only, no render /
no repo landing here — parent renders `beats.npz` + `beats.json`.

## Method (top physics on the 2K26 base, `yaw_general.py` prior lane)

1. **Impact — angular impulse at contact.** Every rigid-body engine
   (Rapier/Jolt/PhysX/Box2D) applies a contact impulse J at arm r from
   the COM as Δv = J/m, Δω = I⁻¹(r × J). Yaw is the vertical component:
   ΔL_yaw = (r × J)_y, summed over simultaneous contacts. The impulse
   decomposes into a normal part plus a tangential friction part
   Coulomb-capped at |J_t| ≤ μ_c·J_n, opposing measured slip velocity
   at the contact point (sequential-impulse solvers clamp the tangent
   impulse to the friction cone exactly this way). A line of action
   through the COM gives zero yaw however hard the hit; offset/slip to
   one side gives one sign, the other side the opposite — no random spin.
   Refs: https://learn.sharebox.app/simulating-physics/3-2/ ·
   https://www.fromscratchlab.com/GameDev/rigid-body ·
   https://deepraster.com/articles/rigid-body-physics-explained/
2. **Midair — angular momentum conservation.** No external torque about
   the COM in flight (gravity acts at the COM), so L = Iω is conserved
   from impact to landing; nothing new is created in the air and coming
   down adds nothing until a contact happens. Limb tuck lowers I_yaw
   (18→11 kg·m² labelled profile) so phi_dot rises by the same factor
   (×1.64); opening out before landing raises I (→20) and brakes
   phi_dot. This is the diving/gymnastics standard: eccentric force at
   takeoff/impact sets L, tuck spins faster, opening out slows for a
   controlled landing; air resistance is negligible for these motions.
   Refs: https://vofti.com/learn/aqa-a-level-pe/angular-projectile-motion-and-fluid-mechanics/ ·
   https://www.physics.utoronto.ca/~phy189h1/Physics%20of%20Somersaults%20and%20Twists.pdf
   Drag bound (labelled estimate): F≈½ρC_dAv² with ρ=1.2, C_d≈1,
   A≈0.6 m², surface speed ωr≈1.4 m/s gives ≈0.7 N, torque ≈0.5 N·m,
   ΔL over 0.42 s ≈0.2 kg·m²/s ≈1% of L — <0.3° of yaw, ignored.
3. **Landing — friction arrest.** First mat contact + sliding friction
   is an external torque again: Coulomb patches give angular
   deceleration α = μ_k·g·r_eff/k² (mat μ_k=0.55 labelled estimate,
   α≈6.2 rad/s²), killing phi_dot in ~0.15–0.23 s and adding only the
   final ~4–9°. Arrest, not origin.
4. **Behaviour layer (Euphoria/Endorphin DMS).** In Dynamic Motion
   Synthesis the authored move is the target and muscle/behaviour
   controllers (brace, protect, balance) resist deviation until
   overwhelmed; the physics deviation layers on top of the source core
   rather than replacing it — which is exactly this wiring: source
   animation intact pre-contact, computed yaw deviation from impact on.
   Refs: https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-6-June-2007-/Mind-Expansion.aspx ·
   http://www.awn.com/news/naturalmotion-announces-euphoria-next-gen-game-platforms

Sign convention (gated): phi = atan2(z,x) body axis, d(phi)/dt = −ω_y,
so sign(delta_phi) = −sign((r × J)_y).

## Provenance (held vs labelled estimate)

HELD / measured from source material:
- Dropkick 11: `exact_poses` (regression audit843) clips
  a `3EB55F8EF1C64013` / d `1FA3FB741881EF60`, defender placed by
  triage `place()` at attacker J_Opponent frame0 → **sep0 = 1.373 m**
  (raw part8 overlay sep0 = 0.000 rejected, asserted in build).
  Impact f101 = min foot–chest distance; landing f126 = attacker
  pelvis-y minimum; air time 0.417 s. Measured at impact: footL
  r=(0.858,−0.059,+0.028) m, footR r=(0.837,+0.011,−0.043) m from
  pelvis; approach velocities xz footL (5.73,+3.10), footR (4.23,+2.37)
  m/s (4-frame average) → v_n=4.98 m/s, tangential slip_z=+2.73 m/s.
  Source guide min_y=−0.116 m inherited (yaw about a vertical axis
  cannot change y), not introduced here.
- Rocket Kick 1 created variant (`created_33029`, blend/landing f51),
  contact f23; centred case uses prior lane's measured contact
  r=(0.82,0.33,0.231), foot vel (5.34,1.51).

NOT HELD — labelled estimates/design values, never 2K file values:
- No WWE 2K friction/inertia values are held in searched repos.
  m_eff=16 kg (both legs), transfer=0.60, μ_contact=0.45, μ_k mat=0.55,
  I_yaw extended/tucked/open = 18/11/20 kg·m², trigger thresholds
  (|phi_dot|≥0.35 rad/s and |theta|≥15°) are labelled values in
  `yaw_general.py` / `build_midair.py`. Signs and the air-vs-landing
  split do not depend on them; magnitudes scale with J and 1/I.
- Glancing variants are labelled variant inputs: Dropkick feet slipping
  across a quarter-turned chest (friction impulse at the Coulomb cap),
  mirror = slip the other way; Rocket fast+glancing foot right of COM.
  The centred beats are the same moves with square/through-COM contact.

## Beats (60 Hz, PA/PB in beats.npz, phases+metrics in beats.json)

Timeline per beat: impact (phi_dot jumps, yaw 0°) → air_early +6f →
air_mid → landing → friction_arrest_end, degrees measured as deviation
vs baseline body-axis change (source rotation never counted as physics).

| beat | phi_dot impact→tuck→land | yaw +6f / air_mid / landing / total | air share | gate |
|---|---|---|---|---|
| dropkick_midair_yaw | −1.03→−1.69→−0.93 | −6.9° / −16.4° / −33.9° / −37.9° | 0.90 | PASS |
| dropkick_midair_yaw_mirror | +0.99→+1.63→+0.89 | +6.6° / +15.8° / +32.7° / +36.3° | 0.90 | PASS |
| dropkick_centred_no_trigger | −0.02→−0.03→−0.02 | −0.1° / −0.3° / −0.6° / −0.6° | — | PASS no-trigger |
| rocket_midair_yaw | −1.52→−2.48→−1.36 | −9.6° / −27.5° / −56.4° / −64.9° | 0.87 | PASS |
| rocket_centred_no_trigger | ~0 | 0.0° / 0.0° / −0.1° / −0.1° | — | PASS no-trigger |

Dropkick impact detail: J_n=47.8 N·s, J_t=−21.5 N·s (μ_c cap, opposing
+z slip); per-foot L_y footL +8.55 / footR +10.02, sum L_y=+18.57 →
phi_dot=−1.03 rad/s at impact. Centred: J_t=0, per-foot L_y −0.68/+1.02
nearly cancel, sum +0.34 → no trigger. Mirror flips J_t sign and the
yaw sign with it. Defender yaw from his own r×J stays ≤1.2° (chest arm
near his COM) — Newton pair applied to both bodies.

Gate: triggered ⇒ sign = −sign(L_y), |measured−predicted| ≤6°,
**midair-begin: |air yaw| ≥15° and ≥60% of total before landing**,
tuck ordering |phi_dot_tuck| > |phi_dot_impact| > |phi_dot_landing|;
no-trigger ⇒ |air| and |total| ≤8°. Honest scope: measured=predicted
to 0.0° because the applied profile is the computed series rotated
about the pelvis — the gate proves sign/magnitude/midair-split
consistency of the wiring, visual verdict is the parent's video pass.

## Integration notes for parent

- `build_midair.py` regenerates beats.npz/beats.json/gate_results.json
  (~12 s). Keys `<beat>_atk/_def`, float32 (frames,15,3) 60 Hz;
  beats.json carries title/lines/blend/contact/vectors/metrics incl.
  `phases` (frame, t, measured deg, phi_dot) for timeline overlays.
- Rotation is about each body's own pelvis vertical axis: pelvis XZ
  path unchanged, no orbit, no inward slide. Defender deviation small
  by geometry, not by omission.
- Generalisation: feed measured contact r / approach velocity / slip
  per move (as Dropkick does) — impact L, tuck profile and arrest then
  follow for any airborne move; μ_c/m_eff/I profile are the labelled
  knobs to tune by eye against video verdicts.
