import subprocess, os, json, time
from concurrent.futures import ThreadPoolExecutor, as_completed
BASE = os.path.expanduser("~/workspace/m-endorphin-modtools-pull-dec20")
jobs = [
 ("PortIT","isMrSUL/PortIT","v1.4.1","PortIT/v1.4.1",["PortIT-1.4.1-win-x64.zip","PortIT-1.4.1-win-x64.zip.sha256","PortIT-BigModel-DLL-1.4.1.zip","PortIT-BigModel-DLL-1.4.1.zip.sha256"]),
 ("OpenRAGE","Two-Play/openRAGE","v0.9.0","OpenRAGE/v0.9.0",["openrage-v0.9.0-linux-x86_64.tar.gz","openrage-v0.9.0-windows-x86_64.zip","SHA256SUMS.txt"]),
 ("FrostyToolsuite","CadeEvs/FrostyToolsuite","v1.0.6.3","FrostyToolsuite/v1.0.6.3",["FrostyEditor.zip","FrostyModManager.zip"]),
 ("FMT","FMTDev/FMT.Releases","FMT-26.10.9654.14105","FMT/FMT-26.10.9654.14105",["FMT-26.10.9654.14105.zip"]),
 ("AuroraForge","davegranlet/AuroraForge-Stable","v3.9.14","AuroraForge/v3.9.14",["AuroraForge-3.9.14-Linux-x64.tar.gz","AuroraForge-Setup-3.9.14-x64.exe","AuroraForge-Setup-3.9.14-x64.exe.blockmap","latest.yml","SHA256SUMS-3.9.14.txt"]),
]
expected = {
 "PortIT-1.4.1-win-x64.zip":47607520,"PortIT-1.4.1-win-x64.zip.sha256":92,
 "PortIT-BigModel-DLL-1.4.1.zip":82001,"PortIT-BigModel-DLL-1.4.1.zip.sha256":97,
 "openrage-v0.9.0-linux-x86_64.tar.gz":58386379,"openrage-v0.9.0-windows-x86_64.zip":48326973,"SHA256SUMS.txt":599,
 "FrostyEditor.zip":95709035,"FrostyModManager.zip":83316582,
 "FMT-26.10.9654.14105.zip":261062429,
 "AuroraForge-3.9.14-Linux-x64.tar.gz":365308201,"AuroraForge-Setup-3.9.14-x64.exe":303908808,
 "AuroraForge-Setup-3.9.14-x64.exe.blockmap":318878,"latest.yml":362,"SHA256SUMS-3.9.14.txt":386,
}
def one(job):
    name, repo, tag, subdir, pat = job
    dest = os.path.join(BASE, subdir); os.makedirs(dest, exist_ok=True)
    target = os.path.join(dest, pat)
    if os.path.exists(target) and os.path.getsize(target) == expected[pat]:
        return (name, pat, "existing-complete", os.path.getsize(target))
    if os.path.exists(target):
        os.remove(target)
    t = time.time()
    r = subprocess.run(["gh","release","download",tag,"--repo",repo,"--pattern",pat,"--dir",dest],
                       capture_output=True, text=True)
    size = os.path.getsize(target) if os.path.exists(target) else 0
    ok = r.returncode == 0 and size == expected[pat]
    return (name, pat, f"{'ok' if ok else 'FAIL'} secs={time.time()-t:.1f} err={r.stderr.strip()[:300]}", size)

def codewalker():
    cw = os.path.join(BASE,"CodeWalker/source-485d56bec002/CodeWalker-485d56bec00262ed7fa472261cce7bbc6202b96e.tar.gz")
    os.makedirs(os.path.dirname(cw), exist_ok=True)
    if os.path.exists(cw) and os.path.getsize(cw) > 0:
        return ("CodeWalker","source-tarball","existing",os.path.getsize(cw))
    with open(cw+".part","wb") as f:
        r = subprocess.run(["gh","api","repos/dexyfex/CodeWalker/tarball/485d56bec00262ed7fa472261cce7bbc6202b96e"],
                           stdout=f, stderr=subprocess.PIPE)
    if r.returncode == 0 and os.path.getsize(cw+".part") > 0:
        os.rename(cw+".part", cw)
        return ("CodeWalker","source-tarball","ok",os.path.getsize(cw))
    return ("CodeWalker","source-tarball","FAIL "+r.stderr.decode()[:300],0)

tasks = [(n,r,t,s,p) for n,r,t,s,pats in jobs for p in pats]
results = []
with ThreadPoolExecutor(max_workers=6) as ex:
    futs = [ex.submit(one, t) for t in tasks] + [ex.submit(codewalker)]
    for fut in as_completed(futs):
        res = fut.result(); results.append(res)
        print(res, flush=True)
print(json.dumps(results, indent=1))
fails = [r for r in results if "FAIL" in r[2]]
print(f"TOTAL {len(results)} FAILS {len(fails)}")
