"""Organise grouped orthographic Blender views while preserving neighbouring
buildings. Checks direct visibility from the unmodified GLBs by rasterising
triangle IDs at 352 x 264. No Blender, browser, GPU or renderer required.
"""
import json,os,struct,math,subprocess,resource
import numpy as np
from catalogue import ROOT,G,M,write_json
from glb import Plate
def projection(lo,hi,a,e):
    c=math.cos(math.radians(a));s=math.sin(math.radians(a));z=math.sin(math.radians(e));t=math.cos(math.radians(e))
    u=(-c,s,0);v=(-s*z,-c*z,t);w=(s*t,c*t,z)
    def width(axis):return sum(abs(q)*(b-a)for q,a,b in zip(axis,lo,hi))
    width_m=max(4.,width(u),width(v)*4/3)*1.17
    depth_m=width(w)*.5+.32
    return u,v,w,tuple((x+y)*.5 for x,y in zip(lo,hi)),width_m,depth_m
def run():
    views=json.loads((G/'views.json').read_text())
    catalog=json.loads((G/'model_index.json').read_text())
    source=ROOT/'tools'/'sight.c';exe=ROOT/'tests'/'sight'
    if not exe.exists()or exe.stat().st_mtime<source.stat().st_mtime:
        subprocess.run([os.getenv('CC','cc'),'-O3','-std=c11',source,'-lm','-o',exe],check=True)
    record={}
    for site,o in catalog.items():
        names=list(o['cards'])
        gl=Plate(M/o['file'])
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
            p.stdin.write(struct.pack('i',o['triangles']))
            for root,body,part,mesh in gl.parts():
                slug=root['extras']['entry'];x,z,y=body['translation']
                for xyz,ix,_,_ in gl.surfaces(mesh):
                    q=np.empty(len(ix)//3,dtype=[('id','<i4'),('q','<f4',(3,3))])
                    q['id']=names.index(slug)
                    vert=xyz[ix][:,(0,2,1)]*[1,-1,1]+[x,-y,z]
                    q['q']=vert.reshape(-1,3,3)
                    p.stdin.write(q.tobytes())
            for j,k in enumerate(names):
                obj=o['cards'][k]
                az,el=views[k]
                def test(a,e):
                    u,v,w,ctr,width,depth=projection(obj['low'],obj['high'],a,e)
                    p.stdin.write(struct.pack('<i14f',j,*u,*v,*w,*ctr,352/width,depth));p.stdin.flush()
                    screen,occ,extra,clipped=map(int,p.stdout.readline().split())
                    assert screen>200 and not clipped,(k,screen,clipped)
                    return dict(pose=[round(a%360,3),e],primary_px=screen,obscured_px=occ,neighbour_px=extra,clipped_tri=clipped)
                base=test(az,el)
                best=base
                def score(q):
                    cost=5*q['obscured_px']/q['primary_px']
                    cost+=.041*min(1,q['neighbour_px']/q['primary_px'])
                    cost+=.00016*abs((q['pose'][0]-az+180)%360-180)+.00071*abs(q['pose'][1]-el)
                    return cost
                if score(base)>.025:
                    for delta in (0,18,-18,36,-36,56,-56,82,-82,116,-116,180):
                        for up in (0,12,24):
                            shot=test(az+delta,el+up)
                            if score(shot)<score(best):best=shot
                if best is not base:print(k,base['obscured_px'],best['obscured_px'],best['pose'],flush=True)
                record[k]=best
            p.stdin.close();assert p.wait()==0
    write_json(G/'cameras.json',record)
    print('Native camera plans',len(record),'max sampled occlusion',round(100*max(v['obscured_px']/v['primary_px']for v in record.values()),2),'%','RSS',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576,1),'MiB')
if __name__=='__main__':run()
