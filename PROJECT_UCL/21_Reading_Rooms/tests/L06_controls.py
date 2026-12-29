"""Counts, furniture datums and perspective controls for the three clinical-library studies.

Run with ../../.venv/bin/python -B tests/L06_controls.py from 21_Reading_Rooms.
build.py --only L06 --audit (and L10, L17) must be current. No scene file,
photograph or Blender installation is needed. Output is one JSON per library.
"""
from collections import Counter,defaultdict
import sys,os,json
from pathlib import Path
from math import hypot
T=Path(__file__).resolve().parent
D=T.parent
sys.path.insert(0,str(D))
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:
    os.environ[k]='1'
import build, geo, rrcheck
import numpy as np
SEATING=('Librarian','Task','Task blue','Visitor','Yellow chair','Four seat','Reader','Seminar')

def floorquads(levels):
    """Extract broad horizontal support faces by vertex heights.
    Keep ordinary floor tiles, raised pod floors and the slab below joints.
    No support from a desk, shifted origin or arbitrary infinite plane.
    """
    out=[]
    for (proto,g,m,*_),values in geo.DATA.items():
        if proto is not None:continue
        pos,ids,starts,name=values
        v=np.frombuffer(pos,dtype='f4').reshape(-1,3)
        if not any(v[:,2].min()<=h+.001 and v[:,2].max()>=h-.005 for h in levels):continue
        stops=list(starts[1:])+[len(ids)]
        for a,b in zip(starts,stops):
            if b-a!=4:continue
            ring=[v[k].tolist() for k in ids[a:b]]
            z=ring[0][2]
            if not any(abs(z-h)<.004 for h in levels) or any(abs(p[2]-z)>1.e-5 for p in ring):continue
            x,y,_=zip(*ring)
            if (max(x)-min(x))*(max(y)-min(y))<.004:continue
            out.append((min(x),max(x),min(y),max(y),z,ring))
    return out

def support(code):
    floors=floorquads([0.,.018,3.168])
    bottoms={}
    for (proto,g,m,*_),values in geo.DATA.items():
        if proto and proto.split(' • ')[1] in SEATING:
            v=np.frombuffer(values[0],dtype='f4').reshape(-1,3)
            z=float(v[:,2].min())
            bottoms[proto]=min(bottoms.get(proto,1.e6),z)
    checks=[]
    for parent,g,t,p,rot,scale in geo.REFS:
        if parent or t not in bottoms:continue
        target=.018 if 'Silent glass rooms' in g else 3.168 if '03 First' in g else 0.
        assert abs(p[2]-target)<1.e-6,('chair origin',g,t,p)
        x,y,z=p
        z+=bottoms[t]*(scale if type(scale) in (int,float) else scale[2])
        hits=[h for a,b,c,d,h,ring in floors if a-1.e-5<=x<=b+1.e-5 and c-1.e-5<=y<=d+1.e-5
              and abs(h-target)<.004 and rrcheck.level(x,y,ring) is not None]
        assert hits,('no slab below seat',g,t,p)
        diff=z-max(hits)
        assert -.003<=diff<=.0045,('seat base',g,t,p,diff)
        checks.append(diff)
    return dict(count=len(checks),gap_mm_at_axis=[round(1000*min(checks),3),round(1000*max(checks),3)])

def counts(code):
    table=defaultdict(Counter)
    for p,g,t,loc,rot,scale in geo.REFS:
        if p is None:table[g][t.split(' • ')[1]]+=1
    out={}
    def count(category,part,prefix,n):
        total=sum(c for g,items in table.items()if part in g for item,c in items.items()if item.startswith(prefix))
        assert total==n,(code,category,total,n)
        out[category]=total
    if code=='L06':
        layer='Pre-transfer collection 2023'
        count('book runs',layer,'Books ',4*6*6*2)
        count('return trolleys',layer,'Book trolley',3)
        count('display racks',layer,'Display rack',2)
        assert sum(sum(c.values())for g,c in table.items()if layer in g)==293
        count('glass study seats','Silent glass rooms','Task',4)
        count('computer desks','Computer bench','Desktop',5)
        count('general study seats','group tables','Task',8)
        count('printing','Print services','Multifunction',2)
        count('microscopy silhouettes','Five linked','Microscope',8)
    elif code=='L10':
        count('desks with power','Telephone-free','Charging desk',32)
        count('ground computer desks','Symons wall','Ground terminal',12)
        for k,n in [('UCL',8),('NHS',4)]:
            v=sum(1 for p,g,t,label,*_ in geo.TEXT if not p and 'Symons wall'in g and label==k)
            assert v==n
            out[k+' labels at ground workstations']=v
        count('printing','Print and borrowing','Multifunction',4)
        count('study pod seats','Pod A B C','Four seat',12)
        for i,n in enumerate((8,8,12)):
            m='Meeting Room '+str(i+1)
            count(m+' visitor chairs',m,'Seminar',n)
        count('quiet UCL','Quiet Study Area','Station',26)
        count('QESA','QESA','Station',8)
        count('TESA','Training and Electronic','Station',42)
        count('book runs','Ground / Books','Books ',640)
    elif code=='L17':
        count('main UCL terminals','Main room /','UCL terminal',14)
        count('main WH terminals','Main room /','WH terminal',12)
        count('main desks','Main room /','Worktop',26)
        count('yellow chairs','window roundels','Yellow chair',14)
        count('hanging drums','Open deck','Shade',16)
        count('white rafts','Open deck','Raft',5)
        count('quiet study booths','Twenty-three booths','Carrel',23)
        count('meeting room guest chairs','Ten places','Visitor',10)
        count('Little Room guest chairs','Two shared terminals','Visitor',6)
        count('Little Room computers','Two shared terminals','Desktop',2)
    return out

def project(c,p):
    e=np.array(c['eye'])
    a=np.array(c['target'])-e
    a=a/np.linalg.norm(a)
    right=np.cross(a,[0.,0.,1.])
    right/=np.linalg.norm(right)
    up=np.cross(right,a);v=np.array(p)-e
    depth=v@a
    assert depth>0
    k=c['lens']/(36*depth)
    x,y=.5+k*(v@right),.5-k*(v@up)*16/9
    assert 0.<=x<=1. and 0.<=y<=1.,(c['name'],p,x,y)
    return [round(float(i),4)for i in (x,y)]

def sight(code,cams):
    anchors={
        'L06':{602:{
            'left case end':(.483,3.226,1.054),'right case end':(.483,4.78,1.054),
            'desk leading edge':(-3.492,4.011,.853),'issue monitor':(-4.043,3.513,1.178),
            'chair back':(-4.953,4.653,.933)},
            604:{'red filter left':(-3.36,.293,.665),'red filter right':(-3.535,.293,.665)}},
        'L10':{1002:{'Pod rear board':(11.623,2.741,1.443),'pod table A':(10.235,1.835,.751),
                   'pod table B':(10.235,3.647,.751)},
           1006:{'projection':(-6.209,19.092,3.168+1.878),'cooling fan':(-7.813,18.81,3.168+1.197)}},
        'L17':{1701:{'orange lintel':(0,19.811,2.46),'TV display':(3.288,19.588,1.75),
                     'reading table':(-1.519,13.224,.734),'desktops':(3.253,13.107,1.056),
                     'lamp':(.979,11.128,2.243)},
               1702:{'orange lintel':(0,0,2.46),'counter':(1.796,2.415,.978),
                     'yellow chair':(-1.49,10.569,.662),'desktops':(3.253,10.164,1.056)}}}
    out={}
    for cam,A in anchors[code].items():
        c=cams[cam]
        out[cam]={k:project(c,p)for k,p in A.items()}
    return out

def check(code):
    m,rails,s=build.draw(code)
    qa=json.loads((T/(code+'_audit.json')).read_text())
    assert qa['module_sha256']==s['module_sha256'],code+' needs rerunning --audit'
    assert qa['audit']['support']==qa['audit']['contacts']==0
    t=dict(code=code,sha256=s['module_sha256'],joinery_sha256=build.digest(D/'l06_joinery.py'),
           finish_sha256=build.digest(D/'rrfinish.py'),qa_sha256=build.digest(T/(code+'_audit.json')),
           scope='Generated source mesh. Seat origin and lowest component against floor at axis. Not a collision scan between objects. Anchors in frame only, not an occlusion test or a surveyed match.',
           counts=counts(code),chair_support=support(code),
           frame_xy_top_left_16_9=sight(code,s['cameras']))
    build.write(T/(code+'_controls.json'),t)
    print(code,t['chair_support'],t['frame_xy_top_left_16_9'])
if __name__=='__main__':
    for room in ('L06','L10','L17'):
        check(room)
