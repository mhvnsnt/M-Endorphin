#!/usr/bin/env python3
"""Fetch wanted verified/batch8 clips from Bannon-game (jgz preferred) else
Bannon (json), pinned HEAD shas, parallel raw download. Resumable: skips
files already present with size>1000. git checkout blob-fetch was ~20x
slower (measured Dec17), hence raw route."""
import json, os, subprocess, sys
OUT = os.path.expanduser("~/workspace/m-endorphin-guideconv-dec17")
SHAS = {"Bannon-game": "a0604779cb69a295483f9b3c1e8f8701719781e7",
        "Bannon": "bb9b2f830dec05c4a50540605e280d264e4f46a1"}
bg = json.load(open("/tmp/Bannon-game-clip-paths.json"))
b = json.load(open("/tmp/Bannon-clip-paths.json"))
want = set(json.load(open("/tmp/want-fetch.json")))
batch8 = set(json.load(open("/tmp/batch8-pair-hashes.json")))
jobs, missing = [], []
for h in sorted(want | batch8):
    if h in bg:
        repo, ext = "Bannon-game", ".json.jgz"
    elif h in b:
        repo, ext = "Bannon", ".json"
    else:
        missing.append(h); continue
    dest = os.path.join(OUT, "fetch", repo, "assets/moves/2k26/clips-animit", h + ext)
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        continue
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    jobs.append((repo, h, ext, dest))
print("jobs", len(jobs), "missing_both_repos", missing, flush=True)
tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
lines = []
for repo, h, ext, dest in jobs:
    url = (f"https://raw.githubusercontent.com/mhvnsnt/{repo}/{SHAS[repo]}"
           f"/assets/moves/2k26/clips-animit/{h}{ext}")
    lines.append(f"{url}\t{dest}")
# xargs parallel curl; token via env only, never printed/written
env = dict(os.environ, TOK=tok)
script = 'while IFS=$(printf "\\t") read -r url dest; do echo "$url $dest"; done'
# simpler: feed pairs to xargs -n2
inp = "\n".join(f"{u} {d}" for u, d in (l.split("\t") for l in lines))
r = subprocess.run(["xargs", "-P", "32", "-n", "2", "sh", "-c",
                    'curl -sL --retry 3 -H "Authorization: Bearer $TOK" -o "$2" "$1"',
                    "sh"], input=inp, text=True, env=env)
print("xargs rc", r.returncode)
bad = [d for _, _, _, d in jobs if not (os.path.exists(d) and os.path.getsize(d) > 1000)]
print("fetched_ok", len(jobs) - len(bad), "bad", len(bad), bad[:10])
json.dump({"shas": SHAS, "jobs": len(jobs), "bad": bad, "missing_both_repos": missing},
          open(os.path.join(OUT, "fetch_result.json"), "w"), indent=1)
