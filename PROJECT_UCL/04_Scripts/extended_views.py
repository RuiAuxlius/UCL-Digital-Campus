"""Prepare a full 32-camera cache from the final master and publish the added plates."""
from pathlib import Path
import os,sys,subprocess,json
from plates import execute,W
from proofs import sheet
D=Path(__file__).resolve().parent;R=D.parent
Q=R/'16_QA';C=Q/'catalogue007';C.mkdir(exist_ok=True)
for i in ('scene.ucl','skies.ucl','atlas.ucl'):
    if not (C/i).exists():(C/i).symlink_to('../cache007/'+i)
if not (C/'track.ucl').exists():
    subprocess.run([sys.executable,str(D/'motion_export.py'),'UCL_007',str(C),'--track-only','--plates',','.join(map(str,range(1,33)))],check=True)
F=R/'15_Final_Renders/Campus_4K'
if __name__=='__main__':
    execute([(29,1),(30,0),(31,0),(32,5),(25,0),(26,5)],C,F,3840,4096)
    sheet(sorted(F.glob('*.png')),Q/'4K_Contact_007.jpg',368,4)
