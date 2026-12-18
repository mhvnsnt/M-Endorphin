#!/usr/bin/env python3
"""Fetch unique missing clip ids: Bannon-game .json.jgz first, then Bannon .json.
Pinned SHAs from prior wave. Verify size>1000 and gzip/JSON parses with
clip_hash matching the clip id. Resumable. Token via gh auth, never printed."""
import json, os, subprocess, gzip, io, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.request, urllib.error

BASE = os.path.expanduser("~/workspace/m-endorphin-exact-rebuild-dec17")
SHAS = {"Bannon-game": "a0604779cb69a295483f9b3c1e8f8701719781e7",
        "Bannon": "bb9b2f830dec05c4a50540605e280d264e4f46a1"}
ids=json.load(open("/home/hatch/workspace/m-endorphin-source-physics-dec17/missing_clips.json"))
missing=ids
tok = subprocess.run(["gh","auth","token"], capture_output=True, text=True).stdout.strip()
assert tok, "no gh token"

def dest(repo, cid):
    ext = ".json.jgz" if repo=="Bannon-game" else ".json"
    return os.path.join(BASE,"fetch",repo,"assets/moves/2k26/clips-animit",cid+ext)

def verify(path, cid):
    if not os.path.exists(path) or os.path.getsize(path) <= 1000:
        return False, "size"
    data = open(path,"rb").read()
    try:
        if path.endswith(".jgz"):
            data = gzip.decompress(data)
        obj = json.loads(data)
    except Exception as e:
        return False, f"parse:{type(e).__name__}"
    # find clip_hash anywhere shallow
    def find(o, depth=0):
        if depth>3: return None
        if isinstance(o, dict):
            for k,v in o.items():
                if k.lower() in ("clip_hash","cliphash","hash","clip_id","id") and isinstance(v,str):
                    if v.upper()==cid.upper(): return v
            for v in o.values():
                r=find(v,depth+1)
                if r: return r
        elif isinstance(o, list):
            for v in o[:5]:
                r=find(v,depth+1)
                if r: return r
        return None
    if find(obj): return True, "ok"
    keys = list(obj.keys())[:20] if isinstance(obj,dict) else type(obj).__name__
    return False, f"no_clip_hash_match keys={keys}"

def fetch_one(cid):
    for repo in ("Bannon-game","Bannon"):
        d = dest(repo,cid)
        ok, why = verify(d,cid)
        if ok: return cid, repo, "already", os.path.getsize(d)
        ext = ".json.jgz" if repo=="Bannon-game" else ".json"
        url = f"https://raw.githubusercontent.com/mhvnsnt/{repo}/{SHAS[repo]}/assets/moves/2k26/clips-animit/{cid}{ext}"
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: continue
            return cid, repo, f"http{e.code}", 0
        except Exception as e:
            return cid, repo, f"err:{type(e).__name__}", 0
        os.makedirs(os.path.dirname(d), exist_ok=True)
        tmp = d+".tmp"
        open(tmp,"wb").write(data)
        ok, why = verify(tmp,cid) if False else (None,None)
        # verify needs proper suffix for gzip detection; check manually
        good=False; reason=""
        if len(data)<=1000: reason="size"
        else:
            try:
                raw = gzip.decompress(data) if ext.endswith("jgz") else data
                obj=json.loads(raw)
                # reuse verify by writing then checking
                os.replace(tmp,d)
                good, reason = verify(d,cid)
                if not good:
                    os.remove(d)
            except Exception as e:
                reason=f"parse:{type(e).__name__}"
                if os.path.exists(tmp): os.remove(tmp)
        if good:
            return cid, repo, "fetched", os.path.getsize(d)
        else:
            # parse/hash failure in this repo: try other repo, remember reason
            last=(cid,repo,f"bad:{reason}",len(data))
            continue
    return cid, None, "missing_both", 0

if __name__=="__main__":
    todo = ids[:1] if len(sys.argv)>1 and sys.argv[1]=="test" else ids
    results=[]
    with ThreadPoolExecutor(max_workers=24) as ex:
        futs={ex.submit(fetch_one,c):c for c in todo}
        for i,f in enumerate(as_completed(futs),1):
            r=f.result(); results.append(r)
            if i%50==0 or len(todo)<=2: print(i,"/",len(todo),r,flush=True)
    from collections import Counter
    print("entries",len(missing),"unique_ids",len(ids))
    print(Counter((r[1],r[2]) for r in results))
    still=[r[0] for r in results if r[1] is None]
    print("still_missing",len(still),still)
    if len(todo)>1:
        json.dump({"shas":SHAS,"entries":len(missing),"unique_ids":len(ids),
                   "results":[{"clip_id":r[0],"repo":r[1],"status":r[2],"size":r[3]} for r in sorted(results)],
                   "still_missing":sorted(still)},
                  open("/home/hatch/workspace/m-endorphin-source-physics-dec17/fetch_result.json","w"),indent=1)
