"""London cast. Geometry and motion checks against the small source libraries."""
import sys
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
def inspect():
 import bpy
 for file in ('Rehearsal','Break','Runners','Pages'):
  if not (D/'data'/'cast'/(file+'.blend')).is_file():continue
  bpy.ops.wm.read_factory_settings(use_empty=True)
  with bpy.data.libraries.load(str(D/'data'/'cast'/(file+'.blend')),link=False) as (a,b):
   b.collections=[c for c in a.collections if c.startswith(('Cast ','Bench ','Seat ','Pedal ','Reader '))]
  print(file,len(b.collections),Counter(tuple(i.size)for i in bpy.data.images if i.name.startswith('Wardrobe')))
  cnt=Counter()
  for c in b.collections:
   o=next(o for o in c.objects if o.type=='ARMATURE')
   body=next(o for o in c.objects if o.type=='MESH' and o.get('study'))
   mesh=[m for m in c.objects if m.type=='MESH']
   cnt.update(len(v.groups) for v in body.data.vertices)
   print(c.name,body.name,len(o.data.bones),list(o.animation_data.action.frame_range),len(body.data.vertices),sum(len(m.data.vertices)for m in mesh),sum(len(m.data.loop_triangles)for m in mesh),len(mesh))
   if o.get('study')=='015032':
    print('Shape',[(t.name,t.value)for t in body.data.shape_keys.key_blocks]if body.data.shape_keys else None)
    for p in mesh:
     print(' ',p.name,len(p.data.vertices),[m.type for m in p.modifiers],list(p.location),list(p.rotation_euler),list(p.scale))
  print('Weights',cnt)


def choose(meta):
    actors,rest,cycles=meta['actors'],meta['seated'],meta['cycles']
    reps=[]
    for role in ('081004','161013','015032','027006','028016','042010'):
        if any(x['role']==role for x in actors):
            reps.append(next(j for j,x in enumerate(actors) if x['role']==role))
    a,b=len(actors),len(actors)+len(rest)
    ids=reps+[a+j for j in (0,7,8) if j<len(rest)]+[b+j for j in range(min(len(cycles),3))]
    readers={r['code']:a+j for j,r in enumerate(rest) if r['seat']=='Reader'}
    return reps,list(dict.fromkeys(ids+list(readers.values())))

def frames():
    return [1.,8.625,41.175,80.375,229.,619.25,974.,1441.,2673.375]

def cases(meta,out,quick):
    a,b=len(meta['actors']),len(meta['actors'])+len(meta['seated'])
    reps,ids=choose(meta)
    path=out/'players3_checks.txt'
    n=len(frames())
    with path.open('w') as fp:
        print('atlas',file=fp)
        print('roots',n,*frames(),file=fp)
        if not quick:
            for i,t in enumerate(frames()):
                for index in ids:print('pose',index,t,'f%d_%d'%(i,index),file=fp)
        for index,t,yaw,pitch,focus,radius,tag in (
            (reps[0],1,32,.57,.89,2.65,'walk'),
            (reps[0],13,32,.57,.89,2.65,'stride'),
            (reps[-2],271,25,.22,1.06,3.29,'umbrella'),
            (a+8,191,-63,.45,.22,2.52,'cafe'),
            (a,122,22,.35,.31,2.69,'steps'),
            (b,15,-45,.54,.78,3.42,'cycling'),
            (b+1,223,93,.34,.83,2.97,'waiting')):
                print('still',index,t,yaw,pitch,focus,radius,tag,file=fp)
        reader=next((a+j for j,r in enumerate(meta['seated']) if r['seat']=='Reader'),None)
        if reader is not None:
            print('still',reader,14,40,.37,.32,2.47,'reader',file=fp)
            print('still',reader,71,40,.37,.32,2.47,'reader_next',file=fp)
    return path

def world(meta,out):
    """Compare the native GPU's actual deformation function to Blender. Evaluate
    the same NLA and root channels with just selected cast members in the scene.
    """
    import json,numpy as np,bpy
    from scipy.spatial import cKDTree
    import people,cyclesport,study_break
    from players3_bake import get
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=24
    reps,ids=choose(meta)
    plan=out/'players3_plan.json'
    plan.write_text(json.dumps(dict(actors=[meta['actors'][j] for j in reps])))
    people.STAGE=plan
    study_break.marks[:]=meta['seated']
    cyclesport.slots=lambda:meta['cycles']
    aux={}
    for module in (people,study_break,cyclesport):module.animate(scene,None,aux)
    rows={}
    a,b=len(meta['actors']),len(meta['actors'])+len(meta['seated'])
    for o in scene.objects:
        if o.type!='MESH':continue
        top=o
        while top.parent:top=top.parent
        if top.get('walk_id') is not None:index=reps[top['walk_id']]
        elif top.get('seated_id') is not None:index=a+top['seated_id']
        elif top.get('cyclist_id') is not None:index=b+top['cyclist_id']
        else:raise ValueError(o.name)
        if index in ids:rows.setdefault(index,[]).append(o)
    assert set(rows.keys())==set(ids)
    records={}
    for i,t in enumerate(frames()):
        scene.frame_set(int(t),subframe=t-int(t))
        dg=bpy.context.evaluated_depsgraph_get()
        for key in ids:
            raw=np.fromfile(out/('f%d_%d.xyz'%(i,key)),'<f4').reshape(-1,4)
            target=cKDTree(raw[:,:3])
            values=[]
            for ob in rows[key]:
                o=ob.evaluated_get(dg)
                mesh=get(o.data.vertices,'co',3)
                m=np.array(o.matrix_world)
                v=mesh@m[:3,:3].T+m[:3,3]
                values.append(target.query(v)[0])
            error=np.concatenate(values)*1000.
            tag='actor' if key<a else 'seated' if key<b else 'cycle'
            record=dict(frame=t,actor=key,maximum_mm=round(float(error.max()),6),
                        rms_mm=round(float(np.sqrt(np.mean(error**2))),6),vertices=int(len(error)))
            if tag=='seated' and meta['seated'][key-a]['seat']=='Reader':tag='reader'
            records.setdefault(tag,[]).append(record)
    for k,rows in records.items():
        print(k,sum(q['vertices'] for q in rows),'samples, peak',max(rows,key=lambda q:q['maximum_mm']),flush=True)
    (out/'players3_deformation.json').write_text(json.dumps(records,indent=2))
    return records

def roots(path,meta,out):
    from PIL import Image
    import numpy as np,json
    source=path.with_name(path.stem+'_motion.npz')
    if not source.is_file():
        print('Missing optional motion cache',source)
        return
    poses=np.fromfile(out/'roots.bin','<f4').reshape(len(frames()),-1,8)
    a=len(meta['actors']);b=a+len(meta['seated']);n=b+len(meta['cycles'])
    assert poses.shape[1]==n
    offsets=[];turns=[]
    motion=np.load(source)
    def at(track,f):
        f=min(f-1,len(track)-1)
        j=int(f)
        return track[j]+(track[min(j+1,len(track)-1)]-track[j])*(f-j)
    for j in range(n):
        p=poses[:,j]
        if j<a:
            t=motion['p%d'%j]
            target=np.array([at(t,f) for f in frames()])
        elif j<b:
            r=meta['seated'][j-a]
            target=np.tile([*r['anchor'],r['yaw']],(len(frames()),1))
        else:
            t=motion['b%d'%meta['cycles'][j-b]['id']]
            target=np.array([at(t,f) for f in frames()])
        offsets.extend(np.linalg.norm(target[:,:3]-p[:,:3],axis=1))
        if target.shape[1]==4:
            turns.extend(np.abs(np.exp(1j*target[:,3])-(p[:,4]+1j*p[:,5])))
    material=np.fromfile(out/'atlas.rgba',np.uint8)
    side=round((material.size/4)**.5)
    pix=material.reshape(side,side,4)[:,:,:3].astype(float)
    lib=json.loads((out/'players3.json').read_text())['library']
    code=next(k for k,v in lib['textures'].items() if v['slice']==0)
    reference=np.asarray(Image.open(D/'data'/'performers'/(code+'.jpg')).resize((side,side)))
    mae=float(np.mean(np.abs(pix-reference)))
    stats=dict(poses=len(offsets),peak_metres=float(max(offsets)),peak_forward_error=float(max(turns)),
               scan=code,side=side,rgb_mae_8bit=mae)
    print(stats,flush=True)
    (out/'players3_roots.json').write_text(json.dumps(stats,indent=2))
    assert max(offsets)<.00025 and max(turns)<.00001 and mae<4.

def plates(spec,out):
    from PIL import Image
    import numpy as np
    count=0
    for line in spec.read_text().splitlines():
        if not line.startswith('still '):continue
        for part in ('','_mirror'):
            key=line.split()[-1]+part
            raw=np.fromfile(out/(key+'.bin'),'<f2').reshape(512,512,4)
            assert np.isfinite(raw).all(),key
            c=np.maximum(0.,raw[:,:,:3].astype('f4'))
            assert np.count_nonzero(np.abs(c[:,:,0]-.135)>.001)>450,key
            # A neutral proof curve, independent of the production film grade.
            v=(c/(.74+c))**(1./2.2)
            Image.fromarray(np.clip(v*255.,0.,255.).astype('u1')).save(out/(key+'.png'))
            count+=1
    print('Finite frame buffers',count)
    assert (out/'walk.bin').read_bytes()!=(out/'stride.bin').read_bytes()

def board(out,spec):
    from PIL import Image,ImageDraw,ImageFont
    frame='reader' if any(row.endswith(' reader') for row in spec.read_text().splitlines()) else 'cafe'
    cards=[('walk','01   Heel strike    /    1'),('stride','02   Stride    /    13'),('umbrella','03   Canopy    /    271'),
           ('cycling','04   Pedalling    /    15'),('waiting','05   At rest    /    223'),
           (frame,'06   Reader    /    14' if frame=='reader' else '06   Seated    /    191')]
    bg=Image.new('RGB',(1300,1058),'#15202C')
    draw=ImageDraw.Draw(bg)
    def font(size):
        try:return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',size)
        except OSError:return ImageFont.load_default()
    draw.text((20,15),'LONDON     /     CAST                                 Metal     +     Neutral stage     /     24 fps',
              font=font(19),fill='#EEF2F5')
    for i,(f,caption) in enumerate(cards):
        x,y=20+(i%3)*422,60+(i//3)*470
        im=Image.open(out/(f+'.png')).resize((416,416),Image.Resampling.LANCZOS)
        bg.paste(im,(x,y))
        draw.text((x,y+425),caption,font=font(17),fill='#E4EAF1')
    draw.text((20,998),'HSRD-100    /    Digital Reality Lab    /    CC BY 4.0    +    Retexturing, rigs, animation and accessories by PROJECT UCL',
              font=font(16),fill='#BECBDD')
    draw.text((20,1023),'Isolated cast pass. Seating, stairs, walls and other floor levels are held in the building model.',
              font=font(15),fill='#BECBDD')
    bg.save(out/'players3_proof.jpg',quality=95,subsampling=0)

def main():
    import argparse,subprocess,json
    pa=argparse.ArgumentParser(description=__doc__)
    pa.add_argument('manifest',type=Path)
    pa.add_argument('directory',type=Path)
    pa.add_argument('--quick',action='store_true',help='Skip pose capture and Blender re-evaluation')
    pa.add_argument('--existing',action='store_true',help='Only evaluate a previous probe')
    pa.add_argument('--built',action='store_true',help='Reuse a compiled probe')
    args=pa.parse_args()
    meta=json.loads(args.manifest.read_text())
    out=args.directory.resolve()
    assert out.is_dir() and (out/'players3.ucl').is_file()
    assert json.loads((out/'players3.json').read_text())['scene_sha256']==meta['sha256']
    spec=cases(meta,out,args.quick)
    if not args.existing:
        exe=out/'probe'
        if not args.built:
            subprocess.run(['xcrun','clang++','-std=c++17','-O2','-ffast-math','-fobjc-arc',
                    '-mmacosx-version-min=14.0','-framework','Metal','-framework','Cocoa',
                    '-framework','ImageIO','viewer/players3_probe.mm','-o',str(exe)],cwd=D,check=True)
        subprocess.run([str(exe),str(out),str(spec)],cwd=D,check=True)
    roots(args.manifest,meta,out)
    plates(spec,out)
    board(out,spec)
    if not args.quick:
        results=world(meta,out)
        assert all(r['maximum_mm']<4. for rows in results.values() for r in rows)

if __name__=='__main__':
    if '--inspect' in sys.argv:inspect()
    else:main()

