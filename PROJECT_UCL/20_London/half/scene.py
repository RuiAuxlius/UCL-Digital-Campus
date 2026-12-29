"""Recreate Under the Apron.blend and ray-test the reopened scenes.
Prerequisite: Workshop/Orchestra.blend. See half/README.md.
"""
import argparse,hashlib
from layout import *
import bpy,fastcurves,pit_studio as shop,pit_release
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from indicator import bit
E=shop.E;OUT=E/'Under the Apron.blend';TEMP=OUT.with_suffix('.proof.blend')
def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
def link(sound,scene):
    se=scene.sequence_editor_create()
    # When the mix exists on disk use it only to initialise the built-in
    # strip, then immediately share the already packed datablock.
    clip=se.strips.new_sound('Borrowed Light     /     60s',str(D/'score/Borrowed Light.wav'),channel=1,frame_start=1)
    clip.sound=sound
    assert clip.frame_final_duration==1440 and clip.sound.packed_file
    scene.use_audio=True;scene.render.use_sequencer=False;scene.sync_mode='AUDIO_SYNC'
    scene.frame_set(1)
    for k,name in enumerate(json.loads((D/'score/orchestration.json').read_text())['chords']):
        scene.timeline_markers.new('%02d   '%(k+1)+name,frame=k*72+1)
def lens(c,s,n,caption,e,a,mm,stop=9.,shift=0.,ortho=0.):
    def xyz(q):return (X+q[0],q[1],L+q[2])
    ob=shop.camera(c,n,caption,xyz(e),xyz(a),mm,stop=stop,sy=shift)
    ob.data.clip_start=.004;ob.data.display_size=.046
    if ortho:
        ob.data.type='ORTHO';ob.data.ortho_scale=ortho;ob.data.dof.use_dof=False
    if not s.camera:s.camera=ob
    return ob
def console_cameras(c,s):
    lens(c,s,2121,'Bridge and desk',(-.175,73.436,1.392),(-1.687,74.465,.885),29.,7.1)
    lens(c,s,2122,'A0 to C8',(-1.132,73.926,.994),(-1.527,74.246,.733),44.,8.9)
    lens(c,s,2123,'Brass',(.122,73.217,1.558),(2.798,74.556,.781),24.3,7.1)
    lens(c,s,2124,'Reeds',(2.028,73.344,.758),(1.67,73.628,.399),31.,12.9)
    lens(c,s,2125,'From a player’s shoulder',(-1.487,73.744,1.261),(-1.481,74.604,1.001),24.2,9.8)
    lens(c,s,2126,'Upper strings',(-3.83,73.523,1.497),(-4.56,74.87,.752),34.,7.3)
    lens(c,s,2127,'Bar and beat',(-1.702,74.648,1.317),(-1.478,75.219,1.423),47.,7.2)
    lens(c,s,2128,'Inside the bow',(.117,73.031,1.671),(-.36,74.79,.836),13.8,9.2)
def table_cameras(c,s):
    lens(c,s,2130,'Rehearsal model',(1.994,64.758,7.334),(0,74.331,.839),28.,ortho=13.48)
    lens(c,s,2131,'Apron section • fifteen places',(0,74.269,9.8),(0,74.27,.786),24.,ortho=13.13)
    lens(c,s,2132,'Conductor at the keyboard',(-.505,72.093,1.771),(-1.999,74.163,.752),32.,7.2)
    lens(c,s,2133,'Along the curve',(4.403,71.203,2.265),(-1.271,74.413,.788),27.3,7.1)
    lens(c,s,2134,'Violin case',(-.888,72.781,.647),(-1.364,73.256,.147),26.,10.1)
    lens(c,s,2135,'Sheet music',(-1.283,73.636,1.366),(-1.547,74.621,.953),44.2,7.47)
def build():
    load(E/'Orchestra.blend')
    full,raised,empty=sorted(bpy.data.scenes,key=lambda s:s.name)
    assert len(bpy.data.sounds)==1
    sound=bpy.data.sounds[0]
    room=shop.configure(bpy.data.scenes.new('04    Half pit   •   under the apron'))
    bench=shop.configure(bpy.data.scenes.new('05    Cutaway   •   fifteen stations'))
    room.world=raised.world
    for c in list(raised.collection.children):
        if not c.name.startswith('42 '):room.collection.children.link(c)
    bpy.context.window.scene=room
    masters=arrange();cutaway()
    shop.finishes.PALETTE.update(shop.interiors.PALETTE)
    shop.finishes.PALETTE.update(westend.PALETTE)
    cols=g.compile_scene(shop.interiors.material)
    for tag in (APRON,MUSIC,'86    Repeater',DECK):
        bench.collection.children.link(cols[(tag,)])
    room.collection.children.unlink(cols[(DECK,)])
    # An open top and front in scene 05 allow overhead inspection.
    # The opaque face curtain originally built for rows A/B stays in 04.
    lamps=shop.coll(room,'87    Half orchestra • desk lights')
    bench.collection.children.link(lamps)
    overhead=shop.coll(room,'88    Soffit return')
    for name,p,w,x,y,t,c,gp in api.AREAS:
        lx=bpy.data.lights.new(name,'AREA');lx.color=c;lx.shape='RECTANGLE';lx.size=x;lx.size_y=y;lx.energy=w
        ob=bpy.data.objects.new(name,lx)
        (overhead if gp.startswith(ROOM)else lamps).objects.link(ob);shop.look(ob,p,t)
    amb=shop.coll(bench,'89    Section • soft boxes')
    for u,w,z,energy,hue in ((-3.2,70.037,5.337,328.,(1.,.714,.479)),(.0,76.33,4.215,271.,(.727,.779,1.)),(4.217,72.469,4.231,207.,(1.,.871,.79))):
        lx=bpy.data.lights.new('Section • wash','AREA');lx.shape='RECTANGLE';lx.size=4.72;lx.size_y=2.616;lx.energy=energy;lx.color=hue
        ob=bpy.data.objects.new(lx.name,lx);amb.objects.link(ob);shop.look(ob,(X+u,w,L+z),(X+u*.681,74.294,L+.774))
    bench.world=room.world.copy();bench.world.name='The notes • cutaway'
    back=bench.world.node_tree.nodes['Background']
    back.inputs[0].default_value=(.176,.204,.251,1.)
    back.inputs[1].default_value=.092
    bench.render.resolution_y=1120
    console_cameras(shop.coll(room,'90    Under the apron • lenses'),room)
    table_cameras(shop.coll(bench,'91    Half pit • lenses'),bench)
    bind={key(m):m for m in masters}
    for o in list(room.objects):
        if o.name in bind:
            m=bind[o.name]
            o['MIDI']=m;o['Stroke angle rad']=swing(m);o['Balance rail mm']=1000*AXIS
    parts={o['MIDI']:o for o in room.objects if 'MIDI'in o}
    assert len(parts)==88
    for m,notes,q in tracks():
        ob=parts[m];ob['Attacks']=len(notes)
        if len(q):fastcurves.curves(ob,q[:,0],{('rotation_euler',0):q[:,1]},'Stage piano • '+ob.name)
    indicator.animate(cols[('86    Repeater',)])
    for s in (room,bench):
        s['Piano attacks']=sum(len(a)for m,a,v in tracks());s['Pitch references']=88
        s['Layout']='Half orchestra • 15 stations. Inferred staging, furniture and working heights.'
        s['Tempo']=80.;s['Metre']='4/4'
        link(sound,s)
    for sound in list(bpy.data.sounds):
        if not sound.users:bpy.data.sounds.remove(sound)
    bpy.context.window.scene=bench
    for sc in bpy.data.screens:
        for area in sc.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.region_3d.view_distance=7.42;sp.region_3d.view_location=(X,74.156,L+.763)
            sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
            sp.shading.light='STUDIO';sp.clip_start=.003
    bpy.data.texts.new('01   Half orchestra.txt').write(
      'BLOOMSBURY THEATRE    /    UNDER THE APRON       •       PROJECT UCL\n\n'
      '05   Cutaway. The front, stage deck and overhead battens are removed for study.\n'
      '04   In position beneath the stage. Both rows A/B retained in the house.\n'
      'Choose a camera in collections 90 and 91. Play either timeline to hear Borrowed Light.\n'
      'The reduced orchestra has fourteen chairs and a keyboard bench for the director.\n'
      'Look for the 88 note objects under 82. The six cue screens count bars and beats.\n'
      'Only the approximate capacity and below-stage location follow the producer guide.\n'
      'The fit-out, furniture, heights and staging are imagined. No operating instructions.\n'
      'Scenes 01–03 are the original orchestra, house and empty changeover.\n')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TEMP),compress=True)
def unblocked(scene):
    # Exclude the musicians themselves when checking the sight screen.
    verts=[];polys=[];tok=[]
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render:continue
        if not (o.get('Platform 2') or any(c.name.startswith(('01 Concrete','03 Lift 1','04 Lift 1','06 Front two rows','Plate over steps','28 Stage','9.13 metre proscenium','House stage','Stage floor'))for c in o.users_collection)):continue
        ix=len(verts);verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        for p in o.data.polygons:
            polys.append([ix+x for x in p.vertices]);tok.append(o.name)
    tree=BVHTree.FromPolygons(verts,polys)
    players=[Vector((o.location.x,o.location.y,L+1.252))for o in scene.objects if o.instance_collection and o.name.startswith((desk.CHAIR,desk.SEAT))]
    audience=[o.location+Vector((0,0,1.164))for o in scene.objects if o.instance_collection and 'WE folding 'in o.name]
    onstage=[Vector((X+x,y,H+1.616))for x in np.linspace(-4.41,4.41,21)for y in (73.672,74.773,76.822,79.593)]
    onstage=[e for e in onstage if e.y>pit.arc1(e.x-X)+.06]
    assert len(audience)==545 and len(players)==15
    def test(eyes):
        reveal=[];blockers=Counter()
        for p in eyes:
            for aim in players:
                v=aim-p;d=v.length
                hit,n,i,z=tree.ray_cast(p,v.normalized(),d-.004)
                if hit is None:reveal.append((list(p),list(aim)))
                else:blockers[tok[i]]+=1
        return dict(rays=len(players)*len(eyes),eyes=len(eyes),visible=len(reveal),
           hits=blockers.most_common(8),examples=reveal[:3])
    return dict(audience=test(audience),stage=test(onstage),polygons=len(polys))
def check():
    full,raised,empty,room,bench=sorted(bpy.data.scenes,key=lambda s:s.name)
    places=[pit_release.seats(s)for s in (full,raised,empty,room,bench)]
    assert places==[497,545,497,545,0]
    for s in [room,bench]:
        assert s.frame_end==1440 and s.render.fps==24
        clip=list(s.sequence_editor.strips)[0]
        assert clip.sound.packed_file and clip.frame_final_duration==1440
    assert not bpy.data.libraries
    assert bench.camera['seat']==2130 and room.camera['seat']==2121
    bpy.context.window.scene=room;room.frame_set(1)
    cover=unblocked(room);print('Rays',cover,flush=True)
    assert cover['audience']['visible']==0 and cover['stage']['visible']==0
    notes={o['MIDI']:o for o in room.objects if 'MIDI'in o}
    lit={o['Trigger']:o for o in room.objects if 'Trigger'in o}
    assert len(notes)==88 and len(lit)==len(indicator.PARTS)
    shifts=[];error=[]
    bpy.context.window.scene=bench
    for m,n,q in tracks():
        for fr,ang in q[3::11]:
            bench.frame_set(int(fr),subframe=fr%1)
            actual=notes[m].rotation_euler.x
            error.append(abs(ang-actual))
            shifts.append((AXIS+(.0904 if m in BLACK else .1459))*1000*sin(actual))
    for t in range(80):
        for f in (1,18):
            bench.frame_set(t*18+f)
            assert all(o.hide_render==bool(1-bit(k,t))for k,o in lit.items()),t
    assert len(error)==198 and max(error)<5e-6 and min(shifts)>5.9 and max(shifts)<9.
    bench.frame_set(1)
    return dict(seats=places,rays=cover,keys=len(notes),attacks=len(error),
        motion_error_rad=float(max(error)),stroke_mm=[min(shifts),max(shifts)],clock_switches=len(lit),clock_frames_tested=160,
        views=[o['seat']for s in (room,bench)for o in s.objects if 'seat'in o],
        score='Borrowed Light',duration_s=60,objects=len(bpy.data.objects),bpy=bpy.app.version_string)
def prove(views,width,spp,metal,tag):
    room,bench=sorted(bpy.data.scenes,key=lambda s:s.name)[-2:]
    for s in (room,bench):
        cams={o['seat']:o for o in s.objects if 'seat'in o};ns=[v for v in views if v in cams]
        if not ns:continue
        bpy.context.window.scene=s
        for n in ns:
            options=argparse.Namespace(metal=metal,threads=3,ev=.08,width=width,aspect=(2.41 if n in (2130,2131)else 1.92),frame=143,view=[n],spp=spp,reel=False,tag=tag)
            shop.test_render(s,cams,options)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--build',action='store_true');a.add_argument('--images',type=int,nargs='+',default=[])
    a.add_argument('--width',type=int,default=936);a.add_argument('--spp',type=int,default=7)
    a.add_argument('--metal',action='store_true');a.add_argument('--tag',default='ApronA')
    args=a.parse_args()
    if args.build:build()
    load(TEMP if args.build else OUT)
    v=check()
    if args.build:TEMP.replace(OUT)
    v['sha256']=hashlib.sha256(OUT.read_bytes()).hexdigest()
    (F/'verified.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print('Verified',v,flush=True)
    if args.images:prove(args.images,args.width,args.spp,args.metal,args.tag)
