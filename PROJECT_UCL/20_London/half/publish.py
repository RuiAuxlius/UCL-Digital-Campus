"""Export the genuine section meshes, controller curves and rehearsal samples.
Run from 20_London after compiling light.cpp (single CPU, no graphics API).
"""
import struct,base64,gzip,subprocess,hashlib,argparse
from layout import *
T=D/'tmp/Half';T.mkdir(exist_ok=True,parents=True)
ORIGIN=np.array([X,POSITION[1],L])
C={**westend.PALETTE,**show.PALETTE}
def triangulate(v,iii,ff):
    ids=np.frombuffer(iii,'i4');starts=np.frombuffer(ff,'i4');n=np.diff(np.r_[starts,len(ids)])
    parts=[]
    for size in np.unique(n):
        pick=starts[n==size];index=ids[pick[:,None]+np.arange(size)]
        convex=np.ones(len(pick),bool)
        if size>4:
            ring=v[index];t=np.roll(ring,-1,axis=1)-ring
            turn=np.cross(t,np.roll(t,-1,axis=1))
            axis=np.argmax(abs(turn.sum(1)),axis=1)
            z=turn[np.arange(len(pick)),:,axis]
            convex=(z.min(1)>=-1e-10)|(z.max(1)<=1e-10)
            for row,k in zip(index[~convex],axis[~convex]):
                p=np.delete(v[row],k,axis=1)
                chain=list(range(size));nexttri=[]
                def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
                if sum(cross((0.,0.),a,b)for a,b in zip(p,np.roll(p,-1,axis=0)))<0:sgn=-1
                else:sgn=1
                while len(chain)>3:
                    found=False
                    for j,b in enumerate(chain):
                        a=chain[j-1];c=chain[(j+1)%len(chain)]
                        if cross(p[a],p[b],p[c])*sgn<1e-12:continue
                        if any(d not in (a,b,c) and
                            all(cross(p[q],p[r],p[d])*sgn>=-1e-12 for q,r in ((a,b),(b,c),(c,a)))for d in chain):continue
                        nexttri.append([a,b,c]);chain.pop(j);found=True;break
                    if not found:break
                nexttri.extend([[chain[0],chain[j],chain[j+1]]for j in range(1,len(chain)-1)])
                parts.append(row[np.array(nexttri)])
        for j in range(1,size-1):
            parts.append(index[convex][:,[0,j,j+1]])
    return np.concatenate(parts)
def appearance(k):
    if k.endswith('LED')or k in ('orLamp','msBulb','msLit','msGlow'):return 116
    if k in ('msCopy','msLeaf','msWhite','pitPaper','pkIvory','pkPearl','msNote'):return 60
    if any(a in k.lower()for a in ('nickel','brass','gilt','bronze','metal','copper','silver','steel','gold','chrome','lacquer','wire','iron','orgrip','orplate')):return 86
    if any(a in k.lower()for a in ('wood','oak','maple','cherry','rose','walnut')):return 39
    if k in ('pkScreenGlass','pkEbony','pkWineWood','msEbony','msBlack'):return 75
    return 23
def normals(v,t):
    a,b,c=v[t].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    norm=np.sqrt((n*n).sum(1));ok=norm>1e-11
    t=t[ok];n=n[ok]/norm[ok,None]
    out=np.zeros(v.shape)
    for k in range(3):
        p=v[t[:,k]];x=v[t[:,k-1]]-p;y=v[t[:,(k+1)%3]]-p
        angle=np.arctan2(np.linalg.norm(np.cross(x,y),axis=1),(x*y).sum(1))
        np.add.at(out,t[:,k],n*angle[:,None])
    norm=np.linalg.norm(out,axis=1)
    out[norm<1e-6]=(0.,0.,1.)
    out[norm>=1e-6]/=norm[norm>=1e-6,None]
    return t,out
def geometry():
    steps=arrange();cutaway()
    groups=defaultdict(list)
    for (proto,b,k,smooth,edge),(points,iii,ff,name)in g.DATA.items():
        if b.startswith(ROOM):continue
        v=np.frombuffer(points,'f4').reshape(-1,3).astype(float)
        t=triangulate(v,iii,ff)
        t,n=normals(v,t)
        code=0
        if (proto or '').startswith('Note'):code=int(proto.split()[1])
        if b.startswith('86 '):code=121+int(b.split(' / ')[1][:2])
        if b.startswith(DECK)and k=='orLino':code=250
        if b.startswith(DECK)and k=='orShadow':code=251
        if k=='msCopy' or (proto==desk.PAGES and 'Ink'in k):code=252
        rgb=list(bytes.fromhex(C[k]));flags=appearance(k)+128*int(smooth)
        groups[proto].append((v,t,n,code,(*rgb,flags)))
    packed=[];faces=[];count=0;surfaces=[];reps=[]
    dtype=[('xyz','<f4',(3,)),('n','i1',(3,)),('code','u1'),('color','u1',(4,)),('light','u1',(4,))]
    def add(p,M,c):
        nonlocal count
        for v,t,n,k,rgb in groups[p]:
            q=np.zeros(len(v),dtype=dtype);q['xyz']=v@M.T+c
            nn=n@np.linalg.inv(M);nn/=np.linalg.norm(nn,axis=1)[:,None]
            q['n']=np.rint(nn*127.).astype('i1');q['code']=k;q['color']=rgb
            packed.append(q);surfaces.append(np.c_[q['xyz'],nn].astype('f4'));faces.append(t+count);count+=len(v)
    add(None,np.identity(3),-ORIGIN)
    for parent,b,n,loc,r,scale in g.REFS:
        assert not parent
        M=np.array(g.matrix(r)).reshape(3,3)*scale
        c=np.asarray(loc)-ORIGIN
        add(n,M,c)
    V=np.concatenate(packed);idx=np.concatenate(faces).astype('u4');P=np.concatenate(surfaces)
    assert idx.min()==0 and idx.max()<len(V)
    lamps=[]
    for name,p,w,x,y,t,c,gp in api.AREAS:
        if not gp.startswith(ROOM):lamps.append([*np.round(np.array(p)-ORIGIN,5),x])
    return V,idx,P,lamps,steps
def prepare(args):
    print('Constructing section',flush=True)
    V,t,work,lamps,steps=geometry()
    w,h=(1664,384)if args.samples>32 else (1040,240)
    a,b=T/'half.in',T/'half.out'
    with a.open('wb') as f:
        f.write(struct.pack('<6I',len(V),len(t),len(lamps),args.samples,w,h));work.tofile(f)
        np.asarray(lamps,'f4').tofile(f);t.tofile(f)
    dg=hashlib.sha256(a.read_bytes()).hexdigest()
    keyhash=T/'light.sha'
    if not(b.is_file()and keyhash.is_file()and dg==keyhash.read_text()):
        subprocess.run([T/'light',a,b],check=True)
        keyhash.write_text(dg)
    rgba=np.fromfile(b,'u1').reshape(-1,4)
    assert len(rgba)==len(V)+w*h
    V['light']=rgba[:len(V)]
    # Drop invisible switch cells in the vertex shader. Each timing run is
    # stored once per physical key and shared by audio and pointer capture.
    timeline={};modes={};active={}
    for m,notes,q in tracks():
        if len(q):timeline[m]=q.round(7).tolist()
        x,y,z=steps[m]
        modes[m]=[round(x+POSITION[0],7),int(m in BLACK),round(swing(m),8),pianola.note_name(m)]
        active[m]=[[round(sec,5),round(dur,5),v,int(part)]for sec,dur,v,part in notes]
    chord=json.loads((D/'score/orchestration.json').read_text())['chords']
    bits=[[indicator.bit(i,j)for i in range(len(indicator.PARTS))]for j in range(80)]
    lamp=[list(map(float,v)) for v in lamps]
    plan=[[label,round(u,5),round(y-POSITION[1],5),round(b,6)]for label,u,y,b in PLAN]
    data=dict(tracks=timeline,keys=modes,events=active,lamps=lamp,repeaters=bits,
        stations=plan,caseX=POSITION[0],balance=[AXIS,HUB],chords=chord,map=[w,h],
        vertices=len(V),triangles=len(t),samples=args.samples)
    raw=V.tobytes()+t.tobytes()+rgba[len(V):].tobytes()
    data.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    packed=gzip.compress(raw,compresslevel=5,mtime=0)
    out=F/'section.js'
    out.write_text('window.SECTION='+json.dumps(data,separators=(',',':'),ensure_ascii=False)+';\nwindow.BLOB="'+base64.b64encode(packed).decode()+'";\n')
    print(len(raw),len(packed),'sha256',data['sha256'])
def sampler():
    from intonation import read
    from scipy.signal import resample_poly
    from math import gcd
    entries=json.loads((D/'score/instruments.json').read_text())
    sounds=[]
    for r in entries:
        if r['unit']!='p2':continue
        sr,a=read(r['file'])
        pre=r['attack'];s=a[pre:pre+int(sr*4.8)].mean(axis=1)
        target=24000;d=gcd(target,sr)
        s=resample_poly(s,target//d,sr//d,window=('kaiser',8.6)).astype('f')
        t=np.arange(len(s))/target
        s*=np.minimum(1.,t*547.)*np.minimum(1.,(t[-1]-t)*1.4)
        rms=np.mean(s[:6000]**2)**.5
        s*=min(.185/max(.0001,rms),.935/abs(s).max())
        b64=base64.b64encode(np.rint(s*32767).astype('<i2').tobytes()).decode()
        sounds.append(dict(k=r['root'],m=r['tuned'],s=b64))
    s=sorted(sounds,key=lambda r:r['k'])
    print('VSCO',len(s),'roots',s[0]['k'],s[-1]['k'])
    (F/'piano.js').write_text('window.SAMPLES='+json.dumps(s,separators=(',',':'))+';\n')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--samples',type=int,default=40)
    ap.add_argument('--only',choices=['sound','mesh','all'],default='all')
    a=ap.parse_args()
    if a.only!='sound':prepare(a)
    if a.only!='mesh':sampler()
