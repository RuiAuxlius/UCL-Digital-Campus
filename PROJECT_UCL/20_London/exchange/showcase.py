"""Check two landmark assemblies against their stored GLB nodes, independently of NumPy.
Only the 497-place Full configuration is present in the static export.
"""
from collections import Counter
from hashlib import sha256
import json
from bloomsbury_materials import explicit

CODES=('B11','B13')
HOUSE='130 Bloomsbury Theatre'
BAY=HOUSE+' / 31 Orchestra pit / '
LEWIS='55 Students’ Union UCL / Lewis’s / 03 / The Huntley · '
FOLD='Eng · WE folding '
MUSIC='Pit • '
PUB='Huntley • '
SECTIONS={'22 Stalls':341,'25 Circle':132,'26 Circle':24}
ORCHESTRA=dict(Drums=1,Guitar=2,Keys=1,Violin=2,Cello=2,Reeds=3,Horn=2)
DESKS={'concert chair':17,'empty deck':1,'lamp and tray':17,'piano bench':1,
       'piano reduction':18,'spare stool':1}
DETAILS={'Arts and Crafts tile':22,'channel-backed settee':4,'elm top and trestle':3,
         'two sliding boxes':3,'paired brass lamps':8,'ash and gut':3,'covered award':5,
         'silver cup':5,'booth':3,'club plywood chair':12,'terracotta mask':20}
PANES={'B11':{'ubEtch':12,'ubGlaze':60},
       'B13':{'pitShield':24,'pitGlassFeet':48,'pkAmberGlass':341,'pkScreenGlass':20}}
IDENTITY=(1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.)

def require(ok,message):
    if not ok:raise ValueError('Static exchange: '+str(message))

def check_layout(meta):
    for name,value in dict(layout='Full',stairs=8,removed_seats=48,circle_seats=156,stalls_seats=341,lamps=22).items():
        require(meta.get(name)==value,(name,meta.get(name),value))
    require([round(x,4) for x in meta['lift_depths_m']]==[2.565,3.085],'lift geometry')
    require(round(meta['opening_m'],4)==12.768 and round(meta['level_m'],4)==1.142,'pit dimensions')

def watched(code,name):
    return name.startswith((FOLD,MUSIC) if code=='B13' else PUB)

def quantize(values):
    return tuple(round(round(x,10)*1.e7) for x in values)

def matrix(geo,xyz,angles,scale):
    """Independent basis conversion. Build column-major GLB components in metres."""
    m=geo.matrix(angles)
    if isinstance(scale,(int,float)):scale=(scale,)*3
    axis=(0,2,1);sign=(1,1,-1)
    result=[]
    for j,c in enumerate(axis):
        result.extend(m[3*r+c]*scale[c]*sign[i]*sign[j] for i,r in enumerate(axis))
        result.append(0.)
    x,y,z=xyz
    result.extend((x,z,-y,1.))
    return result

def summary(code,entries,faces,panes,batches,parts):
    counts=Counter();blocks=Counter();positions=set()
    for name,path,values in entries:
        counts[name]+=1
        if name.startswith(FOLD):
            parent,section,*_=path.split(' / ')
            require(parent==HOUSE and section in SECTIONS,(name,path))
            blocks[section]+=1;positions.add(values[12:15])
        elif name.startswith(MUSIC):
            require(path.startswith(BAY),(name,path))
            if name[len(MUSIC):] in ORCHESTRA:
                require(path.startswith(BAY+'12 Instruments') and faces[name]>=15000,(name,faces[name]))
        elif name.startswith(PUB):
            require(path.startswith(LEWIS),(name,path))
        require(faces[name]>0,('missing prototype',name))
    require(panes==PANES[code],('glass and fittings',code,panes))
    record=dict(glassAndFittingsFaces=dict(sorted(panes.items())))
    if code=='B13':
        require(blocks==SECTIONS and len(positions)==497,('seating',blocks,len(positions)))
        expected={MUSIC+n:v for n,v in {**ORCHESTRA,**DESKS}.items()}
        expected.update({FOLD+str(i):v for i,v in enumerate((196,149,76,76))})
        require(counts==expected,('seats, instruments, stands or furniture',counts))
        require(all(faces[FOLD+str(i)]==304 for i in range(4)),'seat geometry')
        require(faces[MUSIC+'piano reduction']>=1400,'score geometry')
        floors={p[len(BAY):][:2] for p,mat in batches}
        require(floors=={'01','02','03','04','05','07','10','12','13','14'},('pit areas',floors))
        require(any(p.startswith(BAY+'13 ') and k=='pitShield' for p,k in batches),'drum baffles')
        record.update(layout='Full',stalls=blocks['22 Stalls'],circle=blocks['25 Circle']+blocks['26 Circle'],
                      distinctSeats=len(positions),instrumentKits=sum(ORCHESTRA.values()),scoreSets=counts[MUSIC+'piano reduction'])
    else:
        require(all(counts[PUB+n]==v for n,v in DETAILS.items()),('Huntley furniture',counts))
        require(any(p.startswith(LEWIS+'111B') and k=='ubEtch' for p,k in batches),'111B lower panes')
        for room in ('111A','111B','111C'):
            require(any(p.startswith(LEWIS+room) for p,k in batches),('missing Huntley room',room))
        record.update(rooms=['111A','111B','111C'],frostedLowerPanes=2)
    # Keep a compact public inventory plus signatures over parent paths,
    # prototype geometry totals, direct mesh batches and all 16 matrix elements.
    def digest(rows):
        return sha256(json.dumps(sorted(rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    record.update(instances=dict(sorted(counts.items())),
                  prototypeFaces={k:faces[k] for k in sorted(counts)},
                  placementsSHA256=digest(entries),
                  prototypeBatchesSHA256=digest((p,k,v) for (p,k),v in parts.items() if p in counts),
                  fixedGeometrySHA256=digest((p,k,v) for (p,k),v in batches.items()))
    return record

def measurements(code,refs,meshes):
    faces=Counter();panes=Counter();batches=Counter();parts=Counter()
    for name,key,n in meshes:
        if not n:continue
        if watched(code,name):faces[name]+=n;parts[name,key]+=n
        if key in PANES[code]:panes[key]+=n
        if name.startswith(BAY if code=='B13' else LEWIS):batches[name,key]+=n
    return summary(code,list(refs),faces,panes,batches,parts)

def source_summary(code,geo):
    refs=((name,group,quantize(matrix(geo,loc,rot,scale)))
          for proto,group,name,loc,rot,scale,*_ in geo.REFS if not proto and watched(code,name))
    meshes=((p or g,k,len(v[2])) for (p,g,k,*_),v in geo.DATA.items())
    return measurements(code,refs,meshes)

def inspect_part(doc,code):
    """Read scene-reachable meshes once. Count the references separately."""
    nodes=doc['nodes'];meshes=doc['meshes'];materials=doc['materials']
    ids={};used=set();refs=[]
    def visit(i,path,identity):
        node=nodes[i];name=node['name']
        mat=node.get('matrix',IDENTITY);mesh=node.get('mesh')
        if mesh is not None:used.add(mesh)
        if watched(code,name):
            require(identity and mesh is not None,('unplaced mesh',name))
            require(meshes[mesh]['name']==name and ids.setdefault(name,mesh)==mesh,('shared mesh',name))
            refs.append((name,' / '.join(path),quantize(mat)))
        plain=identity and tuple(mat)==IDENTITY
        for j in node.get('children',()):visit(j,path+(name,),plain)
    for i in doc['scenes'][doc['scene']]['nodes']:
        root=nodes[i];require(tuple(root.get('matrix',IDENTITY))==IDENTITY,'root transform')
        for j in root['children']:visit(j,(),True)
    def batches():
        for i in used:
            mesh=meshes[i]
            for part in mesh['primitives']:
                x=part['extras'];k=materials[part['material']]['name']
                if x.get('type')!='inscription':yield mesh['name'],k,x['sourceFaces']
    for m in materials:
        k=m['name'];p=m['pbrMetallicRoughness']
        if k in PANES[code]:
            require(m==explicit(k,p['baseColorFactor'][:3]),('PBR',code,k))
    return measurements(code,refs,batches())

def verify(doc,code,source):
    actual=inspect_part(doc,code)
    require(actual==source==doc['asset']['extras']['showcase'],('source vs GLB',code))
    return actual
