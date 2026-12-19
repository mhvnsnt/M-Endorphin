#!/usr/bin/env python3
"""Classify setup audit: current recorded formulation vs source evidence.
Broken ONLY where source proves it: a file-given J_Opponent formulation
(or raw) materially fixes a broken current metric. No blanket change."""
import json, os, collections, csv
import numpy as np
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-setup-audit-dec18'
rows = [r for r in json.load(open(OUT + '/setup_audit_raw.json')) if 'error' not in r]

def broken(m):
    b = []
    if m['sep0'] < 0.05: b.append('coincident_start_sep0_lt005')
    if m['contact_min'] > 0.35: b.append('no_contact_gt035')
    if m['pelvis_sep_min'] < 0.10 and m['frames_pelvis_lt010'] >= 12:
        b.append('pelvis_sustained_lt010_12f')
    return b

def warn(m):
    w = []
    if m['pelvis_sep_min'] < 0.18 and not broken(m): w.append('close_pelvis_brief_or_mild')
    if 0.05 <= m['sep0'] < 0.30: w.append('close_start_sep0_005_030')
    f = m['face0']
    if m['sep0'] >= 0.30 and min(m['pelvis_y0']) > 0.6 and f[0] is not None and f[1] is not None \
       and f[0] > 65 and f[1] > 65:
        w.append('face0_both_gt65')
    return w

def fixes(cur, alt, name=''):
    """alt materially fixes every broken metric of cur, introduces none,
    and is itself plausible world-space (not coincident-by-construction:
    anim_origin_translation and XZ-coincident raw overlays have trivially
    small contact and are never source proof)."""
    if name == 'anim_origin_translation': return False
    if broken(alt): return False
    cb = broken(cur)
    if not cb: return False
    if alt['sep0_xz'] < 0.30: return False
    if alt['pelvis_sep_min'] < 0.08: return False
    if 'coincident_start_sep0_lt005' in cb and alt['sep0'] < 0.30: return False
    if 'no_contact_gt035' in cb and (alt['contact_min'] > 0.35
                                     or cur['contact_min'] - alt['contact_min'] < 0.05):
        return False
    return True

out = []
for r in rows:
    F = r['formulations']; cur = F['recorded_current']
    cb, cw = broken(cur), warn(cur)
    alts = {k: v for k, v in F.items() if k not in ('recorded_current', 'rot180_def_own_on_recorded')}
    fixing = [k for k, v in alts.items() if fixes(cur, v, k)]
    # prefer file-given J_Opponent rigid over translation/raw
    pref = ['jopp_def_at_atk', 'jopp_atk_at_def', 'raw_exact_overlay',
            'jopp_def_translation_only', 'anim_origin_translation']
    fixing.sort(key=lambda k: pref.index(k) if k in pref else 9)
    opp_any = r['opp_a']['present'] or r['opp_d']['present']
    if cb and fixing:
        cls = ('broken_unused_jopp_placement' if r['recorded_formulation'] == 'raw_exact_overlay'
               and fixing[0].startswith('jopp_') and 'translation' not in fixing[0]
               else 'broken_jopp_yaw_double_applied_translation_only_fixes'
               if fixing[0] == 'jopp_def_translation_only'
               else 'broken_wrong_jopp_direction_alt_direction_fixes'
               if fixing[0] in ('jopp_def_at_atk', 'jopp_atk_at_def')
               else 'broken_recorded_jopp_raw_shared_space_fixes'
               if fixing[0] == 'raw_exact_overlay'
               else 'broken_recorded_formulation_alt_source_fixes')
        verdict = 'BROKEN_FIXABLE'
    elif cb:
        cls = 'unresolved_' + '+'.join(cb); verdict = 'UNRESOLVED'
    elif r['recorded_formulation'] != 'raw_exact_overlay':
        cls = 'clean_recorded_jopp'; verdict = 'CLEAN'
    elif opp_any:
        cls = 'clean_raw_despite_jopp_present_alt_not_better'; verdict = 'CLEAN'
    else:
        cls = 'clean_raw_shared_space_no_jopp'; verdict = 'CLEAN'
    out.append(dict(key=r['key'], name=r['name'], mode=r['mode'], frames=r['frames'],
                    source_clips=r['source_clips'],
                    recorded_formulation=r['recorded_formulation'],
                    opp_a_present=r['opp_a']['present'], opp_d_present=r['opp_d']['present'],
                    opp_a_source=r['opp_a']['source'], opp_d_source=r['opp_d']['source'],
                    verdict=verdict, **{'class': cls},
                    current_broken=cb, current_warn=cw,
                    fixing_formulation=fixing[0] if fixing else None,
                    triage_evidence_fails=r['triage_evidence_fails'],
                    formulations=F))

cnt_v = collections.Counter(r['verdict'] for r in out)
cnt_c = collections.Counter(r['class'] for r in out)
cnt_mode_opp = collections.Counter((r['mode'], r['opp_a_present'], r['opp_d_present']) for r in out)
# formulation comparison aggregates (where available)
form_agg = {}
for fname in ['raw_exact_overlay', 'recorded_current', 'jopp_def_at_atk', 'jopp_atk_at_def',
              'jopp_def_translation_only', 'anim_origin_translation', 'rot180_def_own_on_recorded']:
    ms = [r['formulations'][fname] for r in out if fname in r['formulations']]
    if ms:
        form_agg[fname] = dict(
            n=len(ms),
            sep0_lt005=sum(m['sep0'] < 0.05 for m in ms),
            contact_gt035=sum(m['contact_min'] > 0.35 for m in ms),
            pelvis_sustained=sum(m['pelvis_sep_min'] < 0.10 and m['frames_pelvis_lt010'] >= 12 for m in ms),
            contact_min_median=round(float(np.median([m['contact_min'] for m in ms])), 3),
            sep0_median=round(float(np.median([m['sep0'] for m in ms])), 3),
            face0_both_gt65=sum(1 for m in ms if m['sep0'] >= 0.3 and min(m['pelvis_y0']) > 0.6
                                and m['face0'][0] is not None and m['face0'][1] is not None
                                and m['face0'][0] > 65 and m['face0'][1] > 65))
# both-jopp direction agreement: contact/sep0 delta def_at_atk vs atk_at_def
both = [r for r in out if 'jopp_def_at_atk' in r['formulations'] and 'jopp_atk_at_def' in r['formulations']]
dir_delta = [abs(r['formulations']['jopp_def_at_atk']['contact_min'] -
                 r['formulations']['jopp_atk_at_def']['contact_min']) for r in both]
# contact-frame gate stats on CLEAN recorded
clean = [r['formulations']['recorded_current'] for r in out if r['verdict'] == 'CLEAN']
gate_stats = {}
for field in ['contact_min', 'contact_median', 'contact_pelvis_sep', 'sep0', 'pelvis_sep_min']:
    v = np.array([m[field] for m in clean], float)
    gate_stats[field] = {f'p{p}': round(float(np.percentile(v, p)), 3) for p in (5, 50, 90, 95, 99)}
fwd = np.array([m['contact_rel_pelvis_fwd_lat'][0] for m in clean], float)
lat = np.array([abs(m['contact_rel_pelvis_fwd_lat'][1]) for m in clean], float)
gate_stats['contact_rel_fwd'] = {f'p{p}': round(float(np.percentile(fwd, p)), 3) for p in (5, 50, 95)}
gate_stats['contact_rel_abs_lat'] = {f'p{p}': round(float(np.percentile(lat, p)), 3) for p in (50, 90, 95, 99)}

summary = dict(paired_audited=len(out), total_registry=2479, singles_not_paired=1029,
               verdict_counts=dict(cnt_v), class_counts=dict(cnt_c),
               mode_opp_counts={str(k): v for k, v in sorted(cnt_mode_opp.items())},
               formulation_aggregates=form_agg,
               both_jopp_entries=len(both),
               both_jopp_contact_delta_median=round(float(np.median(dir_delta)), 3) if dir_delta else None,
               both_jopp_contact_delta_p90=round(float(np.percentile(dir_delta, 90)), 3) if dir_delta else None,
               warn_counts=dict(collections.Counter(w for r in out for w in r['current_warn'])),
               clean_contact_gate_stats=gate_stats)
json.dump(dict(summary=summary, entries=out), open(OUT + '/setup_audit.json', 'w'), indent=1)
with open(OUT + '/setup_audit.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['key', 'name', 'mode', 'recorded_formulation', 'opp_a', 'opp_d', 'verdict', 'class',
                'current_broken', 'current_warn', 'fixing_formulation',
                'cur_sep0', 'cur_pelvis_sep_min', 'cur_frames_lt010', 'cur_frames_lt018',
                'cur_contact_min', 'cur_contact_median', 'cur_contact_frame', 'cur_contact_pair',
                'cur_face0_a', 'cur_face0_d', 'raw_sep0', 'raw_contact_min',
                'jopp_def_sep0', 'jopp_def_contact_min', 'jopp_atk_sep0', 'jopp_atk_contact_min'])
    for r in out:
        F = r['formulations']; c = F['recorded_current']
        g = lambda fn, fld: F[fn][fld] if fn in F else ''
        w.writerow([r['key'], r['name'], r['mode'], r['recorded_formulation'],
                    r['opp_a_present'], r['opp_d_present'], r['verdict'], r['class'],
                    ';'.join(r['current_broken']), ';'.join(r['current_warn']),
                    r['fixing_formulation'] or '', c['sep0'], c['pelvis_sep_min'],
                    c['frames_pelvis_lt010'], c['frames_pelvis_lt018'], c['contact_min'],
                    c['contact_median'], c['contact_frame'], c['contact_pair'],
                    c['face0'][0], c['face0'][1],
                    g('raw_exact_overlay', 'sep0'), g('raw_exact_overlay', 'contact_min'),
                    g('jopp_def_at_atk', 'sep0'), g('jopp_def_at_atk', 'contact_min'),
                    g('jopp_atk_at_def', 'sep0'), g('jopp_atk_at_def', 'contact_min')])
print(json.dumps(summary, indent=1))
for r in out:
    if r['verdict'] != 'CLEAN':
        c = r['formulations']['recorded_current']
        print(r['verdict'], r['class'], '|', r['name'], r['key'], r['mode'],
              'oppA/D', r['opp_a_present'], r['opp_d_present'],
              'sep0', c['sep0'], 'pelvis_min', c['pelvis_sep_min'], 'lt010', c['frames_pelvis_lt010'],
              'contact', c['contact_min'], c['contact_pair'], 'fix', r['fixing_formulation'],
              {k: (v['sep0'], v['contact_min'], v['pelvis_sep_min']) for k, v in r['formulations'].items()})
dk = [r for r in out if r['key'] == 'motion_50583_3EB55F8E_1FA3FB74'][0]
print('DROPKICK11', json.dumps(dk, indent=1))
