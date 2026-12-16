import json,os,sys,glob
sys.path.insert(0,os.path.expanduser('~/workspace/top-rope-anim26-23'))
from convert_worker import convert_one
for p in sorted(glob.glob('/tmp/rope-setups/raw/*.json')):
 d=json.load(open(p)); stem=d['clip_hash']; mid=d['motion_id']
 print(mid,stem,convert_one((stem,mid,'/tmp/rope-setups/raw','/tmp/rope-setups/converted',None)))
