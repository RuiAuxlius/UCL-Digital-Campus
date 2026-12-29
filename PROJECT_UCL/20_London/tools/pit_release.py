"""Assemble and verify three linked, individually editable theatre scenes."""
from pathlib import Path
import os,math,sys,json,hashlib
import bpy,numpy as np
import pit_shell as pit,recital,pianola,fastcurves
D=Path(__file__).resolve().parents[1]
E=D.parent/'17_Exports/London'/'Workshop'
def lift_height(f):
    u=max(0.,min(1.,(float(f)-49.)/191.))
    return (pit.A-pit.LOW)*(1-u*u*u*(10-15*u+6*u*u))
def tables(s,t,d,c,cols,configure,coll,camera):
    # Split only the relevant children. All common meshes remain shared across
    # the three scenes. No overlapping substitute floors under a visible pit.
    main=cols[('130 Bloomsbury Theatre',)]
    pocket=cols[('130 Bloomsbury Theatre','31 Orchestra pit')]
    spare=cols[('130 Bloomsbury Theatre','31 Orchestra pit','06 Front two rows • seats A and B')]
    pocket.children.unlink(spare)
    static=next(v for v in s.collection.children if v.name.startswith('40 Stage and auditorium'))
    for lens in (2080,2081,2084,2088,2089,2090,2092,2050,1815):
        c[lens].data['View']=lens
    stg=configure(bpy.data.scenes.new('02    Front rows   •   545 seats'))
    run=configure(bpy.data.scenes.new('03    Changeover   •   second lift'))
    run.frame_end=288
    def common(scene):
        scene.world=s.world
        master=coll(scene,'130     •     House')
        for child in main.children:
            if child!=pocket:master.children.link(child)
        scene.collection.children.link(static)
        seats=coll(scene,'42     •     House views')
        for n,cam in c.items():
            if n not in (2080,2088,88,89,1326,1324,79,1815,2050,2052,2055):continue
            seats.objects.link(cam)
        chamber=coll(scene,'31     •     Forestage')
        for cc in pocket.children:
            if cc.name.startswith(('01 ','03 ','04 ')):chamber.children.link(cc)
        return chamber,seats
    mounted,views=common(stg)
    empty,rviews=common(run)
    mounted.children.link(spare)
    for cc in pocket.children:
        if cc.name.startswith('02 '):empty.children.link(cc)
    deck=cols[('130 Bloomsbury Theatre','31 Orchestra pit','05 Lift 2 • curved platform')]
    def duplicate(v,location,parent=None):
        c1=bpy.data.collections.new('Lift 2    /    platform')
        v.children.link(c1)
        for source in deck.objects:
            a=source.copy();c1.objects.link(a)
            a.name='Deck   /   '+source.name
            a.parent=parent;a.location.z+=location
            a['Platform 2']=True
        return c1
    up=duplicate(mounted,pit.A-pit.LOW)
    ctrl=bpy.data.objects.new('LIFT 2    /    Orchestra elevator',None)
    ctrl.empty_display_type='PLAIN_AXES';ctrl.empty_display_size=.3
    empty.objects.link(ctrl)
    down=duplicate(empty,0.,ctrl)
    t=np.arange(1,289,dtype=np.float32)
    z=np.asarray([lift_height(f) for f in t],'f')
    fastcurves.curves(ctrl,t,dict(location=np.column_stack([z*0.,z*0.,z])))
    ctrl['Travel • model metres']=pit.A-pit.LOW
    ctrl['Caption']='Model of a change of configuration only. Illustrative duration. Empty platform.'
    run.timeline_markers.new('Audience level    /    chairs removed',frame=1)
    run.timeline_markers.new('Lowering',frame=49)
    run.timeline_markers.new('Orchestra floor',frame=240)
    run['Notes']='Empty deck. Rows A and B and the band have been removed before the demonstration.'
    travel=camera(rviews,2094,'The second lift',(pit.X+3.672,66.472,9.174),
                 (pit.X+.017,72.451,2.794),21.14,stop=8.7)
    # Short curved jib travel. Director at the front, no lens inside the rake.
    from mathutils import Vector
    pts=[];ori=[];target_d=[]
    for f in range(288):
        q=f/287.;x=4.12-6.391*q
        eye=(pit.X+x,66.136+.578*q,9.714-.859*q+.23*math.sin(math.pi*q))
        target=(pit.X+.119,72.697,2.783-1.038*q)
        direction=Vector(target)-Vector(eye)
        pts.append(eye);ori.append(tuple(direction.to_track_quat('-Z','Y').to_euler()))
        target_d.append(direction.length)
    fastcurves.curves(travel,t,dict(location=np.asarray(pts,'f'),rotation_euler=np.asarray(ori,'f')))
    fastcurves.curves(travel.data,t,{'dof.focus_distance':np.asarray(target_d,'f')})
    stg.camera=c[2088];stg.frame_set(1175)
    run.camera=travel;run.frame_set(1)
    d['deck']=dict(parts=len(down.objects),matched=len(up.objects),travel_m=pit.A-pit.LOW,
      frames=288,lowering_from=49,lowering_to=240,maximum_m_s=float(np.max(np.abs(np.diff(z)))*24))
    s.camera=c[2080]
    # Only the rehearsal receives the full mix. Keep room for editing in the
    # other two scenes, including genuinely silent mechanical study playback.
    d['piano']=pianola.rig(s,cols,recital,with_score=True)
    for i,name in enumerate(json.loads((D/'score/orchestration.json').read_text())['chords']):
        s.timeline_markers.new('%02d   %s'%(i+1,name),frame=72*i+1)
    s.timeline_markers.new('House lights',frame=1117)
    s.frame_set(1)
    return stg,run
def seats(scene):
    return sum(1 for o in scene.objects if o.instance_collection and 'WE folding 'in o.instance_collection.name)
def verify():
    first,second,third=sorted(bpy.data.scenes,key=lambda s:s.name)
    count=[seats(scene)for scene in (first,second,third)]
    assert count==[497,545,497],count
    assert [s.camera['seat']for s in (first,second,third)]==[2080,2088,2094]
    assert first.sequence_editor and len(bpy.data.sounds)==1 and bpy.data.sounds[0].packed_file
    assert not bpy.data.libraries and third.frame_end==288
    assert not any('Pit •' in o.name for o in third.objects if o.instance_collection)
    assert any(o.instance_collection and 'Pit • Drums' in o.instance_collection.name for o in first.objects)
    assert all(not sum(o.name.startswith('Desk •')for o in s.objects) for s in (second,third))
    ctrl=next(o for o in third.objects if 'Travel • model metres'in o)
    platform=[o for o in third.objects if o.get('Platform 2',False)]
    assert len(platform)>1 and all(o.parent==ctrl for o in platform)
    assert all(o.data.users>=3 for o in platform)
    import motiondata
    channels=motiondata.curves(ctrl)
    z=channels['location',2]
    zs=[z.evaluate(f)for f in range(1,289)]
    delta=max(abs(k-lift_height(f))for f,k in enumerate(zs,1))
    assert delta<=1e-5 and max(np.diff(zs))<=1e-5
    bpy.context.window.scene=third
    for f in (1,49,144,237,288):
        third.frame_set(f)
        assert abs(ctrl.location.z-lift_height(f))<1e-5,(f,ctrl.location.z,lift_height(f))
        assert all(abs((a.matrix_world.translation.z-a.location.z)-lift_height(f))<1e-5 for a in platform)
    third.frame_set(1);bpy.context.window.scene=second;second.frame_set(1175)
    bpy.context.window.scene=first
    perf=pianola.validate(first)
    first.frame_set(1)
    return dict(room_names=[s.name for s in (first,second,third)],seating=count,linkage=True,
        objects=[len(s.objects)for s in (first,second,third)],deck_pieces=len(platform),
        z_positions=len(zs),maximum_error_m=delta,instrument=perf,
        packed_music=bpy.data.sounds[0].packed_file.size,lights=len(bpy.data.lights))
def release(s,d,c,cols,configure,coll,camera):
    E.mkdir(exist_ok=True,parents=True)
    p=E/'Orchestra.blend'
    stg,run=tables(s,None,d,c,cols,configure,coll,camera)
    for sc in bpy.data.screens:
        for area in sc.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.region_3d.view_distance=11.;sp.region_3d.view_location=(pit.X,72.65,2.842)
            sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
            sp.shading.light='STUDIO';sp.clip_start=.01
    bpy.data.texts.new('00   Read me.txt').write(
      'BLOOMSBURY THEATRE       /       IN THE PIT          •          PROJECT UCL\n\n'
      'Use the Scene menu in the top bar. The seat layout and the empty lift have their own scenes.\n\n'
      '01 / Full pit, 497 audience seats. Play the timeline for the music and stage piano.\n'
      'Cameras 2080–2092 include the pit, substage, brass and woodwind desk, conductor score,\n'
      'keyboard, strings and drums. The seated part layout imagines a rehearsal break.\n'
      '02 / Audience floor, A and B restored. 545 seat markers including four alternate places.\n'
      '03 / Lift 2 alone, unoccupied. Twelve seconds at 24 fps. Heights and speed are inferred.\n'
      'The stage apron, or Lift 1, stays up throughout. The floor below it is modelled too.\n'
      'Geometry is shared across all three scenes. Select LIFT 2 to edit the travel.\n'
      'See 20_London/research/Pit.md. No ground survey, as-built or operating data are implied.\n')
    for col in bpy.data.collections:
        if col.name.startswith('Asset · Pit •'):
            col.asset_mark();col.asset_data.author='PROJECT UCL'
            col.asset_data.description='Bloomsbury Theatre • original rehearsal property, metric scale'
            for tag in ('Bloomsbury Theatre','Orchestra','UCL'):col.asset_data.tags.new(tag)
    assert seats(s)==497 and seats(stg)==545 and seats(run)==497
    bpy.context.preferences.filepaths.save_version=0
    temp=E/'Orchestra.proof.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(temp),load_ui=False,use_scripts=False)
    d['verified']=verify();d['sha256']=hashlib.sha256(temp.read_bytes()).hexdigest()
    temp.replace(p)
    (D/'logs/Orchestra.json').write_text(json.dumps(d,ensure_ascii=False,indent=1))
    print('Reopened',p,d['verified'],flush=True)

