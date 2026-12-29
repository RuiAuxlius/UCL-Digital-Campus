"""Export evaluated Blender meshes and animation to a compact scene for motion.mm.
The viewer reads one unmodified geometry snapshot, deduplicating collection instances.
Camera animation is live. All surface colours are linear RGB.
"""
from pathlib import Path
import argparse, struct, os, sys, time, json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
if '--' in sys.argv:sys.argv=[sys.argv[0]]+sys.argv[sys.argv.index('--')+1:]
parser=argparse.ArgumentParser()
parser.add_argument('source',help='Blender file or stem in 10_Master_Scenes')
parser.add_argument('output',type=Path,help='Local binary cache directory')
parser.add_argument('--cam',type=int,default=11);parser.add_argument('--start',type=int,default=1)
parser.add_argument('--end',type=int,default=0)
parser.add_argument('--plates',help='Comma-separated cameras in order. Outputs one sample per camera')
parser.add_argument('--track-only',action='store_true')
parser.add_argument('--no-bevel',action='store_true',help='Skip optional micro-bevels in a temporary, unsaved scene')
parser.add_argument('--leaf-fraction',type=float,default=1.,help='Fraction of leaf polygons retained, deterministic')
args=parser.parse_args()
import bpy
from mathutils import Matrix,Quaternion,Euler,Vector
out=args.output.resolve();out.mkdir(exist_ok=True,parents=True)
src=Path(args.source)
if not src.exists():src=ROOT/'10_Master_Scenes'/(src.stem+'.blend')
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()))
s=bpy.context.scene
t0=time.perf_counter()
def log(*a):print('[%.2f]'%(time.perf_counter()-t0),*a,flush=True)
if args.no_bevel:
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type=='BEVEL' and m.width<.035:m.show_viewport=False
s.frame_set(args.start)
dg=bpy.context.evaluated_depsgraph_get()
def code(n):
    n=n.lower()
    if n.startswith(('paving','paver','cobble','york','flag','sett','sidewalk')):return 1
    if n.startswith(('glass','darkglass','window','skyglass')):return 2
    if n.startswith(('glow','lit','lamp','light','warm','bulb','emiss')):return 3
    if n.startswith(('leaf','leaves','hedge','foliage','shrub','fern','flower')):return 4
    if n.startswith(('grass','turf','lawn','moss')):return 5
    if n.startswith(('redbrick','brick','stockbrick','stock','terracotta','lodgebrick','greybrick')):return 6
    if n.startswith(('iron','lead','zinc','brass','black','copper','steel','metal','bronze','gold')):return 7
    if n.startswith('bark'):return 8
    if n.startswith(('asphalt','tarmac','road')):return 9
    if n.startswith(('step','granite','stair','kerb')):return 10
    if n.startswith(('slate','roof')):return 11
    if n.startswith(('water','wet','puddle')):return 12
    if n.startswith(('stone','pale','trim','soot','stucco','chalk','limestone','portland','mortar')):return 13
    return 0
def export_scene():
    groups={}
    for ins in dg.object_instances:
        ob=ins.object
        if ob.type not in ('MESH','FONT','CURVE','SURFACE') or ob.hide_render or not ins.show_self:continue
        if ins.is_instance and ins.parent and ins.parent.hide_render:continue
        slot=ob.active_material
        ob=ob.original
        key=(ob.as_pointer(),slot.as_pointer() if slot else 0)
        if key not in groups:groups[key]=(ob,[])
        groups[key][1].append(tuple(v for col in ins.matrix_world.transposed() for v in col))
    log('Evaluated meshes',len(groups),'placements',sum(len(g[1]) for g in groups.values()))
    names={};triangles=0;ngeom=0;unique=0
    with open(out/'scene.tmp','wb') as fp:
        fp.write(b'UCL444V1'+struct.pack('<II',0,0))
        for raw,placements in groups.values():
            ob=raw.evaluated_get(dg)
            mesh=ob.data if ob.type=='MESH' else ob.to_mesh()
            if not mesh or not len(mesh.polygons):continue
            mesh.calc_loop_triangles()
            count=len(mesh.vertices);tris=len(mesh.loop_triangles)
            if not tris:continue
            vertices=np.zeros((count,4),'f4')
            xs=np.empty(count*3,'f4');mesh.vertices.foreach_get('co',xs);vertices[:,:3]=xs.reshape(-1,3)
            if mesh.polygons[0].use_smooth:
                mesh.vertices.foreach_get('normal',xs)
                vertices.view('i1').reshape(-1,16)[:,12:15]=np.clip(np.rint(xs.reshape(-1,3)*127),-127,127).astype('i1')
            idx=np.empty(tris*3,dtype=np.int32);mesh.loop_triangles.foreach_get('vertices',idx);idx=idx.reshape((-1,3))
            xfm=np.array(placements,dtype='<f4')
            ma=ob.active_material
            key=ob.get('finish') or (ma.name.removeprefix('Model · ') if ma else 'none')
            tag=code(key);color=list(ma.diffuse_color[:3]) if ma else [.40,.39,.36]
            if tag==4 and args.leaf_fraction<1.0:
                pidx=np.empty(tris,dtype=np.int32);mesh.loop_triangles.foreach_get('polygon_index',pidx)
                mask=np.random.default_rng(5272).random(len(mesh.polygons))<args.leaf_fraction
                idx=idx[mask[pidx]]
                if not len(idx):continue
            # Project geometry is grouped by material. Font meshes inherit their object finish.
            meta=struct.pack('<4I4f',len(vertices),len(idx)*3,len(placements),0,*color,float(tag))
            fp.write(meta);vertices.tofile(fp);xfm.tofile(fp);idx.astype('<u4',copy=False).tofile(fp)
            fp.write(b'\0'*((-fp.tell())%16))
            unique+=len(idx);triangles+=len(idx)*len(placements);ngeom+=1
            names.setdefault(key,{'rgb':color,'code':tag,'triangles':0})['triangles']+=len(idx)*len(placements)
            if ob.type!='MESH':ob.to_mesh_clear()
        fp.seek(8);fp.write(struct.pack('<I',ngeom))
    os.replace(out/'scene.tmp',out/'scene.ucl')
    desc=dict(source=str(src.name),meshes=ngeom,triangles=triangles,unique=unique,materials=names,leaf_fraction=args.leaf_fraction,skip_bevel=args.no_bevel)
    (out/'scene.json').write_text(json.dumps(desc,indent=2))
    log('Triangles',triangles,'unique',unique,'bytes',(out/'scene.ucl').stat().st_size)

def generate_textures():
    from PIL import Image
    tex=ROOT/'08_Textures'
    maps=('old_sandstone_02','asphalt_02','mixed_brick_wall','tree_bark_03','worn_mossy_plasterwall')
    with open(out/'atlas.ucl','wb') as fp:
        for m in maps:
            img=Image.open(tex/(m+'_Diffuse.jpg')).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
            t=np.asarray(img).astype(np.float32)/255.
            t=((t+.055)/1.055)**2.4
            # Preserve mineral detail without imposing the reference texture's hue.
            t=np.clip(t/(2*t.mean(axis=(0,1),keepdims=True)),0.,1.)
            raw=np.full((1024,1024,4),255,np.uint8);raw[:,:,:3]=np.rint(t*255)
            raw.tofile(fp)
    with open(out/'skies.ucl','wb') as fp:
        for hd in ('kloofendal_overcast_puresky','qwantani_dusk_2_puresky','kloofendal_38d_partly_cloudy_puresky'):
            im=bpy.data.images.load(str(tex/(hd+'_hdri.hdr')),check_existing=False)
            im.scale(1536,768);t=np.empty(1536*768*4,dtype=np.float32);im.pixels.foreach_get(t);t=t.reshape((768,1536,4))[::-1].copy()
            # Median daylight avoids a white-hot sun disc biasing the ambient calibration.
            t[:,:,:3]*=.97/max(.00001,float(np.median(t[80:335,:,1])))
            t[:,:,:3]=np.clip(t[:,:,:3],0,20.)
            t.astype('<f2').tofile(fp);bpy.data.images.remove(im)
    log('Prepared material atlas and skies')

def camera(k):return next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM %02d '%int(k)))
def bindings(id):
    ad=id.animation_data
    if not ad or not ad.action:return []
    try:return list(ad.action.fcurves)
    except AttributeError:
        return [c for l in ad.action.layers for st in l.strips for b in st.channelbags if b.slot_handle==ad.action_slot_handle for c in b.fcurves]
def sample(cam,start,end,fp):
    anim=bindings(cam);data=bindings(cam.data);M=cam.matrix_world.copy()
    # Axis-aligned sensor in landscape orientation. Other constraints fall back to Blender.
    must_eval=bool(cam.parent or cam.constraints or (cam.animation_data and not anim) or (cam.data.animation_data and not data))
    for i in range(start,end+1):
        loc,rotq,scale=M.decompose();euler=cam.rotation_euler.copy()
        lens=cam.data.lens;sy=cam.data.shift_y;sx=cam.data.shift_x
        if must_eval:
            s.frame_set(i);dc=cam.evaluated_get(dg)
            matrix=dc.matrix_world.normalized()
            P=dc.calc_matrix_camera(dg,x=1920,y=1080)
        else:
            for c in anim:
                prop={'location':loc,'rotation_quaternion':rotq,'rotation_euler':euler}.get(c.data_path)
                if prop is not None:prop[c.array_index]=c.evaluate(i)
            for c in data:
                if c.data_path=='lens':lens=c.evaluate(i)
                if c.data_path=='shift_y':sy=c.evaluate(i)
                if c.data_path=='shift_x':sx=c.evaluate(i)
            R=rotq.normalized().to_matrix() if cam.rotation_mode=='QUATERNION' else euler.to_matrix()
            matrix=Matrix.Translation(loc)@R.to_4x4()
            af=1920/1080;n=.045;f=1200.
            if cam.data.type=='ORTHO':
                q=2/cam.data.ortho_scale
                P=Matrix(((q,0,0,-2*sx),(0,q*af,0,-2*sy*af),(0,0,-2/(f-n),-(f+n)/(f-n)),(0,0,0,1)))
            else:
                q=2*lens/cam.data.sensor_width
                P=Matrix(((q,0,2*sx,0),(0,q*af,2*sy*af,0),(0,0,-(f+n)/(f-n),-2*f*n/(f-n)),(0,0,-1,0)))
        vp=np.asarray(P,dtype='f8')@np.asarray(matrix.inverted(),dtype='f8')
        vp[2,:]=.5*(vp[3,:]-vp[2,:]) # reversed depth in Metal NDC [0,1]
        inv=np.linalg.inv(vp)
        fp.write(vp.T.astype('<f4').tobytes());fp.write(inv.T.astype('<f4').tobytes())
        fp.write(struct.pack('<4f',*matrix.translation,float(i)))
    log('Track',cam.name,start,end,'scene evaluation' if must_eval else 'direct F-curves')
def track():
    with open(out/'track.tmp','wb') as fp:
        if args.plates:
            for k in args.plates.split(','):sample(camera(k),1,1,fp)
        else:sample(camera(args.cam),args.start,args.end or s.frame_end,fp)
    os.replace(out/'track.tmp',out/'track.ucl')
if not args.track_only:
    export_scene();generate_textures()
track();log('Export complete')
