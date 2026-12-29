"""Read the archived Geofabrik snapshot. Use one C process at a time.
Only small public building outlines are distributed with the atlas.
"""
from pathlib import Path
import os,sys,subprocess,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'tests'
P=ROOT.parent/'20_London'/'survey'/'london.osm.pbf'
EXE=T/'extract'

def query(mode,file,out):
    if not EXE.exists() or EXE.stat().st_mtime<(ROOT/'tools'/'extract.c').stat().st_mtime:
        subprocess.run([os.getenv('CC','cc'),'-std=c11','-O2',str(ROOT/'tools'/'extract.c'),'-lz','-o',str(EXE)],check=True)
    with out.open('wb') as f:subprocess.run([EXE,P,mode,file],stdout=f,check=True)

def rows(path):
    with path.open(encoding='utf-8') as f:
        for line in f:
            key,refs,*attrs=line.rstrip('\n').split('\t')
            yield key,refs,dict(z.split('=',1) for z in attrs)

def ways_and_nodes(source,stem):
    ways=set()
    for k,r,t in rows(source):
        if k.startswith('r') and t.get('type')=='multipolygon' and 'building' in t:
            ways.update(int(i[1:].split(':')[0]) for i in r.split(',') if i.startswith('w'))
    inputs=[source]
    if ways:
        f=T/(stem+'_members.txt');f.write_text(''.join('%d\n'%i for i in sorted(ways)))
        q=T/(stem+'_members.tsv');query('ways',f,q);inputs.append(q)
    ids=set()
    for file in inputs:
        for k,r,t in rows(file):
            if k.startswith('w'):ids.update(map(int,r.split(',')))
    f=T/(stem+'_nodes.txt');f.write_text(''.join('%d\n'%i for i in sorted(ids)))
    out=T/(stem+'_nodes.tsv');query('nodes',f,out)
    print(stem,len(ids),'point coordinates',flush=True)

def geometry(stem):
    coords={}
    with (T/(stem+'_nodes.tsv')).open() as source:
        for row in source:
            k,x,y=row.split()
            coords[int(k)]=(float(x),float(y))
    for f in [T/(stem+'.tsv'),T/(stem+'_members.tsv')]:
        if not f.exists():continue
        for k,r,t in rows(f):
            if k.startswith('w'):
                yield k,[coords[int(i)] for i in r.split(',')],t
            elif k.startswith('n'):
                yield k,[tuple(map(float,r.split(',')))],t
            else:yield k,r.split(','),t

def blakeney(file):
    """Read the public map response for this single landmark. Discard changeset attributes."""
    import xml.etree.ElementTree as et
    d=et.parse(file)
    N={n.get('id'):(float(n.get('lon')),float(n.get('lat')))for n in d.findall('node')}
    w=d.find('way[@id="1339470697"]')
    t={k.get('k'):k.get('v')for k in w.findall('tag')if k.get('k') in ('name','operator','building')}
    assert t['operator']=='University College London'
    obj=dict(id=int(w.get('id')),version=w.get('version'),tags=t,coords=[N[n.get('ref')]for n in w.findall('nd')],retrieved='2026-12-16',url='https://api.openstreetmap.org/api/0.6/map?bbox=0.9720,52.9725,0.9755,52.9745',license='© OpenStreetMap contributors, ODbL 1.0')
    (ROOT/'sources'/'blakeney.json').write_text(json.dumps(obj,indent=2,ensure_ascii=False))

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='search':
        query('find',ROOT/'sources'/'search.txt',T/'found.tsv')
        ways_and_nodes(T/'found.tsv','found')
    elif mode=='found':ways_and_nodes(T/'found.tsv','found')
    elif mode=='box':
        query('box',ROOT/'sources'/'areas.txt',T/'area.tsv')
        ways_and_nodes(T/'area.tsv','area')
    elif mode=='blakeney':blakeney(T/'blakeney.osm')
    else:raise SystemExit('Pass search, box or blakeney')

