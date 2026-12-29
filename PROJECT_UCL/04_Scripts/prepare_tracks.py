"""Build the Metal camera cache from the final project. Recreate pointers on relocation."""
import shutil,subprocess,sys,os
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;V=R/'17_Exports/Walkable/data'
stem=sys.argv[1];ver=stem.split('_')[-1]
def attach(folder,files):
    folder.mkdir(parents=True,exist_ok=True)
    for item in files:
        f=folder/item
        if not f.exists():f.symlink_to(os.path.relpath(V/item,folder))
for name,opts in [('south',['--cam','21','--end','3840']),('plates',['--plates',','.join(map(str,range(1,33) if int(ver)>=7 else range(1,28)))]),('main',[])]:
    folder=R/'16_QA'/(name+ver);attach(folder,['scene.ucl','atlas.ucl','skies.ucl']+(['track.ucl'] if name=='main' else []))
    if opts:subprocess.run([sys.executable,str(D/'motion_export.py'),stem,str(folder),'--track-only',*opts],check=True)
    if name=='south':shutil.copy2(folder/'track.ucl',V/'south.ucl')
