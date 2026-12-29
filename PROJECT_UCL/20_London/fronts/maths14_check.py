"""Low-memory local checks. Run before staging the Blender copy.
These checks address new GF surfaces and the projected camera paths. The
host verifies final released paths against the complete campus separately.
"""
import csv,json
import numpy as np
from shapely.geometry import LineString,Point
from shapely import multipoints,convex_hull
import maths14 as site
from maths14 import g,D,Path,origin,ang,cos,sin
from math import pi
from collections import Counter
F=Path(__file__).resolve().parent
TEST=D/'tests/Before14/source.tsv'
SCENE=D/'viewer/build/UCL_013/bloomsbury'
RADIUS=.26
def route_report():
    frame=json.loads((SCENE/'inside.json').read_text())['walks']
    near={}
    for tr in frame:
        data=np.fromfile(SCENE/tr['file'],dtype='<f4')
        if data.size!=tr['frames']*36:continue
        x,y,z=data.reshape(-1,36)[:,32:35].astype(float).T
        x=x-origin[0];y=y-origin[1]
        x,y=x*cos(ang)+y*sin(ang),y*cos(ang)-x*sin(ang)
        ids=(np.abs(x)<15.5)&(y<13.31)&(y>-5.24)&(z>.61)&(z<3.85)
        if sum(ids)>1:near[tr['id']]=np.stack((x[ids],y[ids]),axis=-1)
    return len(frame),near
def lines(near):
    common=[(.0,-3.01),(0.,.28),(0.,2.6)]
    lobby=common+[(.47,3.72),(1.20,5.10),(2.48,6.55)]
    paths={'Hanger':common+[(0.,3.85),(-2.33,3.87),(-4.92,4.396),(-6.93,4.55)],
           'Cafe':lobby+[(4.4,6.55),(6.89,6.52),(9.57,6.59),(11.431,6.48)],
           'Approach':lobby+[(3.312,9.342),(2.52,11.86),(1.755,12.69),(1.755,13.25)],
           'Exit':[(0.,-.977),(0.,-2.6),(2.54,-4.7)],
           'Cafe 310':near[310],'Corner 1092':near[1092]}
    track=TEST.parent/'routes.json'
    if track.exists():
        # Replace preview control lines with the actual proposed Gordon keys.
        surveyed=json.loads(track.read_text())
        for key,label in ((312,'Hanger'),(313,'Cafe'),(314,'Approach'),(395,'Exit'),
                          (1023,'Mathematics'),(1094,'Advice')):
            if str(key) not in surveyed:continue
            points=np.array(surveyed[str(key)],dtype=float)
            x,y,z=points.T
            x=x-origin[0];y=y-origin[1]
            x,y=x*cos(ang)+y*sin(ang),y*cos(ang)-x*sin(ang)
            in_approach=(z<2.09)&(y<13.52)&(y>-5.25)&(np.abs(x)<15.5)
            # Use the contiguous portion from the street into the lobby.
            idx=np.flatnonzero(in_approach)
            if len(idx)<2:continue
            ix=np.split(idx,np.flatnonzero(np.diff(idx)>1)+1)[0]
            if len(ix)>1:paths[label+' '+str(key)]=np.column_stack([x[ix],y[ix]])
        for label in ('Hanger','Cafe','Approach','Exit'):
            if any(n.startswith(label+' ') and not n.endswith('310')for n in paths):del paths[label]
    return {n:LineString(v) for n,v in paths.items()}
def occluders():
    # A compact conservative envelope per *primitive* at body height.
    # Large compound perforated walls are evaluated one boundary at a time.
    objects=[]
    old=g.mesh
    def take(n,verts,faces,mat,smooth=False,bevel=0):
        old(n,verts,faces,mat,smooth,bevel)
        a=np.asarray(verts)
        if a[:,2].min()>1.91 or a[:,2].max()<.266:return
        bounds=np.ptp(a[:,:2],axis=0)
        if n in ('Bonded brickwork','Plaster soffit','Repaired ashlar band','Base damp course') and max(bounds)>4.:
            for f in faces:
                q=a[list(f)]
                if q[:,2].min()>1.91 or q[:,2].max()<.266:continue
                # Skip end-cap triangles whose projection spans a cutout.
                if len(f)!=4:continue
                q=q[:,:2]
                if np.ptp(q,axis=0).max()>2.8:continue
                objects.append((n,convex_hull(multipoints(q))))
        else:
            objects.append((n,convex_hull(multipoints(a[:,:2]))))
    g.mesh=take
    try:site.build()
    finally:g.mesh=old
    return objects
def metrics():
    # New mesh bounds, minimum polygon areas after conversion to Float32.
    stats={};small=Counter();dupes=0
    for (proto,group,mat,smooth,b),data in g.DATA.items():
        assert mat in site.MATERIALS and group.startswith('174 Mathematics / ')
        pos,indices,starts,name=data
        a=np.frombuffer(pos,'f4').astype(float).reshape(-1,3)
        ids=np.frombuffer(indices,'i4')
        starts=np.array(starts,dtype='i4')
        n=np.diff(np.append(starts,len(ids)))
        assert np.isfinite(a).all() and ids.min()>=0 and ids.max()<len(a) and n.min()>=3
        end=np.roll(ids,-1);end[starts+n-1]=ids[starts]
        cross=np.cross(a[ids],a[end])
        ar=np.linalg.norm(np.add.reduceat(cross,starts,axis=0),axis=1)*.5
        if ar.min()<1.e-11:small[group+' | '+mat]+=int((ar<1.e-11).sum())
        r=stats.setdefault(group.split(' / ')[-1],dict(vertices=0,faces=0,triangles=0))
        r['vertices']+=int(len(a));r['faces']+=len(n);r['triangles']+=int((n-2).sum())
    return dict(counts={k:sum(r[k]for r in stats.values())for k in ('vertices','faces','triangles')},
                batches=len(g.DATA),groups=stats,zero_area=dict(small))
def replacements():
    with TEST.open()as file:rows=list(csv.DictReader(file,delimiter='\t'))
    names=Counter(r['name']for r in rows)
    keys=set(site.HIDE_OBJECTS+[n for rule in site.CUTS for n in rule['objects']])
    assert all(names[n]==1 for n in keys)
    assert all(len(set(r['collection_index']for r in rows if r['collection']==c))==1 for c in site.REPLACE)
    return dict(exact_names=len(keys),collections=site.REPLACE)
def main():
    n,near=route_report()
    paths=lines(near);obs=occluders()
    data=metrics();data['replacement_keys']=replacements()
    data.update(old_route_count=n,ground_corridors=sorted(near),test_radius_m=RADIUS)
    data['clearance_m']={}
    for name,path in paths.items():
        d,tag,p=min(((path.distance(p),tag,p.centroid)for tag,p in obs),key=lambda r:r[0])
        data['clearance_m'][name]=dict(clear_radius=round(d,4),margin=round(d-RADIUS,4),nearest=tag,
                                        xy=[round(p.x,3),round(p.y,3)])
    data['camera_axis_clear_m']={}
    for number,name,a,b,f in site.cameras():
        if a[2]>1.91:continue
        d,tag,p=min(((Point(a[:2]).distance(p),tag,p.centroid)for tag,p in obs),key=lambda r:r[0])
        data['camera_axis_clear_m'][number]=round(d,4)
    print(json.dumps({k:v for k,v in data.items()if k!='groups'},indent=1,ensure_ascii=False))
    (F/'maths14_check.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    assert not data['zero_area']
    assert min(row['margin']for row in data['clearance_m'].values())>0
if __name__=='__main__':main()

