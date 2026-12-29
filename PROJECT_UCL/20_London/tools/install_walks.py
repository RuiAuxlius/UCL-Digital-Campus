"""在主工程的 Blender 文字编辑器中打开。改下一行的编号，点运行。
Open this script in the matching master's Blender Text Editor. Set JOURNEY.
Does not write to disk. Undo by reopening your original master or working copy.
"""
JOURNEY=3001       # 3001..3025 for UCL_014, UCL_015 or UCL_016, 3201..3208 for UCL_East_002
LIBRARY=''         # optional absolute path to Walking Cameras.blend

from pathlib import Path
import bpy

def locate():
    candidates=[]
    if LIBRARY:candidates.append(Path(LIBRARY).expanduser())
    else:
        for key in [globals().get('__file__'),bpy.data.filepath]:
            if not key:continue
            here=Path(key).resolve().parent
            if 'UCL_016' in Path(bpy.data.filepath).stem:
                for base in (here.parent,here.parent.parent):
                    candidates.append(base/'17_Exports/London/Workshop/016/Walking Cameras.blend')
            if 'UCL_015' in Path(bpy.data.filepath).stem:
                for base in (here.parent,here.parent.parent):
                    candidates.append(base/'17_Exports/London/Workshop/015/Walking Cameras.blend')
            candidates.append(here/'Walking Cameras.blend')
            candidates.append(here.parent/'17_Exports/London/Workshop/Walking Cameras.blend')
            candidates.append(here.parent.parent/'17_Exports/London/Workshop/Walking Cameras.blend')
    for path in candidates:
        if path.is_file():return path
    raise FileNotFoundError('Set LIBRARY to the absolute path of Walking Cameras.blend')

def install(key,library,scene,master):
    key=int(key)
    if 3001<=key<=3025:expected='UCL_016' if 'UCL_016' in Path(master).stem else 'UCL_015' if 'UCL_015' in Path(master).stem else 'UCL_014'
    elif 3201<=key<=3208:expected='UCL_East_002'
    else:raise ValueError('Select 3001–3025 for Bloomsbury or 3201–3208 for UCL East')
    if expected not in Path(master).stem:raise ValueError('Please open '+expected+'.blend or a copy bearing its name')
    previous=[o for o in scene.objects if o.type=='CAMERA' and o.get('Journey')==key and o.get('Master')==expected]
    if len(previous)>1:raise ValueError('This scene contains multiple copies of Walk '+str(key))
    if any(m.camera is not None for m in scene.timeline_markers):
        raise ValueError('Camera markers would override the new shot. Use an uncut copy of the master.')
    if previous:ob=previous[0]
    else:
        with bpy.data.libraries.load(str(library),link=False)as(a,b):
            names=[s for s in a.objects if s.startswith('Walk %d '%key)]
            if len(names)!=1:raise ValueError('No unique camera for Walk '+str(key))
            b.objects=names
        ob=b.objects[0]
        if ob is None or ob.type!='CAMERA' or ob.get('Master')!=expected or ob.get('Journey')!=key:
            raise ValueError('Library mismatch')
        group=scene.collection.children.get('UCL | Walking cameras')
        if group is None:
            group=bpy.data.collections.new('UCL | Walking cameras')
            scene.collection.children.link(group)
        group.objects.link(ob)
    scene.camera=ob;scene.frame_start=1;scene.frame_end=int(ob['Frames'])
    scene.use_preview_range=False;scene.frame_step=1
    scene.render.fps=24;scene.render.fps_base=1
    scene.render.frame_map_old=scene.render.frame_map_new=100
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1
    scene.render.resolution_y=9*round(scene.render.resolution_x/16)
    scene.render.resolution_x=16*(scene.render.resolution_y//9)
    scene.render.use_border=False
    scene.frame_set(1)
    for screen in [bpy.context.screen] if bpy.context.screen else []:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                slot=area.spaces.active
                slot.camera=ob;slot.region_3d.view_perspective='CAMERA'
    print('Walk',key,ob['Title'],scene.frame_end,'frames · 24 fps')
    return ob

if __name__=='__main__':install(JOURNEY,locate(),bpy.context.scene,bpy.data.filepath)
