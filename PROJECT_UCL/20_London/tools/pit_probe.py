"""Very small camera and fit check of the actual theatre meshes. No Blender."""
from pathlib import Path
import sys,math,json,time,hashlib,os
from collections import Counter,defaultdict
D=Path(__file__).resolve().parents[1];R=D.parent
sys.path[:0]=[str(D),str(D/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts'),str(D/'tests'),str(D/'score')]
import geo as g,campus_api as api,westend,westend_house as house,pit_desks as desk,pit_shell as pit,pit_play as show

import numpy as np
def setup():
    for k in (79,88,89):api.CAMERAS[k]={}
    house.build()
    api.camera(2099,'Over the orchestra',(pit.X-.002,72.45,11.33),(pit.X,72.451,.877),22.0)
    assert not [n for _,_,n,*_ in g.REFS if not any(key[0]==n for key in g.DATA)]
def batches():
    data=defaultdict(list)
    for (key,b,m,sm,bv),(xyz,ii,ff,n)in g.DATA.items():
        x=np.frombuffer(xyz,'f4').reshape(-1,3)
        if m=='pitShield':continue
        if key is None:yield b,key,n,m,x,ii,ff
        else:data[key].append((m,n,x,ii,ff))
    for p,gr,key,centre,r,scale in g.REFS:
        assert p is None
        a=np.asarray(g.matrix(r),np.float32).reshape(3,3)
        if isinstance(scale,(int,float)):a*=scale
        else:a*=np.asarray(scale,'f')
        for m,n,x,ii,ff in data[key]:
            if m=='pitShield':continue
            yield gr,key,n,m,x@a.T+np.asarray(centre,'f'),ii,ff
def draw():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--views',default='2080,2088,2081,2084,2083,2089')
    ap.add_argument('--size',type=int,default=696)
    ap.add_argument('--sample',type=int,default=1)
    ap.add_argument('--tag',default='Orchestra');ap.add_argument('--solar',action='store_true')
    a=ap.parse_args()
    setup()
    from cornice_draw import draw
    pal=defaultdict(lambda:'8a8170',westend.PALETTE)
    # Draw all of the assembly, including the audience, but cull ceiling
    # solids only in the dedicated top view.
    draw(D/'tests',D,a,api.CAMERAS,batches,pal)
if __name__=='__main__':draw()
