"""Editable 24 Hz perspective cameras and two small independent location sheets.
The overview is deliberately a plan under the routes. Each camera imports
at the master coordinates, without geometry, text, external fonts or drivers.
Run with the project Python+bpy distribution. See Rebuild.md.
"""
from pathlib import Path
import json,sys,math,time,hashlib,argparse
import numpy as np
D=Path(__file__).resolve().parents[1];V=D/'viewer'
sys.path[:0]=[str(V),str(D)]
import journeys as J
from fastcurves import curves
OUT=D.parent/'17_Exports/London/Workshop'
FILE=OUT/'Walking Cameras.blend'
REPORT=D/'logs/WalkCamera.json'
WEST='UCL_014'
PLAN=D/'proofs'/'walks'
SETS=(('Bloomsbury',3007,'West',WEST),('Stratford',3201,'East','UCL_East_002'))
SITES={
 'West':('Bloomsbury','Theatre to Newsam',('Bloomsbury Theatre','Student Centre','Institute of Archaeology','20 Bedford Way','Newsam Library')),
 'East':('Stratford','Across the river',('Waterworks River','Marshgate','One Pool Street'))}
COLORS=dict(paper='F3F1E8',ground='EBE8DD',park='C6D6BC',water='A3C9D1',block='D4D0C6',
 campus='8FACA6',court='E0E6D9',road='FFFEFA',street='FDFCF8',path='F6F5EF',muted='77958F',
 route='D54B2A',ink='14383A',quiet='486667',white='FFFFFD',rule='C9D2C4',ochre='BE5328')
def linear(a):return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
def color(c):
    a=COLORS[c]
    return tuple(linear(int(a[i:i+2],16)/255.)for i in (0,2,4))+(1.,)
def setdir(city,name):
    work=V/'build'/WEST
    scene=work/'bloomsbury'if name=='West'else V/'build/east'
    return scene,work/'Journeys'/city
def add_collection(parent,name):
    import bpy
    c=bpy.data.collections.new(name);parent.children.link(c);return c
def attach(col,name,data,material=None):
    import bpy
    ob=bpy.data.objects.new(name,data)
    if material:
        data.materials.append(material)
        ob.color=material.diffuse_color
    col.objects.link(ob);return ob
def emission(k):
    import bpy
    m=bpy.data.materials.new('Sheet / '+k);m.use_nodes=True;m.diffuse_color=color(k)
    nodes=m.node_tree.nodes;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial')
    emit=nodes.new('ShaderNodeEmission');emit.inputs[0].default_value=color(k)
    m.node_tree.links.new(emit.outputs[0],out.inputs['Surface'])
    return m
def paths(data,place,legs):
    # Horizontal sensor fit fills the 16:9 field. Invert basis analytically
    # so city-scale translations never reduce rotation accuracy.
    import bpy
    from mathutils import Matrix
    raw=np.fromfile(place,'<f4').reshape(-1,36)
    n=len(raw);a=raw[:,:16].astype(float).reshape(n,4,4).transpose(0,2,1)
    x=J.unit(a[:,0,:3]);p=J.unit(a[:,3,:3])
    y=J.unit(np.cross(x,p));x=J.unit(np.cross(p,y))
    basis=np.stack((x,y,-p),2)
    rot=np.array([tuple(Matrix(q.tolist()).to_quaternion())for q in basis])
    signs=np.r_[1.,np.cumprod(np.where(J.dot(rot[:-1],rot[1:])<0.,-1.,1.))]
    rot*=signs[:,None]
    lens=18.*J.norm(a[:,0,:3])
    assert np.max(np.abs(J.norm(a[:,1,:3])/J.norm(a[:,0,:3])-16/9))<.0001
    key=data['key'];name='Walk %d · '%key+data['en'][:44]
    cam=bpy.data.cameras.new(name);cam.type='PERSP';cam.sensor_fit='HORIZONTAL'
    cam.sensor_width=36.;cam.clip_start=.041;cam.clip_end=4500.;cam.display_size=.52
    cam.lens=float(lens[0]);cam.dof.use_dof=False
    ob=attach(legs,name,cam);ob.rotation_mode='QUATERNION';ob.show_name=False
    ob['Journey']=key;ob['Title']=data['cn'];ob['Original walks']=' → '.join(map(str,data['legs']))
    ob['Frames']=n;ob['Metres']=data['length'];ob['Timing']='24 fps · 1-based frame numbering'
    ob['Turns']=json.dumps([[q['start']+1,q['stop']+1]for q in data['turns']])
    ob['Source path']=data['sha256'];ob['Master']=legs['Master'];ob['Campus']=legs['Campus']
    frames=np.arange(1,n+1,dtype='f4')
    curves(ob,frames,dict(location=raw[:,32:35],rotation_quaternion=rot))
    if np.ptp(lens)>.0005:curves(cam,frames,dict(lens=lens))
    ob.asset_mark()
    ob.asset_data.description=f"{data['cn']}  ·  {data['length']:.1f} m  ·  {n/24:.1f} s · 24 fps"
    ob.asset_data.tags.new(legs['Campus']);ob.asset_data.tags.new("Walk")
    return ob,raw
def poly(col,what,polys,z,m):
    import bpy
    v=[];f=[]
    for pp in polys:
        p=[]
        for x in pp:
            a=(float(x[0]),float(x[1]),z)
            if not p or p[-1]!=a:p.append(a)
        if len(p)>1 and p[-1]==p[0]:p.pop()
        if len(p)<3:continue
        a=sum(c[0]*b[1]-c[1]*b[0]for c,b in zip(p,p[1:]+p[:1]))
        if abs(a)<1e-9:continue
        if a<0:p=p[::-1]
        f.append(tuple(range(len(v),len(v)+len(p))));v+=p
    if not f:return
    mesh=bpy.data.meshes.new(what);mesh.from_pydata(v,[],f);mesh.update()
    return attach(col,what,mesh,m)
def strokes(col,what,coords,r,m,cyclic=False):
    import bpy
    c=bpy.data.curves.new(what,'CURVE');c.dimensions='3D';c.resolution_u=1
    c.bevel_resolution=0;c.bevel_depth=r;c.use_fill_caps=True
    for p in coords:
        if len(p)<2:continue
        s=c.splines.new('POLY');s.points.add(len(p)-1)
        s.points.foreach_set('co',np.column_stack([p,np.ones(len(p))]).astype('f4').ravel())
        s.use_cyclic_u=cyclic
    return attach(col,what,c,m)
def circle(pos,r,n=48):
    t=np.arange(n)*math.tau/n
    return np.asarray(pos)+np.column_stack([np.cos(t),np.sin(t)])*r
def sheet(scene,guide,index,walks,focus,region,swatch,font):
    import bpy
    edition,tag,names=SITES[region]
    trace=index[str(focus)]
    course=walks[focus][:,32:35].astype(float)
    a=math.radians(guide['bearing']);c,s=math.cos(a),math.sin(a);rot=np.array([[c,s],[-s,c]])
    p=course[:,:2]@rot.T
    metres=max(np.ptp(p[:,0])/850,np.ptp(p[:,1])/645)
    mid=(np.max(p,axis=0)+np.min(p,axis=0))*.5
    def world(x,y):return (mid+np.array([x-1063.,y-459.])*metres)@rot
    def page(v):return (v@rot.T-mid)/metres+np.array([1063.,459.])
    def rect(x,y,w,h):return [world(u,v)for u,v in ((x,y),(x+w,y),(x+w,y+h),(x,y+h))]
    root=add_collection(scene.collection,region+' / 02  Plan and key')
    root['Attribution']=guide['attribution'];root['Map terms']=guide['licence']
    cart=add_collection(root,region+' / Location plan')
    seq=add_collection(root,region+' / Walking lines')
    text=add_collection(root,region+' / Lettering')
    def txt(x,y,size,value,ink='ink',align='LEFT'):
        data=bpy.data.curves.new(value[:42],'FONT');data.body=value;data.font=font
        data.size=metres*size;data.align_x=align;data.align_y='CENTER'
        obj=attach(text,value[:55],data,swatch[ink]);obj.location=(*world(x,y),77.);obj.rotation_euler.z=a
        return obj
    def bar(x,y,w,h,ink,z=74.):poly(text,ink+' bar',[rect(x,y,w,h)],z,swatch[ink])
    poly(cart,'Paper',[rect(-30,-30,1660,960)],-23.,swatch['ground'])
    # The plan stays below all basement trajectories. The centre lines
    # themselves keep their real XYZ values in the two local master spaces.
    for i,key in enumerate(['park','block','campus','court','path','street','road','water']):
        z=-22+i*1.25;rows=[]
        for shape in guide['layers'][key]:
            v=np.asarray(shape).reshape(-1,2);uv=page(v)
            if not len(v)or uv[:,0].max()<495 or uv[:,0].min()>1630 or uv[:,1].max()<-20 or uv[:,1].min()>920:continue
            rows.append(v)
        if not rows:continue
        if key in ('road','street','path'):
            line=[np.column_stack((v,np.full(len(v),z)))for v in rows]
            strokes(cart,region+' / '+key,line,dict(road=3.5,street=2.,path=.7)[key]*metres,swatch[key])
        else:poly(cart,region+' / '+key,rows,z,swatch[key])
    if region=='East':
        # The mapped Thornton deck is a polygon in the street layer.
        # Its paved surface crosses over the water, following the contour.
        outlines=[]
        for path in guide['layers']['street']:
            v=np.asarray(path).reshape(-1,2)
            if len(v)>10 and v[:,0].min()<-38 and v[:,0].max()>40 and np.any(J.norm(v-[23.1,12.8])<.2):
                outlines.append(v)
        assert len(outlines)==1
        poly(cart,'Thornton Bridge / deck',outlines,-11,swatch['street'])
        strokes(cart,'Thornton Bridge / edge',[np.column_stack([v,np.full(len(v),-10.)])for v in outlines],
                .95*metres,swatch['block'],True)
        txt(*page(np.array([3.,.2])),19,'Thornton Bridge','quiet','CENTER').rotation_euler.z+=math.radians(20.5)
        txt(*page(np.array([29.,-49.])),23,'Waterworks River','quiet','CENTER').rotation_euler.z-=math.radians(71.)
    else:
        for centre,label in [((147.,137.5),'Gordon Square'),((147.,292.),'Tavistock Square'),((280.,148.),'Woburn Square')]:
            x,y=page(np.array(centre))
            words=txt(x,y,18,label,'quiet','CENTER')
            words.rotation_euler.z-=math.radians(55.7)
    # All 33 lines can be exposed independently in the Outliner.
    # Keeping the overview limited to one avoids painting over overlapping legs.
    other=add_collection(root,region+' / Other lines (hidden)')
    other.hide_render=other.hide_viewport=True
    for k,raw in walks.items():
        show=k==focus;xyz=raw[:,32:35]
        # Avoid coincident samples during the pan and resolve the bevel
        # using at most one point per fourth of a metre on straight links.
        select=np.r_[0,np.where(np.linalg.norm(np.diff(xyz,axis=0),axis=1)>1e-5)[0]+1]
        line=xyz[select]
        marks=np.r_[0.,np.cumsum(J.norm(np.diff(line,axis=0)))]
        ids=np.unique(np.r_[np.searchsorted(marks,np.arange(0,marks[-1],.14)),len(line)-1])
        ob=strokes(seq if show else other,'Line %d'%k,[line[ids]],(3.6 if show else 1.3)*metres,
                   swatch['route'if show else'muted'])
        ob['Journey']=k;ob['Metres']=index[str(k)]['length']
    def spot(x,y,r,paint,z):
        poly(text,paint+' disc',[circle(world(x,y),r*metres)],z,swatch[paint])
    def duration(frame):return '%02d:%02d'%(frame//24//60,frame//24%60)
    bar(-20,-20,534,950,'paper');bar(512,0,2,900,'rule')
    bar(53,815,33,5,'route',75.)
    txt(99,818,18,'UCL    /    LONDON     +     FIELD WALKS','quiet')
    txt(50,720,74,edition)
    txt(54,653,31,tag,'quiet')
    bar(54,602,400,1.5,'rule')
    txt(54,569,18,'STOPS','quiet');txt(456,569,18,'MIN   SEC','quiet','RIGHT')
    stations=[0]+[q['start']for q in trace['turns']]+[len(course)-1]
    assert len(stations)==len(names)
    for i,(station,label)in enumerate(zip(stations,names)):
        x,y=page(course[station,:2])
        tint='ink'if i not in [0,len(names)-1]else'route'
        spot(x,y,21,'white',65.);spot(x,y,17,tint,68.)
        txt(x,y+.8,23,str(i+1),'white','CENTER')
        h=509-58*i;spot(69,h,15,tint,75.)
        txt(69,h+.5,20,str(i+1),'white','CENTER')
        txt(101,h,23,label);txt(456,h,21,duration(station),'quiet','RIGHT')
    bar(54,199,400,1.5,'rule')
    txt(54,154,18,'CAMERA','quiet');txt(223,154,18,'LENGTH','quiet')
    txt(456,154,18,'RATE','quiet','RIGHT')
    txt(54,106,31,str(focus));txt(223,106,31,'%.0f m'%trace['length']);txt(456,106,31,'24 fps','ink','RIGHT')
    bar(566,794,265,48,'paper')
    txt(587,818,19,'%02d   /   %02d      WALKING ATLAS'%(1 if region=='West'else 2,2))
    # The guide's +Y bearing determines true north, not magnetic north.
    spot(1515,812,44,'paper',74.)
    poly(text,'North',[np.array([world(*p)for p in [(1515,842),(1501,806),(1515,813),(1529,806)]])],75.,swatch['ink'])
    txt(1515,793,23,'N','ink','CENTER')
    scale=50 if region=='West'else 20
    length=scale/metres
    bar(566,46,length+102,52,'paper')
    bar(584,70,length,3,'ink',75.)
    for x in [584,584+length]:bar(x,68,2,11,'ink',75.)
    txt(602+length,72,20,'%d m'%scale)
    bar(1146,46,405,52,'paper')
    txt(1348,72,18,guide['attribution'],'quiet','CENTER')
    camera=bpy.data.cameras.new('Walking atlas / '+edition);camera.type='ORTHO'
    camera.ortho_scale=1600.*metres;camera.clip_end=4000.;camera.display_size=3.
    ob=attach(root,camera.name,camera);ob.location=(*world(800,450),1200.);ob.rotation_euler.z=a
    scene.camera=ob;scene.frame_start=1;scene.frame_end=len(course);scene.frame_set(1)
    for i,k in enumerate(stations):scene.timeline_markers.new(names[i],frame=k+1)
    scene['Focus']=focus;scene['Sample time']='24 fps';scene['Walking cameras']=len(walks)
    scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.cycles.samples=10;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=False
    scene.cycles.max_bounces=0;scene.render.fps=24;scene.render.fps_base=1
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=3840;scene.render.resolution_y=2160;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.filepath='//'+edition+' plan.png'
def orientation(scene):
    for screen in __import__('bpy').data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            slot=area.spaces.active
            slot.overlay.show_overlays=False;slot.clip_start=.035;slot.clip_end=4600
            slot.shading.type='SOLID';slot.shading.light='FLAT';slot.shading.color_type='MATERIAL'
            slot.shading.show_shadows=False;slot.shading.show_cavity=False;slot.shading.show_specular_highlight=False
            slot.region_3d.view_perspective='CAMERA';slot.region_3d.view_camera_zoom=1
def instructions(index):
    import bpy
    intro="""WALKING CAMERAS    /    UCL LONDON

The two scenes are location plans. Use the scene selector to switch cities.
The perspective cameras are assets in the 01 collections. The buildings
remain in UCL_014.blend (west) and UCL_East_002.blend (east).

To film inside the model, first open its matching master. Use File > Append,
open Walking Cameras.blend > Object, then append ONE Walk camera by number.
Set it as the active camera. Set the frame range from 1 to the camera's
Frames property and use 24 fps with a 16:9 output. The supplied install_walks.py
can do these steps in the Text Editor. It never saves over the master.
Keep the original coordinates. The camera is already in place.

这两张定位图用于选线。要沿路线看建筑，请先打开对应主场景。
用 文件 > 追加 > Walking Cameras.blend > Object 追加所选 Walk 相机。
在自定义属性中读取 Frames，设为帧末和活动相机，使用 24 fps、16:9 画幅。
也可在文字编辑器中打开同目录下的 install_walks.py，填入编号，运行一次。
它只操作当前打开场景，不保存主文件。

Location plan data © OpenStreetMap contributors, ODbL 1.0
https://www.openstreetmap.org/copyright
Map font DM Sans, SIL OFL. See the packed text OFL.txt.
The authored camera motion is not a field measurement or an access guide.

"""
    bpy.data.texts.new('00 · Read me').write(intro.replace('UCL_014',WEST)+'\n'.join(index))
    bpy.data.texts.new('OFL.txt').write((D/'data/type/OFL.txt').read_text())
    bpy.data.texts.new('install_walks.py').write((D/'tools/install_walks.py').read_text())
def assemble(file):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.use_global_undo=False
    font=bpy.data.fonts.load(str(D/'data/type/DM_Sans.ttf'));font.pack()
    swatch={k:emission(k)for k in COLORS}
    index=[]
    for i,(city,focus,region,master)in enumerate(SETS):
        scene=bpy.data.scenes.new(city)if i else bpy.context.scene
        scene.name=city
        legs=add_collection(scene.collection,region+' / 01  Walking cameras')
        legs['Campus']=city;legs['Master']=master
        src,folder=setdir(city,region)
        records=J.validate_folder(src,folder)['journeys']
        guide=J.load(src/'guide3.json');walks={}
        index+=['',city.upper()+'     /     '+master,'']
        for row in records:
            k=row['key'];ob,raw=paths(row,folder/f'journey-{k}.ucl',legs)
            walks[k]=raw
            index.append('%d    %5d f  ·  %7.2f m     %s     %s'%(k,len(raw),row['length'],row['cn'],row['en']))
        sheet(scene,guide,{str(q['key']):q for q in records},walks,focus,region,swatch,font)
        print(city,len(records),len(scene.objects))
    orientation(bpy.context.scene);instructions(index)
    assert len(bpy.data.cameras)==35
    file.parent.mkdir(exist_ok=True,parents=True)
    assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)

def unpack(block,n):
    ad=block.animation_data;out={}
    strip=ad.action.layers[0].strips[0]
    for curve in strip.channelbag(ad.action_slot).fcurves:
        pair=np.empty((n,2),'f4')
        assert len(curve.keyframe_points)==n
        curve.keyframe_points.foreach_get('co',pair.ravel())
        assert np.all(pair[:,0]==np.arange(1,n+1))
        assert curve.keyframe_points[0].interpolation=='LINEAR'
        out[(curve.data_path,curve.array_index)]=pair[:,1].astype('f8')
    return out

def check(file,width,only=None):
    import bpy
    from scipy.spatial.transform import Rotation
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    assert len(bpy.data.cameras)==35 and len(bpy.data.scenes)==2
    assert all(font.packed_file for font in bpy.data.fonts if font.filepath and font.filepath!='<builtin>')
    summary=dict(sha256=J.sha(file),cameras=[],plans=[],samples=0,tests=0)
    for city,focus,region,master in SETS:
        scene=bpy.data.scenes[city];src,folder=setdir(city,region)
        if bpy.context.window:bpy.context.window.scene=scene
        bpy.context.view_layer.update()
        group=scene.collection.children[region+' / 01  Walking cameras']
        records=J.validate_folder(src,folder)['journeys']
        assert len(group.objects)==len(records) and scene.render.fps==24
        assert scene.camera.data.type=='ORTHO'and scene['Focus']==focus
        for d in records:
            k=d['key'];o=next(o for o in group.objects if o['Journey']==k)
            n=d['frames'];assert n==o['Frames']and o['Source path']==d['sha256']and o.asset_data
            raw=np.fromfile(folder/f'journey-{k}.ucl','<f4').reshape(n,36)
            a=raw[:,:16].astype(float).reshape(n,4,4).transpose(0,2,1)
            data=unpack(o,n)
            xyz=np.stack([data['location',j]for j in range(3)],axis=1)
            q=np.stack([data['rotation_quaternion',j]for j in [1,2,3,0]],axis=1)
            assert J.dot(q[1:],q[:-1]).min()>.98
            matrix=Rotation.from_quat(q).as_matrix()
            lens=unpack(o.data,n)['lens',0] if o.data.animation_data else o.data.lens
            ep=float(J.norm(xyz-raw[:,32:35]).max())
            ef=float(J.norm(-matrix[:,:,2]-J.unit(a[:,3,:3])).max())
            er=float(J.norm(matrix[:,:,0]-J.unit(a[:,0,:3])).max())
            el=float(np.max(np.abs(lens-18.*J.norm(a[:,0,:3]))))
            assert ep<.0001 and max(ef,er)<.00004 and el<.0006,(k,ep,ef,er,el)
            ids={0,n//2,n-1}
            for turn in d['turns']:ids.update((turn['start'],(turn['start']+turn['stop'])//2,turn['stop']))
            for j in sorted(ids):
                scene.frame_set(j+1)
                M=np.array(o.matrix_world)
                assert np.max(np.abs(M[:3,:3]-matrix[j]))<5e-6 and J.norm(M[:3,3]-xyz[j])<.0001,(k,j,M.tolist(),matrix[j].tolist(),xyz[j].tolist())
                assert abs(o.data.lens-18.*J.norm(a[j,0,:3]))<.0006
            summary['samples']+=n;summary['tests']+=len(ids)
            summary['cameras'].append(dict(key=k,frames=n,metres=d['length'],position_m=ep,forward=ef,right=er,lens_mm=el))
        print(city,'valid',summary['samples'],summary['tests'])
        scene.frame_set(1)
        if width:
            dest=PLAN/(city+('-4K'if width==3840 else'-draft')+'.png')
            dest.parent.mkdir(exist_ok=True,parents=True)
            scene.render.filepath=str(dest);scene.render.resolution_x=width;scene.render.resolution_y=width//16*9
            if not only or city==only:
                assert 'FINISHED'in bpy.ops.render.render(scene=scene.name,write_still=True)
            summary['plans'].append(dict(name=dest.name,sha256=J.sha(dest)))
    return summary

def test_import(file):
    import bpy,install_walks
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    for key,master in [(3013 if WEST in ('UCL_015','UCL_016') else 3001,WEST),(3201,'UCL_East_002')]:
        for _ in range(2):ob=install_walks.install(key,file,s,master)
        assert s.camera==ob and s.frame_end==ob['Frames']and ob.data.sensor_fit=='HORIZONTAL'
        assert len([a for a in s.objects if a.get('Journey')==key])==1
        pos=ob.location.copy();s.frame_set(s.frame_end)
        assert (ob.location-pos).length>1
    try:install_walks.install(3201,file,s,WEST)
    except ValueError:pass
    else:raise AssertionError('Eastern route accepted by western scene')
    assert len(bpy.data.objects)==2 and not bpy.data.meshes and not bpy.data.fonts.get('DM Sans')
    return True

def handbook(out):
    rows=['# UCL London　步行相机','',
          '[打开相机库](<Walking Cameras.blend>)　[打开追加脚本](install_walks.py)　[漫游导览](../../../20_London/viewer/guide3.md)','',
          '第一次建议选 **3001**。从 Gordon Street 到剧院乐池约 40 秒，中间会停下转身。**3007** 可以横穿 Bloomsbury 前往 Newsam。两校区分别使用各自的米制坐标。','',
          '## 在 Blender 中使用','',
          '1. 打开对应校区主工程的工作副本，并在文件名里保留工程编号。主校区用 UCL_014，东校区用 UCL_East_002。',
          '2. 在文字编辑器里打开与相机库同目录的安装脚本。把开头的 JOURNEY 改为表中的编号，运行一次。脚本追加一台本地相机和动画，设置帧区间、活动相机、16∶9 画幅和 24 fps，不写入磁盘。已有同号相机时重复使用，保留用户修改。',
          '3. 也可用 文件 → 追加 → Walking Cameras.blend → Object 选择一台 Walk 相机。在原坐标把它设成活动相机，帧范围从 1 到表中最后一帧。不要移动相机到 3D 游标。',
          '4. 用数字键盘 0 切到相机视角，先用实体预览。移动轨迹、四元数和两校区可能变化的焦距都是真实关键帧。若要剪切，请先复制动作。建筑、光、人物和天气由主工程单独控制，长路线不会延长原有演员表演。',
          '','相机库本身只含轨迹和两张定位图。切换场景可看另一校区。图例中时间按正常速度下的分、秒向下取整。橙线保留了三维高度，平面图把不同楼层投影到一起。导览路线包含推定的室内和过渡空间，仅供体验模型。','',
          '## 在 UCL London 3.7 中使用','',
          '按 G 搜索“联程”或表中编号，选中路线后按 ⌥回车播放。按住 Shift 为两倍速，按住 Option 为半速。J 和 K 向前后调整十秒。按 WASD 接管，抵达终点自动留在当地。','']
    for city,focus,region,master in SETS:
        src,folder=setdir(city,region)
        data=J.validate_folder(src,folder)
        rows+=['## '+city,'','[主工程](../../../10_Master_Scenes/'+master+'.blend)　[定位图](../../../20_London/proofs/walks/'+city+'-4K.png)','',
          '| 编号 | 行程 | 路长（米） | 分∶秒 | 最后一帧 | 原步道 |',
          '| ---: | --- | ---: | ---: | ---: | --- |']
        for a in data['journeys']:
            t=round(a['frames']/24)
            rows+=['| %s | %s · %s | %.1f | %d∶%02d | %d | %s |'%(a['key'],a['cn'],a['en'],a['length'],t//60,t%60,a['frames'],' → '.join(map(str,a['legs'])))]
        rows+=['']
    rows+=['表中时长四舍五入到秒。路长包含不同联程共用的路段。定位底图由模型导览图生成，采用 [OpenStreetMap 贡献者数据](https://www.openstreetmap.org/copyright)，遵循 ODbL 1.0。','']
    guide='\n'.join(rows)
    if WEST in ('UCL_015','UCL_016'):
        guide=guide.replace('UCL_014',WEST).replace('../../../','../../../../').replace('proofs/walks/','proofs/walks/'+WEST[-3:]+'/')
    (out/'Walking Cameras.md').write_text(guide,encoding='utf8')

def main():
    global OUT,FILE,REPORT,SETS,WEST,PLAN
    import shutil
    cli=argparse.ArgumentParser()
    cli.add_argument('--verify',action='store_true')
    cli.add_argument('--edition',choices=['UCL_014','UCL_015','UCL_016'],default='UCL_014')
    cli.add_argument('--sheet-px',type=int,choices=[0,1280,1600,3840],default=1280)
    cli.add_argument('--only',choices=['Bloomsbury','Stratford'],help='Redraw one of the existing two plan images')
    opts=cli.parse_args()
    if opts.edition in ('UCL_015','UCL_016'):
        WEST=opts.edition;OUT=OUT/WEST[-3:];OUT.mkdir(parents=True,exist_ok=True)
        SETS=((*SETS[0][:3],WEST),SETS[1])
        REPORT=D/('logs/WalkCamera'+WEST[-2:]+'.json');FILE=OUT/FILE.name;PLAN=PLAN/WEST[-3:]
    temp=FILE.with_name('.Walking Cameras.pending.blend')if not opts.verify else FILE
    if not opts.verify:assemble(temp)
    report=check(temp,opts.sheet_px,opts.only)
    report['linked']=test_import(temp)
    if not opts.verify:
        temp.replace(FILE)
        shutil.copy2(D/'tools/install_walks.py',OUT/'install_walks.py')
        handbook(OUT)
    assert J.sha(OUT/'install_walks.py')==J.sha(D/'tools/install_walks.py')
    J.save(REPORT,report)
    print('Passed',report['samples'],report['tests'],len(report['cameras']),report['sha256'])
if __name__=='__main__':main()
