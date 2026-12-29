"""Streaming CPU audit of manifest.js and geometry.b64.js, standard library only.

Run in a fresh terminal after export. No Blender, browser or network required.
The block reader also works inside a copied offline bundle without .blend files.
"""
from array import array
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import json
import math
import struct
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import stageio as io


def norm(a):
    return math.sqrt(sum(x*x for x in a))


def delta(a,b):
    return [x-y for x,y in zip(a,b)]


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def pose(cam):
    assert len(cam)==10 and all(math.isfinite(t) for t in cam)
    dv=delta(cam[3:6],cam[:3])
    assert norm(dv)>.02 and 1<cam[9]<250
    assert abs(norm(cam[6:9])-1.)<1.e-5
    assert abs(dot(dv,cam[6:9]))<norm(dv)*1.e-4


def track_ok(track):
    assert all(len(p)==2 and min(p)>=0 and math.isfinite(sum(p)) for p in track)
    assert all(a[0]<b[0] for a,b in zip(track,track[1:]))


def verify_motion(m):
    motion=m['motion']
    assert [motion[k] for k in ('rateHz','fps','frames','seconds')]==[48000,24,1008,42]
    assert [c[0] for c in motion['markers']]==[1,73,121,312,361,865]
    assert m['visibility']==io.REGIONS and m['always']==list(io.ALWAYS)
    track_ok(motion['lift'])
    assert len(motion['lift'])==288
    z=[io.interpolate(motion['lift'],f) for f in range(1,1009)]
    max_error=max(abs(h-io.height(f)) for f,h in enumerate(z,1))
    assert max_error<1.e-6 and all(h1>=h2 for h1,h2 in zip(z,z[1:]))
    assert all(abs(h-1.196)<1e-6 for h in z[:121])
    assert all(abs(h)<1e-6 for h in z[311:])
    hits=motion['attacks']
    assert len(hits)==76
    bynote=Counter(r['midi'] for r in hits)
    assert sorted(map(int,motion['keys']))==list(range(21,109))
    for key,track in motion['keys'].items():
        track_ok(track)
        assert len(track)==11*bynote[int(key)]
        if track:
            assert track[0][1]==track[-1][1]==0 and max(y for _,y in track)<.04
    depths=[]
    for r in hits:
        midi=r['midi']
        assert abs(r['frame']-1-24*r['seconds'])<1.e-6
        lead=.0074 if midi>63 else .012
        assert abs((r['seconds']-lead)*48000-r['sample'])<.501
        angle=io.interpolate(motion['keys'][str(midi)],r['frame'])
        assert .01<angle<.04
        depths.append(math.sin(angle)*(224 if io.black(midi) else 318))
    assert min(depths)>7 and max(depths)<10.1
    return dict(frames=1008,liftErrorMetres=max_error,
                travel=round(z[0]-z[-1],6),pianoAttacks=len(hits),
                activeMidiNotes=len(bynote),dipMM=[round(min(depths),5),round(max(depths),5)])


def verify_metadata(m,call=None,orchestra=None):
    assert m['version']==1 and m['layout']['stride']==20
    assert m['payload']['bytes']==20*m['vertices']+4*m['indices']
    assert m['indices']%3==0 and m['indices']>0 and m['vertices']>0
    assert 1<len(m['materials'])<65536
    matnames=[p['name'] for p in m['materials']]
    assert len(matnames)==len(set(matnames))
    for mat in m['materials']:
        assert len(mat['rgb'])==len(mat['glow'])==3
        assert all(0<=t<2000 for t in mat['rgb']+mat['glow'])
        assert all(0<=mat[k]<=1 for k in ('alpha','rough','metal','coat','sheen'))
    for n in ('psCello','psBell','pitShield','pianoBlack','pianoKey','msBulb','orLino'):
        assert n in matnames,n
    source=m['sourceCounts']
    assert source['keyPieces']==140 and source['deckPieces']==6
    assert source['sourceTriangles']-source['zeroArea']==m['indices']//3
    assert source['collectionInstances']==613
    if call is not None:
        assert m['sources'][0]['sha256']==orchestra['sha256']==call['source_hash']
        assert m['sources'][1]['sha256']==call['sha256']
        assert m['motion']['switchedObjects']==call['band_and_rows']==195
        assert m['motion']['attacks']==io.contacts()
    motion=verify_motion(m)
    views=m['views']
    assert set(range(2080,2096)) <= {v['cam'] for v in views}
    assert set(range(2050,2057)) <= {v['cam'] for v in views}
    assert len(views)==len({v['cam'] for v in views})
    for v in views:
        pose(v['eye']+v['aim']+v['up']+[v['mm']])
    next_frame=1
    for j,shot in enumerate(m['shots'],1):
        start,end=shot['frames']
        assert shot['shot']==j and start==next_frame and len(shot['poses'])==end-start+1
        for p in shot['poses']:
            pose(p)
        next_frame=end+1
    assert next_frame==1009 and j==13
    for l in m['lights']:
        track_ok(l['curve'])
        assert l['watts']>=0 and abs(norm(delta(l['target'],l['position']))-1)<1e-5
        assert all(0<=c<=1.01 for c in l['color'])
        assert l['role'] in ('band','house') and l['type'] in ('SPOT','AREA')
        if l['curve']:
            assert abs(max(p for f,p in l['curve'])-l['watts'])<1e-5
    lx=Counter(o['type'] for o in m['lights'])
    # Recital converts seven of the base venue's 54 area lights to spots.
    # The Call lighting pass adds eleven more spot specials.
    assert lx=={'SPOT':18,'AREA':47},lx
    assert sum(o['name'].startswith('Call |') for o in m['lights'])==11
    batches=m['batches']
    assert {b['role'] for b in batches}==set(io.ALWAYS)|set(io.REGIONS)
    seats,people,keyboard,chairs=Counter(),[],[],{}
    audience_ids=set()
    optional=0
    groups={}
    visible={}
    for b in batches:
        assert b['first']%3==b['count']%3==0 and b['count']>0 and b['instances']
        assert all(hi>=lo and math.isfinite(hi+lo) for lo,hi in zip(b['lo'],b['hi']))
        group=(b['count'],b['vertexFirst'],b['vertexCount'],b['lo'],b['hi'],b['transparent'])
        assert groups.setdefault(b['first'],group)==group
        role=b['role']
        for inst in b['instances']:
            t=inst['m']
            assert len(t)==16 and all(math.isfinite(a) for a in t)
            assert t[3::4]==[0,0,0,1]
            c0,c1,c2=t[:3],t[4:7],t[8:11]
            assert min(norm(c0),norm(c1),norm(c2))>.001
            assert max(abs(dot(x,y)) for x,y in [(c0,c1),(c0,c2),(c1,c2)])<1e-5
            if inst.get('audience'):
                assert inst['id'] not in audience_ids
                audience_ids.add(inst['id'])
                seats[role]+=1
                if role=='rows':
                    seats[inst['row']]+=1
                    optional+=int(inst['optional'])
                    assert abs(t[14]-m['stage']['audienceZ'])<1.e-5
            if 'seat' in inst:
                assert role=='band'
                people.append(inst['seat'])
                chairs[inst['seat']]=t[12:15]
                assert abs(t[14]-m['stage']['pitZ'])<1.e-5
            if 'midi' in inst:
                n=inst['midi']
                keyboard.append(n)
                assert role==('keyBlack' if io.black(n) else 'keyWhite')
                assert abs(t[14]-3.915)<.0001 and c2==[0,0,1]
    assert seats==dict(A=22,B=26,stalls=341,circle=156,rows=48),seats
    assert optional==4
    assert sorted(people)==list(range(1,18))
    assert len(m['stations'])==17 and all(p['position']==chairs[p['seat']] for p in m['stations'])
    assert sorted(keyboard)==list(range(21,109))
    for state in m['states']:
        a,b=state['frames']
        roles=set(m['always']+state['also'])
        for f in (a,b):
            assert roles==set(m['always'])|{r for r,(u,v) in m['visibility'].items() if u<=f<=v}
        assert state['audience']==497+(48 if 'rows' in roles else 0)
        assert state['players']==(17 if 'band' in roles else 0)
        visible[state['id']]=sum(b['count']//3*len(b['instances']) for b in batches if b['role'] in roles)
    vi=ii=0
    for i,(n,v,vc,*_) in sorted(groups.items()):
        assert ii==i and vi==v
        vi+=vc
        ii+=n
    assert (vi,ii)==(m['vertices'],m['indices'])
    return dict(motion=motion,views=len(views),shots=len(m['shots']),lights=dict(lx),
                seats=dict(seats),optionalOuterPositions=optional,players=len(chairs),
                movingKeys=len(keyboard),uniqueGeometry=len(groups),batches=len(batches),
                materials=len(matnames),trianglesByState=visible)


def verify_bytes(m,source):
    # Only two bytes per vertex are retained, its material ID. All vertices
    # and triangles pass through fixed-size blocks. Never allocate a copy of
    # the encoded string or full WebGL arrays in this CPU check.
    hash_=sha256()
    mats=array('H')
    unique={b['first']:b for b in m['batches']}
    batches=[unique[k] for k in sorted(unique)]
    vcount=icount=total=0
    vlimit=m['vertices']
    alpha=[f['alpha']<1. for f in m['materials']]
    materials=Counter()
    b=batches[0]
    lo,hi=[math.inf]*3,[-math.inf]*3
    vx=ix=0
    min_n=max_n=32767**2
    residue=b''
    for chunk in io.decoded(source):
        hash_.update(chunk)
        total+=len(chunk)
        data=residue+chunk
        take=min(len(data)//20,vlimit-vcount)*20
        for x,y,z,u,v,w,k in io.VERTEX.iter_unpack(data[:take]):
            assert -110<x<110 and -110<y<110 and -30<z<50
            nn=u*u+v*v+w*w
            if nn<min_n:min_n=nn
            if nn>max_n:max_n=nn
            assert alpha[k]==b['transparent']
            mats.append(k)
            materials[k]+=1
            if x<lo[0]:lo[0]=x
            if y<lo[1]:lo[1]=y
            if z<lo[2]:lo[2]=z
            if x>hi[0]:hi[0]=x
            if y>hi[1]:hi[1]=y
            if z>hi[2]:hi[2]=z
            vcount+=1
            if vcount==b['vertexFirst']+b['vertexCount']:
                assert norm(delta(lo,b['lo']))<1e-7 and norm(delta(hi,b['hi']))<1e-7
                lo,hi=[math.inf]*3,[-math.inf]*3
                vx+=1
                b=batches[vx] if vx<len(batches) else batches[0]
        residue=data[take:]
        if vcount<vlimit:
            continue
        take=len(residue)//12*12
        for i,j,k in struct.iter_unpack('<3I',residue[:take]):
            assert i!=j and i!=k and j!=k
            base=b['vertexFirst']
            assert base<=i<base+b['vertexCount'] and base<=j<base+b['vertexCount'] and base<=k<base+b['vertexCount']
            assert mats[i]==mats[j]==mats[k]
            icount+=3
            if icount==b['first']+b['count']:
                ix+=1
                b=batches[ix] if ix<len(batches) else None
        residue=residue[take:]
    assert not residue and len(materials)==len(alpha)
    assert vcount==vlimit and icount==m['indices'] and vx==ix==len(batches)
    assert total==m['payload']['bytes'] and hash_.hexdigest()==m['payload']['sha256']
    error=max(abs(math.sqrt(n)/32767-1) for n in (min_n,max_n))
    assert error<3.e-5
    return dict(vertices=vcount,triangles=icount//3,payloadBytes=total,
                payloadSHA256=hash_.hexdigest(),maxNormalLengthError=error)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,help='Write the audit JSON inside stage/')
    p.add_argument('--sources',action='store_true',help='Also check both .blend and score files against release hashes')
    a=p.parse_args()
    m=io.manifest(io.HERE/io.MANIFEST)
    report=verify_metadata(m,*(io.sources() if a.sources else ()))
    report.update(verify_bytes(m,io.HERE/io.GEOMETRY))
    s=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    print(s,end='')
    if a.output:
        assert a.output.resolve().parent==io.HERE and a.output.suffix=='.json'
        a.output.write_text(s,encoding='utf-8')


if __name__=='__main__':
    main()
