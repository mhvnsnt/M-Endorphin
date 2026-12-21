#!/usr/bin/env python3
"""Corrected reel beats: TRUE-TIRED only (measured, gate-pass, named).
30Hz guides upsampled x2 to 60Hz, same convention as extract_source_tired.py.
Parent renders; this lane does not render/land."""
import json, os
import numpy as np
from audit import main as audit_main, OUT
PICK = [  # key, slug, note
 ('motion_33033_2E01D4E2_8D7BF2DA','corkscrew_axe_kick','only survivor of the old source-tired reel'),
 ('motion_50429_3A6C16CE_3294F0E8','batista_bomb_1','full branch, attacker flat far from defender'),
 ('motion_50679_750B2ACE_BB2A10B6','front_slam_3','full branch, attacker flat separated'),
 ('motion_33031_85CF3D4E_4FECA067','axe_kick_3','strike, attacker down well clear'),
 ('motion_50307_D09B3D87_2FFD717F','ripcord_flatliner','SEGMENT branch (starts down/down), labelled as such'),
]
def up(P):
    idx = np.linspace(0, len(P)-1, len(P)*2)
    i0 = np.floor(idx).astype(int); i1 = np.minimum(i0+1, len(P)-1)
    fr = (idx-i0)[:,None,None]
    return (P[i0]*(1-fr) + P[i1]*fr).astype(np.float32)
rows, poses = audit_main()
by = {r['key']: r for r in rows}
beats, arrays = [], {}
for key, slug, note in PICK:
    r = by[key]
    assert r['classification'] == 'TRUE-TIRED' and r['gate_pass'] == 'True', r
    A, B = poses[key]; PA, PB = up(A), up(B)
    arrays[slug+'_atk'] = PA; arrays[slug+'_def'] = PB
    beats.append(dict(key=slug,
        title=f"TRUE TIRED — {r['name'].upper()} ({r['branch_kind']} branch, no pin)",
        lines=[note,
               f"pelvis sep {r['pelvis_sep_xz']}m · chest sep {r['chest_sep_xz']}m · no chest cover",
               f"attacker pelvis/chest/head y {r['atk_pelvis_y']}/{r['atk_chest_y']}/{r['atk_head_y']}m · defender knee raise {r['def_knee_raise']}m (no leg hook-up)",
               "trigger: no pin input + low stamina (trigger.py)"],
        frames=len(PA), fps=60, source_key=key, metrics=r))
np.savez(OUT + '/beats.npz', **arrays)
json.dump(beats, open(OUT + '/beats.json', 'w'), indent=1)
print([(b['key'], b['frames']) for b in beats])
