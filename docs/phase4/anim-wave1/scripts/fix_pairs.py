import sys, os, json, glob
sys.path.insert(0,'/tmp/anim-wave1/scripts')
import extract_wave1 as E
from guide_lib import Rig
rig=Rig()
cat=json.load(open('/tmp/anim-wave1/wave1_catalogue.json'))
# remove suspect guides sep<0.3
bad=[c for c in cat if c["closest"] and c["closest"]["initial_pelvis_separation_m"]<0.3]
print("removing suspect",[(c["motion_id"],c["guide_file"]) for c in bad])
for c in bad:
    os.remove(os.path.join('/tmp/anim-wave1/guides',c["guide_file"]))
cat=[c for c in cat if c not in bad]
# reprocess affected motions strict
for family,motion,cap,src in [("grapple_lockup",100,2,"local"),("reversal",40,2,"local"),
  ("reversal",4832,1,"local"),("spear",42578,1,"fetch"),("spear",42591,1,"fetch")]:
    if src=="fetch": cids=E.fetch_convert(motion)
    else: cids=[cid for cid,e in E.local_index.items() if e["motion_id"]==motion]
    cat+=E.process(rig,family,motion,cap,cids)
# owner-identified 938 reversal 259f pair explicit
A=E.prepare(rig,"AF7622E55AE253BC"); B=E.prepare(rig,"4F392CDEDBD486EF")
m=E.measure(A,B); print("938 reversal measure",m)
g=E.write_guide("reversal",A,B,m)
g["label"]="opponent REVERSAL branch of Spear opp on Apron, owner-identified reversal segment, file name kept"
# patch doc label too
doc=json.load(open(os.path.join('/tmp/anim-wave1/guides',g["guide_file"])))
doc["label"]=g["label"]; doc["branch"]="reversal"
json.dump(doc,open(os.path.join('/tmp/anim-wave1/guides',g["guide_file"]),"w"),separators=(",",":"))
cat.append(g)
# multi-name motions: name = all file-given names
for c in cat:
    names=[n for n in E.link.get(str(c["motion_id"]),{}).get("names",[]) if n and n!="TBD"]
    if len(names)>1:
        c["file_given_name"]=" / ".join(names)
        p=os.path.join('/tmp/anim-wave1/guides',c["guide_file"])
        doc=json.load(open(p)); doc["name"]=c["file_given_name"]
        json.dump(doc,open(p,"w"),separators=(",",":"))
json.dump(cat,open('/tmp/anim-wave1/wave1_catalogue.json',"w"),indent=1)
print("TOTAL",len(cat))
from collections import Counter; print(Counter(c["family"] for c in cat))
print("pairs",sum(1 for c in cat if c["d_clip"]),"singles",sum(1 for c in cat if not c["d_clip"]))
