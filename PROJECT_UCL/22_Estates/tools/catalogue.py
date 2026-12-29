"""Cross-index the 171 supplied FM records with audited public building exteriors.

No network and no imports from the archived volumes. Signed way IDs match the
original 011 district ledger. A register row is never a building count.
"""
from pathlib import Path
import math,json,hashlib,collections
ROOT=Path(__file__).resolve().parents[1]
S=ROOT/'sources';G=ROOT/'geo';M=ROOT/'model'
LEGACY=ROOT.parent/'00_Project_Management'/'LONDON_BUILDING_REGISTRY.json'
def write_json(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf-8')
def hash_of(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(table):
    for line in (S/(table+'.tsv')).read_text(encoding='utf-8').splitlines():
        if line and not line.startswith('#'):yield line.split('|') if table!='blocks' else line.split()
def scale(lat):
    # Differential scale of WGS84 at the site anchor. Preserve both older custom grids.
    phi=math.radians(lat)
    a=6378137.;p=math.pi/180.;e=0.00669437999014
    d=1-e*math.sin(phi)**2
    return [round(p*a*math.cos(phi)/math.sqrt(d),7),round(p*a*(1-e)/d**1.5,7)]
def catalogue():
    r=json.loads(LEGACY.read_text(encoding='utf-8'))
    refs={k:[n,u] for k,n,u in rows('references')}
    assert len(refs)==len(list(rows('references')))
    sites={}
    for k,zh,en,grid,x,y in rows('sites'):
        data=r['coordinates'].get(grid)
        if not data:data=dict(origin_lon_lat=[float(x),float(y)],m_per_degree=scale(float(y)),bearing_of_y=0)
        sites[k]=dict(zh=zh,en=en,grid=grid,frame=data,entries=[])
    legacy=r['managed_addresses'];old=r['places']
    records={}
    for i,v in legacy.items():
        row={k:v[k]for k in ('title','state','places','note','footprints')if k in v}
        # Non-public operations are retained by ID only. No floor, person or contact data.
        if i in ('A025','A065','A079','A120','A141','A161','A162'):
            row.update(title='非公众设施 · 仅登记',note='')
        row.update(status='沿用前卷')
        records[i]=row
    assert set(records)=={'A%03d'%i for i in range(1,172)}
    blank={i for i,v in records.items()if v['state']in('未建立对应','候选待核')}
    assert len(blank)==69
    entries={};blocks={}
    for k,site,ids,en,zh,kind,grade,era,bib,note in rows('entries'):
        assert site in sites and grade in ('A','B','C') and k not in entries
        ids=['A'+u for u in ids.split()]
        entries[k]=dict(site=site,ids=ids,en=en,zh=zh,kind=kind,grade=grade,era=era,refs=list(dict.fromkeys(['FM']+bib.split())),note=note,blocks=[])
        sites[site]['entries'].append(k)
        assert set(entries[k]['refs'])<=set(refs),k
        for i in ids:
            assert records[i]['status']=='沿用前卷'
            records[i].update(postcode=legacy[i].get("postcode",""),status={'A':'轮廓核对','B':'合用或近似','C':'仅示街廓'}[grade],entry=k)
    for k,osm,style,levels,h,front,section in rows('blocks'):
        assert osm not in blocks and section in ('shell','envelope','component')
        v=entries[k]
        previous=r['footprints']['by_signed_osm'].get(osm)
        b=blocks[osm]=dict(entry=k,style=style,levels=int(levels),height=h,front=float(front),section=section)
        if previous:
            b['prior']={s:a for s,a in zip(r['footprints']['fields'],previous)if s in ('district_tile','district_base_eaves_z_m','status','geometry_source','campus','places')}
            assert not b['prior']['places'],(k,b['prior'])
        v['blocks'].append(int(osm))
    for i,status,en,context,bib,proof in rows('pending'):
        i='A'+i
        assert i in blank and records[i]['status']=='沿用前卷'
        assert context=='–'or(context[1:]in old if context.startswith('@')else context in entries)
        assert set(bib.split())<=set(refs)
        records[i].update(status=status,ref=context if context!='–'else '',refs=['FM']+[x for x in bib.split()if x!='FM'],explanation=proof,en=en)
    for i in blank:assert records[i]['status']!='沿用前卷'
    for k,v in entries.items():assert len(v['blocks'])>0
    for k,v in sites.items():assert v['entries']
    place_keys={p for obj in records.values()for p in obj['places']}|{'huntley','petrie'}
    places={k:{field:old[k][field]for field in ('label','scope','atlas_camera','suggested_camera')if field in old[k]}for k in sorted(place_keys)}
    counts={k:collections.Counter(v['status']for i,v in records.items()if i in ids)for k,ids in [('all',records),('investigated',blank)]}
    result=dict(title='UCL · 22 Estates',asof='2026-12-16',legacySHA=hash_of(LEGACY),units='metres',sites=sites,entries=entries,blocks=blocks,records=records,places=places,references=refs,counts=counts)
    write_json(G/'register.json',result)
    print(len(sites),'plates',len(entries),'cards',len(blocks),'source polygons/parts',counts)
if __name__=='__main__':catalogue()

