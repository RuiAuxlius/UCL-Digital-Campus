"""London | portable static exchange. Launch each generation with a fresh Python process."""
import os,sys,json,resource,time,importlib,types,argparse,hashlib,re,shutil,contextlib
from pathlib import Path
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
from exchange_glb import D,R,C,geo,Bank,Part,metadata,registration,ATTRIBUTION,ORIGIN,EAST
from validate import verify,OUT
import showcase

START=time.monotonic()
HERE=Path(__file__).resolve().parent
def trace(*v):
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print('%6.1fs %4.0f MiB'%(time.monotonic()-START,rss/(1048576 if sys.platform=='darwin' else 1024)),*v,flush=True)
def save_json(path,data):
    tmp=path.with_name(path.name+'.partial')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf-8')
    tmp.replace(path)

@contextlib.contextmanager
def material_context():
    # Module-level import of finishes/interiors for their authored palette only.
    # No Blender runtime, dependency graph, handlers, or material operations.
    marker=types.ModuleType('bpy')
    if 'bpy' in sys.modules:raise RuntimeError('Use the project Python process outside Blender.')
    sys.modules['bpy']=marker
    try:yield
    finally:del sys.modules['bpy']

def palette(modules):
    with material_context():
        import finishes,interiors
    out=dict(finishes.PALETTE);out.update(interiors.PALETTE)
    for m in modules:out.update(getattr(m,'PALETTE',{}))
    return out

def east():
    sys.path.insert(0,str(D/'east'))
    import campus_api as cap,east_parts as kit,riverside,marshgate,mg,pool,ops,river_detail
    originals=[riverside,marshgate,pool];additions=[mg,ops,river_detail]
    cap.begin(additions)
    for m in originals:
        m.build();trace('Envelope',m.__name__)
    cap.finish();kit.kit()
    for m in additions:
        m.build();trace('Detail',m.__name__)
    mods=[kit,*originals,*additions]
    totals=dict(source_faces=sum(len(a[2]) for a in geo.DATA.values()),source_vertices=sum(len(a[0])//3 for a in geo.DATA.values()),placements=len(geo.REFS))
    recorded=D/'east/logs/UCL_East_002.json'
    if recorded.exists():
        q=json.loads(recorded.read_text())
        if any(q[k]!=v for k,v in totals.items()):raise ValueError('East build differs from release: '+str(totals))
    trace('East',totals)
    return mods

def east_parts():
    return {**{str(i).zfill(2):('E01_Olympic_Park','Queen Elizabeth Olympic Park · bridges, Stratford and Waterworks River') for i in (1,2)},
            **{str(i):('E02_Marshgate','UCL East · Marshgate, public art, East Library and Refectory') for i in range(40,48)},
            **{str(i):('E03_One_Pool_Street','UCL East · One Pool Street, Urban Room, cinema and residences') for i in range(50,56)}}

def write_part(bank,site,name,title,groups,out):
    path=out/(name+'.glb');tmp=path.with_suffix('.glb.partial')
    code=name.split('_',1)[0]
    expected=showcase.source_summary(code,geo) if code in showcase.CODES else None
    part=Part(bank,site,name,title)
    if expected:part.info['showcase']=expected
    part.include(groups)
    part.write(tmp)
    del part
    data=verify(tmp)
    if expected and data.get('showcase')!=expected:
        raise ValueError('Unmatched source inventory for '+code)
    tmp.replace(path)
    trace('Verified',path.name,'%.2f MB'%(data['bytes']/1.e6),data['triangles'],'stored,',data['placedTriangles'],'placed')
    return dict(file=path.name,**data)

def group_parts(bank,rules):
    sets={}
    for g in sorted(bank.groups):
        root=g.split(' / ')[0].strip()
        key=next((k for k in (g,root,g.split()[0]) if k in rules),None)
        if key in rules:sets.setdefault(rules[key],set()).add(g)
        else:raise KeyError('Unexpected group '+repr(g))
    return sets

def index(out,site,reports):
    path=out/'index.json';prior=[]
    if path.exists():
        domain=reports[0]['part'][0]
        prior=[r for r in json.loads(path.read_text())['parts'] if not r['part'].startswith(domain)]
    parts=sorted(prior+reports,key=lambda r:r['part'])
    summary={}
    for s in sorted(set(q['site'] for q in parts)):
        sub=[q for q in parts if q['site']==s]
        summary[s]=dict(parts=len(sub))
        for key in ('bytes','triangles','vertices','placedTriangles','nodes','meshes','sharedMeshes','instances','nestedInstances','images','labels'):
            summary[s][key]=sum(q.get(key,0) for q in sub)
    template=metadata('Bloomsbury','','')
    save_json(path,dict(format='glTF 2.0 binary · one self-contained file per district',credit=ATTRIBUTION,
        summary=summary,metresPerUnit=1,axes=template['axes'],verticalDatum=template['verticalDatum'],quality=template['quality'],
        trueNorthGlTF=template['trueNorthGlTF'],wgs84OriginLonLat=ORIGIN,localEastWGS84=EAST,
        localEastToGlobalGlTF=registration('East').T.ravel().tolist(),parts=parts))
    shutil.copyfile(D/'research/peacegarden_OFL.txt',out/'OFL.txt')
    trace('Index',summary)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('site',choices=['east','sample','west','district'])
    ap.add_argument('--out',type=Path,default=None)
    ap.add_argument('--inventory',action='store_true')
    ap.add_argument('--master',type=Path,help='Fail before exporting a west or district stage whose counts differ from the supplied studio.py report.')
    ap.add_argument('--only',help='Comma-separated part IDs for a local proof, e.g. B01,B06. Requires --out.')
    a=ap.parse_args();out=(a.out if a.out else (HERE/'sample' if a.site=='sample' else OUT)).resolve()
    if a.only and (not a.out or out==OUT):ap.error('Use a separate --out folder for --only.')
    if a.site=='east':
        site='East';mods=east();rules=east_parts()
    elif a.site=='district':
        import exchange_city as district
        site='Bloomsbury';mods=district.build();rules=district.RULES
    else:
        from west import west,west_parts
        site='Bloomsbury';mods=west(a.site=='sample');rules=west_parts()
    if a.master:
        reference=json.loads(a.master.read_text())
        if a.site=='west':
            showcase.check_layout(reference['orchestra_pit'])
            generated=json.loads((HERE/'district_plan.json').read_text())
            tests={k:generated[k] for k in ('layer_delta','modules')}
            tests.update(source_faces=generated['faces'],source_vertices=generated['vertices'])
        elif a.site=='district':
            tests=json.loads((HERE/'district_stats.json').read_text())
        else:ap.error('--master is for west or district. East automatically checks UCL_East_002.')
        differences=[k for k,v in tests.items() if reference.get(k)!=v]
        if differences:raise ValueError('Geometry inventory differs from '+str(a.master)+' in '+repr(differences))
        trace('Matched',a.master.name)
    trace('Assembling batches')
    bank=Bank(palette(mods))
    if a.inventory:
        from collections import Counter
        trace('Plan',[(n,len(q)) for (n,t),q in sorted(group_parts(bank,rules).items())])
        totals=Counter()
        for name in bank.groups:
            totals[name.split(' / ')[0]]+=sum(len(x[3][2]) for x in bank.batches[name])
        trace('Assemblies',len(bank.groups),'prototypes',len(bank.protos),'placements',len(geo.REFS),'labels',len(geo.TEXT))
        for k,v in sorted(totals.items()):print('%8d'%v,k)
        print('Top prototype face counts')
        print(sorted(((sum(len(x[3][2]) for x in bank.batches[name]),name) for name in bank.protos),reverse=True)[:20])
        print('Missing colours',sorted({k[2] for k in geo.DATA}-set(bank.palette)))
        if a.site=='west':
            for code in showcase.CODES:trace('Source check',code,showcase.source_summary(code,geo))
        return
    out.mkdir(exist_ok=True,parents=True)
    reports=[]
    for (name,title),groups in sorted(group_parts(bank,rules).items()):
        if a.only and name.split('_',1)[0] not in a.only.split(','):continue
        reports.append(write_part(bank,site,name,title,groups,out))
    if not reports:ap.error('No parts matched')
    index(out,site,reports)
if __name__=='__main__':main()

