"""CPU-only independent checks of the 2026-12-16 facade implementation.
Uses the local C++ sampler and axis-aligned test fixture, not bpy or Metal.
Inputs are read-only. Temporary synthetic grids stay under tests/.
Run: ../../.venv/bin/python -B tests/face_review.py
"""
from pathlib import Path
import contextlib, io, json, math, runpy, shutil, subprocess, sys, tempfile, types
import numpy as np
D=Path(__file__).resolve().parent
C=D.parent/'climate'

def compile_checks(tmp):
    """Keep local build products and all generated fixtures out of climate/."""
    root=Path(tmp)
    libs=root/'checks'
    libs.mkdir()
    cc=['xcrun','clang++','-std=c++17']
    subprocess.run(cc+['-O3','-dynamiclib',str(C/'walls.cpp'),'-o',str(libs/'walls.dylib')],check=True)
    subprocess.run(cc+['-O1','-ffast-math','-fobjc-arc',str(D/'face_review_cache.mm'),'-framework','Foundation',
                       '-o',str(root/'check_cache')],check=True)
    subprocess.run([str(root/'check_cache')],check=True)
    module=root/'envelope.py'
    shutil.copyfile(C/'envelope.py',module)
    return types.SimpleNamespace(**runpy.run_path(str(module)))


def addresses(path):
    # Recover every 1-based record by geometric 3D position rather than decoding
    # the table in storage order. Check the exclusive upper endpoint of each run.
    head,table,cells,items=ep.read(path)
    x0,y0,dx,ds=np.frombuffer(head,'<f4',4,24)
    x,y,z,az=items[:,:4].T
    i,j,k=[np.floor(p/(2*ds)).astype(int) for p in (x-x0,y-y0,z)]
    nx=np.cos(az)
    ny=np.sin(az)
    side=np.where(abs(nx)>=abs(ny),np.where(nx>0,0,1),np.where(ny>0,2,3))
    base,bounds=table[j,i,side].T
    begin=bounds & 65535
    end=bounds>>16
    assert np.all((k>=begin)&(k<end)&(base>=4))
    address=base+k-begin
    assert np.array_equal(cells[address],np.arange(len(items))+1)
    assert np.allclose(z,(k+.5)*(2*ds))
    assert np.all(items[:,4]>0)
    raw=path.with_suffix('.grid')
    with raw.open('rb') as f:
        assert f.read(40)==head
    g=np.memmap(raw,dtype='<u2',mode='r',offset=40,shape=(2*table.shape[0],2*table.shape[1],5))
    v=(items[:,4]*ny+y-y0)/ds
    u=(items[:,4]*nx+x-x0)/ds
    assert np.all((u>=0)&(u<g.shape[1])&(v>=0)&(v<g.shape[0]))
    probes=g[v.astype(int),u.astype(int)]
    assert np.all((probes[:,0]<=z*100)|((probes[:,3]<z*100)&(probes[:,4]>z*100)))
    return dict(points=len(items),sides=np.bincount(side).tolist(),max_address=int(address.max()),
                extra_gpu_bytes=table.nbytes+cells.nbytes+len(items)*100)


def nested(ds, reverse=False):
    with tempfile.TemporaryDirectory(dir=D,prefix='face_review') as tmp:
        out=Path(tmp)
        data=np.zeros((100,100,5),dtype='<u2')
        data[20:60,20:60,0]=600
        with open(out/'test.grid','wb')as f:
            np.array([0x55434c33,100,100,24,4,5],'<u4').tofile(f)
            np.array([0,0,4*ds,ds],'<f4').tofile(f)
            data.tofile(f)
        q=ep.Survey(out,['test'])
        boxes=[(*ep.box(ds*20,ds*20,0,ds*60,ds*60,6),0,1),
               (*ep.box(ds*22,ds*22,0,ds*58,ds*58,6),5,2)]
        for row in (boxes[::-1] if reverse else boxes):q.add(*row)
        with contextlib.redirect_stdout(io.StringIO()):
            q.save()
        path=out/'test.walls'
        meta=addresses(path)
        rows=ep.read(path)[-1]
        inner=rows[rows[:,7]==2]
        meta.update(outer=int((rows[:,7]==1).sum()),inner=len(inner),
                    interior_setback_m=ds*2,interior_air_offset_m=float(inner[0,4]) if len(inner) else 0)
        assert meta['outer']==int(80*6/(2*ds)) and meta['inner']==0,meta
        return meta


def panels(ds,kind):
    """Meshes use fine-cell coordinates. All sloped faces in this test
    remain X-dominant. A single wall row spans two fine cells."""
    with tempfile.TemporaryDirectory(dir=D,prefix='face_review') as tmp:
        out=Path(tmp)
        geom=[]
        data=np.zeros((96,96,5),dtype='<u2')
        top=round(12*ds*100)
        data[16:64,20:60,0]=top
        def rect(k,x,y1=20,y2=44,z1=0,z2=12,slope=0,mat=0):
            p=[(x+slope*(y-20),y,z) for y,z in [(y1,z1),(y1,z2),(y2,z2),(y2,z1)]]
            geom.append((ds*np.asarray(p),[(0,1,2),(2,3,0)],mat,k))
        if kind=='recess':
            # Two jambs. A deep pane is set 2 ds behind the front face.
            # It shares tangent samples with the projecting sill and lintel
            # but shares no triangle with them at the same elevation.
            rect(1,20,20,26)
            rect(1,20,38,44)
            rect(2,20,26,38,0,2)
            rect(3,19,26,38,2,4,mat=3)
            rect(4,22,26,38,4,10,mat=6)
            rect(5,19,26,38,10,12)
            rect(6,23)
            data[26:38,19,0]=top
            expect={1:36,2:6,3:6,4:18,5:6}
        elif kind=='arcade':
            rect(1,20)
            rect(2,24)
            # Level-to-soffit air space only in the centre four levels.
            data[16:64,21:23,3]=round(2*ds*100)
            data[16:64,21:23,4]=round(10*ds*100)
            expect={1:72,2:48}
        elif kind=='corner':
            rect(1,20)
            rect(2,22,20,22,0,12,.46)
            expect={1:72,2:6}
        elif kind=='tilt':
            slope=.59
            data[:]=0
            for j in range(16,64):
                start=int(round(20+(j+.5-20)*slope))
                data[j,start:68,0]=top
            rect(1,20,slope=slope)
            rect(2,22.4,slope=slope)
            expect={1:72}
        else:raise ValueError(kind)
        with (out/'test.grid').open('wb')as f:
            np.array([0x55434c33,96,96,24,4,5],'<u4').tofile(f)
            np.array([0,0,4*ds,ds],'<f4').tofile(f)
            data.tofile(f)
        q=ep.Survey(out,['test'])
        for pts,faces,mat,k in geom:
            q.add(pts,faces,mat,k)
        with contextlib.redirect_stdout(io.StringIO()):
            q.save()
        path=out/'test.walls'
        addresses(path)
        rows=ep.read(path)[-1]
        result={int(k):int(v) for k,v in zip(*np.unique(rows[:,7],return_counts=True))}
        assert result==expect,(kind,ds,result,expect,rows[rows[:,7]==2][:9])
        return result


def standard():
    fixture=C/'checks/facade/assets'
    with tempfile.TemporaryDirectory(dir=D,prefix='face_review') as tmp:
        out=Path(tmp)
        blocks=[(17,14,0,23,20,8),(17,31,0,23,35,12),(38,17,0,42,25,13),(35,5,0,46,9,19)]
        data=np.zeros((208,240,5),dtype='<u2')
        for x,y,z,X,Y,Z in blocks:
            data[y*4:Y*4,x*4:X*4,0]=Z*100
            data[y*4:Y*4,x*4:X*4,2]=3
        with (out/'test.grid').open('wb')as f:
            np.array([0x55434c33,240,208,24,4,5],'<u4').tofile(f)
            np.array([0,0,1,.25],'<f4').tofile(f)
            data.tofile(f)
        q=ep.Survey(out,['test'])
        for i,box in enumerate(blocks):
            q.add(*ep.box(*box),[0,3,8,7][i],i+1)
        with contextlib.redirect_stdout(io.StringIO()):q.save()
        meta=addresses(out/'test.walls')
        assert meta['points']==5256
        if (fixture/'test.walls').exists():
            old=ep.read(fixture/'test.walls')
            new=ep.read(out/'test.walls')
            for a,b in zip(old[:3],new[:3]):assert np.array_equal(a,b)
            assert np.allclose(old[3],new[3],atol=1e-5)
            meta['matches_reference']=True
        return meta


def balance(material):
    # SI control volume and implicit film boundary terms from throughSolid.
    ins=.078
    if material=='masonry':
        layers=((.112,1.46,2.11e6), (ins,.041,49000), (.105,1.33,1.96e6))
        alpha,eps=.564,.919
    else:
        layers=((.006,1.,1.913e6),(.016,.092,1260.),(.008,1.,1.91e6))
        alpha,eps=.237,.839
    length,k,cap=np.repeat(np.array(layers),[2,2,4],axis=0).T
    length/=np.repeat([2,2,4],[2,2,4])
    R=.5*length/k
    G=length*cap/15.
    air,back=17.5,21.
    hc=5.7+3.8*4.5
    T=air+(np.arange(8)+.5)*(back-air)/8
    sink=air-12.5*(1-.83*.27)*.5
    peak_balance=peak_matrix=0.
    for j in range(80):
        A=sink+273.15
        B=T[0]+273.15
        hr=eps*5.6703744e-8*(A+B)*(A*A+B*B)
        hf=hc+hr
        source=(hc*air+hr*sink+alpha*706.)/hf
        conductance=1/np.r_[R[0]+1/hf,R[1:]+R[:-1],R[-1]+1/7.7]
        L=conductance[:-1]
        M=conductance[1:]
        D=G+L+M
        rhs=G*T
        rhs[0]+=L[0]*source
        rhs[-1]+=M[-1]*back
        matrix=np.diag(D)-np.diag(L[1:],-1)-np.diag(M[:-1],1)
        independent=np.linalg.solve(matrix,rhs)
        nextT=np.empty(8)
        P=np.empty(8)
        for i in range(8):
            den=D[i] if i==0 else D[i]-L[i]*P[i-1]
            P[i]=M[i]/den
            nextT[i]=(rhs[i] if i==0 else rhs[i]+L[i]*nextT[i-1])/den
        for i in range(6,-1,-1):
            nextT[i]+=P[i]*nextT[i+1]
        qout=L[0]*(source-nextT[0])
        qroom=M[-1]*(nextT[-1]-back)
        peak_balance=max(peak_balance,abs(qout-qroom-np.dot(G,nextT-T)))
        peak_matrix=max(peak_matrix,np.max(np.abs(independent-nextT)).item())
        T=nextT
    assert peak_balance<1.e-8 and peak_matrix<1.e-10
    return dict(after_20min_C=T[0]+R[0]*qout,balance_residual_Wm2=peak_balance,
                max_solver_delta_K=peak_matrix,precision='CPU float64 independent transcription')


def soffit(x,y,z,extend=False):
    # A synthetic wall-facing observation in the original Quad DSM below the portico.
    # Use the same 16 azimuths, evaluate angle-resolved rays independently;
    # no trees for this diagnostic (canopy=0 in both calculations).
    g=np.memmap(C/'assets'/'quad.grid',dtype='<u2',mode='r',offset=40,shape=(768,1024,5))
    ds=.25
    # Read-only source. Test only the effect of opening the high fascia row
    # in a separate array, using the neighbouring column-walk clearances.
    j=int((104-1.125)/ds)
    sel=np.abs(-128+(np.arange(1024)+.5)*ds)<11.63
    before=int(np.count_nonzero((g[j,sel,0]>1460)&(g[j,sel,4]==0)))
    if extend:
        g=np.array(g)
        g[j,sel,3:]=[545,1460]
    alpha=np.pi/2*(np.arange(240)+.5)/240
    elev=np.tan(alpha)
    uz=np.cos(alpha)**2
    def view(h):
        return 1-(np.arctan(h)+h/(1+h*h))*2/np.pi
    def sample(cx,cy,t):
        i,j=np.floor((x+128)/ds+t*cx).astype(int),np.floor((y+104)/ds+t*cy).astype(int)
        return g[j,i]
    raw=weight=resolved=resolved_solid=0.
    for a in np.pi*((np.arange(16)+.5)/16-.5):
        c,s=math.sin(a),-math.cos(a)
        h=0.
        t=.753
        for j in range(32):
            col=sample(c,s,t)
            h=max(h,(.01*col[0]-z)/(ds*t))
            t+=max(1.,t*.161)
        # Accumulate unobstructed fraction cos(alpha)^2 over the upper quadrant.
        t=np.arange(.753,370,.25)
        cols=sample(c,s,t)
        hRay=z+ds*t[:,None]*elev[None,:]
        block=cols[:,0,None]*.01>hRay
        gap=(cols[:,3,None]*.01<hRay)&(hRay<cols[:,4,None]*.01)
        yes=np.all(~block|gap,axis=0)
        no=np.all(~block,axis=0)
        wt=-s
        weight+=wt
        raw+=wt*view(h)
        resolved+=wt*uz[yes].sum()/uz.sum()
        resolved_solid+=wt*uz[no].sum()/uz.sum()
    return dict(point_m=[x,y,z],normal=[0,-1],canopy=0,trial_clearance=extend,
        originally_blocked_cells=before,solid_horizon_reference=raw/(2*weight),
        dense_as_solid=resolved_solid/(2*weight),dense_with_gap=resolved/(2*weight))


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=D,prefix='face_review') as temp:
        ep=compile_checks(temp)
        results={'horizon_cache':'passed','fixture':standard()}
        for key,ds in [('quad',.25),('campus',.75)]:
            m=nested(ds)
            assert m==nested(ds,True)
            results[key]={'nested':m,**{name:panels(ds,name)for name in ('recess','arcade','corner','tilt')}}
        results.update(masonry=balance('masonry'),glass=balance('glass'))
        if '--portico' in sys.argv:
            results['portico_diagnostic']=[soffit(.25,7.8575,z,t)for z in (7.25,10.25) for t in (False,True)]
        print(json.dumps(results,indent=2))

