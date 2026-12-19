import json
base='/home/hatch/workspace/m-endorphin-source-physics-dec17/'
want={'motion_50713_B0104562_79F7297B':9,'motion_50871_CECFE9A9_6D8435B2':11,
'motion_50983_97408759_CBA6A340':12,'motion_50536_3A230F38_84254B20':8,
'motion_50402_5917546B_8D107053':7,'motion_50023_AB4DAD18_F623C10F':6}
out={}
for k,part in want.items():
 s=open(f'{base}guides_source_all_part{part}.js').read()
 reg=json.loads(s[s.index('={')+1:s.rindex('}')+1]); out[k]=reg[k]
 print(k,out[k]['name'],len(out[k]['frames']),out[k]['frames'][-1]['t'],out[k]['gate_pass'],out[k]['source_clips'],
       out[k]['frames'][0]['a']['pelvis'],out[k]['frames'][0]['d']['pelvis'])
json.dump(out,open('/home/hatch/workspace/m-endorphin-reversals-dec18/chain_guides.json','w'))
