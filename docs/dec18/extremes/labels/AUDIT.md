# M-Endorphin LABEL AUDIT — Dec 18, owner 21:49 CST (lane 5)

Owner verdict logged against: **Slapjack labelled standing strike was WRONG.
Slapjack is a standing front grapple.** Every move/animation label must come
from the WWE 2K26 files; no guessing, no hand-tooling, no shooting in the
dark. Gate + standard: `LABEL_GATE.md` + `label_gate.py` (permanent, FAIL =
regression). Parent renders from `corrected_labels.csv` / `.json`.

## Headline finding: category has NO retail-file field in held data

Checked every held record type for a category/position field:

| Record | Fields held | Category/position? |
|---|---|---|
| CAMMoveData.jsfb (via `move-bank-index.json`, 14,999 records) | f0 name, f1 motion_id, f2/f4 raw u32 (meaning not asserted) | **No** |
| Decoded clip JSON / `animit-clip-map.json` (11,372) | clip_hash, motion_id, move_name, frames, source_file/archive | **No** |
| CharMoveSetDataTable (via `animit-move-slots.json`, 673×358) | char_id → slot index assignments only; slot→situation `slot-map.json` referenced in HANDOFF_CURRENT_WORK.md but **not held in this clone** | Slot index only, situation name not held |
| `animit-motion-map.json` (8,459) | motion, names, clip status/file, slots | **No cat field** |
| `animit-move-map.json` (8,321 library rows, generated 2026-11-22, source "library.json + CAMMoveData + move-clip-linkage + 673 movesets + equivalence") | name, **cat**, motion_id, slots, signature situations | `cat` exists ONLY here; its derivation is undocumented in held docs/scripts (searched Bannon-game docs/tools, bannon-anim15k, bank-waveB: no generator, no taxonomy doc) |
| Registry guides `guides_source_all_part*.js` (2,471) | name, move_id, source_clips, frames, gate_pass/fails | **No family/category field at all** — any family shown on a HUD was added by the render lane |

Taxonomy values in bank `cat`: grapple_front 3,306 / strike_stand 1,333 /
taunt 1,125 / ground 654 / corner 652 / dive 489 / rope 186 /
grapple_back 154 / strike_run 144 / system 83 / carry 65 / apron 55 /
springboard 50 / whip 25 (of 8,321). This is a bank-library classification,
**INFERRED provenance** — usable for internal sorting, never presented as
file-given. Slapjack proves it can be flat wrong.

## Slapjack, field by field (motion 50788)

- CAM record 13896: name `Slapjack`, motion_id 50788, cam_f2 null,
  cam_f4 50788. No category field exists to cite.
- Clips (clip-map, MotionArea_50375_50990.clips, bakedfile03):
  DBAB25B0200E34C4 431f, DBC615B02024E14C 436f, FA6AF9CAF90D399F 431f,
  FA8609CAF9241C87 431f; move_name `Slapjack` on all. No category field.
- CharMoveSet: exactly 1 assignment — char 692 (TOMMASO CIAMPA, sole_user)
  slot **181**. Slot 181 peers (111 motions): Rock Bottom 1, Powerbomb 2,
  Brainbuster 5, Michinoku Driver 4… 412/500 assignments grapple_front;
  **Slapjack is the only strike_stand among slot-181 motions**, and the only
  strike_stand among the 9 motions whose slot_range is exactly [181,181].
  (Signature situations held name slots 38–47 signatures/finishers,
  179–180 tag finishers; slot 181's situation name is not held — not guessed.)
- Bank library row `2k26_slapjack`: cat `strike_stand` ← the wrong label.
  `extract_source_tired.py` WANT copied/guessed it as family `strike_stand`
  ("strike lay-out") and `render_source_tired.py` printed it on the HUD.
- **Correction: standing front grapple (grapple_front)**, authority owner
  Dec 18 21:49 CST, consistent with slot-181 peer evidence above; no held
  retail field contradicts it, and the struck strike_stand had no
  retail-file basis. 3 registry entries corrected (1 paired + 2 singles).
  Struck everywhere: never re-present Slapjack as standing strike.

## Registry audit counts (2,480 entries, gate_all_results.json)

Name provenance:
- FILE-CAM (name = CAMMoveData f0 for its motion): **2,141**
- FILE-CLIP (name = decoded clip move_name): **61**
- MISMATCH vs file names: **22** — 12 corrected to the single CAM name
  (e.g. registry `TBD` motion 33003 → `The Stomp 2` ×4; `CX '02` →
  `Ego's Edge 1`; `Powerbomb H-Bomb 1` → `Powerbomb 5`); 10 have multiple
  CAM names on the motion → HUD name UNKNOWN until branch-level naming is
  file-proven (incl. rev938 composite name).
- UNKNOWN-no-file-name-held: **256** — mostly registry `TBD` / `motion <id>`
  / non-move motions, plus the 9 no-source-clips singles (Spear 4 duplicate,
  rope-climb/reach names unverified against any held file record).
  HUD name = UNKNOWN (266 total incl. the 10 multi-name above). Never guessed.

Category provenance:
- OWNER-CORRECTED: **3** (Slapjack, standing front grapple)
- INFERRED-bank-library-cat (single bank cat): **2,088**
- INFERRED-CONFLICTING (motion carries >1 library cat, e.g.
  grapple_front|strike_stand ×66): **104**
- UNKNOWN-no-bank-cat: **285**
- File-given category: **0** — none exists in held data.
  HUD category is therefore UNKNOWN for 2,477/2,480, or `INFERRED: <cat>`
  if a render must show the bank sorting. Bank cat distribution over the
  registry is in `corrected_labels.json` summary (grapple_front 1,384,
  strike_stand 387, corner 106, ground 87, …).

Motion identity: 2,471/2,480 motion-known (key or clip record); 9 unknown
(the no-source-clips singles).

## Other guessed-family labels found (same defect class)

- `m-endorphin-yaw-surfaces-tired-dec18/extract_source_tired.py` WANT:
  5 hand-written families. Vs bank cat: Corkscrew Axe Kick dive ✓matches,
  Cave-In grapple_front ✓, Rolling Pin ground ✓, Running Knee Strike 6
  corner ✓ (library name `2K26 Running Knee Strike 6`, motion 33039),
  **Slapjack strike_stand ✗ STRUCK**. All five remain INFERRED provenance
  regardless of match; HUD must say INFERRED or omit.
- `m-endorphin-tired-dec18/census.py`: cat joined from animit-move-map by
  motion — INFERRED; census counts by cat inherit Slapjack-class errors
  (1 known). Not re-run here; parent note.
- Created-tired wave1 / donor pool family sorting: same bank-cat source,
  INFERRED.

## Deliverables (this dir)

- `corrected_labels.csv` / `corrected_labels.json` — all 2,480 entries:
  key, name + name_provenance, motion_id, clips, CAM/clip/library names,
  bank_cat + cat_provenance, **hud_label_name / hud_label_category**
  (render these), moveset slots. `audit_labels.py` regenerates.
- `LABEL_GATE.md` — permanent standard. `label_gate.py` — checker,
  verified: 0 FAIL on corrected table; FAILs the struck Slapjack
  strike_stand label (tested).
- Not rendered, not landed (parent/coordinator).

## Open fetch job (named, not guessed)

Slot→situation map for the 358 CharMoveSet slots (`slot-map.json`, in
`assets/moves/moveset-2k26/` per HANDOFF_CURRENT_WORK.md, absent from this
clone) and/or the library.json cat derivation. Either would upgrade some
categories from INFERRED to file-given; until held and cited field-by-field,
category stays UNKNOWN/INFERRED on every HUD.
