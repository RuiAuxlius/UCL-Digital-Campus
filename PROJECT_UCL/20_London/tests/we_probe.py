"""Use the 19_Campus corridor checker in memory on the isolated generated study."""
import sys,time,json,math,hashlib,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
from pathlib import Path
D=Path(__file__).resolve().parent
def probe(s,api):
    sys.path.insert(0,str(D.parent))
    import walks3 as walk
    def make_camera(i,title,eye,target,lens,col):
        cam=bpy.data.objects.new('CAM %02d · %s'%(i,title),bpy.data.cameras.new(title))
        col.objects.link(cam);cam.location=eye;cam.data.lens=lens
        return cam
    meta=dict(tracks=walk.animate(make_camera,s.collection,api.ROUTES),cameras=api.CAMERAS,sha256='in-memory')
    for i,row in api.CAMERAS.items():make_camera(i,row['name'],row['eye'],row['target'],row['lens'],s.collection)
    src=Path('we_local.blend')
    code=(D.parents[1]/'19_Campus/audit_walk.py').read_text()
    code=code[code.index('t0=time.monotonic()'):code.rindex("(D/'logs'/(version+")]
    code=code.replace('bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene','')
    if '--wide' in sys.argv:code=code.replace('if sep<radius:', 'if sep<.298:')
    ctx=dict(globals(),**locals());exec(compile(code,'probe','exec'),ctx)
    result=ctx['result']
    result['tracks']=meta['tracks']
    result['cameras']=api.CAMERAS
    result['routes']=api.ROUTES
    (D/('we_join.json' if '--join' in sys.argv else 'we_wide.json' if '--wide' in sys.argv else 'we_walk.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print('Flags',result['events'],'bookmarks under 25 cm',[(k,v) for k,v in result['shots'].items() if v[0]<.25])
