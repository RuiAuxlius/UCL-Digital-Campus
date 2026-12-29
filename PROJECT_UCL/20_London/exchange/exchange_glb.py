"""Self-contained glTF 2.0 exchange for the UCL architectural geometry kernel.

Positions are rotated to Y-up before writing. Nodes hold shared meshes, including
recursive prototypes. No implicit Blender import, required extensions, network
resources, GPU calls or material-baking context.
"""
from pathlib import Path
import hashlib, json, math, os, io, sys, struct, tempfile, shutil
from collections import Counter, defaultdict
from functools import lru_cache
import numpy as np
from PIL import Image
from topology import topology, shading, material_type
from bloomsbury_materials import explicit as detailed_surface

D=Path(__file__).resolve().parents[1]
R=D.parent
C=R/'19_Campus'
TEX=R/'08_Textures'
sys.path[:0]=[str(D/'architecture'),str(D),str(C),str(R/'04_Scripts'),str(C/'east')]
import geo
BASE=json.loads((R/'02_GIS/transform.json').read_text())
ORIGIN=BASE['wgs84_lon_lat']
EAST=[-.011,51.5384]
A=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
ATTRIBUTION=('Project UCL • spatial reference © OpenStreetMap contributors under ODbL 1.0 '
 'https://www.openstreetmap.org/copyright · © Environment Agency 2022 · Contains OS data © Crown copyright '
 'and database right (OGL 3.0) · textures Poly Haven (CC0) · outlines from Shippori Mincho (OFL 1.1).')

def registration(site):
    mat=np.eye(4)
    if site=='East':
        a=math.radians(BASE['y_bearing_from_true_north_deg'])
        c,s=math.cos(a),math.sin(a)
        m=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
        dx,dy=(np.array(EAST)-ORIGIN)*BASE['metres_per_degree']
        mat[:3,3]=A @ m @ [dx,dy,0.]
        mat[:3,:3]=A @ m @ A.T
    return mat

def metadata(site,title,key):
    return dict(part=key,title=title,site=site,metresPerUnit=1,
                wgs84OriginLonLat=ORIGIN,localOriginLonLat=EAST if site=='East' else ORIGIN,
                localToGlobalGlTF=registration(site).T.ravel().tolist(),
                trueNorthGlTF=[BASE['true_north_xy'][0],0.,-BASE['true_north_xy'][1]],
                axes='Local glTF XYZ = Blender X,Z,-Y. East top node registers its local metric grid to Bloomsbury.',
                verticalDatum='Independent local ground zero. No inter-campus terrain.',
                quality='Architectural interpretation. Static base meshes and PBR approximations. No survey warranty.')

def _text_bank(bank):
    # Keep signs readable across importers. Flat silhouettes at the lettering front.
    from tools.peacegarden_glyphs import SRC, TTFont, tessellate
    font=TTFont(SRC);cmap=font.getBestCmap();glyph=font.getGlyphSet()
    from array import array
    fallback={'‐':'-','‑':'-','‒':'-','–':'-','—':'-','‧':'·','•':'·','ʼ':"'",'→':'>','←':'<','×':'x',' ':' ',' ':' ',' ':' '}
    missing=set()
    @lru_cache(None)
    def get(c):
        # Two chalk-board symbols absent from the OFL font, drawn as strokes.
        if c in ('λ','ω'):
            import shapely as sh
            if c=='λ':
                width=570
                lines=[[(64,649),(118,670),(159,654),(197,583),(364,134),(406,44),(447,24),(494,46)],[(251,407),(61,24)]]
            else:
                width=720
                lines=[[(134,474),(84,372),(59,225),(73,111),(112,50),(187,20),(256,40),(308,99),(347,187),(348,322)],
                       [(562,474),(612,372),(637,225),(623,111),(584,50),(509,20),(440,40),(388,99),(347,187)]]
            region=sh.MultiLineString(lines).buffer(32.,quad_segs=3)
            lookup={};faces=[]
            for f in sh.get_parts(sh.constrained_delaunay_triangles(region)):
                points=list(f.exterior.coords)[:3]
                if not f.exterior.is_ccw:points.reverse()
                faces.append([lookup.setdefault(pt,len(lookup)) for pt in points])
            return width,np.asarray(list(lookup),'f8'),np.asarray(faces,'i4')
        if ord(c) not in cmap:
            if c not in fallback:missing.add(c)
            c=fallback.get(c,' ')
        if c.isspace():return 290,None,None
        w,v,f=tessellate(font,glyph,cmap[ord(c)])
        if not f:return w,None,None
        return w,np.asarray(v,'f8'),np.asarray(f,'i4')
    for p,group,title,text,center,size,key,rot,opts in geo.TEXT:
        target=p if p else group
        bank.words[target].append(str(text))
        name='Signage · '+str(text).replace('\n',' ')[:50]
        batch=(target,key)
        if batch not in bank.letters:
            bank.letters[batch]=(array('f'),array('i'),array('i'),name)
        vs,ids,starts,_=bank.letters[batch]
        m=np.asarray(geo.matrix(rot)).reshape(3,3)
        lines=text.splitlines()
        for j,line in enumerate(lines):
            sequence=list(map(get,line))
            w=-sum(a[0] for a in sequence)*.5
            for advance,v,t in sequence:
                if v is not None:
                    P=np.zeros((len(v),3))
                    P[:,0]=(v[:,0]+w)*size*.00091
                    P[:,1]=(v[:,1]-340+1090*((len(lines)-1)*.5-j))*size*.00099
                    P[:,2]=opts.get('extrude',.004)+.00008
                    P=P @ m.T+center
                    starts.frombytes((len(ids)+np.arange(len(t),dtype='i4')*3).tobytes())
                    ids.frombytes((t+len(vs)//3).astype('<i4').tobytes())
                    vs.frombytes(P.astype('<f4').tobytes())
                w+=advance
    bank.missing=sorted(missing)
    for (name,key),record in bank.letters.items():
        if record[2]:bank.batches[name].append((key,False,0.,record,True))
    font.close()

class Bank:
    """Index geo by local prototype or by full world-space collection path."""
    def __init__(self,palette):
        self.batches=defaultdict(list);self.children=defaultdict(list)
        self.words=defaultdict(list);self.letters={};self.missing=[]
        self.groups=set();self.protos=set()
        self.palette=palette
        for (p,g,key,smooth,bevel),record in geo.DATA.items():
            if len(record[2]):self.batches[p or g].append((key,smooth,bevel,record,False))
            if p:self.protos.add(p)
            else:self.groups.add(g)
        for p,g,*record in geo.REFS:
            self.children[p or g].append(record)
            if p:self.protos.add(p)
            else:self.groups.add(g)
        for p,g,*_ in geo.TEXT:
            if p:self.protos.add(p)
            else:self.groups.add(g)
        if geo.TEXT:_text_bank(self)
        collision=self.groups&self.protos
        if collision:raise ValueError('Ambiguous prototype names: '+str(collision))
        missing={x[2] for x in geo.REFS}-self.protos
        if missing:raise ValueError('Missing prototypes: '+str(missing))
        if self.missing:print('Unmapped type:',repr(''.join(self.missing)),flush=True)

@lru_cache(maxsize=12)
def texture_bytes(stem,mode):
    name=stem+'_'+mode+'.jpg'
    loc=TEX/name
    if not loc.exists():loc=D/'textures'/name
    with Image.open(loc) as src:
        side=1024 if mode=='Diffuse' and stem in ('old_sandstone_02','mixed_brick_wall','brown_brick_02') else 512
        src.draft('RGB',(side,side))
        src=src.resize((side,side),Image.Resampling.LANCZOS)
        gray=np.asarray(src.convert('L'),dtype='f4')
        if mode=='Diffuse':
            depth=.44 if stem in ('mixed_brick_wall','tree_bark_03') else .32
            v=np.rint(255*np.clip(.873+(gray-gray.mean())*depth/126,.34,1.)**(1/2.2))
        else:
            v=np.clip(198+(gray-gray.mean())*.87,44,255)
        baked=Image.fromarray(np.uint8(v)).convert('RGB')
        buf=io.BytesIO();baked.save(buf,format='JPEG',quality=87,optimize=True)
        return buf.getvalue()

def pbr(k,rgb):
    fixed=detailed_surface(k,rgb)
    if fixed is not None:return fixed
    low=k.lower()
    metal=any(s in low for s in ('steel','iron','brass','copper','bronze','metal','nickel','galv','gold','patina','zinc','chrome','inox','mirror'))
    rough=.33 if metal else .67
    alpha=1.
    if k=='clearPane' or any(a in low for a in ('clearglass','clearpane','transparen','wireglass','glazeopen')):
        rough=.096;alpha=.128
    elif (k=='wcSheet' or 'glass' in low or 'glaze' in low or low.endswith('pane')) and not any(a in low for a in ('fibreglass','glassblock','opaque')):
        rough=.152;alpha=.74 if k in ('glass','darkglass') else .43
    elif low.endswith(('water','pond','puddle','rain','river')):rough=.12
    elif any(a in low for a in ('asphalt','slab','paving')):rough=.478
    elif any(a in low for a in ('wood','oak','vene','walnut')):rough=.442
    elif any(a in low for a in ('carpet','fabr','wool','tweed')):rough=.87
    p=dict(baseColorFactor=[*rgb,alpha],roughnessFactor=rough,metallicFactor=.74 if metal else 0.)
    m=dict(name=k,pbrMetallicRoughness=p,doubleSided=True)
    if alpha<1:m['alphaMode']='BLEND'
    if k in ('opalGlow','opalWarm','screenBlue','wDaylight') or low.endswith(('neon','glow','emitter','ledlight')):
        m['emissiveFactor']=[c*.79 for c in rgb];p['roughnessFactor']=.27
    return m

IDENTITY=np.eye(4).ravel().tolist()

def matrix_list(loc,rotation,scale):
    m=np.eye(4)
    m[:3,:3]=A@(np.asarray(geo.matrix(rotation)).reshape(3,3)*np.asarray(scale))@A.T
    m[:3,3]=A@loc
    return np.round(m.T.ravel(),10).tolist()

def json_bytes(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')

class Part:
    def __init__(self,bank,site,key,title):
        self.bank=bank;self.key=key
        self.info=metadata(site,title,key)
        self.materials={};self.textures={};self.meshes={};self.folders={}
        self.stats=Counter();self.fallback=set();self.missing=[]
        self.buffer=tempfile.TemporaryFile(mode='w+b')
        self.doc=dict(asset=dict(version='2.0',generator='Project UCL · London exchange / geo',
                       copyright=ATTRIBUTION,extras=self.info),scene=0,scenes=[dict(name=title,nodes=[0])],
                       accessors=[],bufferViews=[],meshes=[],nodes=[],materials=[])
        self.node(title,None)
        if site=='East':self.doc['nodes'][0]['matrix']=self.info['localToGlobalGlTF']

    def add(self,what,value):
        seq=self.doc.setdefault(what,[]);seq.append(value)
        return len(seq)-1

    def blob(self,data,target=None):
        offset=self.buffer.tell();n=self.buffer.write(data)
        self.buffer.write(bytes((-n)%4))
        view=dict(buffer=0,byteOffset=offset,byteLength=n)
        if target:view['target']=target
        return self.add('bufferViews',view)

    def accessor(self,V,bounds=False):
        vec=V.ndim==2
        j=self.blob(memoryview(np.ascontiguousarray(V)).cast('B'),34962 if vec else 34963)
        ac=dict(bufferView=j,componentType={'<f4':5126,'<u2':5123,'<u4':5125}[V.dtype.str],
                count=len(V),type='VEC'+str(V.shape[1]) if vec else 'SCALAR')
        if bounds:ac.update(min=V.min(axis=0).tolist(),max=V.max(axis=0).tolist())
        return self.add('accessors',ac)

    def texture(self,stem,mode):
        label=stem+' · '+mode
        if label not in self.textures:
            view=self.blob(texture_bytes(stem,mode))
            im=self.add('images',dict(mimeType='image/jpeg',name=label,bufferView=view))
            self.textures[label]=self.add('textures',dict(name=label,source=im))
        return dict(index=self.textures[label])

    def material(self,key,stem):
        if key in self.materials:return self.materials[key]
        color=self.bank.palette.get(key)
        if color is None:
            self.fallback.add(key);color='85776a'
        if isinstance(color,str):
            h=color.lstrip('#');rgb=[(int(h[i:i+2],16)/255.)**2.2 for i in (0,2,4)]
        else:rgb=color[:3]
        m=pbr(key,[round(min(1.,max(0.,float(v))),7) for v in rgb])
        if key=='uBlueMarble':
            import globe
            p=m['pbrMetallicRoughness'];name='Marshgate · Earth study'
            view=self.blob(globe.baked_texture())
            im=self.add('images',dict(mimeType='image/jpeg',name=name,bufferView=view,extras={'credit':globe.CREDIT}))
            tex=self.add('textures',dict(name=name,source=im))
            p.update(baseColorTexture={'index':tex},baseColorFactor=[1.,1.,1.,1.],roughnessFactor=.68)
            m.update(emissiveTexture={'index':tex},emissiveFactor=[.82,.82,.82])
            self.doc['asset']['copyright']+=' '+globe.CREDIT
        elif key.startswith('printed') and key[-2:].isdigit():
            j=int(key[-2:]);art='%02d'%(j//2 if j%2==0 else 5)
            name='UCL200 · printed cloth '+art
            if name not in self.textures:
                with Image.open(D/'textures'/'hangings'/(art+'.png')) as original:
                    buf=io.BytesIO();original.convert('RGB').resize((1024,2048),Image.Resampling.LANCZOS).save(buf,format='JPEG',quality=93,subsampling=0,optimize=True)
                view=self.blob(buf.getvalue())
                im=self.add('images',dict(mimeType='image/jpeg',name=name,bufferView=view))
                self.textures[name]=self.add('textures',dict(name=name,source=im))
            p=m['pbrMetallicRoughness']
            p.update(baseColorTexture={'index':self.textures[name]},baseColorFactor=[1.,1.,1.,1.],roughnessFactor=.668)
        elif stem:
            p=m['pbrMetallicRoughness']
            p.update(baseColorTexture=self.texture(stem,'Diffuse'),metallicRoughnessTexture=self.texture(stem,'Rough'))
            p['roughnessFactor']=min(1.,p['roughnessFactor']*1.23)
        self.materials[key]=self.add('materials',m)
        return self.materials[key]

    def primitive(self,key,smooth,bevel,record,letter):
        # Match the Blender garden's September visibility without deleting
        # the spring prototypes from the generator or its geometry ledger.
        if key.startswith('pg'):
            import peacegarden
            if peacegarden.is_sakura(record[3],key):
                self.stats['hiddenSpringMeshes']+=1
                self.stats['hiddenSpringFaces']+=len(record[2])
                return
        stats=Counter()
        result=topology(record,stats)
        if result is None:
            self.stats['emptyBatches']+=1;return
        stem,uv_scale=material_type(key)
        if key=='uBlueMarble':
            from globe import unwrap
            V,T,N,UV=unwrap(result[0],result[1])
        else:V,T,N,UV=shading(*result,smooth,uv_scale)
        if key.startswith('printed') and key[-2:].isdigit():
            assert len(V)==37*88,key
            ix=np.arange(len(V));UV=np.column_stack([(ix%37)/36.,1.-(ix//37)/87.]).astype('<f4')
        self.stats.update(stats)
        self.stats['triangles']+=len(T);self.stats['vertices']+=len(V)
        if letter:self.stats['letterFaces']+=len(record[2])
        attrs={'POSITION':self.accessor((V@A.T).astype('<f4'),True)}
        if N is not None:attrs['NORMAL']=self.accessor((N@A.T).astype('<f4'))
        if UV is not None:attrs['TEXCOORD_0']=self.accessor(UV)
        ids=self.accessor(T.ravel().astype('<u2' if len(V)<=65535 else '<u4'))
        info=dict(source=str(record[3]),sourceFaces=len(record[2]))
        if bevel:info['bevelMetresOmitted']=float(bevel)
        if letter:info['type']='inscription'
        return dict(attributes=attrs,indices=ids,material=self.material(key,stem),extras=info)

    def mesh(self,name):
        if name not in self.meshes:
            prims=[q for batch in self.bank.batches.get(name,()) if (q:=self.primitive(*batch))]
            i=None
            if prims:
                mesh=dict(name=name,primitives=prims)
                if name in self.bank.words:mesh['extras']=dict(inscriptions=self.bank.words[name])
                i=self.add('meshes',mesh)
            self.meshes[name]=i
        return self.meshes[name]

    def node(self,name,parent,**kwargs):
        idx=self.add('nodes',dict(name=name,**kwargs))
        if parent is not None:self.doc['nodes'][parent].setdefault('children',[]).append(idx)
        return idx

    def attach(self,name,i,stack):
        if name in stack:raise ValueError('Loop in prototype chain '+name)
        mesh=self.mesh(name)
        if mesh is not None:self.doc['nodes'][i]['mesh']=mesh
        for part,loc,rot,scale,*osm in self.bank.children.get(name,()):
            if np.min(abs(np.asarray(scale)))<1.e-9:
                self.stats['zeroScaleOmitted']+=1;continue
            self.stats['instances']+=1
            if stack:self.stats['nestedInstances']+=1
            transform=matrix_list(loc,rot,scale)
            j=self.node(part,i) if transform==IDENTITY else self.node(part,i,matrix=transform)
            if osm:self.doc['nodes'][j]['extras']=dict(source_osm=osm[0])
            self.attach(part,j,stack+(name,))

    def include(self,groups):
        self.info['collections']=sorted(groups)
        for group in sorted(groups):
            idx=0;path=()
            for p in group.split(' / '):
                path=path+(p,)
                if path not in self.folders:self.folders[path]=self.node(p,idx)
                idx=self.folders[path]
            self.attach(group,idx,())
        self.stats['prototypes']=len(self.bank.protos.intersection(self.meshes))
        self.stats['labels']=sum(len(self.bank.words.get(k,())) for k in self.meshes)
        self.info.update(counters=dict(self.stats),fallbackColours=sorted(self.fallback))
        if self.bank.missing:self.info['unmappedCharactersAcrossSite']=self.bank.missing
        if self.fallback:print('Check fallback materials:',sorted(self.fallback),flush=True)
        self.doc['buffers']=[dict(byteLength=self.buffer.tell())]

    def write(self,path):
        head=json_bytes(self.doc);head+=b' '*((-len(head))%4)
        n=self.buffer.tell();self.buffer.seek(0)
        with open(path,'wb') as f:
            f.write(struct.pack('<4sIIII',b'glTF',2,len(head)+n+28,len(head),0x4e4f534a));f.write(head)
            f.write(struct.pack('<II',n,0x004e4942));shutil.copyfileobj(self.buffer,f,1024*1024)
        self.buffer.close()

