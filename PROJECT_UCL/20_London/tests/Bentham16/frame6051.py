"""Read the existing film camera files, never modify them.
Run from 20_London with the local environment. No renderer needed.
"""
import sys,numpy as np,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/k)for k in ('fronts','video','viewer')]
import journeys as J
from bentham16_check import b,Geometry
from venue_plan16 import upright
def take(k,b,mm,h=0.,v=0.,start=.48,label='',ev=0.):
    return (k,b,mm,h,v,start,label,ev)
def portrait(cut):
    plan=[[None]*8 for _ in range(9)]
    upright(plan,take)
    shot,beats,mm,h,v,start,_,_=plan[3][2]
    assert shot==6051
    length=beats*18
    first=round(start*(len(cut)-length))
    v1=J.triad(cut)[first:first+length].copy()
    v1[:,3:5]+=np.radians([h,v])
    v1[:,6]=mm/10.125;v1[:,7]=mm/18.
    return J.camera(v1)
def test(cut,g):
    result={}
    eye=cut[:,32:35]
    count=len(cut)
    distance,j,nearest=g.nearest(eye)
    result['samples']=count
    result['travel_m']=round(float(np.linalg.norm(np.diff(eye,axis=0),axis=1).sum()),4)
    result['eye_clearance_m']=round(float(distance),5)
    result['clearance_search_radius_m']=.844
    result['nearest']=g.parts[nearest][0] if nearest is not None else None
    assert distance>.32
    card=[(x,54.22,b.Z+2.407+z) for x in (-2.407,0.,2.407)for z in (-1.336,0.,1.336)]
    m=cut[:,:16].reshape((-1,4,4)).astype('d')
    q=np.column_stack((card,np.ones(len(card))))@m
    uv=.5+.5*q[:,:,:2]/q[:,:,3,None]*[1.,-1.]
    result['screen_min_uv']=uv.min((0,1)).round(5).tolist()
    result['screen_max_uv']=uv.max((0,1)).round(5).tolist()
    label=[(x,54.22,b.Z+2.407+z)for x in (-2.116,-.15)for z in (-.056,.659)]
    q=np.column_stack((label,np.ones(len(label))))@m
    xy=.5+.5*q[:,:,:2]/q[:,:,3,None]*[1.,-1.]
    result['title_min_uv']=xy.min((0,1)).round(5).tolist()
    result['title_max_uv']=xy.max((0,1)).round(5).tolist()
    sight=[]
    for i in np.linspace(0.,count-1,7).round().astype('i'):
        for p in card:
            z,n,m=g.ray(eye[i],p)
            diff=z-np.linalg.norm(eye[i]-p)
            if abs(diff)>.048:sight.append([int(i),n,round(float(diff),3)])
    result['screen_tests']=7*len(card)
    result['unexpected_occlusion']=sight
    return result
if __name__=='__main__':
    source=ROOT/'tmp/films/Lectures16/negatives/West/cam6051.ucl'
    target=ROOT/'tmp/films/Intermezzo16/negatives/West/cam7043.ucl'
    a=np.fromfile(source,'<f4').reshape((-1,36))
    h=portrait(a)
    actual=False
    if target.exists():
        final=np.fromfile(target,'<f4').reshape((-1,36))
        actual=bool(np.allclose(h,final))
        if actual:h=final
    g=Geometry()
    result={'cam6051_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'tall_final_readback':actual,
            'horizontal':test(a,g),'vertical':test(h,g)}
    print(json.dumps(result,indent=1))
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=1)+'\n')

