# M-Endorphin lane 4 — TIRED vs PIN re-audit (Dec 18, 2026)

Owner correction 21:48 CST confirmed by measurement: Slapjack and the next
reel move (Running Knee Strike 6) are normal move + normal pin from source,
not tired. The old census called all 222 A-down/D-down branches "both-down
lay-outs"; both-down includes pin covers, segments and intertwined finishes.

## Honest counts (222 both-down branches, end-window geometry, audit.py)

| Class | All 222 | Gate-pass (132) | Full branches up/up (22) | Segments (200) |
|---|---:|---:|---:|---:|
| TRUE-TIRED lay-out | 51 | 19 | 8 | 43 |
| NORMAL-PIN-COVER | 35 | 31 | 4 | 31 |
| TIRED-PIN | **0** | 0 | 0 | 0 |
| AMBIGUOUS | 136 | 82 | 10 | 126 |

- No tired-pin branch is proven anywhere in the 222 under the gate
  (cover + collapsed + no leg hook-up). Draped-flat covers either hook the
  leg or sit in near-contact ambiguity. Tired-pin remains a class to
  author/attach, not a source branch we can point to yet.
- Only 22/222 start up/up (full move); 151 start down/down. Segment
  lay-outs are not full-move tired variants and are labelled as segments.
- Ambiguous breakdown: 86 near-contact intertwined, 26 chest cover without
  posture/collapse evidence, 12 below-floor/label-swap geometry,
  8 seated upright, 4 separated but attacker not flat.
- Per-move table: tired_pin_audit.csv (metrics, reason, branch_kind,
  gate/fails per row). Summary: summary.json.

## Source-tired reel verdicts (5 moves, end-window medians)

| Move | Verdict | Pelvis sep | Chest sep | Hand→leg | Def knee raise | Atk pelvis/chest/head y |
|---|---|---:|---:|---:|---:|---|
| Corkscrew Axe Kick | **TRUE-TIRED** (still settling, 0.43 m/s) | 0.475 | 0.657 | 0.413 | −0.021 | 0.204/0.338/0.538 |
| Slapjack | **NORMAL-PIN-COVER** | 0.350 | 0.115 | 0.175 | 0.339 | 0.323/0.406/0.576 |
| Running Knee Strike 6 | **NORMAL-PIN-COVER** | 0.482 | 0.147 | 0.194 | 0.389 | 0.258/0.341/0.491 |
| Cave-In | AMBIGUOUS — seated upright holding legs, no cover, not a lay-out | 0.991 | 0.887 | 0.186 | −0.030 | 0.111/0.423/0.752 |
| Rolling Pin | **NORMAL-PIN-COVER** | 0.519 | 0.241 | 0.184 | 0.467 | 0.378/0.356/0.455 |

Slapjack/Running Knee/Rolling Pin: chest-on-chest (0.12–0.24m), defender
leg hooked up (knee raise 0.34–0.47m, hand 0.18m from leg), attacker head
propped 0.46–0.58m — textbook normal pin posture. Owner read was right.

## Corrected reel data (parent renders; not rendered/landed here)

beats.npz/beats.json — TRUE-TIRED only, gate-pass, named, 60Hz PA/PB as
{slug}_atk/{slug}_def, titles/lines/metrics in beats.json:
Corkscrew Axe Kick (236f, reel survivor), Batista Bomb 1 (612f, full),
Front Slam 3 (382f, full), Axe Kick 3 (208f), Ripcord Flatliner (252f,
segment — labelled segment on its title).

## Files

- audit.py — classifier + metrics (poses_cache.npz caches the 222 guide
  extractions; delete it to re-extract from guides)
- tired_pin_audit.csv · summary.json — per-move table and counts
- TIRED_PIN_GATE.md — permanent labelling gate + trigger table
- trigger.py — pin/stamina branch selection + label gate, tests pass
- build_beats.py · beats.npz · beats.json — corrected TRUE-tired reel data
