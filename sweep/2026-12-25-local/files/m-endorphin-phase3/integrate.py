import os, shutil, subprocess, sys
R=os.path.expanduser('~/workspace/m-endorphin'); P2=os.path.expanduser('~/workspace/m-endorphin-phase2'); P3=os.path.expanduser('~/workspace/m-endorphin-phase3')
def cp(src,dst,ignore=None):
    if not os.path.exists(src): print('MISSING',src); return
    if os.path.isdir(src): shutil.copytree(src,dst,dirs_exist_ok=True,ignore=ignore)
    else:
        os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copy2(src,dst)
    print('copied',src,'->',dst)
def ig(*pats): return shutil.ignore_patterns(*pats)
stage=sys.argv[1]
if stage=='docs':
    for lane in ['arena','benchmark','chair-code','docs-feedback','move-ik','reaction','spear-correction','spear-verdict','weapons','toribash']:
        for f in os.listdir(f'{P2}/{lane}'):
            if f.endswith(('.md','.json')): cp(f'{P2}/{lane}/{f}',f'{R}/docs/phase2/{lane}/{f}')
    cp(f'{P2}/godot/GODOT_REPORT.md',f'{R}/docs/phase2/godot/GODOT_REPORT.md')
    cp(f'{P2}/godot/proof',f'{R}/proof/godot',ig('frames*'))
    cp(f'{P2}/opendms/RUN_REPORT.md',f'{R}/docs/phase2/opendms/RUN_REPORT.md')
    cp(f'{P2}/opendms/proof',f'{R}/proof/opendms'); cp(f'{P2}/opendms/exports',f'{R}/exports/opendms')
    cp(f'{P2}/guide/GUIDE_REPORT.md',f'{R}/docs/phase2/guide/GUIDE_REPORT.md')
    cp(f'{P2}/guide/proof',f'{R}/proof/guide-938-reversal')
    for f in os.listdir(f'{P2}/guide'):
        if f.endswith('.json'): cp(f'{P2}/guide/{f}',f'{R}/guide/{f}')
    cp(f'{P2}/vendor-stage/LANE_A_REPORT.md',f'{R}/docs/phase2/vendor/LANE_A_REPORT.md')
    # phase3
    cp(f'{P3}/playable',f'{R}/playable',ig('node_modules'))
    cp(f'{P3}/real-spear',f'{R}/guide/real-spear',ig('prototype','raw','converted','node_modules'))
    cp(f'{P3}/contrast',f'{R}/proof/contrast',ig('node_modules'))
    cp(f'{P3}/guide-bulk',f'{R}/guide/guide-bulk',ig('prototype','node_modules'))
    for f in ['PATCHES.md']:
        cp(f'{P3}/opendms-fixes/{f}',f'{R}/opendms-fixes/{f}')
    cp(f'{P3}/opendms-fixes/proof',f'{R}/opendms-fixes/proof'); cp(f'{P3}/opendms-fixes/exports',f'{R}/opendms-fixes/exports'); cp(f'{P3}/opendms-fixes/tools',f'{R}/opendms-fixes/tools')
    cp(f'{P3}/opendms-wiring',f'{R}/opendms-wiring',ig('node_modules'))
elif stage=='vendor1':
    for v in ['opendms','reendorphin','physim']:
        cp(f'{P2}/vendor-stage/vendor/{v}',f'{R}/vendor/{v}',ig('.git','node_modules'))
    cp(f'{P2}/vendor-stage/vendor/LICENSE_AUDIT.md',f'{R}/vendor/LICENSE_AUDIT.md')
    cp(f'{P2}/vendor-stage/vendor/VENDOR_MANIFEST.json',f'{R}/vendor/VENDOR_MANIFEST.json')
elif stage=='vendor2':
    cp(f'{P2}/vendor-stage/vendor/phoria-sandbox',f'{R}/vendor/phoria-sandbox',ig('.git','node_modules','*.dll','*.exe'))
elif stage=='torille':
    src=f'{P2}/toribash/clones/torille'
    def ignore(dir,names):
        out=[]
        for n in names:
            p=os.path.join(dir,n)
            if n=='.git' or p==os.path.join(src,'torille','toribash') or n.lower().endswith(('.exe','.dll')): out.append(n)
        return out
    cp(src,f'{R}/vendor/torille',ignore)
print('done',stage)
