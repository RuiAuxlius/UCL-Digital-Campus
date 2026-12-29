"""Independent sky-window reference. NumPy only, all geometry is read-only.
Run from 20_London. No bpy, Metal, application or on-disk fixtures are created.
"""
from pathlib import Path
import argparse, json, math, re, struct, subprocess, tempfile
import numpy as np

C=Path(__file__).resolve().parents[1]/'climate'
ALT=(4,17,27,48)
RAYS=64

def domain(name,replay):
    if name=='synthetic':
        ds=.25
        grid=np.zeros((96,512,5),'<u2')
        grid[40:,:,0]=1000
        grid[40:,:,3:]=[100,800]
        grid[16:21,:,0]=375
        grid[44,280,3:]=0
        probes=[(64.125,18.125,2.25),(64.125,18.125,4.25),
                (70.125,18.125,2.25),(58.125,10.125,7.95)]
        return grid,(0.,0.),ds,probes
    src=C/'assets'/(name+'.grid')
    with src.open('rb') as stream:
        _,w,h,nz,scale,fields=map(int,np.fromfile(stream,'<u4',6))
        x,y,dx,ds=map(float,np.fromfile(stream,'<f4',4))
        assert scale==4 and fields==5
        grid=np.fromfile(stream,'<u2',h*w*5).reshape(h,w,5)
    if replay:
        # Apply the amended export mask to this private array for an early
        # comparison. Never save over the reference grids or temporary assets.
        X=x+(np.arange(w)[None,:]+.5)*ds
        Y=y+(np.arange(h)[:,None]+.5)*ds
        roof=grid[:,:,0]*.01
        walk=((abs(X)<12.61)&(Y>=-1.366)&(Y<3.24))|((abs(X)<11.63)&(Y>=3.24)&(Y<=7.997))
        columns=((X%2.54-1.27)**2+Y*Y<.56**2)|((abs(X)-11.43)**2+(Y-2.54)**2<.62**2)
        grid[walk&~columns&(roof>=14.295),3:]=[545,1460]
    probes=[(.25,7.8575,7.25),(.25,7.8575,10.25),(1.27,7.8575,7.25)]
    return grid,(x,y),ds,probes

def cuts(x0,ds,count,dx):
    if abs(dx)<1e-13:return np.empty(0)
    x=(np.arange(count+1)*ds-x0)/dx
    return np.sort(x[x>1e-9])

def segments(grid,origin,ds,p,beta):
    # Exact intersection distances with all grid lines. This does not use
    # the incremental Metal traversal and therefore checks its cell order.
    x,y=p[0]-origin[0],p[1]-origin[1]
    vx,vy=math.sin(beta),-math.cos(beta)
    h,w=grid.shape[:2]
    a,b=cuts(x,ds,w,vx),cuts(y,ds,h,vy)
    end=min(a[-1] if a.size else np.inf,b[-1] if b.size else np.inf)
    edges=np.sort(np.r_[0.,a[a<=end],b[b<=end]])
    t=(edges[1:]+edges[:-1])*.5
    select=(edges[1:]-edges[:-1])>1.e-8
    ix=np.floor((x+vx*t[select])/ds).astype(int)
    iy=np.floor((y+vy*t[select])/ds).astype(int)
    col=grid[iy,ix,:].astype(float)*.01
    return edges[:-1][select],edges[1:][select],col[:,0],col[:,3],col[:,4]

def ray(grid,origin,ds,p,beta,inspect=False):
    entry,exit,top,floor,soffit=segments(grid,origin,ds,p,beta)
    z=p[2]
    if inspect:
        out=[]
        for angle in ALT:
            tan=math.tan(math.radians(angle))
            low=z+entry*tan
            high=z+exit*tan
            solid=(low<top)&((low<floor)|((top>soffit)&(high>soffit)))
            out.append(int(not np.any(solid)))
        return out
    # The occupied angular intervals for a segment are [0,floor] and
    # [soffit,roof], each projected from the observation point. Use their
    # full union, integrating the visible complement with cos(elevation)^2.
    near=np.maximum(entry,1.e-10)
    blocks=(top>soffit)&(top>z)
    lower_block=(np.minimum(top,floor)-z)/near
    lower_block=np.maximum(lower_block,np.where(soffit<=z,(top-z)/near,0.))
    lower_limit=max(0.,lower_block.max())
    active=blocks&(soffit>z)&((top-z)/near>lower_limit)
    begin=(soffit[active]-z)/exit[active]
    finish=(top[active]-z)/near[active]
    def tail(t):return 1-(math.atan(t)+t/(1+t*t))*2/math.pi
    left=lower_limit
    sky=0.
    for a,b in sorted(zip(begin,finish)):
        if a>left:sky+=tail(left)-tail(a)
        left=max(left,b)
    return sky+tail(left)

def direct_reference(grid,origin,ds,p):
    return ray(grid,origin,ds,p,0.,True)

def sky_reference(grid,origin,ds,p,n):
    total=weighted=0.
    for i in range(n):
        beta=math.pi*((i+.5)/n-.5)
        w=math.cos(beta)
        total+=w
        weighted+=w*ray(grid,origin,ds,p,beta)
    return .5*weighted/total

def evaluate(name,replay,count):
    grid,origin,ds,probes=domain(name,replay)
    data=[]
    for p in probes:
        x,y,z=p
        c=grid[int((y-origin[1])/ds),int((x-origin[0])/ds)]
        assert c[3]<100*z<c[4]<c[0],(name,p,c)
        trans=direct_reference(grid,origin,ds,p)
        sky=sky_reference(grid,origin,ds,p,count)
        sampled=sky_reference(grid,origin,ds,p,RAYS)
        assert 0<=sky<=.5 and 0<=sampled<=.5
        data.append(dict(probe_m=p,sky=sky,same_angles=sampled,
                         quadrature_delta=sampled-sky,pass_DNI=trans))
    assert data[0]['pass_DNI'][1:]==[1,1,0],(name,data)
    assert data[1]['pass_DNI'][1:]==[1,0,0],(name,data)
    assert data[2]['pass_DNI']==[0,0,0,0],(name,data)
    assert data[0]['sky']>data[1]['sky']>0
    if name=='synthetic':
        assert data[0]['pass_DNI'][0]==0 and data[1]['pass_DNI'][0]==1
        assert data[3]['pass_DNI']==[1,1,0,0]
    return data

def cpu_source(results,names,replay):
    """Build a float32 host translation. This is not a Metal compiler test."""
    tests=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(dir=tests,prefix='face_review') as tmp:
        root=Path(tmp)
        code=(C/'compute.metal').read_text()
        types=code[code.index('struct Column'):code.index('constant int3 ci')]
        body=code[code.index('struct WallNode'):code.index('kernel void wallInitial')]
        (root/'types.inc').write_text(types)
        (root/'facade.inc').write_text(re.sub(r'\[\[.*?\]\]','',body))
        exe=root/'host'
        subprocess.run(['xcrun','clang++','-std=c++17','-O2','-I',str(root),
                        str(tests/'face_review_aperture_host.cpp'),'-o',str(exe)],check=True)
        for key in names:
            grid,(x,y),ds,points=domain(key,replay)
            rows=np.array([(*p,-math.pi/2,0,11,0,i) for i,p in enumerate(points)],'<f4')
            h,w=grid.shape[:2]
            header=struct.pack('<4I4f',w,h,4,len(points),x,y,4*ds,ds)
            log=subprocess.run([str(exe)],input=header+grid.tobytes()+rows.tobytes(),
                               stdout=subprocess.PIPE,check=True).stdout.decode().splitlines()
            assert len(log)==len(points)
            for line,item in zip(log,results[key]):
                s,*t=map(float,line.split())
                assert t==item['pass_DNI'] and abs(s-item['same_angles'])<.002,(key,line,item)
                item.update(host_float32=s,host_delta=s-item['same_angles'])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('sets',nargs='*',default=['synthetic'])
    ap.add_argument('--angles',type=int,default=2048)
    ap.add_argument('--replay',action='store_true',help='old grid only; recompute corrected mask in RAM')
    ap.add_argument('--compare',type=Path,nargs='+',help='logs of wall_check climate aperture commands')
    ap.add_argument('--cpu-source',action='store_true',help='also run the shader arithmetic in a CPU harness')
    args=ap.parse_args()
    results=dict(reference='Independent angular union on the raster, canopy=0, normal=(0,-1)',
                 rays=args.angles,metal_azimuths=RAYS,altitude_degrees=ALT,replayed_mask=args.replay)
    for key in args.sets:
        assert key in ('synthetic','quad','campus')
        results[key]=evaluate(key,args.replay,args.angles)
    if args.cpu_source:cpu_source(results,args.sets,args.replay)
    if args.compare:
        tested=set()
        for log in args.compare:
            for line in log.read_text().splitlines():
                if not line.startswith('Aperture '):continue
                _,key,i,svf,*beam=line.split()
                k=int(i)
                expected=results[key][k]
                assert len(beam)==4 and [int(x) for x in beam]==expected['pass_DNI'],(line,expected)
                assert abs(float(svf)-expected['same_angles'])<.002,(line,expected)
                tested.add((key,k))
        assert tested=={(key,k) for key in args.sets for k in range(len(results[key]))},tested
        results['gpu_checks']=len(tested)
    print(json.dumps(results,indent=2))

if __name__=='__main__':main()

