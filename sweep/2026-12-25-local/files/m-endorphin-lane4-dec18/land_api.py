#!/usr/bin/env python3
"""Land Dec18 stack to mhvnsnt/M-Endorphin main via GitHub Git Data API.
No repo code executed, no checkout. Non-force ref update only."""
import base64, json, os, subprocess, sys, hashlib
H = os.path.expanduser('~')
REPO = 'mhvnsnt/M-Endorphin'
def gh(method, path, payload=None):
    cmd = ['gh', 'api', '-X', method, path]
    inp = None
    if payload is not None:
        cmd += ['--input', '-']; inp = json.dumps(payload).encode()
    r = subprocess.run(cmd, input=inp, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'gh {method} {path} failed: {r.stderr.decode()[:500]}')
    return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(path):
    data = open(path, 'rb').read()
    out = gh('POST', f'repos/{REPO}/git/blobs',
             {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
    print('blob', path, len(data), out['sha'][:10], flush=True)
    return out['sha']

files = []  # (local, repo_path)
staged = H + '/workspace/m-endorphin-land-dec18-staged'
for root, _, fns in os.walk(staged + '/docs'):
    for fn in sorted(fns):
        lp = os.path.join(root, fn)
        files.append((lp, 'docs/' + os.path.relpath(lp, staged + '/docs')))
for i in range(1, 13):
    files.append((f'{H}/workspace/m-endorphin-lane4-dec18/guides/guides_source_all_part{i}.js',
                  f'docs/dec17/source-physics/guides_source_all_part{i}.js'))
lane4 = H + '/workspace/m-endorphin-lane4-dec18'
for fn in ['AUDIT.md', 'rebuild_guides.py', 'render_reel.py', 'orbit_check.py',
           'rebuild_summary.json', 'reel_metrics.json', 'contact-sheet.jpg',
           'm-endorphin-lane4-placement-tired.mp4']:
    files.append((f'{lane4}/{fn}', f'docs/dec18/lane4/{fn}'))

main = gh('GET', f'repos/{REPO}/commits/main')
base_sha, base_tree = main['sha'], main['commit']['tree']['sha']
print('base', base_sha)
# AGENT_COMMS append
cur = gh('GET', f'repos/{REPO}/contents/AGENT_COMMS.md')
text = base64.b64decode(cur['content']).decode()
entry = open(staged + '/AGENT_COMMS_ENTRY_2026-12-18.md').read()
lane4_note = ('\n### Lane 4 proof (docs/dec18/lane4/)\nPlacement-fix reel '
              'm-endorphin-lane4-placement-tired.mp4 (Famouser/Razor/F-5/Chop old '
              'pelvis FAIL -> PASS, Pedigree 3, SCM2 tired both-down, Corkscrew '
              'fresh vs tired), AUDIT.md with gate counts before/after, '
              'reselection 89 verified / 3 rejected, SCM pin-orbit measured '
              '(orbiting variants are gate-fail coincident-start, quarantined).\n')
if 'Dec 18 wave' not in text:
    text = text.rstrip() + '\n' + entry + lane4_note
    tmp = '/tmp/AGENT_COMMS_new.md'; open(tmp, 'w').write(text)
    files.append((tmp, 'AGENT_COMMS.md'))
tree = []
for lp, rp in files:
    tree.append({'path': rp, 'mode': '100644', 'type': 'blob', 'sha': blob(lp)})
new_tree = gh('POST', f'repos/{REPO}/git/trees', {'base_tree': base_tree, 'tree': tree})
msg = ('Dec 18 wave: placement-corrected guides (gate 1717->2113 pass, evidence '
       '2336/2479, 143 quarantined), tired Pedigree/SCM branches, reversals, '
       'more-perfect triage, lane4 proof reel; procedural bodies only')
commit = gh('POST', f'repos/{REPO}/git/commits',
            {'message': msg, 'tree': new_tree['sha'], 'parents': [base_sha]})
print('commit', commit['sha'])
# re-check main hasn't moved, then non-force update
now = gh('GET', f'repos/{REPO}/commits/main')['sha']
if now != base_sha:
    raise SystemExit(f'main moved {base_sha} -> {now}; commit {commit["sha"]} NOT pushed, rebase needed')
gh('PATCH', f'repos/{REPO}/git/refs/heads/main', {'sha': commit['sha'], 'force': False})
print('LANDED', commit['sha'])
json.dump({'base': base_sha, 'commit': commit['sha'], 'files': [rp for _, rp in files]},
          open(lane4 + '/landing.json', 'w'), indent=1)
