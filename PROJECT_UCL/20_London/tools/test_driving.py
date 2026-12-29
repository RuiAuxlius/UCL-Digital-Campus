"""Separating-axis test on moving vehicle rectangles, sampled at 24 Hz."""
import numpy as np,json,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import transport,euston
def collisions(fleet):
    times=np.arange(1441)/24
    pos=np.asarray([[(*xyz,a) for xyz,a,d in (transport.placement(m,t) for t in times)] for m in fleet])
    c=np.cos(pos[:,:,3]);s=np.sin(pos[:,:,3])
    axes=np.stack([c,s,-s,c],axis=2).reshape(len(fleet),len(times),2,2)
    radii=np.array([[m['asset']['L']+.097,m['asset']['track']+.198] for m in fleet])
    flags=[]
    for j,m in enumerate(fleet):
        for k in range(j):
            d=pos[k,:,:3]-pos[j,:,:3]
            ok=(np.sum(d[:,:2]**2,axis=1)<130)&(abs(d[:,2])<1.84)
            if not ok.any():continue
            for a,b in [(j,k),(k,j)]:
                v=axes[a];w=axes[b]
                dot=np.abs(np.einsum('tai,ti->ta',v,d[:,:2]))
                support=radii[a]+np.abs(np.einsum('tai,tbi->tab',v,w))@radii[b]
                ok=ok&(dot<support).all(1)
            if ok.any():
                flags.append([m['label'],fleet[k]['label'],int(ok.sum()),round(float(min(times[ok])),2),round(float(max(times[ok])),2)])
    return flags
if __name__=='__main__':
    fleet=json.load(open(D/'logs'/(sys.argv[1]+'.json')))['traffic']
    f=collisions(fleet);print(len(f));print(*f[:21],sep='\n')
