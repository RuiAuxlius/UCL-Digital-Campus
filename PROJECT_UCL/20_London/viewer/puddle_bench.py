"""Alternate full and clipped planar reflections in one warmed Metal process.
The four switches do not exist in a live window. Keep surface shading, weather,
angles, and the exposure sequence identical. Check each image before reporting.
"""
from pathlib import Path
import argparse,json,statistics,subprocess,hashlib
import numpy as np
from PIL import Image
V=Path(__file__).resolve().parent;D=V.parent;B=V/'build'
def digest(f):
    with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def dump(path,value):path.write_text(json.dumps(value,indent=1,ensure_ascii=False)+'\n')
def locations(site):
    shots=[
      ('through',dict(route=116,at=409,step=1)),('steps',dict(route=116,at=1100,step=1)),
      ('quad',dict(view=2,forward=True)),('storm',dict(view=284,weather=6,turn=True)),
      ('cover',dict(route=116,at=716,step=1,weather=6)),('vault',dict(route=116,at=1592,step=1)),
      ('pit',dict(route=1215,at=48,step=1)),('leaf',dict(route=116,at=923,step=1,weather=9)),
      ('gower',dict(route=116,at=51,step=1,weather=1))]
    if any(r['id']==2202 for r in json.loads((site/'inside.json').read_text())['walks']):
        shots+=[('ionic',dict(route=2200,at=232,step=2)),('ford',dict(route=2201,at=524,step=1,weather=6)),
                ('no26',dict(route=2202,at=1455,step=1))]
    return shots
def diff(path,other):
    a=np.asarray(Image.open(path).convert('RGB'),dtype='i2')
    b=np.asarray(Image.open(other).convert('RGB'),dtype='i2')
    d=np.abs(a-b);e=d.max(axis=2)
    return dict(mae=float(d.mean()),peak=int(d.max()),above4=int((e>4).sum()),above16=int((e>16).sum()),pixels=int(e.size))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('test');p.add_argument('--site',type=Path,default=B/'bloomsbury')
    p.add_argument('--app',action='store_true');p.add_argument('--report',action='store_true')
    p.add_argument('--prepare',action='store_true');p.add_argument('--screen',action='store_true')
    p.add_argument('--ranges',action='store_true',help='Compare contiguous draw ranges instead of wet-plane tests')
    p.add_argument('--variants',default='0123');p.add_argument('--frames',type=int,default=11)
    p.add_argument('--held',action='store_true',help='A stationary photographic view, warmed to eight samples')
    p.add_argument('--pair',action='store_true',help='Compare both moving optimizations against their disabled controls')
    p.add_argument('--width',type=int)
    a=p.parse_args()
    if a.held or a.pair:
        a.ranges=True;a.variants='02'
    width=a.width or (2304 if a.held else 1440)
    assert width%32==0 and 960<=width<=2560
    directory=D/'tmp/Pace'/a.test
    assert a.test.isalnum()
    directory.mkdir(parents=True,exist_ok=True)
    if a.ranges and a.variants=='0123':a.variants='012'
    if a.app:
        if a.variants=='0123':a.variants='02'
        if not a.ranges and any(int(v)&1 for v in a.variants):p.error('Vertex clip is trial-only')
        app=D/'Explore/UCL London.app/Contents'
        exe=app/'MacOS/London';shader=app/'Resources/london.metal';site=app/'Resources/Bloomsbury'
    else:
        exe=B/'LondonTrial';shader=B/'londonTrial.metal';site=a.site.resolve()
    path=directory/'runs.json'
    shots=locations(site);cases=[]
    log=D/'logs'/('mirror'+a.test+'.log')
    v=[int(x)for x in a.variants]
    assert v[0]==0 and len(set(v))==len(v) and set(v)<={0,1,2,3}
    for i,(name,s) in enumerate(shots):
        # Matched forward and reversed runs to expose order and thermal drift.
        group=v+v[::-1] if not a.screen else v
        for count,state in enumerate(group):
            label=f'{name}-{state}-{count}'
            q=dict(label=label,frames=a.frames,warm=5,fixed=True,resetStep=True,noClip=not(state&1),noReceiver=not(state&2),**s)
            if a.ranges:q.update(noClip=True,noReceiver=False,portions=state)
            if a.held or a.pair:q.update(noReceiver=not state)
            if a.held:q.update(still=True,exact=True,heldRanges=bool(state),step=0,turn=False,forward=False,warm=8)
            if count<len(v):q['png']=str((directory/(name+str(state)+'.png')).relative_to(D))
            cases.append(q)
    if not a.report:
        dump(path,cases)
        if a.prepare:
            print(len(cases),'runs');return
        with log.open('wb')as f:
            subprocess.run([exe,'--pace',site,shader,str(width),path],stdout=f,stderr=f,cwd=D,check=True)
    assert json.loads(path.read_text())==cases
    data={}
    for row in log.read_text().splitlines():
        if not row.startswith('pace '):continue
        t=row.split();label,k,c=t[1].split('-')
        data.setdefault(label,{}).setdefault(int(k),[]).append([float(t[l]) for l in (7,11,17,18,20,21)])
    names=['wall_ms','gpu_ms','main_M','mirror_M','main_calls','mirror_calls']
    assert sum(len(rows)for item in data.values()for rows in item.values())==len(cases)
    summary={}
    for key,rec in data.items():
        vals={k:dict(zip(names,map(float,np.median(r,axis=0)))) for k,r in rec.items()}
        png=directory/(key+'0.png')
        for k in v[1:]:
            vals[k]['diff']=diff(png,directory/(key+str(k)+'.png'))
            if a.ranges:
                assert vals[k]['main_M']<=vals[0]['main_M'] and vals[k]['mirror_M']<=vals[0]['mirror_M']
            else:assert vals[0]['main_M']==vals[k]['main_M']
        summary[key]=vals
        print(key,' GPU ms',*(round(vals[k]['gpu_ms'],2)for k in v),' mirror M',*(vals[k]['mirror_M'] for k in v),
              ' pixels >4',*(vals[k]['diff']['above4'] for k in v[1:]),flush=True)
    results=dict(scene=json.loads((site/'inside.json').read_text())['sha256'],binary=digest(exe),shader=digest(shader),
      study='held' if a.held else 'pair' if a.pair else 'ranges' if a.ranges else 'wet',jobs=digest(path),runs=len(cases),frames=a.frames,width=width,rows=summary)
    dump(D/'logs'/('mirror'+a.test+'.json'),results)
    for k in v:
        print(k,'average',*(round(statistics.mean(d[k][n] for d in summary.values()),4) for n in names))
if __name__=='__main__':main()
