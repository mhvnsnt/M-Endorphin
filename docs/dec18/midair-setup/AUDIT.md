# Dec 18 22:56 wave — midair yaw + Dropkick 11 setup audit

Owner: yaw computed DURING impact/off impact/midair, not only landing.
Dropkick 11 positioning/world-space off from source; audit all, fix only
source-proven broken, leave correct untouched.

## Midair yaw (5 beats, all gate PASS)
Impact angular impulse ΔL=Σ r×J (normal + Coulomb-capped friction opposing
measured foot slip) → airborne L=Iω conserved, tuck I 18→11 speeds phi_dot
×1.64, opening to 20 brakes, drag <0.3° ignored → landing mat friction
arrests. 87–90% of yaw accumulates BEFORE landing.
- Dropkick glancing: impact phi_dot −1.03 → tuck −1.69 → land −0.93;
  yaw −6.9° at +6f, −16.4° air-mid, −33.9° landing, −37.9° total.
- Mirror slip: +36.3° total, sign flips with geometry.
- Dropkick centred square both feet: −0.6°, no trigger.
- Rocket Kick foot right of COM: −56.4° airborne, −64.9° total.
- Rocket centred: −0.1°, no trigger.
Source core pre-contact byte-identical both bodies. Estimates labelled
(m_eff/transfer/μc/I profile; no 2K values held). Research: RESEARCH.md
in midair-yaw lane (rigid-body impulse, diving/gymnastics L conservation,
Euphoria/Endorphin DMS).

## Setup audit (1,450 paired of 2,479; 1,029 singles no opponent setup)
CLEAN 1,386 · BROKEN_FIXABLE 36 · UNRESOLVED 28 (quarantined, not shown).
- Dropkick 11: old part8 raw overlay sep0=0.000 was the defect shown;
  recorded J_Opponent placement sep0=1.373, feet 0.13/0.19m from chest at
  impact f101, contact_min 0.008. CLEAN recorded, untouched.
- 36 broken fixed per-entry only (guides_setup_corrected36.js, re-gated):
  26 J_Opponent yaw double-applied → translation-only; 6 wrong J_Opponent
  direction → alt direction; 3 unused J_Opponent placement applied;
  1 recorded placement double-offset shared-space → raw.
- 1,386 clean untouched. No blanket formulation switch (translation-only
  overall worse: 128 vs 52 no-contact).
- Gate: docs/SETUP_GATE.md. Full audit: setup-audit lane AUDIT.md +
  setup_audit.json/csv.

## Video
m-endorphin-midair-yaw-dropkick-setup.mp4 43.6s ffprobe-verified,
contact sheet eye-checked. Defects named: bodies smaller than ideal;
defender down/out of readable frame late in Dropkick midair beats;
timeline strip text small. Before beat shows both bodies overlapping at
origin (the defect), after beat separated facing setup, contact connected.

## Next
1. Merge corrected36 into guides_source_all parts at next rebuild.
2. 14 proto-good unresolved: exact-FK _root composition audit.
3. Waist Lock coincident/sustained re-pair or permanent quarantine.
