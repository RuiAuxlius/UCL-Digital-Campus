"""Smoke test saved files without writing to them. Run from the 19_Campus directory."""
from pathlib import Path
import bpy,sys,json,math,re,hashlib
D=Path(__file__).resolve().parents[1]
for tag in (sys.argv[1:] or ['UCL_010','UCL_East_001']):
    p=D.parent/'10_Master_Scenes'/(tag+'.blend')
    with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    db=json.loads((D/'logs'/(tag+'.json')).read_text())
    assert h==db['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(p))
    scene=bpy.context.scene
    names=[o.name for o in scene.objects if o.type=='CAMERA']
    assert not len(bpy.data.libraries) and len(names)==len(set(n.split(' · ')[0] for n in names))
    missing=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file]
    assert not missing
    menu=next(t for t in bpy.data.texts if t.name.startswith('00 ')).as_string()
    output=dict(version=bpy.app.version_string,source=p.name,sha256=h,missing=missing,default=scene.camera.name,cameras=len(names),tested=[])
    for k in ([2,40,51,90,93] if 'East' in tag else [2,42,51,68,90,104,116,119,120]):
        src=re.sub(r'(?m)^CAMERA *= *[0-9]+',f'CAMERA = {k}',menu)
        exec(compile(src,'embedded','exec'),{})
        assert scene.camera.name.startswith('CAM %02d ·'%k),(k,scene.camera.name)
        if k==120:assert scene.frame_end==1440
        tokens=[v for v in db['tracks'].values() if v['id']==k]
        if tokens:assert scene.frame_end==tokens[0]['frames']
        if k in [90,116,120]:scene.frame_set(scene.frame_end)
        assert all(map(math.isfinite,scene.camera.location))
        output['tested'].append([k,scene.frame_end])
    (D/'logs'/(tag+'_controls.json')).write_text(json.dumps(output,ensure_ascii=False,indent=1))
    print(output,flush=True)
