"""Reopen the finished Blender book and check saved scene and camera bindings.
Use --files alone for the portable, read-only Python audit with no Blender import.
"""
from pathlib import Path
import json,math,sys
import build

def require(b,o):
    if not b:raise ValueError(o)


def verify(files=False):
    rec=json.loads((build.REPORT/'verification.json').read_text('utf-8'))
    records=rec['scenes']
    require(list(records)==list(build.BOOK),list(records))
    require(build.digest(build.TARGET)==rec['sha256'],'book digest')
    require(rec['support_sha256']=={p:build.digest(build.HERE/p)for p in build.SUPPORT},'support files changed')
    clips=0;frames=0;views=0
    for k,q in records.items():
        require(build.digest(build.HERE/q['source'])==q['module_sha256'],k+' source changed')
        if files:require((build.REPORT/(k+'.md')).is_file(),k+' notes')
        require(q['audit']['contacts']==q['audit']['support']==0,(k,'clearance'))
        require(q['audit']['samples']==q['walks'][-1]['last']+len(q['cameras']),(k,'sampling'))
        for item in q['walks']:
            require(item['peak_turn_deg']<3 and item['peak_step_m']<.066,(k,item['name']))
            frames+=item['frames'];clips+=1
        views+=len(q['cameras'])
    result=dict(book=rec['blend'],sha256=rec['sha256'],cameras=views,rooms=len(records),walks=clips,frames=frames)
    if files:
        print('Files',result);return result
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(build.TARGET),load_ui=False,use_scripts=False)
    names={sc.get('Reading room ID'):sc for sc in bpy.data.scenes}
    require(len(bpy.data.scenes)==len(names)==len(build.BOOK),names)
    require(not list(bpy.data.libraries),'external library')
    require(not [im.name for im in bpy.data.images if im.source=='FILE' and im.filepath and not im.packed_file],'unpacked texture')
    saved=json.loads(bpy.data.texts['02 · Scenes.json'].as_string())
    require(saved==records,'embedded log')
    result.update(texts=[s.name for s in bpy.data.texts],version=bpy.app.version_string,
                  linked_libraries=len(bpy.data.libraries),scenes={})
    for key,r in records.items():
        sc=names[key]
        require(sc.render.fps==r['fps'] and sc.frame_end==r['walks'][-1]['last'],sc.name)
        require(len(sc.objects)==r['objects'],sc.name+' object count')
        allcams={str(o['Camera ID']):o for o in sc.objects if 'Camera ID'in o}
        require(set(allcams)==set(r['cameras']),(key,'cameras'))
        for c,v in allcams.items():
            require(math.dist(v.location,r['cameras'][c]['eye'])<.0001,(key,c,'eye'))
        cuts=sorted(sc.timeline_markers,key=lambda m:m.frame)
        require(len(cuts)==len(r['walks']),key+' marker count')
        maxerr=0
        for cut,item in zip(cuts,r['walks']):
            ob=cut.camera
            require(ob and cut.frame==item['first'],key+' missing marker')
            curves={(f.data_path,f.array_index):f for layer in ob.animation_data.action.layers
                    for strip in layer.strips for bag in strip.channelbags for f in bag.fcurves}
            require(len(curves)==6 and all(len(f.keyframe_points)==item['frames'] for f in curves.values()),ob.name)
            for idx,frame in ((0,item['first']),(-1,item['last'])):
                xyz=[curves[('location',j)].evaluate(frame)for j in range(3)]
                maxerr=max(maxerr,math.dist(xyz,item['eye_nodes'][idx]))
        require(maxerr<.00004,(key,maxerr))
        result['scenes'][key]=dict(frame_end=sc.frame_end,objects=len(sc.objects),walks=len(cuts),
                                    cameras=len(allcams),endpoint_error_m=round(maxerr,9),current=sc.camera.name)
    result['missing_assets']=0
    # Only execute the locally distributed script after an exact match.
    view=(build.HERE/'select_view.py').read_text('utf-8')
    require(view.strip()==bpy.data.texts['01 · View.py'].as_string().strip(),'view script mismatch')
    for key,r in records.items():
        sc=names[key]
        num=next(iter(r['cameras']))
        source=view.replace("SITE = 'L14'","SITE = "+repr(key))
        exec(compile(source.replace('CAMERA = 0','CAMERA = '+num),'select_view.py','exec'),{})
        sc.frame_set(1)
        require(sc.camera.get('Camera ID')==int(num),(key,'select still'))
        exec(compile(source,'select_view.py','exec'),{})
        require(sc.camera==min(sc.timeline_markers,key=lambda m:m.frame).camera,(key,'restore walking'))
        result['scenes'][key]['still_switch_test']=int(num)
    build.write(build.REPORT/'reopened.json',result)
    print(json.dumps(result,ensure_ascii=False))
    return result


if __name__=='__main__':verify('--files' in sys.argv)

