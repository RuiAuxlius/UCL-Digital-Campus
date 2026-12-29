"""Export only the published stand-alone Bloomsbury Theatre into stage/.

From 20_London run ../../.venv/bin/python -B stage/export_pit.py
then ../../.venv/bin/python -B stage/check_pit.py to re-read the output.
No rendering. No campus import. Projects on disk are opened read-only.
"""
from collections import Counter, defaultdict
import math
import os
from pathlib import Path
import sys
import tempfile
from time import monotonic

for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[env]='1'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stageio as io

START = monotonic()


def status(*v):
    print('%5.2fs'%(monotonic()-START), *v, flush=True)


def rounded(v, n=8):
    return [round(float(x),n) for x in v]


def matrix(m):
    return rounded((m[i][j] for j in range(4) for i in range(4)),10)


def curves(o):
    a = o.animation_data
    if not a or not a.action:
        return {}
    return {(c.data_path,c.array_index):c for layer in a.action.layers
        for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves}


def samples(c):
    if c is None:
        return []
    assert all(p.interpolation=='LINEAR' for p in c.keyframe_points)
    return [rounded(p.co,11) for p in c.keyframe_points]


def score(scene,m):
    board = {int(o['MIDI']):o for o in scene.objects if 'MIDI' in o}
    ctrl, = (o for o in scene.objects if 'Travel • model metres' in o)
    assert sorted(board)==list(range(21,109))
    assert scene.frame_start==1 and scene.frame_end==io.FRAMES
    assert scene.render.fps==io.FPS and scene.render.fps_base==1.
    attacks = Counter(hit['midi'] for hit in m['motion']['attacks'])
    keys = {}
    for n,k in sorted(board.items()):
        assert k['Attacks']==attacks[n] and len(k.children)==int(not io.black(n))
        track = samples(curves(k).get(('rotation_euler',0)))
        assert len(track)==11*attacks[n]
        assert k.rotation_mode=='XYZ' and abs(k.rotation_euler.x)<1.e-6
        assert k.parent is None and max(abs(e-1.) for e in k.scale)<1.e-6
        keys[str(n)] = track
    z = samples(curves(ctrl)['location',2])
    assert len(z)==288 and z[0][0]==73 and z[-1][0]==360
    assert max(abs(io.interpolate(z,f)-io.height(f)) for f in range(1,1009))<1e-6
    m['motion'].update(keys=keys,lift=z)
    return board,ctrl


def projection(eye,rot,focus,mm):
    return rounded(eye)+rounded(eye+rot@Vector((0,0,-focus)))+\
           rounded(rot@Vector((0,1,0)))+[round(float(mm),7)]


def cameras(scene,call,m):
    shots = {int(o['Shot']):o for o in scene.objects if 'Shot' in o}
    assert len(shots)==13
    m['shots'] = []
    for entry in call['shots']:
        o = shots[entry['shot']]
        xyz, lens = curves(o),curves(o.data)
        assert o.rotation_mode=='XYZ' and o.data.sensor_width==36.
        start,end = entry['frames']
        poses = []
        for f in range(start,end+1):
            eye = Vector([xyz['location',j].evaluate(f) for j in range(3)])
            r = Euler([xyz['rotation_euler',j].evaluate(f) for j in range(3)],'XYZ').to_matrix()
            md = lens['lens',0].evaluate(f)
            focus = lens['dof.focus_distance',0].evaluate(f)
            poses.append(projection(eye,r,focus,md))
        shot = {key:entry[key] for key in ('shot','name','reference','frames')}
        m['shots'].append(dict(shot,poses=poses))
    views = []
    for o in scene.objects:
        if o.type!='CAMERA' or 'seat' not in o:
            continue
        c = o.data
        p = projection(o.matrix_world.translation,o.matrix_world.to_3x3(),c.dof.focus_distance,c.lens)
        views.append(dict(cam=int(o['seat']),name=o.name.split('·',1)[-1].strip(),
                     eye=p[:3],aim=p[3:6],up=p[6:9],mm=p[9],shiftY=round(c.shift_y,7)))
    if not any(v['cam']==2094 for v in views):
        # The original Orchestra camera is in the separate changeover scene.
        # Its moving counterpart uses the same first eye in Call, frame 73.
        p=m['shots'][1]['poses'][0]
        views.append(dict(cam=2094,name='The second lift · Before the Call, frame 73',
                      eye=p[:3],aim=p[3:6],up=p[6:9],mm=p[9],shiftY=0))
    m['views']=sorted(views,key=lambda v:v['cam'])


def lights(scene,call,m):
    out=[]
    for o in scene.objects:
        if o.type!='LIGHT':
            continue
        l=o.data
        assert l.type in ('AREA','SPOT')
        spot=l.type=='SPOT'
        power=samples(curves(l).get(('energy',0)))
        p=o.matrix_world.translation
        up=o.matrix_world.to_3x3()@Vector((0,1,0))
        t=p+o.matrix_world.to_3x3()@Vector((0,0,-1))
        watts=max(q[1] for q in power) if power else float(l.energy)
        role='band' if o.get('Changeover')==361 else 'house'
        cue=call['lighting'].get(l.name,[None])[0]
        out.append(dict(name=l.name,type=l.type,role=role,cue=cue,position=rounded(p),
                        target=rounded(t),up=rounded(up),watts=round(watts,7),
                        color=rounded(l.color),curve=power,
                        width=None if spot else round(l.size,6),
                        height=None if spot else round(l.size_y,6),
                        spot=round(l.spot_size,8) if spot else None,
                        blend=round(l.spot_blend,6) if spot else None,
                        radius=round(l.shadow_soft_size,6) if spot else None))
    m['lights']=sorted(out,key=lambda v:(v['type'],v['name']))


def reveal(scene,call):
    # Read and verify each source visibility action before muting it in RAM.
    # Regenerate the view layer once so all objects have evaluated bevels,
    # regardless of whether they are visible in the opening shot.
    count = 0
    for o in scene.objects:
        if 'Changeover' not in o:
            continue
        count += 1
        frame = int(o['Changeover'])
        assert frame in (73,361)
        channels=curves(o)
        for tag in ('hide_viewport','hide_render'):
            c=channels[tag,0]
            assert all(k.interpolation=='CONSTANT' for k in c.keyframe_points)
            assert c.evaluate(frame)!=c.evaluate(frame-1)
            c.mute=True
        o.hide_viewport=False
        o.hide_render=False
    assert count==call['band_and_rows']
    scene.frame_set(1)
    bpy.context.view_layer.update()
    return count


def material_info(mat):
    # Approximate the procedural grain by the authored base tint. Do not
    # mistake the default white of a linked shader input for its actual colour.
    p=next(n.inputs for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    def value(name):
        return float(p[name].default_value)
    rough=value('Roughness')
    if p['Roughness'].is_linked:
        # The lacquer and stage floor use a calibrated Map Range in Cycles.
        src=p['Roughness'].links[0].from_node
        if src.type=='MAP_RANGE':
            rough=.5*(src.inputs[3].default_value+src.inputs[4].default_value)
    dye=mat.diffuse_color if p['Base Color'].is_linked else p['Base Color'].default_value
    glow=[t*value('Emission Strength') for t in p['Emission Color'].default_value[:3]]
    alpha=value('Alpha')
    if mat.name=='pitShield':
        # Clear acrylic in the film combines air with a transmissive BSDF.
        # Use a low coverage per surface in the transparent WebGL pass.
        alpha=.095
    elif mat.name=='clearPane':
        alpha=.12
    return dict(name=mat.name,rgb=rounded(dye[:3]),rough=round(rough,6),
                metal=round(value('Metallic'),6),alpha=round(alpha,6),glow=rounded(glow),
                coat=round(value('Coat Weight'),6),sheen=round(value('Sheen Weight'),6))


def collection_paths(root):
    paths={}
    def visit(col,chain):
        chain=chain+(col.name,)
        for o in col.objects:
            assert o not in paths
            paths[o]=chain
        for c in col.children:
            visit(c,chain)
    visit(root,())
    return paths


def role_of(chain):
    idx=int(chain[1][:2])
    if idx==31:
        return {1:'well',2:'stairs',3:'apron',4:'apron',5:'deck',6:'rows',
                7:'rail',10:'band',11:'band',12:'band',13:'band',14:'band'}[int(chain[2][:2])]
    return {21:'stalls',22:'stalls',24:'stalls',25:'circle',26:'circle',
            27:'house',28:'stage',29:'piano',30:'stage'}[idx]


def part_attr(part,role):
    """Record the source identity without inferring chair/instrument pairings."""
    col=part.instance_collection.name
    out=dict(id=part.name,m=matrix(part.matrix_world))
    if 'WE folding ' in col:
        out['audience']=True
        if role=='rows':
            x,y,_=part.matrix_world.translation
            u=x+2.018
            errors=[abs(y-y0-k+math.sqrt(k*k-u*u)) for k,y0 in [(21.79,71.031),(22.61,70.181)]]
            assert min(errors)<.00005
            out.update(row='AB'[errors.index(min(errors))],
                       optional='End pairs' in part.users_collection[0].name)
    return out


def plan(scene,board,ctrl,m):
    """Separate transforms from immutable evaluated geometry.

    All four folding-chair prototypes can be drawn in multiple roles using
    the same index range. Other collection instances stay in their local frame.
    Keyboard pieces retain their pivots, not a baked world-space position.
    """
    venue,=(c for c in scene.collection.children if c.name.startswith('130 Bloomsbury'))
    paths=collection_paths(venue)
    keymap={child:n for n,key in board.items() for child in (key,*key.children)}
    data=defaultdict(list)
    draws=defaultdict(list)
    names={}
    seen=set()
    chairs=[]
    counts=Counter()
    identity=Matrix.Identity(4)
    for o,path in paths.items():
        if o==ctrl:
            continue
        role=role_of(path)
        group=' / '.join(path[1:])
        if role in io.REGIONS:
            debut,finale=io.REGIONS[role]
            assert int(o['Changeover'])==max(debut,(finale+1 if finale<io.FRAMES else 0))
            vis=curves(o)['hide_render',0]
            assert vis.evaluate(debut)==0 and vis.evaluate(finale)==0
        else:
            assert 'Changeover' not in o
        assert not o.hide_viewport, o.name
        if o.type=='EMPTY':
            col=o.instance_collection
            assert col and o.instance_type=='COLLECTION' and col.instance_offset.length<1.e-6
            key='Asset:'+col.name
            if key not in seen:
                for child in col.all_objects:
                    assert child.type in ('MESH','FONT') and not child.parent
                    data[key].append((child,child.matrix_basis.copy()))
                names[key]=col.name.removeprefix('Asset · ')
                seen.add(key)
            inst=part_attr(o,role)
            draws[key,role].append(inst)
            if 'Pit • concert chair' in col.name:
                chairs.append(inst)
            counts['collectionInstances']+=1
            continue
        assert o.type in ('MESH','FONT'),(path,o.name,o.type)
        if o in keymap:
            n=keymap[o]
            role='keyBlack' if io.black(n) else 'keyWhite'
            key='MIDI %03d'%n
            keybase=board[n]
            local=identity if o==keybase else o.matrix_parent_inverse@o.matrix_basis
            data[key].append((o,local))
            if not draws[key,role]:
                names[key]=keybase.name
                draws[key,role].append(dict(id=key,m=matrix(keybase.matrix_world),midi=n))
            counts['keyPieces']+=1
            continue
        if role=='deck':
            assert o.parent==ctrl and o.get('Platform 2')
            local=o.matrix_parent_inverse@o.matrix_basis
            counts['deckPieces']+=1
        else:
            assert o.parent is None
            local=o.matrix_world.copy()
        key=group
        data[key].append((o,local))
        if not draws[key,role]:
            names[key]=group
            draws[key,role].append(dict(id=group,m=matrix(identity)))
    # Stable numbers, left to right in three bands; actual placements are
    # from the collection matrices, names do not indicate assigned players.
    stations=[]
    def chair_order(i):
        x,y=i['m'][12:14]
        return (0 if y<72 else 1 if y<73 else 2,x)
    for j,chair in enumerate(sorted(chairs,key=chair_order),1):
        chair['seat']=j
        t=chair['m']
        stations.append(dict(seat=j,id=chair['id'],position=t[12:15],forward=t[4:7]))
    m['stations']=stations
    counts['orchestraChairs']=len(chairs)
    counts['venueObjects']=len(paths)
    counts['evaluatedParts']=sum(len(items) for items in data.values())
    counts['prototypes']=len(seen)
    m['sourceCounts']=dict(counts)
    assert counts['keyPieces']==140 and counts['orchestraChairs']==17
    assert counts['deckPieces']==6 and counts['collectionInstances']==613
    return data,draws,names


def fetch(values,field,width,kind='f4'):
    arr=np.empty(len(values)*width,dtype=kind)
    values.foreach_get(field,arr)
    return arr.reshape(-1,width) if width>1 else arr


def encode_mesh(me,local,mat_id,counts):
    """Use one vertex for each distinct (position, split normal, material).

    Blender's evaluated loop triangles preserve concave outlines, openings,
    text and tiny chamfers. Reuse loop records across triangulated n-gons.
    Arrays are scoped to a single source object to bound temporary storage.
    """
    me.calc_loop_triangles()
    if not len(me.loop_triangles):
        return None
    tri=fetch(me.loop_triangles,'loops',3,'i4')
    co=fetch(me.vertices,'co',3)
    corners=fetch(me.loops,'vertex_index',1,'i4')
    if len(me.corner_normals)==len(me.loops):
        normals=fetch(me.corner_normals,'vector',3)
    else:
        normals=fetch(me.loops,'normal',3)
    if local!=IDENTITY:
        co=co@np.asarray(local.to_3x3().transposed(),dtype='f4')
        co+=np.asarray(local.translation,dtype='f4')
        normals=normals@np.asarray(local.to_3x3().inverted(),dtype='f4')
        if local.to_3x3().determinant()<0:
            tri=tri[:,::-1]
    assert np.isfinite(co).all() and np.isfinite(normals).all()
    # Reject zero-area faces only. Geometry finer than a millimetre (including
    # the printed notes, tuning pins and instrument strings) stays present.
    xyz=co[corners[tri]]
    area=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    valid=np.einsum('ij,ij->i',area,area)>1.e-28
    counts['sourceTriangles']+=len(tri)
    counts['zeroArea']+=int((~valid).sum())
    if not valid.all():
        area=area[valid]
        tri=tri[valid]
    del xyz
    if not len(tri):
        return None
    lengths=np.sqrt(np.einsum('ij,ij->i',normals,normals))
    if lengths.min()<1.e-7:
        idx,which=np.nonzero(lengths[tri]<1.e-7)
        normals[tri[idx,which]]=area[idx]
        lengths=np.sqrt(np.einsum('ij,ij->i',normals,normals))
        counts['cornerRepairs']+=len(idx)
    # Normals of unused corners are immaterial and excluded by the remap.
    normals/=np.maximum(lengths[:,None],1.e-24)
    packed=np.empty(len(corners),dtype=[('p','<f4',(3,)),('n','<i2',(3,)),('m','<u2')])
    assert packed.itemsize==io.VERTEX.size
    packed['p']=co[corners]
    packed['n']=np.rint(np.clip(normals,-1.,1.)*32767)
    packed['m']=mat_id
    # Use bytewise keys to avoid fuzzy welding. Restore the order of first
    # appearance instead of leaving indices scattered in sort order.
    used=np.unique(tri.ravel())
    _,first,inv=np.unique(packed[used].view('V20'),return_index=True,return_inverse=True)
    order=first.argsort()
    keep=used[first[order]]
    renumber=np.empty(len(order),dtype='<u4')
    renumber[order]=np.arange(len(order),dtype='<u4')
    remap=np.empty(len(corners),dtype='<u4')
    remap[used]=renumber[inv.ravel()]
    return packed[keep],remap[tri].reshape(-1)


def geometry(data,draws,names,m,vout,iout):
    dg=bpy.context.evaluated_depsgraph_get()
    materials={}
    batches=[]
    vertex_count=index_count=0
    counts=Counter()
    grouped=defaultdict(list)
    for (key,role),instances in draws.items():
        grouped[key].append((role,instances))
    for key,items in sorted(data.items()):
        parts=defaultdict(list)
        for o,local in items:
            assert len(o.data.materials)==1,(o.name,len(o.data.materials))
            mat=o.data.materials[0]
            if mat.name not in materials:
                materials[mat.name]=len(materials),material_info(mat)
            mat_id,info=materials[mat.name]
            parts[info['alpha']<1.].append((o,local,mat_id))
        for transparent,stuff in sorted(parts.items()):
            base=index_count
            start=vertex_count
            lo,hi=np.full(3,np.inf),np.full(3,-np.inf)
            for o,local,mat_id in stuff:
                obs=o.evaluated_get(dg)
                if o.type=='FONT':
                    evaluated=obs.to_mesh()
                    counts['textObjects']+=1
                else:
                    evaluated=obs.data
                    if o.modifiers:
                        counts['bevelObjects']+=1
                assert evaluated is not None,o.name
                packed=encode_mesh(evaluated,local,mat_id,counts)
                if o.type=='FONT':
                    obs.to_mesh_clear()
                if packed is None:
                    counts['empty']+=1
                    continue
                v,i=packed
                lo=np.minimum(lo,v['p'].min(axis=0))
                hi=np.maximum(hi,v['p'].max(axis=0))
                i+=vertex_count
                vout.write(memoryview(v).cast('B'))
                iout.write(memoryview(i).cast('B'))
                vertex_count+=len(v)
                index_count+=len(i)
                del v,i,packed
            assert index_count>base, key
            for role,instances in grouped[key]:
                batches.append(dict(name=names[key]+(' · clear' if transparent else ''),role=role,
                    first=base,count=index_count-base,vertexFirst=start,vertexCount=vertex_count-start,
                    lo=rounded(lo,9),hi=rounded(hi,9),transparent=transparent,instances=instances))
    m['batches']=sorted(batches,key=lambda b:(b['transparent'],b['role'],b['name']))
    m['materials']=[info for _,info in materials.values()]
    m['vertices']=vertex_count
    m['indices']=index_count
    assert vout.tell()==io.VERTEX.size*vertex_count and iout.tell()==4*index_count
    assert counts['sourceTriangles']-counts['zeroArea']==index_count//3
    m['sourceCounts'].update(counts)
    m['sourceCounts']['expandedTriangles']=sum(b['count']//3*len(b['instances']) for b in batches)


def build():
    global bpy,np,Matrix,Vector,Euler,IDENTITY
    call,orchestra=io.sources()
    m=io.base_manifest(call,orchestra)
    status('SHA256 of both linked releases and original soundtrack passed')
    import bpy,numpy as np
    from mathutils import Matrix,Vector,Euler
    IDENTITY=Matrix.Identity(4)
    bpy.ops.wm.open_mainfile(filepath=str(io.WORK/(io.CALL+'.blend')),load_ui=False,use_scripts=False)
    assert len(bpy.data.scenes)==1
    scene=bpy.context.scene
    assert scene.unit_settings.scale_length==1.
    scene.frame_set(1)
    board,ctrl=score(scene,m)
    cameras(scene,call,m)
    lights(scene,call,m)
    status('Measures',len(m['views']),'views',len(m['lights']),'lights',len(board),'keys')
    m['motion']['switchedObjects']=reveal(scene,call)
    data,draws,names=plan(scene,board,ctrl,m)
    status('Mesh plan',m['sourceCounts'])
    with tempfile.TemporaryDirectory(dir=io.HERE,prefix='.pit_export_') as td:
        folder=Path(td)
        with tempfile.TemporaryFile(dir=td) as verts, tempfile.TemporaryFile(dir=td) as indices:
            geometry(data,draws,names,m,verts,indices)
            status(m['vertices'],'unique vertices,',m['indices']//3,'triangles,',len(m['batches']),'draw batches')
            m['payload']=io.write_payload(folder/io.GEOMETRY,verts,indices)
        io.write_manifest(folder/io.MANIFEST,m)
        assert io.manifest(folder/io.MANIFEST)==m
        from check_pit import verify_metadata
        verify_metadata(m,call,orchestra)
        for name in (io.GEOMETRY,io.MANIFEST):
            (folder/name).replace(io.HERE/name)
    status('Done',m['payload'])


if __name__=='__main__':
    import resource
    try:
        build()
    finally:
        if sys.platform=='darwin':
            status('Peak RSS MiB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576,2))
