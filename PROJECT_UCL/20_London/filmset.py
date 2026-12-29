"""Optional, reproducible Cycles work print of a film shot's *3D set*.
Build once in a separate process to release all editor, geometry importer
and orphan purge buffers before the first frame is exposed. A stored set
has only the camera and sky used by this particular take. Per-frame lenses,
aperture, focus, actor deformations, the action stack and the shutter stay live.
A stock set is neither a replacement for the editable master nor a render.
"""
from pathlib import Path
import os,sys,json,hashlib,time,shutil,resource,math
D=Path(__file__).resolve().parent
ROOT=D/'tmp'/'filmsets'
VERSION=3
def digest(p):
    with p.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def key(q):
    return hashlib.sha256((str(VERSION)+json.dumps(q,sort_keys=True,separators=(',',':'))).encode()).hexdigest()
def paths(q):
    k=key(q)
    p=ROOT/('%02d-%s.blend'%(q['shot'],k[:22]))
    return p,p.with_suffix('.json')
def by_name(q):
    p,a=paths(q)
    if not p.exists()and not a.exists():return None
    if not (p.is_file()and a.is_file())or p.is_symlink()or a.is_symlink():
        raise RuntimeError('Incomplete work print '+str(p))
    r=json.loads(a.read_text())
    assert r['key']==key(q)and r['config']==q
    assert digest(p)==r['sha256'],'The work print was edited. Inspect it before remounting.'
    return r
def capture(s,q):
    import bpy
    import numpy as np
    c=s.camera
    old=s.frame_current
    gate=[]
    for i in sorted({q['first'],q['last'],(q['first']+q['last'])//2}):
        s.frame_set(i)
        gate.append((i,*c.location,*c.rotation_euler,c.data.lens,c.data.shift_y,c.data.dof.focus_distance,c.data.dof.aperture_fstop))
    s.frame_set(old)
    return dict(eye=gate,exposure=s.view_settings.exposure,materials=len(bpy.data.materials),
                mesh_faces=sum(len(m.polygons)for m in bpy.data.meshes if m.users>0),
                width=s.render.resolution_x,height=s.render.resolution_y,
                light_count=sum(o.type=='LIGHT'for o in s.objects),
                sky=s['Weather'],object_count=len(s.objects),camera=c.name)
def release(s,q):
    import bpy
    old=by_name(q)
    if old:return old
    p,a=paths(q);ROOT.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(ROOT).free<3.7e9:raise RuntimeError('Please keep at least 3.7 GB transient space available for the film.')
    s.frame_start=q['first'];s.frame_end=q['last'];s.frame_set(q['first'])
    c=s.camera
    base=capture(s,q)
    d=bpy.data
    # Only cameras and editor content here. The whole frustum swept by the
    # camera has already been protected by the normal photograph.py pass.
    parents={o.parent for o in d.objects if o.parent}
    drop=[o for o in s.objects if o.type=='CAMERA' and o!=c and o not in parents and o.name.startswith('CAM ')]
    if drop:d.batch_remove(ids=drop)
    s.camera=c
    keep={n.image for n in s.world.node_tree.nodes if n.type in ('TEX_ENVIRONMENT','TEX_IMAGE') and n.image}
    for im in d.images:
        if im not in keep and im.use_fake_user:im.use_fake_user=False
    # Controller text blocks refer to unmounted cameras and skies. They are
    # available on the source master and intentionally absent from a cache.
    inactive=[t for t in d.texts if t.name.startswith(('00 ','01 ','02 ','03 ','04 '))]
    if inactive:d.batch_remove(ids=inactive)
    d.orphans_purge(do_recursive=True)
    filtered=[]
    if q.get('mip',0):
        import film_mips
        filtered=film_mips.prepare(q['mip'])
    s['Work print']=key(q)
    s['Film source']=q['source']+'.blend'
    s.render.filepath='//preview/frame'
    note=d.texts.new('Work print.txt')
    note.write('Temporary scope set for shot %02d, frames %04d to %04d.\n'%(q['shot'],q['first'],q['last'])+
               'Edit the campus in '+q['source']+'.blend. This file is a verified render cache.\n')
    state=capture(s,q)
    for field in ('light_count','width','height','camera','eye','sky','exposure','mesh_faces'):assert state[field]==base[field],field
    assert not d.libraries and len(keep)>0
    assert 0<=state['object_count']<=base['object_count']
    bpy.context.preferences.filepaths.save_version=0
    tmp=p.with_suffix('.part.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=False)
    info=dict(config=q,sha256=digest(tmp),key=key(q),size=tmp.stat().st_size,
              source_count=base['object_count'],state=state,
              packed=sum(bool(x.packed_file)for x in d.images),version=VERSION,filtered=filtered)
    stage=a.with_suffix('.writing')
    stage.write_text(json.dumps(info,ensure_ascii=False,indent=1))
    tmp.replace(p);stage.replace(a)
    print('Stored',p.name,'%.1f MiB'%(p.stat().st_size/1048576.),'objects',state['object_count'],
          'peak',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1.e6),'MB',flush=True)
    return info
def load(q,device):
    import bpy,numpy as np
    p,a=paths(q)
    r=by_name(q)
    if not r:raise RuntimeError('Prepare the film set before loading '+str(p))
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert s['Work print']==key(q) and s.camera.name==r['state']['camera']
    if r.get('filtered'):
        import film_mips
        film_mips.check(r['filtered'])
    state=capture(s,q)
    for k in ('object_count','mesh_faces','width','height','sky','light_count','exposure'):
        assert state[k]==r['state'][k],(k,state[k],r['state'][k])
    assert np.allclose(state['eye'],r['state']['eye'],atol=1e-5,rtol=0.)
    if device:
        opts=bpy.context.preferences.addons['cycles'].preferences
        opts.compute_device_type='METAL';opts.refresh_devices()
        for d in opts.devices:d.use=d.type=='METAL'
        if not any(d.use for d in opts.devices):raise RuntimeError('Metal unavailable for this exposure')
    s.render.engine='CYCLES';s.cycles.device='GPU'if device else'CPU'
    assert s.view_settings.exposure==r['state']['exposure']
    assert s.cycles.samples==q['samples'] and s.render.resolution_percentage==100
    print('Loaded',p.name,'frames',s.frame_start,s.frame_end,'exposure',s.view_settings.exposure,
          'geometry',state['mesh_faces'],r['sha256'],flush=True)
    return s,r
def info():
    for p in sorted(ROOT.glob('*.json')):
        data=json.loads(p.read_text())
        q=data['config']
        stem=p.with_suffix('.blend')
        status='not present'if not stem.exists()else'ready'if stem.stat().st_size==data['size']else'changed'
        print(stem.name,status,round(data['size']/1.e6,2),'MB',q['source'],q['shot'],q['width'],q['samples'])
if __name__=='__main__':info()
