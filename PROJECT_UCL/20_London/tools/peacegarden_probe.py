"""Preflight on one CPU core without importing bpy.
Run from 20_London with ../../.venv/bin/python -B tools/peacegarden_probe.py.
Compiler command for macOS:
    clang -std=c11 -Os -dynamiclib tools/peacegarden_cpu.c -o tests/peacegarden_cpu.dylib
The exported .jpg files are flat-shaded inspection views, not final renders.
"""
import argparse,ctypes as c,json,os,re,sys,time
from pathlib import Path
from collections import defaultdict
os.environ['VECLIB_MAXIMUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import geo as g,campus_api as api,peacegarden as pg
import gallery_common, gallery_ground, gallery_garden, student_science as sc
import learn, central,wings,wilkins_inside as wi,sightlines,portico,refectory as rf,gallery
def build():
    api.begin([sc,wi,learn,pg])
    gallery_ground.install(wi)
    api.OMIT.append(rf.omit);rf.prepare()
    for module in (central,wings,portico):
        for key,old in (('mesh',api._orig),('label',api._text),('instance',api._inst)):
            if getattr(module,key,None)is old:setattr(module,key,getattr(g,key))
    central.garden()
    central.eastern_range()
    wings.build(True)
    wings.DRAFT=False;g.group(wi.L);wings.library()
    g.group('03 Wilkins / South Cloister')
    wings.cloister(wings.Face(31.925,6.59),39.85,17.22,False)
    portico.building(True)
    portico.cupola(False)
    api.finish()
    wi.furniture();wi.floors()
    gallery_ground.fitting()
    for i in range(1,10):
        if i!=5:
            gallery_ground.lightwell(gallery_ground.Room(gallery_ground.bay(1,i),23.408,0,.704),i)
    rf.library();rf.dining_land.subfloor();rf.dining_land.southsteps()
    rf.connections();rf.views();rf.routes()
    gallery_garden.room()
    sc.library=lambda:None
    sc.build()
    learn.build('centre')
    start=(sum(len(i[2])for i in g.DATA.values()),len(g.DATA),len(g.REFS))
    pg.build()
    med=(sum(len(i[2])for i in g.DATA.values()),len(g.DATA),len(g.REFS))
    return dict(zip(('faces','groups','references'),[b-a for a,b in zip(start,med)]))

def get_legacy():
    # Read the published 009 polyline from the matching generator. Do not
    # rely on logs in the distributable build, or run the wider city layer.
    import ast
    key='Japanese Garden • terrace to Garden Room'
    tree=ast.parse((D.parent/'19_Campus/bloomsbury.py').read_text())
    for n in ast.walk(tree):
        if (isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='route'
                and n.args and isinstance(n.args[0],ast.Constant) and n.args[0].value==key):
            api.route(key,ast.literal_eval(n.args[1]));break
    assert key in api.ROUTES
    old=api.CAMERAS.get(46)
    api.CAMERAS[46]={}
    gallery_garden.adapt()
    gallery_garden.views()
    if old is None:api.CAMERAS.pop(46)
    else:api.CAMERAS[46]=old

def process_routes():
    for name,path in api.ROUTES.items():
        if 'Garden' not in name and 'beneath the garden bridge' not in name:continue
        frames,xyz,angles,total,stats=sightlines.camera(path)
        ticks=np.arange(1,int(frames[-1])+1)
        samples=np.column_stack([np.interp(ticks,frames,axis)for axis in xyz.T])
        in_zone=(samples[:,1]>=24.1)&(samples[:,1]<56.401)&(samples[:,0]<=47.32)
        if name.startswith('Wilkins'):in_zone&=samples[:,0]>=13.24
        if in_zone.any():yield name,samples[in_zone]

def grouped(visible_to=64.):
    data=defaultdict(list);children=defaultdict(list)
    for (prototype,group,mat,smooth,bevel),(pos,indices,starts,name) in g.DATA.items():
        if not len(starts) or pg.is_sakura(name,mat):continue
        counts=np.diff(np.r_[starts,len(indices)]).astype(np.int32)
        assert counts.min()>=3
        i=np.repeat(np.asarray(starts),counts-2)
        ofs=np.repeat(np.cumsum(counts-2)-(counts-2),counts-2)
        j=i+np.arange(len(i))-ofs+1
        triangles=np.ascontiguousarray(np.asarray(indices,'i4')[np.column_stack([i,j,j+1])],dtype='i4')
        vertices=np.asarray(pos,'f4').reshape(-1,3)
        assert int(triangles.max())<len(vertices) and int(triangles.min())>=0 and np.isfinite(vertices).all()
        data[prototype].append((group+' / '+name+' / '+mat,mat,vertices,triangles))
    for parent,group,proto,loc,rot,scal in g.REFS:
        T=np.asarray(g.matrix(rot)).reshape((3,3))*np.broadcast_to(scal,(3,))
        children[parent].append((proto,T,loc))
    def expanded(key,M,b):
        assert key in data or key in children,key
        for label,mat,v,tri in data[key]:
            world=np.ascontiguousarray(v@M.T+b,'f4')
            if world[:,1].min()>visible_to:continue
            yield label,mat,world,tri
        for proto,T,loc in children[key]:
            origin=M@loc+b
            if origin[1]<=visible_to+4.:yield from expanded(proto,M@T,origin)
    yield from expanded(None,np.eye(3),np.zeros(3))

def optics(shot,w,h):
    def unit(a):return a/np.linalg.norm(a)
    eye=np.array(shot['eye'])
    look=unit(np.array(shot['target'])-eye);right=unit(np.cross(look,[0,0,1]))
    up=np.cross(right,look)
    return [*eye,*right,*up,*look,w*shot['lens']/36.,w*.5,h*.5+shot.get('shift',0)*w]

class Vec(c.Structure):_fields_=[(q,c.c_float)for q in 'xyz']
def preflight(views,w=416):
    from PIL import Image
    t=time.perf_counter()
    report={'method':'CPU inspection of a subset of buildings. No fonts, bevel or other campus objects. Sampled inside the garden and immediate approaches only.'}
    report['additional']=build();get_legacy()
    routes=dict(process_routes())
    shots={i:p for i,p in api.CAMERAS.items()if i==820 or 1660<=i<=1689 or (15<=p['eye'][0]<=47.38 and 24.1<=p['eye'][1]<56.4)}
    pts=np.ascontiguousarray(np.concatenate([*routes.values(),np.array([cam['eye']for cam in shots.values()])]),'f4')
    first=np.full((48,48),-1,'i4');nxt=np.full(len(pts),-1,'i4')
    for j,p in enumerate(pts):
        x=int(p[0])-10;y=int(p[1])-20
        assert 0<=x<48 and 0<=y<48
        nxt[j]=first[y,x];first[y,x]=j
    values=np.full((len(pts),4),.57**2,'f4');values[:,0]=10.
    ids=np.full(values.shape,-1,'i4')
    lib=c.CDLL(str(D/'tests/peacegarden_cpu.dylib'))
    I=c.c_int;A=c.c_void_p
    lib.draw.restype=lib.test.restype=None
    lib.draw.argtypes=[I,A,A,A,A,I,I,A,I,Vec]
    lib.test.argtypes=[I,A,A,I,A,A,A,A,A]
    colors={}
    for fn in ('04_Scripts/finishes.py','19_Campus/interiors.py'):
        colors.update(re.findall(r"(\w+)='([0-9a-fA-F]{6})'",(D.parent/fn).read_text()))
    for mod in (wi,sc,learn,pg,gallery,rf):colors.update(mod.PALETTE)
    colors.update(gallery_common.COLOURS)
    colors.update(clearPane='6490AA',glass='46555C')
    h=round(w*9/16)
    selected=list(shots) if views=='all' else [int(x) for x in views.split(',')if x]
    nc=len(selected)
    cams=np.ascontiguousarray([optics(shots[k],w,h)for k in selected],'f4')
    depth=np.zeros((nc,h,w),'f4');image=np.zeros((nc,h,w,3),'u1');image[:]=[185,199,219]
    meshes=[];tris=0
    for label,mat,v,tri in grouped():
        idx=len(meshes);meshes.append(label);tris+=len(tri)
        lib.test(len(tri),v.ctypes.data,tri.ctypes.data,idx,pts.ctypes.data,first.ctypes.data,nxt.ctypes.data,values.ctypes.data,ids.ctypes.data)
        if not nc:continue
        col=colors.get(mat,'967e67')
        if isinstance(col,str):color=Vec(*bytes.fromhex(col.lstrip('#')))
        else:color=Vec(*(255*float(x)**.45 for x in col[:3]))
        lib.draw(len(tri),v.ctypes.data,tri.ctypes.data,depth.ctypes.data,image.ctypes.data,w,h,cams.ctypes.data,nc,color)
    for j,k in enumerate(selected):
        Image.fromarray(image[j]).save(D/f'tests/peacegarden_cpu_{k}.jpg',quality=93)
    values[:,1:]=np.sqrt(values[:,1:]);meshes.append('beyond 0.57m')
    cursor=0
    report['walks']={};report['shots']={}
    for title,path in routes.items():
        n=len(path);a=values[cursor:cursor+n]
        bad=np.c_[(a[:,0]<1.2)|(a[:,0]>2.05),a[:,1:]<[.143,.17,.145]]
        problems=[]
        for j,k in np.argwhere(bad)[:12]:
            problems.append([int(j),('foot','eye','chest','knees')[k],meshes[ids[cursor+j,k]],round(float(a[j,k]),4),path[j].round(3).tolist()])
        row=dict(frames=n,length=round(float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()),3),
                 floor=[round(float(x),4)for x in (a[:,0].min(),a[:,0].max())],
                 clearance_capped=[round(float(x),4)for x in a[:,1:].min(0)],faults=int(bad.sum()),problems=problems)
        report['walks'][title]=row
        print(title,{k:v for k,v in row.items()if k!='problems'},problems[:1])
        cursor+=n
    for i,shot in shots.items():
        row=[round(float(values[cursor,1]),4),meshes[ids[cursor,1]]]
        report['shots'][i]=row
        if row[0]<.3:print('TIGHT CAMERA',i,row)
        cursor+=1
    report['triangles']=tris
    print(report['additional'],tris,'triangles',len(meshes),'meshes in',round(time.perf_counter()-t,3),'s')
    (D/'tests/peacegarden_probe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--views',default='all')
    cli.add_argument('--width',type=int,default=416)
    p=cli.parse_args();assert 32<=p.width<=960
    preflight(p.views,p.width)
