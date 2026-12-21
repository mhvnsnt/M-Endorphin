# TIRED vs PIN gate — permanent standard (owner correction, Dec 18 2026 21:48 CST)

Owner rule: **tired animations only trigger when you DON'T pin, unless a
tired-pin animation is attached.** A normal move ending in a normal pin is
not a tired animation, however low the attacker ends. Both-down end state
alone never earns the tired label (that was the census error: 222 A-down/
D-down branches were called "both-down lay-outs"; measured, only 51 are
true tired lay-outs and 35 are normal pin covers — see AUDIT.md).

## Labelling gate (measured geometry, end-window medians, audit.py)

A branch may be labelled **tired** only with one of these evidences:

1. **TRUE-TIRED lay-out** — attacker down (pelvis ≤0.40m, chest ≤0.50m),
   no pin cover: chest separation ≥0.55m XZ, pelvis separation ≥0.45m,
   attacker chest ≥0.50m from defender pelvis. Seated-upright attacker
   (torso rise ≥0.25m, head ≥0.65m) is not a lay-out.
2. **TIRED-PIN** — pin cover (chest separation ≤0.40m XZ, pelvis ≤0.90m,
   attacker chest above defender chest) **plus** collapsed attacker:
   head ≤0.35m, chest ≤0.30m, torso flat (|chest−pelvis height| ≤0.15m),
   and no leg hook-up (defender knee raise <0.20m or hand-to-leg >0.40m).

**NORMAL-PIN-COVER** — chest cover + pin posture (defender knee raised
≥0.20m with attacker hand ≤0.40m from defender leg/foot) + attacker not
collapsed. Never labelled tired, never shown as tired proof.

Everything else is **AMBIGUOUS** (near-contact intertwined, cover without
posture/collapse evidence, draped-but-hooking, seated, below-floor/label-
swap geometry) and is not shown as tired or pin proof until resolved.
`trigger.label_allowed()` enforces this in code.

## Trigger rule (trigger.py, tests pass)

| Pin input | Stamina | Branches held | Plays |
|---|---|---|---|
| yes | low | tired-pin attached | tired-pin |
| yes | any | pin (tired also held) | **pin — tired never triggers on pin** |
| yes | low | tired only, no pin | fresh (tired not substituted) |
| no | low (≤0.35) | tired | tired lay-out |
| no | low | pin only | fresh (pin never relabelled tired) |
| no | above threshold | any | fresh |

Stamina threshold and branch selection are our system (retail condition
fields are not held — VARIANT_SYSTEM.md §3); branch labels are measured.

## Standing consequences

- Census language corrected: "222 both-down" is an end-state count only.
  Tired counts are the measured classes in summary.json.
- Segment branches (151/222 start down/down) are not full-move tired
  variants; branch_kind is recorded per row and stated on proof titles.
- Any future tired reel/proof passes this gate first; normal-pin branches
  (Slapjack, Running Knee Strike 6, Rolling Pin) are pin proof, not tired.
