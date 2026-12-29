"""PROJECT UCL | low-memory static glTF 2.0 exchange writer and independent re-import check.
Run in the project venv, in separate processes:
    python interchange.py UCL_004 --preview
    python interchange.py UCL_004 --preview --verify
    python interchange.py UCL_006
    python interchange.py UCL_006 --verify
The master is opened read-only. Core glTF, no required extensions or external files.
"""
from pathlib import Path
import sys,argparse,time,json,struct,os,mmap,shutil,hashlib,collections,io
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
if '--' in sys.argv:sys.argv=sys.argv[:1]+sys.argv[sys.argv.index('--')+1:]
ap=argparse.ArgumentParser()
ap.add_argument('scene');ap.add_argument('--preview',action='store_true')
ap.add_argument('--verify',action='store_true',help='Read file back via Blender glTF importer and compare against original export statistics')
ap.add_argument('--inspect',action='store_true',help='Audit GLB binary structure without Blender')
ap.add_argument('--output',type=Path);ap.add_argument('--keep-bevels',action='store_true')
args=ap.parse_args()
src=Path(args.scene)
if not src.is_file():src=ROOT/'10_Master_Scenes'/(src.stem+'.blend')
qa=ROOT/'16_QA'
out=args.output or (qa/(src.stem+'_preview.glb') if args.preview else ROOT/'17_Exports'/'UCL_Bloomsbury.glb')
out=out.resolve();out.parent.mkdir(exist_ok=True,parents=True)
qa.mkdir(exist_ok=True,parents=True)
report=qa/(out.stem+'_interchange.json')
t0=time.time()
def log(*a):print('[%5.1f]'%(time.time()-t0),*a,flush=True)
def sha(p):
    with open(p,'rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
R=np.asarray([[1.,0.,0.,0.],[0.,0.,1.,0.],[0.,-1.,0.,0.],[0.,0.,0.,1.]],'f4')
def axis(v):
    a=np.empty_like(v);a[:,0]=v[:,0];a[:,1]=v[:,2];a[:,2]=-v[:,1];return a
def material_type(k):
    if k in ('stone','trim','pale','soot','granite','mortar'):return 'rough_plaster_03',.51
    if k in ('brick','lodgebrick','redbrick'):return 'mixed_brick_wall',.39
    if k=='asphalt':return 'asphalt_02',.34
    if k.startswith('paving') or k in ('band','step','sidewalk'):return 'old_sandstone_02',.34
    if k=='bark':return 'tree_bark_03',.58
    return None,0
def export():
    import bpy
    from PIL import Image
    bpy.ops.wm.open_mainfile(filepath=str(src.resolve()))
    s=bpy.context.scene
    removed=0
    if not args.keep_bevels:
        for ob in bpy.data.objects:
            for m in ob.modifiers:
                if m.type=='BEVEL' and m.width<.02 and m.show_viewport:m.show_viewport=False;removed+=1
    s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
    meta=dict(version='2.0',generator='PROJECT UCL · interchange.py / Blender '+bpy.app.version_string,
              copyright='Project UCL. Spatial reference © OpenStreetMap contributors (ODbL, https://www.openstreetmap.org/copyright). Texture sources Poly Haven, CC0.',
              extras={'source':src.name,'axis':'Blender X,Y,Z → glTF X,Z,−Y','metresPerUnit':1.0,'geographicOrigin':list(s.get('WGS84 lon,lat',[])),'snapshot':'Static architectural mesh at frame 1. PBR approximations of Blender materials. No animation, lights or HDR environment.'})
    root=dict(asset=meta,scene=0,scenes=[dict(name='UCL · Bloomsbury | London',nodes=[])],meshes=[],materials=[],nodes=[],buffers=[],bufferViews=[],accessors=[],images=[],textures=[])
    groups={};coll_paths={};names={};stats=collections.Counter();matids={};textureids={};material_triangles=collections.Counter()
    def follow(coll,trail):
        coll_paths[coll.as_pointer()]=trail
        for child in coll.children:follow(child,trail+(child.name,))
    follow(s.collection,())
    total=0
    for ins in dg.object_instances:
        ob=ins.object
        if ob.type not in ('MESH','FONT','CURVE','SURFACE') or ob.hide_render or not ins.show_self:continue
        if ins.is_instance and ins.parent and ins.parent.hide_render:continue
        raw=ob.original
        anchor=ins.parent.original if ins.is_instance and ins.parent else raw
        path=next((coll_paths[c.as_pointer()] for c in anchor.users_collection if c.as_pointer() in coll_paths),())
        if anchor!=raw:path=path+(anchor.name,)
        groups.setdefault(raw.as_pointer(),(raw,[]))[1].append((path,np.asarray(ins.matrix_world,dtype='f4')))
        total+=1
    log('Collected',len(groups),'evaluated assets and',total,'placements')
    temp=out.with_suffix('.bin.partial');tmpglb=out.with_suffix('.glb.partial')
    bins=open(temp,'wb')
    def blob(data,target=None):
        assert bins.tell()%4==0
        view={'buffer':0,'byteOffset':bins.tell(),'byteLength':len(data)}
        if target:view['target']=target
        root['bufferViews'].append(view);bins.write(data);bins.write(b'\x00'*((-bins.tell())%4))
        return len(root['bufferViews'])-1
    def accessor(arr,kind,ct=5126,ranges=False):
        b=blob(memoryview(np.ascontiguousarray(arr)).cast('B'),34963 if kind=='SCALAR' else 34962)
        ac=dict(bufferView=b,count=len(arr),componentType=ct,type=kind)
        if ranges:ac.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        root['accessors'].append(ac);return len(root['accessors'])-1
    def texture(stem,mode):
        key=stem,mode
        if key in textureids:return textureids[key]
        # Bake a neutral albedo modulation for the shader's mineral colour pass.
        # Green-channel roughness is valid for dielectrics (metallicFactor = 0).
        filename=ROOT/'08_Textures'/(stem+'_'+mode+'.jpg')
        with Image.open(filename) as scan:
            scan.thumbnail((1024,1024))
            if mode=='Diffuse':
                field=np.asarray(scan.convert('L'),dtype=np.float32)
                mid=float(np.mean(field))
                coeff=.62 if stem in ('mixed_brick_wall','tree_bark_03') else .36
                factor=np.clip(.845+(field-mid)*coeff/115,.34,1.)
                packed=Image.fromarray(np.uint8(np.rint(255*factor**(1/2.2)))).convert('RGB')
            else:packed=scan.convert('RGB')
            f=io.BytesIO();packed.save(f,format='JPEG',quality=88,optimize=True)
        n=stem+' · '+mode
        root['images'].append(dict(name=n,mimeType='image/jpeg',bufferView=blob(f.getvalue())))
        root['textures'].append(dict(name=n,source=len(root['images'])-1))
        textureids[key]=len(root['textures'])-1
        return textureids[key]
    def material(ma):
        k=ma.name if ma else 'Unassigned'
        if k in matids:return matids[k]
        rgb=[min(1,max(0,float(q))) for q in ma.diffuse_color[:3]] if ma else [.5]*3
        metallic=0.;rough=.64
        if ma and ma.node_tree:
            node=next((n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if node:
                for nm in ['Metallic','Roughness']:
                    val=node.inputs.get(nm)
                    if val is None or val.is_linked:continue
                    if nm=='Metallic':metallic=float(val.default_value)
                    else:rough=float(val.default_value)
        if metallic>.5:rough=.41
        stem,_=material_type(k)
        if stem:rough=.44 if k.startswith('paving') or k=='band' else .735
        pbr=dict(baseColorFactor=rgb+[1.],metallicFactor=metallic,roughnessFactor=rough)
        if stem:
            pbr['baseColorTexture']={'index':texture(stem,'Diffuse')}
            pbr['metallicRoughnessTexture']={'index':texture(stem,'Rough')}
        m=dict(name=k,pbrMetallicRoughness=pbr,doubleSided=True)
        if k=='glow':m['emissiveFactor']=[.18,.095,.036]
        if k in ('signalRed','signalGreen'):m['emissiveFactor']=rgb
        root['materials'].append(m);matids[k]=len(root['materials'])-1
        return matids[k]
    def children(path):
        if not path:return root['scenes'][0]['nodes']
        if path not in names:
            ch=children(path[:-1]);names[path]=len(root['nodes']);ch.append(names[path])
            root['nodes'].append(dict(name=path[-1],children=[]))
        return root['nodes'][names[path]]['children']
    def primitive(v,idx,norm,ma):
        k=ma.name if ma else 'Unassigned'
        stem,freq=material_type(k)
        vv=v[idx];cr=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0])
        nondeg=np.einsum('ij,ij->i',cr,cr)>1.e-24
        stats['removed_zero_area_triangles']+=int((~nondeg).sum())
        if not nondeg.all():cr=cr[nondeg];idx=idx[nondeg]
        if not len(idx):return None,0
        uv=None
        if stem:
            # One planar projection per face. Duplicate only the vertices on a UV seam.
            dom=np.abs(cr).argmax(1).astype('i4')
            code=(idx*3+dom[:,None]).ravel()
            ids,tri=np.unique(code,return_inverse=True)
            original=ids//3;plane=ids%3;pv=v[original]
            uv=np.empty((len(ids),2),'f4')
            uv[:,0]=np.where(plane==0,pv[:,1],pv[:,0])*freq
            uv[:,1]=-np.where(plane==2,pv[:,1],pv[:,2])*freq
        else:
            original,tri=np.unique(idx.ravel(),return_inverse=True)
            pv=v[original]
        attrib={'POSITION':accessor(axis(pv),'VEC3',ranges=True)}
        if norm is not None:
            nm=axis(norm[original])
            length=np.linalg.norm(nm,axis=1)
            nm[length<1e-8]=(0,1,0);length[length<1e-8]=1
            nm/=length[:,None];attrib['NORMAL']=accessor(nm,'VEC3')
        if uv is not None:attrib['TEXCOORD_0']=accessor(uv,'VEC2')
        # Folded leaves can triangulate the same diagonal twice with opposite
        # winding. Core glTF double-sided materials need only one of the two.
        tri=tri.reshape(-1,3)
        packed=np.ascontiguousarray(np.sort(tri.astype('<u4'),axis=1)).view('V12').ravel()
        keep=np.unique(packed,return_index=True)[1]
        stats['removed_duplicate_triangles']+=len(tri)-len(keep)
        if len(keep)!=len(tri):tri=tri[np.sort(keep)]
        short=len(original)<=65535
        tri=tri.ravel().astype('<u2' if short else '<u4')
        piece=dict(attributes=attrib,indices=accessor(tri,'SCALAR',5123 if short else 5125),material=material(ma))
        stats['unique_vertices']+=len(pv)
        return piece,len(tri)//3
    extent_min=np.full(3,np.inf);extent_max=-extent_min
    for j,(raw,placements) in enumerate(groups.values()):
        ob=raw.evaluated_get(dg);me=ob.data if ob.type=='MESH' else ob.to_mesh()
        if not me:continue
        try:
            me.calc_loop_triangles();nt=len(me.loop_triangles)
            if nt==0:stats['empty_objects']+=1;continue
            v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
            tri=np.empty(nt*3,'i4');me.loop_triangles.foreach_get('vertices',tri);tri=tri.reshape(-1,3)
            n=None
            if me.polygons[0].use_smooth:
                n=np.empty(v.size,'f4');me.vertices.foreach_get('normal',n);n=n.reshape(-1,3)
            if len(ob.material_slots)>1:
                choice=np.empty(nt,'i4');me.loop_triangles.foreach_get('material_index',choice)
                sets=[(ob.material_slots[int(k)].material,tri[choice==k]) for k in np.unique(choice)]
            else:sets=[(ob.active_material,tri)]
            ps=[]
            for ma,idx in sets:
                prim,count=primitive(v,idx,n,ma)
                if prim is None:continue
                ps.append(prim)
                stats['unique_triangles']+=count
                stats['placed_triangles']+=count*len(placements)
                material_triangles[ma.name if ma else 'Unassigned']+=count*len(placements)
            if not ps:stats['empty_objects']+=1;continue
            mi=len(root['meshes'])
            source_type=raw.type
            root['meshes'].append(dict(name=raw.name,primitives=ps,extras={'blenderType':source_type}))
            if source_type=='FONT':stats['font_meshes']+=1
            lo=v.min(axis=0);hi=v.max(axis=0)
            bounds=np.array([(i,k,l,1) for i in (lo[0],hi[0]) for k in (lo[1],hi[1]) for l in (lo[2],hi[2])],'f4')
            for trail,mat in placements:
                node=dict(name=raw.name,mesh=mi)
                gm=R@mat@R.T
                if not np.array_equal(gm,np.eye(4,dtype='f4')):node['matrix']=gm.T.ravel().tolist()
                ch=children(trail);ch.append(len(root['nodes']));root['nodes'].append(node)
                b=(bounds@mat.T)[:,:3];extent_min=np.minimum(extent_min,b.min(0));extent_max=np.maximum(extent_max,b.max(0))
                if any('Wilkins' in q for q in trail):stats['wilkins_placements']+=1
            stats['mesh_placements']+=len(placements)
            if j and j%250==0:log('Written',j,'assets',bins.tell()//1024//1024,'MiB')
        finally:
            if ob.type!='MESH':ob.to_mesh_clear()
    nbytes=bins.tell();bins.close();root['buffers']=[dict(byteLength=nbytes)]
    if not root['images']:root.pop('images');root.pop('textures')
    chunk=json.dumps(root,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8')
    chunk+=b' '*(-len(chunk)%4)
    with open(tmpglb,'wb') as fp:
        fp.write(struct.pack('<4s4I',b'glTF',2,28+len(chunk)+nbytes,len(chunk),0x4e4f534a));fp.write(chunk)
        fp.write(struct.pack('<I4s',nbytes,b'BIN\x00'))
        with open(temp,'rb') as bins:shutil.copyfileobj(bins,fp,1<<20)
    os.replace(tmpglb,out);temp.unlink()
    info=dict(source=src.name,sha256_source=sha(src),file=out.name,bytes=out.stat().st_size,sha256_glb=sha(out),frame=1,
            importer='Blender '+bpy.app.version_string,approximation='Core glTF PBR colours, projected dielectric albedo and roughness. Static meshes, no Cycles node graphs, camera animation, environment or light objects.',
            omitted_micro_bevels=removed,stats=dict(stats),materials=dict(material_triangles),source_bounds_xyz=[extent_min.tolist(),extent_max.tolist()])
    report.write_text(json.dumps(info,indent=2,ensure_ascii=False))
    log('Wrote',out,dict(stats))

def inspect():
    info=json.loads(report.read_text());assert sha(out)==info['sha256_glb']
    with open(out,'rb') as fp:
        mem=mmap.mmap(fp.fileno(),0,access=mmap.ACCESS_READ)
        ident,version,length,nj,jtag=struct.unpack_from('<4s4I',mem,0)
        assert (ident,version,length,jtag)==(b'glTF',2,len(mem),0x4e4f534a)
        assert nj%4==0
        data=json.loads(mem[20:20+nj])
        nb,btag=struct.unpack_from('<I4s',mem,20+nj);start=28+nj
        assert btag==b'BIN\x00' and nb==data['buffers'][0]['byteLength']==len(mem)-start
        def arr(i):
            ac=data['accessors'][i];v=data['bufferViews'][ac['bufferView']]
            dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[ac['componentType']]
            nch={'SCALAR':1,'VEC3':3,'VEC2':2}[ac['type']]
            assert len(data['buffers'])==1 and v['buffer']==0 and v['byteOffset']%4==0 and v['byteOffset']+v['byteLength']<=nb
            assert v['byteLength']==ac['count']*nch*np.dtype(dtype).itemsize
            return np.frombuffer(mem,dtype=dtype,count=ac['count']*nch,offset=start+v['byteOffset']).reshape((-1,nch))
        visited=set();cnt=collections.Counter()
        def visit(k):
            assert k not in visited
            visited.add(k);n=data['nodes'][k]
            if 'matrix' in n:assert abs(np.linalg.det(np.reshape(n['matrix'],(4,4))))>1e-11
            if 'mesh' in n:cnt[n['mesh']]+=1
            for i in n.get('children',[]):visit(i)
        for root in data['scenes'][0]['nodes']:visit(root)
        assert len(visited)==len(data['nodes']) and len(cnt)==len(data['meshes'])
        tri=0;placed=0
        for k,m in enumerate(data['meshes']):
            for prim in m['primitives']:
                attrib=prim['attributes'];a=attrib['POSITION'];pos=arr(a);ac=data['accessors'][a]
                assert np.isfinite(pos).all() and np.allclose(pos.min(0),ac['min']) and np.allclose(pos.max(0),ac['max'])
                indices=arr(prim['indices']).ravel()
                assert len(indices)%3==0 and 0<=indices.min()<=indices.max()<len(pos)
                normids=np.ascontiguousarray(np.sort(indices.reshape((-1,3)).astype('<u4'),axis=1)).view('V12').ravel()
                assert len(np.unique(normids))==len(normids)
                assert indices.max()<np.iinfo(indices.dtype).max
                for attr,q in attrib.items():
                    vals=arr(q);assert np.isfinite(vals).all() and len(vals)==len(pos)
                    if attr=='NORMAL':assert np.allclose(np.linalg.norm(vals,axis=1),1.,atol=2.e-5)
                b=data['materials'][prim['material']]['pbrMetallicRoughness']
                if 'baseColorTexture' in b:assert 'TEXCOORD_0' in attrib
                assert min(b['baseColorFactor'])>=0 and max(b['baseColorFactor'])<=1
                tri+=len(indices)//3;placed+=cnt[k]*len(indices)//3
        for im in data.get('images',[]):
            v=data['bufferViews'][im['bufferView']];i=start+v['byteOffset']
            assert mem[i:i+2]==b'\xff\xd8' and mem[i+v['byteLength']-2:i+v['byteLength']]==b'\xff\xd9'
        st=info['stats']
        assert tri==st['unique_triangles'] and placed==st['placed_triangles'] and sum(cnt.values())==st['mesh_placements']
        assert st['wilkins_placements']>0 and st['font_meshes']>0
        assert sum(v for k,v in info['materials'].items() if k.startswith('leaf'))>0
        info['structure']=dict(verified=True,meshes=len(cnt),nodes=len(visited),materials=len(data['materials']),images=len(data.get('images',[])),instanced_meshes=sum(n>1 for n in cnt.values()),max_placements=max(cnt.values()),buffer_views=len(data['bufferViews']),accessors=len(data['accessors']))
        report.write_text(json.dumps(info,indent=2,ensure_ascii=False))
        log('Structure',info['structure'])
        return info
def reimport():
    import bpy
    info=inspect()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
    except Exception:pass
    log('Reimporting in clean scene',out)
    status=bpy.ops.import_scene.gltf(filepath=str(out),merge_vertices=False,import_pack_images=True)
    assert 'FINISHED' in status
    scene=bpy.context.scene;scene.view_layers[0].update()
    obs=[ob for ob in scene.objects if ob.type=='MESH']
    bymesh=collections.Counter(ob.data.as_pointer() for ob in obs)
    mats={m.name for m in bpy.data.materials}
    missing=set(info['materials'])-mats
    # Use Blender's GLB import transform to recover Z-up coordinates in metres.
    mn=np.full(3,np.inf);mx=-mn;tri=0;tri_unique=0
    for ob in obs:
        b=np.array([list(v)+[1] for v in ob.bound_box])@np.asarray(ob.matrix_world).T
        mn=np.minimum(mn,b[:,:3].min(0));mx=np.maximum(mx,b[:,:3].max(0))
        tri+=len(ob.data.polygons)
    for me in bpy.data.meshes:
        if me.as_pointer() in bymesh:tri_unique+=len(me.polygons)
    bnd=np.array([mn,mx])
    source=np.asarray(info['source_bounds_xyz'])
    drift=float(np.max(np.abs(source-bnd)))
    stats=info['stats']
    results=dict(blender=bpy.app.version_string,objects=len(obs),unique_meshes=len(bymesh),placed_triangles=tri,unique_triangles=tri_unique,
                  material_count=len(mats),missing_material_names=sorted(missing),bounds_xyz=bnd.tolist(),maximum_extent_error_m=drift,
                  embedded_images_loaded=sum(1 for im in bpy.data.images if im.type=='IMAGE' and im.size[0]>0),
                  meshes_with_reused_buffers=sum(n>1 for n in bymesh.values()))
    results['passed']=bool(len(obs)==stats['mesh_placements'] and tri==stats['placed_triangles'] and not missing and drift<.015 and results['meshes_with_reused_buffers']>0 and results['embedded_images_loaded']>=info['structure']['images'])
    info['reimport']=results
    report.write_text(json.dumps(info,indent=2,ensure_ascii=False));log('Blender import',results)
    if not results['passed']:raise ValueError('Reimport mismatch, see '+str(report))
if __name__=='__main__':
    if args.verify:reimport()
    elif args.inspect:inspect()
    else:export();inspect()
