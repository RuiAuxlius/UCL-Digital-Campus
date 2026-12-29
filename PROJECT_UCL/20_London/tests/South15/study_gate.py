"""Local CPU-only reprojection of replacement geometry with 014 neighbours."""
from pathlib import Path
import json,math,sys,numpy as np,os
D=Path.cwd();T=D/'tests/South15'
sys.path[:0]=[str(D),str(D/'fronts')]
import study
study.T=T
import south15 as site
from archive import Writer
angles=int(os.getenv('CLOSED','0'));w=int(os.getenv('W','816'));lights=int(os.getenv('SAMPLES','5'))
if os.getenv('PORTAL'):
    from south15_portal import carving,fanlight,oak,pavement
    carving();fanlight();oak(0 if angles else math.pi/2);pavement()
    import south15_shell; south15_shell.build()
else:
    if angles:
        import south15_portal
        from south15_portal import oak
        south15_portal.oak=lambda:oak(0)
    site.build()
q=Writer(site)
glb=q.data()
print('geometry',q.full,q.flat,len(glb),'bytes',len(q.surfaces),'finishes',len(q.notes),'invalid',q.notes[:4],flush=True)
new=study.packets(site.colors)
tr=np.concatenate([v.astype('f4')for v,c in new])
co=np.concatenate([c for v,c in new]);print('bounds',tr.reshape(-1,3).min(0),tr.reshape(-1,3).max(0))
if not angles and not os.getenv('PORTAL'):np.savez(T/'new.npz',tri=tr,colors=co)
old=np.load(T/'old.npz')
if not os.getenv('NOHOST'):
    tr=np.concatenate((tr,old['tri']))
    co=np.concatenate((co,old['colors']))
views=site.cameras()+[(2499,'Photograph',(0,-3.87,1.61),(0,.008,2.246),22.4),(2498,'East',(0,6.,2.),(0.,.14,2.39),32.)]
def clipped(t,c,eye,aim):
    d=np.subtract(aim,eye).astype(float);d/=np.linalg.norm(d)
    dot=(t-eye)@d-.061
    visible=np.all(dot>=0,axis=1)
    edge=np.any(dot>0,axis=1)&~visible
    vt=[];cl=[]
    for face,col,dist in zip(t[edge],c[edge],dot[edge]):
        poly=[]
        for i in (0,1,2):
            j=(i+1)%3
            if dist[i]>=0:poly.append(face[i])
            if (dist[i]>=0)!=(dist[j]>=0):
                poly.append(face[i]+(face[j]-face[i])*(dist[i]/(dist[i]-dist[j])))
        if len(poly)>=3:
            for i in range(len(poly)-2):
                vt.append((poly[0],poly[i+1],poly[i+2]))
                cl.append(col)
    return [(t[visible],c[visible])]+([(np.asarray(vt,'f4'),np.asarray(cl,'f4'))]if len(vt)else [])
from south15_survey import fit
sx,sy,sz,yaw,el,_,fp=fit()['model']
views.append((2496, 'G08 retained',(-4.364,14.621,2.419),(-2.651,7.137,1.983),19.997))
views.append((2495, 'G08 side',(-2.839,5.519,2.334),(-1.260,12.861,2.323),20.41))
views.append((2494, 'G08 front',(-2.82,11.991,2.317),(-2.634,16.234,2.46),20.46))
views.append((2497,'2020 lens',(sx,sy,sz),(sx-sy*math.tan(yaw),0.,sz-sy*math.tan(el)/math.cos(yaw)),fp*36./864.))
if len(sys.argv)==1:sys.exit()
for no,title,eye,aim,lens in views:
    if str(no) not in sys.argv and 'all' not in sys.argv:continue
    focus=math.dist(eye,aim)
    span=focus*36/lens
    aspect=.75 if no in (2499,2497) else 1.776
    radius=max(4.95,span*1.22)
    ids=np.all(tr.max(1)>np.array(aim)-radius,1)&np.all(tr.min(1)<np.array(aim)+radius,1)
    filename=T/(str(no)+('C' if angles else '')+'.png')
    study.render(clipped(tr[ids],co[ids],eye,aim),filename,eye,aim,span,w,aspect,lights)
    for ext in ('.ppm','.tri'):filename.with_suffix(ext).unlink(missing_ok=True)
    print(no,title,ids.sum(),flush=True)

