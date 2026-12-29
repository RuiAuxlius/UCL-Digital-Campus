"""Offline, single-threaded walk and sight index for the UCL native app.

    python3 -B viewer/walk3.py scene.ucl output-directory --check
    python3 -B viewer/walk3.py scene.ucl output-directory --check --tracks directory-with-inside-json
    python3 -B viewer/walk3.py --self-test

No Python packages, Blender processes or GPU resources are required. Reads
the UCL444V1 geometry stream. Only creates walk3.ucl and optional diagnostics.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import math
import os
import struct
import subprocess
import sys

HEADER=Path(__file__).with_suffix('.hpp')


def compile_baker(tmp):
    exe=tmp/'walk3'
    cmd=['xcrun','clang++'] if sys.platform=='darwin' else [os.getenv('CXX','c++')]
    subprocess.run(cmd+['-std=c++17','-O3','-DUCL_WALK_BAKE','-x','c++','-include',str(HEADER),
                        '/dev/null','-o',str(exe)],check=True)
    return exe


def fixture(tmp,exe):
    scene=tmp/'test-only.ucl'
    meshes=[]
    def quad(a,b,c,d,mat=0,offsets=((0,0,0,1),),flags=0):
        meshes.append((mat,(a,b,c,d),offsets,flags))
    def panel(x,a,b,z,Z,mat=0,**kwargs):
        quad((x,a,z),(x,b,z),(x,b,Z),(x,a,Z),mat,**kwargs)
    ground=((0,0,0,1),(1024,0,0,1),(2478,0,0,1))
    quad((-3.8,-1.9,0),(3.8,-1.9,0),(3.8,1.9,0),(-3.8,1.9,0),1,ground)
    quad((-3.8,-1.9,3),(3.8,-1.9,3),(3.8,1.9,3),(-3.8,1.9,3),20)
    panel(0,-1.5,-.33,0,2.7,6,offsets=ground)
    panel(0,.33,1.5,0,2.7,14)
    panel(1,.33,1.5,0,2.7,4)
    panel(0,-.35,.35,0,2.7,flags=0x80000000)
    panel(-1.305,-1.4,-.55,.608,.71,7)
    offsets=[(sign*2,-1+k*.31,.17*(k+1),sign) for sign in (1,-1) for k in range(6)]
    quad((-.24,-.155,0),(.32,-.155,0),(.32,.155,0),(-.24,.155,0),10,offsets)
    # A projecting stair nose, with and without an accessible lower tread.
    # A real foot may reach the tread. A flat approach must still be stopped.
    for x in (6.,9.):
        quad((x-1,-.6,0),(x+1,-.6,0),(x+1,.6,0),(x-1,.6,0),1)
        panel(x,-.6,.6,.285,.37,6)
    quad((6.02,-.6,.17),(7.,-.6,.17),(7.,.6,.17),(6.02,.6,.17),10)
    # A true break, narrower than the stance. Never step on air.
    for a,b in ((11.,11.7),(11.82,12.5)):
        quad((a,-.6,0),(b,-.6,0),(b,.6,0),(a,.6,0),1)
    # Beyond the solid district: a ramp into a short flight, with both upper
    # and underside panels, and an intentionally impossible 30 cm upstand.
    for x,grade in ((1032.,.08),(1036.,0.)):
        quad((x-1.,-.61,grade),(x+1.,-.61,-grade),(x+1.,.61,-grade),(x-1.,.61,grade),1)
        for j in range(2):
            a=x+.32*j;b=a+.32
            for top in (.30+.15*j,.30+.15*j-.398):
                quad((a,-.6,top),(b,-.6,top),(b,.6,top),(a,.6,top),10)
    with scene.open('wb') as f:
        f.write(struct.pack('<8sII',b'UCL444V1',len(meshes)+1,0))
        for mat,vertices,instances,flags in meshes:
            f.write(struct.pack('<4I4f',4,6,len(instances),flags,1,1,1,mat))
            for p in vertices:f.write(struct.pack('<3fI',*p,0))
            for x,y,z,scale in instances:
                f.write(struct.pack('<16f',scale,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1))
            f.write(struct.pack('<6I8x',0,1,2,0,2,3))
        # Two physically identical prisms, one rotated around the local origin.
        f.write(struct.pack('<4I4f',8,36,2,0,1,1,1,6))
        for h in (0,1.2):
            for x,y in ((-.16,-.18),(.16,-.18),(.16,.18),(-.16,.18)):
                f.write(struct.pack('<3fI',x,y,h,0))
        for x,angle in ((1.352,0.),(-2.25,.461)):
            c,s=math.cos(angle),math.sin(angle)
            f.write(struct.pack('<16f',c,s,0,0,-s,c,0,0,0,0,1,0,x,1.375,0,1))
        for a,b,c,d in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            f.write(struct.pack('<6I',a,b,c,a,c,d))
    subprocess.run([str(exe),'fixture',str(scene),str(tmp/'test-walk.ucl'),'600','2000','1'],check=True)
    test_catalogue(tmp)


# Five photo/film cameras are explicitly appended outside the pedestrian
# catalogue by export3.tours(). Their IDs also exist as walks at Stratford.
CAMERA_TRACKS={11,21,28,120,1799}

def catalogue(meta,explicit=None):
    """Use shot types, never altitude, jumps or a failed ground query."""
    site=meta.get('site','')
    east=site=='east' or (not site and any('Marshgate' in q['name'] for q in meta.get('shots',[])))
    stem=Path(meta.get('source','')).stem
    root=HEADER.resolve().parent.parent
    if east:root=root/'east'
    log=Path(explicit) if explicit else root/'logs'/(stem+'.json')
    if log.is_file():
        source=json.loads(log.read_text(encoding='utf-8'))
        if not source.get('sha256') or source['sha256']!=meta.get('sha256'):
            if explicit:raise ValueError(f'Camera catalogue does not match scene SHA-256: {log}')
        else:return source,log.name,east
    elif explicit:raise FileNotFoundError(log)
    # Old standalone exports don't necessarily ship their source log. Do
    # not silently drop an unfamiliar track. Accept embedded flight metadata.
    return meta,'inside.json',east


def track_points(folder,excluded=None,source_log=None):
    folder=Path(folder)
    meta=json.loads((folder/'inside.json').read_text(encoding='utf-8'))
    source,origin,east=catalogue(meta,source_log)
    flights={r['id']:r for r in source.get('flights',[])}
    pedestrian={r['id'] for r in source.get('tracks',{}).values()}
    if pedestrian.intersection(flights):raise ValueError('Mixed flight and walk classifications')
    for row in meta['walks']:
        key=row['id']
        path=folder/row['file']
        if path.stat().st_size!=144*row['frames']:raise ValueError(f'Bad camera track length {path}')
        flight=flights.get(key)
        if flight and (flight['name'],flight['frames'])!=(row['name'],row['frames']):
            raise ValueError(f'Flight metadata mismatch for {key}')
        if flight or (not east and key in CAMERA_TRACKS and key not in pedestrian):
            if excluded is not None:
                excluded.append(dict(key=key,title=row['name'],frames=row['frames'],
                    kind='flight' if flight else 'cinematic',source=origin if flight else 'export3.tours'))
            continue
        with path.open('rb') as f:
            points=[p for p in struct.iter_unpack('<128x3f4x',f.read())]
        if not all(math.isfinite(x) for p in points for x in p):raise ValueError(f'Invalid camera eye {path}')
        yield key,row['name'],points


def test_catalogue(tmp):
    """An unlabelled flight-like shot is still a test case, even at altitude."""
    site=tmp/'catalogue-test'
    site.mkdir()
    rows=[dict(id=k,name=str(k),file=str(k)+'.ucl',frames=2) for k in (501,502,503)]
    for r in rows:(site/r['file']).write_bytes(struct.pack('<128x3f4x',1.,2.,175.)*2)
    meta=dict(site='bloomsbury',source='test.blend',sha256='test',walks=rows)
    (site/'inside.json').write_text(json.dumps(meta))
    log=tmp/'check.json'
    log.write_text(json.dumps(dict(sha256='test',flights=[rows[1]])))
    excluded=[]
    keys=[k for k,_,_ in track_points(site,excluded,log)]
    if keys!=[501,503] or len(excluded)!=1 or excluded[0]['kind']!='flight':
        raise ValueError('Incorrect pedestrian/flight split')
    log.write_text(json.dumps(dict(sha256='stale',flights=[rows[1]])))
    try:list(track_points(site,[],log))
    except ValueError:return
    raise ValueError('Unmatched catalogue silently accepted')


def manifest_points(path):
    """A polyline diagnostic only. Actual Blender camera tracks are preferable."""
    meta=json.loads(Path(path).read_text(encoding='utf-8'))
    for title,row in meta['tracks'].items():
        route=meta['routes'][title]
        points=[route[0]]
        for a,b in zip(route,route[1:]):
            steps=max(1,math.ceil(math.dist(a,b)/.055))
            for i in range(1,steps+1):points.append(tuple(u+(v-u)*i/steps for u,v in zip(a,b)))
        yield row['id'],title,points


def probe(exe,tmp,directory,tracks=None,manifest=None,source_log=None,probe_output=None):
    src=tmp/'routes.bin'
    cases={}
    excluded=[]
    with src.open('wb') as out:
        out.write(bytes(4))
        samples=track_points(tracks,excluded,source_log) if tracks else manifest_points(manifest)
        for key,title,points in samples:
            if key in cases:raise ValueError(f'Repeated route {key}')
            cases[key]=title
            out.write(struct.pack('<II',key,len(points)))
            for p in points:out.write(struct.pack('<3f',*p))
        if not cases:raise ValueError('No pedestrian tracks')
        out.seek(0);out.write(struct.pack('<I',len(cases)))
    target=tmp/'probe.txt'
    subprocess.run([str(exe),'probe',str(directory/'walk3.ucl'),str(src),str(target)],check=True)
    results=[]
    def tally(p):
        gaps,blocked,drift,first=map(int,p[:4])
        return dict(gaps=gaps,blocked=blocked,drift=drift,first=first,
                    xyz=list(map(float,p[4:7])) if first>=0 else [])
    for line in target.read_text().splitlines():
        parts=line.split()
        key,direction,n=map(int,parts[:3])
        advances,slides,stances=map(int,parts[17:20])
        peaks=dict(zip(('offset','eye_error','rise','drop','stride','sole_reach'),map(float,parts[20:26])))
        results.append(dict(key=key,title=cases[key],direction=direction,samples=n,**tally(parts[3:10]),
                       raw=tally(parts[10:17]),advances=advances,slides=slides,stances=stances,peak_metres=peaks))
    contacts=[]
    reasons=[None,'gap','blocked','drift']
    for line in Path(str(target)+'.contacts').read_text().splitlines():
        row=line.split()
        key,direction,k,raw,actual=map(int,row[:5])
        contacts.append(dict(key=key,direction=direction,sample=k,raw=reasons[raw],actual=reasons[actual],
                             desired=list(map(float,row[5:8])),body=list(map(float,row[8:11])),
                             support=list(map(float,row[11:14])),offset=float(row[14]),eye_error=float(row[15])))
    if {(r['key'],r['direction']) for r in results}!={(k,d) for k in cases for d in (-1,1)}:
        raise ValueError('Incomplete bidirectional diagnostic')
    report=dict(source='evaluated frames' if tracks else 'resampled polyline preview',
                warning='Geometric waypoint replay with the live controller. Original camera centreline tested separately.',
                routes=len(cases),samples=sum(r['samples'] for r in results),excluded=excluded,
                issues=sum(r['first']>=0 for r in results),exceptions=sum(r['actual'] is not None for r in contacts),
                raw_issues=sum(r['raw']['first']>=0 for r in results),
                raw_exceptions=sum(r['raw'] is not None for r in contacts),results=results,contacts=contacts)
    f=Path(probe_output) if probe_output else directory/'walk3_probe.json'
    if f.suffix!='.json' or f.resolve().name=='inside.json':raise ValueError('Choose a diagnostic JSON output file')
    f.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print('Walk diagnostics •',f,flush=True)
    return report


def build(scene,directory,detail=600.,extent=2000.,check=False,tracks=None,manifest=None,probe_only=False,source_log=None,probe_output=None):
    directory=Path(directory);scene=Path(scene)
    directory.mkdir(parents=True,exist_ok=True)
    outfile=directory/'walk3.ucl'
    if scene.resolve()==outfile.resolve():raise ValueError('Input and output must differ')
    if not probe_only and not scene.is_file():raise FileNotFoundError(scene)
    with TemporaryDirectory(prefix='ucl-walk3-') as td:
        tmp=Path(td);exe=compile_baker(tmp)
        if check:fixture(tmp,exe)
        if not probe_only:
            # Stage in the destination filesystem. An app with an active mapping
            # can finish using its old inode when the new file is published.
            with TemporaryDirectory(prefix='.walk3-',dir=directory) as staging:
                fresh=Path(staging)/'walk3.ucl'
                subprocess.run([str(exe),'build',str(scene),str(fresh),str(detail),str(extent),str(int(check))],check=True)
                fresh.replace(outfile)
        if tracks or manifest:return probe(exe,tmp,directory,tracks,manifest,source_log,probe_output)
    return outfile


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('scene',type=Path,nargs='?')
    ap.add_argument('directory',type=Path,nargs='?')
    ap.add_argument('--detail',type=float,default=600.,help='Half-width of solid district in local metres')
    ap.add_argument('--extent',type=float,default=2000.,help='Half-width of terrain region in local metres')
    ap.add_argument('--check',action='store_true',help='Verify packed faces and run synthetic engine checks')
    ap.add_argument('--self-test',action='store_true',help='Run synthetic engine checks without a campus archive')
    ap.add_argument('--probe-only',action='store_true',help='Use a previously generated walk3.ucl')
    ap.add_argument('--source-log',type=Path,help='Use the matching source metadata for flight classification')
    ap.add_argument('--probe-output',type=Path,help='Save diagnostics separately from walk3.ucl')
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--tracks',type=Path,help='Audit 144-byte Shot frames enumerated by inside.json')
    group.add_argument('--manifest',type=Path,help='Audit dense positions sampled along model route polylines')
    args=ap.parse_args()
    if args.self_test:
        with TemporaryDirectory(prefix='ucl-walk3-') as td:fixture(Path(td),compile_baker(Path(td)))
        return
    if not args.scene or not args.directory:ap.error('Pass scene.ucl and an output directory')
    if args.probe_only and not (args.tracks or args.manifest):ap.error('Choose --tracks or --manifest')
    if args.source_log and not args.tracks:ap.error('--source-log requires --tracks')
    if args.probe_output and not (args.tracks or args.manifest):ap.error('--probe-output requires --tracks or --manifest')
    report=build(args.scene,args.directory,args.detail,args.extent,args.check,args.tracks,args.manifest,
                 args.probe_only,args.source_log,args.probe_output)
    if isinstance(report,dict) and report['issues']:raise SystemExit(1)


if __name__=='__main__':main()
