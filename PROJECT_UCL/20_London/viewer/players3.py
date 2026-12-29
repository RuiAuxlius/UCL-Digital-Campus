"""Build the native cast package from PROJECT_UCL's rig libraries.

Run in 20_London with the same Python used to build the London collection.
../../.venv/bin/python -B viewer/players3.py logs/Rain17.json /tmp/players3
No complete campus file is read or altered. The shader receives the original
skin weights, rest meshes, UVs, accessories and compact joint motions. Re-use
of an unchanged library is automatic when the target already contains a bank.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import os
import struct
import sys
import tempfile
import time

import numpy as np

HERE = Path(__file__).resolve().parent
D = HERE.parent
sys.path[:0] = [str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
SRC = D/'data'/'cast'
LIBS = ('Rehearsal','Break','Runners')
MAGIC = b'UCLPLY03'
HEADER = struct.Struct('<8s6I32s')
MODEL = struct.Struct('<16s8I4f')
ACTOR = struct.Struct('<4I8f')
VERTEX = np.dtype([('p','<3f4'),('n','4i1'),('skin','<5u2'),('mat','<u2'),('uv','<2u2')])
assert VERTEX.itemsize == 32 and HEADER.size == MODEL.size == 64 and ACTOR.size == 48

# These 12 values are the object colours in cyclesport.animate. They are local
# to each cyclist, independent of the paint on the model's frame and wheels.
CYCLING = ((1,1,1),(.65,.72,.37),(.34,.57,.69),(1.72,.65,.42),(.914,.44,.329),
           (.238,.268,.497),(.284,.617,.347),(.628,.839,.743),(1.039,.823,.726),
           (.473,.597,.883),(.94,.861,1.61),(.325,.362,.496))

def signature(libraries=LIBS,code=True):
    h=hashlib.sha256()
    paths=[SRC/(n+'.blend') for n in libraries]
    if code:paths.extend([HERE/'players3_bake.py',HERE/'players3.py'])
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError('Missing rig bank required by this cast: '+str(path))
        with path.open('rb') as f:
            for piece in iter(lambda:f.read(1024*1024),b''):h.update(piece)
    return h.digest()

def reading_light(lights,anchor):
    # The seated body remains close to the table. Integrate the room's
    # architectural area lights around a point between face and chest.
    point=np.asarray(anchor,dtype=float)+[0.,0.,.56]
    contributions=np.zeros(3)
    direction=np.zeros(3)
    for label,centre,watts,w,h,aim,colour,layer in lights:
        if 'Donaldson' not in label and 'Donaldson' not in layer:continue
        src=np.asarray(centre)
        delta=src-point
        dis=float(np.dot(delta,delta))
        if dis>225 or dis<.01:continue
        look=src-aim
        side=float(np.dot(delta,look))/max(1.e-5,math.sqrt(dis)*float(np.linalg.norm(look)))
        cut=min(1.,max(0.,(225.-dis)/124.))
        scatter=.108+.892*max(0.,min(1.,.33+.67*side))
        weight=(watts*scatter*cut*cut*(3.-2.*cut))/(math.pi*(dis+.39*w*h+2.69))
        contributions+=weight*np.asarray(colour)
        direction+=weight*delta/math.sqrt(dis)
    if not np.any(contributions):return 0.,0.
    ambient=.63*contributions/(3.98+contributions)
    normal=direction/max(1.e-6,np.linalg.norm(direction))
    # Two 24-bit integers exactly representable as floats in UCLPLY03.
    def pack(rgb):
        r,g,b=np.rint(255.*np.clip(rgb,0.,1.)).astype(int)
        return float(r+(g<<8)+(b<<16))
    return pack(ambient),pack(.5*(normal+1.))

def write_pose(out,lookup,body,mode,scale,rgb,start,period,wrap,times,poses,room=(0.,0.)):
    """Mode 0 standing, 1 moving, 2 seated, 3 cycling. Frame numbers are one-based.
    World keys correspond exactly to the LINEAR root actions in the scene.
    """
    if len(times)<1 or len(times)!=len(poses):raise ValueError('Root samples do not agree')
    if times[0] or len(times)>1 and (np.diff(times)<=0).any():raise ValueError('Root times')
    if not np.isfinite(poses).all():raise ValueError('Non-finite cast position')
    out.write(ACTOR.pack(lookup[body],mode,len(times),wrap,*rgb,scale,start,period,*room))
    # Each key contains the original frame number minus one and XYZ + yaw.
    keys=np.column_stack([times,poses]).astype('<f4')
    out.write(keys.tobytes())
    return len(times)

def motion(out,meta,records):
    import circulation as lanes
    lookup={m['model']:j for j,m in enumerate(records)}
    by_name={m['model']:m for m in records}
    white=(1.,1.,1.)
    counts=Counter()
    ns=0
    for row in meta.get('actors',[]):
        key='Cast '+row['role']
        period=lanes.strideperiod(row)
        if abs(period-row.get('step_frames',period))>.001:raise ValueError('Changed stride for '+key)
        # Match people.animate, including strip start truncation toward zero.
        offset=int(-37.-row.get('offset',0)*period)
        if row.get('circuit'):
            _,wrap=lanes.period(row)
            tm=np.array([*range(0,wrap,2 if row.get('surface') else 5),wrap])
            pos,yaw=lanes.poses(row,tm)
            mode=1
            counts['walking']+=1
        else:
            tm=np.array([0]);wrap=0
            pos,yaw=lanes.poses(row,tm)
            mode=0
            counts['standing']+=1
        ns+=write_pose(out,lookup,key,mode,row.get('scale',1.),row.get('tint',white),
                       offset,period,wrap,tm,np.column_stack([pos,yaw]))
    for index,row in enumerate(meta.get('seated',[])):
        key=row['seat']+' '+row['code']
        offset=row.get('start_frame',-index*13 if index>=6 and index%3 else 1)
        if key not in by_name:raise ValueError('Missing seated action '+key)
        ns+=write_pose(out,lookup,key,2,1.,row['shade'],offset,by_name[key]['period'],
                       0,np.array([0]),np.array([[*row['anchor'],row['yaw']]]),
                       reading_light(meta.get('lighting',[]),row['anchor']) if row['seat']=='Reader' else (0.,0.))
        counts['seated']+=1
    if meta.get('cycles'):
        import cyclesport as cycling
        tm=cycling.stamps()
        for row in meta['cycles']:
            key='Pedal '+str(row['model'])
            model=by_name[key]
            if model['code']!=row['people']:raise ValueError('Unexpected rider for '+key)
            rg=CYCLING[row['id']%len(CYCLING)]
            pos,yaw=zip(*(cycling.placement(row,float(f)/24.) for f in tm))
            ns+=write_pose(out,lookup,key,3,1.,rg,1,model['period'],0,tm,np.column_stack([pos,yaw]))
            counts['cycling']+=1
    return dict(counts),ns

def reuse(path,digest):
    try:
        info=json.loads(path.with_suffix('.json').read_text())
        with path.open('rb') as f:
            header=HEADER.unpack(f.read(HEADER.size))
            if header[0]!=MAGIC or header[-1]!=digest:return None
            n=header[5]
            if n>256*1024*1024:return None
            static=f.read(n)
            if len(static)!=n or hashlib.sha256(static).hexdigest()!=info['library']['sha256']:return None
            return static,info['library']
    except (OSError,KeyError,ValueError,struct.error):
        return None

def legacy(path):
    """Accept the exact, already checked Rain17 bank if all three rigs agree.
    Pages is appended separately. A legacy cache must never silently replace
    a newly edited base asset. --force / --verify always build from source.
    """
    if signature(code=False).hex()!='1727dd2aa4485f315b92433ca7a47364fb5c20ddcdb36c484f0606fddc08bb4f':
        return None
    orig=reuse(path,bytes.fromhex('a3b2ead244f497379d51ff7a0d3069ad6120afd6fda9e3a4ef9e87672f616f83'))
    if orig and orig[1]['sha256']=='7b8ba6bbb7369b3ae960a51a7f9468b8724c950e6202d33a1b3ad33fbafb5171':
        return orig

def generate(meta,directory,force=False,bank=None,verify=False):
    start=time.monotonic()
    directory.mkdir(parents=True,exist_ok=True)
    path=directory/'players3.ucl'
    pages=any(x.get('seat')=='Reader' for x in meta.get('seated',[]))
    libraries=LIBS+('Pages',) if pages else LIBS
    sig=signature(libraries)
    old=base=None
    if not (force or verify):
        for source in dict.fromkeys([path,bank]):
            if source is not None and source.is_file():
                old=reuse(source,sig)
                if old is not None:break
                if base is None:base=(reuse(source,signature()) if pages else None) or legacy(source)
        if not pages:old=old or base
    if old is None:
        import players3_bake
        static,lib=players3_bake.bake(verify=verify,libraries=libraries,base=base)
        lib['sha256']=hashlib.sha256(static).hexdigest()
        print('Built shared cast in %.1f s'%(time.monotonic()-start),flush=True)
    else:
        static,lib=old
        print('Re-using verified cast bank',flush=True)
    notes=path.with_suffix('.json')
    with tempfile.TemporaryDirectory(prefix='cast-',dir=directory) as tmp:
        fn=Path(tmp)/path.name
        with fn.open('wb') as out:
            out.write(b'\0'*HEADER.size)
            out.write(static)
            counts,roots=motion(out,meta,lib['models'])
            out.seek(0)
            out.write(HEADER.pack(MAGIC,lib['materials'],len(lib['textures']),len(lib['models']),
                                  sum(counts.values()),len(static),0,sig))
        audit=dict(scene=meta.get('name',''),scene_sha256=meta.get('sha256',''),
                   counts=counts,root_keys=roots,library=lib,source_sha256=sig.hex(),libraries=list(libraries),
                   static_bytes=len(static),bytes=fn.stat().st_size,format=MAGIC.decode())
        log=Path(tmp)/notes.name
        log.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
        os.replace(fn,path);os.replace(log,notes)
    print(path,counts,'root samples',roots,'%.2f MiB in %.1f s'%(audit['bytes']/1048576,time.monotonic()-start),flush=True)
    return audit

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--bank',type=Path,help='Reuse another players3.ucl with an identical cast source hash')
    parser.add_argument('--force',action='store_true',help='Rebuild the shared cast even if unchanged')
    parser.add_argument('--verify',action='store_true',help='Rebuild and check against Blender poses')
    args=parser.parse_args()
    j=json.loads(args.manifest.read_text())
    if not any(j.get(k) for k in ('actors','seated','cycles')):
        print('No cast in this manifest. Do not include a players3.ucl from another scene.')
    else:
        generate(j,args.directory,args.force,args.bank,args.verify)

