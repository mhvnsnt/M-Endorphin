import hashlib, json, os, zipfile, tarfile
BASE = os.path.expanduser("~/workspace/m-endorphin-modtools-pull-dec20")

tools = [
 {
  "tool":"PortIT","repo":"isMrSUL/PortIT","repo_url":"https://github.com/isMrSUL/PortIT",
  "version":"v1.4.1","release_url":"https://github.com/isMrSUL/PortIT/releases/tag/v1.4.1",
  "published_at":"2026-11-19T16:21:46Z","license":"MIT",
  "license_file":"licenses/PortIT-MIT-LICENSE.txt","dir":"PortIT/v1.4.1",
  "files":["PortIT-1.4.1-win-x64.zip","PortIT-1.4.1-win-x64.zip.sha256","PortIT-BigModel-DLL-1.4.1.zip","PortIT-BigModel-DLL-1.4.1.zip.sha256"],
  "not_pulled":[],
  "note":"All 4 release assets pulled. Windows x64 build; no Linux asset in release."
 },
 {
  "tool":"CodeWalker","repo":"dexyfex/CodeWalker","repo_url":"https://github.com/dexyfex/CodeWalker",
  "version":"source @ 485d56bec00262ed7fa472261cce7bbc6202b96e (master HEAD, 2025-04-11)",
  "release_url":None,"published_at":None,
  "license":"NO LICENSE FILE in repo (GitHub license API 404, checked 2026-12-20) - all rights reserved by default; use/redistribution terms not granted in repo",
  "license_file":None,"dir":"CodeWalker/source-485d56bec002",
  "files":["CodeWalker-485d56bec00262ed7fa472261cce7bbc6202b96e.tar.gz"],
  "not_pulled":[],
  "note":"FAILURE/NAMED GAP: repo has 0 GitHub releases and 0 tags, so no release binary exists to pull; pinned-commit source tarball pulled instead via GitHub API tarball endpoint. No binary build staged."
 },
 {
  "tool":"OpenRAGE","repo":"Two-Play/openRAGE","repo_url":"https://github.com/Two-Play/openRAGE",
  "version":"v0.9.0","release_url":"https://github.com/Two-Play/openRAGE/releases/tag/v0.9.0",
  "published_at":"2026-12-16T05:50:20Z","license":"GPL-3.0 (LICENSE file text; GitHub SPDX detection NOASSERTION)",
  "license_file":"licenses/OpenRAGE-GPL-3.0-LICENSE.txt","dir":"OpenRAGE/v0.9.0",
  "files":["openrage-v0.9.0-linux-x86_64.tar.gz","openrage-v0.9.0-windows-x86_64.zip","SHA256SUMS.txt"],
  "not_pulled":["openrage-v0.9.0-all-platforms.zip","openrage-v0.9.0-macos-arm64.tar.gz","openrage-v0.9.0-x86_64.AppImage","openrage-v0.9.0-x86_64.flatpak"],
  "note":"Linux + Windows builds pulled; macOS/AppImage/flatpak/all-platforms variants not pulled (duplicate platform packaging)."
 },
 {
  "tool":"FrostyToolsuite","repo":"CadeEvs/FrostyToolsuite","repo_url":"https://github.com/CadeEvs/FrostyToolsuite",
  "version":"v1.0.6.3","release_url":"https://github.com/CadeEvs/FrostyToolsuite/releases/tag/v1.0.6.3",
  "published_at":"2023-09-29T11:45:15Z","license":"GPL-3.0",
  "license_file":"licenses/FrostyToolsuite-GPL-3.0-LICENSE.txt","dir":"FrostyToolsuite/v1.0.6.3",
  "files":["FrostyEditor.zip","FrostyModManager.zip"],
  "not_pulled":[],
  "note":"Both release assets pulled. Upstream publishes no asset digests for this 2023 release; hashes below are locally computed only."
 },
 {
  "tool":"FMT (Frostbite Modding Tool)","repo":"FMTDev/FMT.Releases","repo_url":"https://github.com/FMTDev/FMT.Releases",
  "version":"FMT-26.10.9654.14105 (latest non-prerelease)",
  "release_url":"https://github.com/FMTDev/FMT.Releases/releases/tag/FMT-26.10.9654.14105",
  "published_at":"2026-06-07T15:39:47Z",
  "license":"NO LICENSE FILE in FMT.Releases repo (GitHub license API 404, checked 2026-12-20); terms not stated in release repo",
  "license_file":None,"dir":"FMT/FMT-26.10.9654.14105",
  "files":["FMT-26.10.9654.14105.zip"],
  "not_pulled":["FMT-27.0.9848.38303.zip (newer, flagged prerelease, 2026-12-18)"],
  "note":"Latest stable pulled; newer prerelease FMT-27.0.9848.38303 exists and was not pulled."
 },
 {
  "tool":"AuroraForge","repo":"davegranlet/AuroraForge-Stable","repo_url":"https://github.com/davegranlet/AuroraForge-Stable",
  "version":"v3.9.14","release_url":"https://github.com/davegranlet/AuroraForge-Stable/releases/tag/v3.9.14",
  "published_at":"2026-12-17T02:43:06Z",
  "license":"GPL-3.0-or-later per sibling source repo davegranlet/AuroraForge-Source LICENSE (SPDX-License-Identifier: GPL-3.0-or-later, Copyright VikingStudios / Dave Granlet); AuroraForge-Stable release repo itself has no LICENSE file",
  "license_file":"licenses/AuroraForge-Source-GPL-3.0-or-later-LICENSE.txt","dir":"AuroraForge/v3.9.14",
  "files":["AuroraForge-3.9.14-Linux-x64.tar.gz","AuroraForge-Setup-3.9.14-x64.exe","AuroraForge-Setup-3.9.14-x64.exe.blockmap","latest.yml","SHA256SUMS-3.9.14.txt"],
  "not_pulled":[],
  "note":"All 5 release assets pulled (Linux tarball + Windows installer + updater metadata)."
 },
]

# upstream digests from GitHub release API metadata saved in metadata/*-release.json
upstream = {}
for fn in os.listdir(os.path.join(BASE,"metadata")):
    if fn.endswith("-release.json"):
        d = json.load(open(os.path.join(BASE,"metadata",fn)))
        for a in d["assets"]:
            if a.get("digest"):
                upstream[a["name"]] = a["digest"].removeprefix("sha256:").lower()

def sha256(path):
    h = hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda: f.read(1<<20), b""):
            h.update(chunk)
    return h.hexdigest()

def archive_entries(path):
    try:
        if path.endswith(".zip"):
            with zipfile.ZipFile(path) as z:
                return len(z.namelist())
        if path.endswith(".tar.gz"):
            with tarfile.open(path,"r:gz") as t:
                return sum(1 for _ in t)
    except Exception as e:
        return f"ERROR {e}"
    return None

manifest = {"date":"2026-12-20","stage_dir":"~/workspace/m-endorphin-modtools-pull-dec20",
            "source_registry":"~/workspace/m-endorphin-modtools-pack-dec20/tools-registry/modtools_registry.json",
            "route":"Direct legit GitHub release/source downloads only. No game dumps, no keys, no cracks.",
            "tools":[]}
sums = []
total_files = total_bytes = verified = unverifiable = mismatches = 0
for t in tools:
    entry = dict(t); entry["pulled_files"] = []
    for fn in t["files"]:
        rel = f"{t['dir']}/{fn}"; path = os.path.join(BASE, rel)
        size = os.path.getsize(path); digest = sha256(path)
        up = upstream.get(fn)
        status = "match-upstream" if up == digest else ("MISMATCH" if up else "no-upstream-digest")
        if status == "match-upstream": verified += 1
        elif status == "MISMATCH": mismatches += 1
        else: unverifiable += 1
        total_files += 1; total_bytes += size
        sums.append(f"{digest}  {rel}")
        entry["pulled_files"].append({
            "file":rel,"bytes":size,"sha256":digest,
            "upstream_sha256":up,"hash_status":status,
            "archive_entries":archive_entries(path)})
    manifest["tools"].append(entry)

manifest["counts"] = {"tools_named":6,"tools_pulled":6,"release_binary_tools":5,
                      "source_only_tools":1,"files_pulled":total_files,"bytes_pulled":total_bytes,
                      "hash_match_upstream":verified,"hash_no_upstream_digest":unverifiable,
                      "hash_mismatches":mismatches}
json.dump(manifest, open(os.path.join(BASE,"MANIFEST.json"),"w"), indent=1)
open(os.path.join(BASE,"SHA256SUMS.txt"),"w").write("\n".join(sums)+"\n")
print(json.dumps(manifest["counts"], indent=1))
for t in manifest["tools"]:
    for f in t["pulled_files"]:
        print(t["tool"], f["file"], f["bytes"], f["sha256"][:16], f["hash_status"], "entries=", f["archive_entries"])
