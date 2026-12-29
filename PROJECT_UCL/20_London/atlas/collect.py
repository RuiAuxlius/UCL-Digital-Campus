"""Project UCL • true-north city atlas from the same OSM / EA corpus as the model.
Coordinates are east and south of the Wilkins local datum in metres. The north-up
orientation does not identify the horizontal plane with British National Grid.
"""
import argparse,csv,gzip,hashlib,json,math,os,re,sys,unicodedata
from pathlib import Path
from collections import Counter,defaultdict
for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,LineString,Point
D=Path(__file__).resolve().parent
L=D.parent
R=L.parent
SURVEY=L/'survey'
sys.path.insert(0,str(L/'viewer'))
import guide3
def read(path):
    if path.suffix=='.gz':
        with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f)
    return json.loads(path.read_text(encoding='utf-8'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(path,obj,pretty=False):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=1 if pretty else None,
               separators=None if pretty else (',',':'),allow_nan=False)+'\n',encoding='utf-8')

SOURCE=R/'02_GIS'/'transform.json'
ORIGIN=read(SOURCE)
THETA=math.radians(ORIGIN['y_bearing_from_true_north_deg'])
C=math.cos(THETA);S=math.sin(THETA)
def east(p):
    x,y=p[:2];return [round(C*x+S*y,2),round(S*x-C*y,2)]
def geographic(xy):
    e,n=xy
    return [round(d+p/k,7) for d,p,k in zip(ORIGIN['wgs84_lon_lat'],(e,-n),ORIGIN['metres_per_degree'])]
def compact(v):
    return [round(c*10)for p in v for c in east(p)]
def unpack(v):
    return [(a/10,b/10)for a,b in zip(v[::2],v[1::2])]
def osm(k):
    return 'https://www.openstreetmap.org/'+('way/'if k>0 else 'relation/')+str(abs(k))
def route_url(k):
    return '../research/peacegarden_guide.html#'+k
OFFICIAL='https://maps.ucl.ac.uk/downloads/'
BRAIN='https://www.ucl.ac.uk/brain-sciences/sites/brain_sciences/files/fbs_ecr_handbook_2021-22.pdf#page=15'
# Named when a second source corroborates the attribution. This is deliberately
# conservative. No university is inferred from the building=university tag alone.
ASSOC={28226880:BRAIN,125297704:BRAIN,132165777:BRAIN,132165780:BRAIN,90016554:'https://www.ucl.ac.uk/engineering/biochemical-engineering/about'}
ESTATES='https://www.ucl.ac.uk/estates/our-services/area-facilities-management'
REGENTS='https://www.regents.ac.uk/sites/default/files/2025-08/RSE%20student%20Handbook%202025_August.pdf#page=10'
CAMPMAP='https://maps.ucl.ac.uk/downloads/campus-map.pdf#page=2'
# An organisation's own place listing corroborates the name or address, never
# legal ownership. OSM names and operator fields remain intact in every row.
REVIEW={
 32882967:('U','UCL Estates 将 Mecklenburgh Square 的 Wolfson Centre 列在儿童健康研究所名下。',ESTATES),
 40836223:('U','UCL 院系在联络页将该楼列作 33 Cleveland Street。','https://www.ucl.ac.uk/brain-sciences/prion/contact-us'),
 748992327:('U','UCL Estates 将 69–75 Chenies Mews 列为 Roger Williams Building。',ESTATES),
 748992328:('U','位于 UCL Estates 列出的 Hatter Institute 地址段 51–67 Chenies Mews。',ESTATES),
 748992329:('U','UCL Estates 列出 86–96 和 96A–98 Chenies Mews。',ESTATES),
 1392117018:('U','位于 UCL Estates 列出的 Hatter Institute 地址段 51–67 Chenies Mews。',ESTATES),
 750589882:('U','UCL Estates 将 Maple House 列作 149 Tottenham Court Road。',ESTATES),
 800170200:('U','UCL Estates 将 7 Queen Square 列作神经病学研究所用房。',ESTATES),
 1107194844:('U','UCL Estates 列出 Woburn Square 的 Slade 校舍。校方活动页沿用 Slade Research Centre 名称。',ESTATES,'https://www.ucl.ac.uk/social-historical-sciences/events/2026/nov/past-imperfect-reading-group-rachel-carsons-undersea'),
 1361142036:('U','对照校方的 Tavistock Square 31、34、35 号和 DPU 相邻地块判断，地图仅写 31。',ESTATES,CAMPMAP),
 1361142037:('U','Bartlett 将 DPU 列于 34 Tavistock Square。','https://www.ucl.ac.uk/bartlett/about/our-locations-and-facilities',ESTATES),
 1361142039:('U','校方地图在 35 Tavistock Square 标注 Jill Dando Institute。院系现址安排可能变化。',CAMPMAP,ESTATES),
 557814845:('H','地图运营标签为医院，UCL Estates 也列出 49–51 Gordon Square。不能据此区分使用范围。',ESTATES),
 557814846:('H','地图运营标签为医院，UCL Estates 也列出 49–51 Gordon Square。不能据此区分使用范围。',ESTATES),
 557814835:('?','伦敦卫生与热带医学院旧规划和 UCL Estates 均列出 36–38 Gordon Square，现时使用范围待核。','https://www.lshtm.ac.uk/media/82561#page=6',ESTATES),
 108251973:('?','50 Bolsover Street 项目包含住宅、办公室与门诊。现有标签不足以判定本轮廓用途。','https://sisk.com/what-we-do/projects/50-bolsover-street-london'),
 181939040:('O','伦敦政治经济学院地图将 51 Lincoln’s Inn Fields 标作 51L。','https://www.lse.ac.uk/lse-information/campus-map'),
 657183909:('O','伦敦国王学院 2025 年地图将 Old Watch House 标为 H。','https://www.kcl.ac.uk/assets/pdf24/strand-campus-map-2025.pdf#page=1'),
 677195628:('O','威斯敏斯特大学列出 35 Marylebone Road 校区。','https://www.westminster.ac.uk/about-us/visit-us/marylebone'),
 684622789:('O','皇家音乐学院确认 York Gate 1–5 号与学校相关。','https://www.ram.ac.uk/press-and-media-enquiries/academy-announces-transformational-30m-donation'),
 807397729:('O','霍特国际商学院列出 37–38 John Street 校址。','https://www.hult.edu/masters/contact-us/'),
 1182135377:('O','伦敦摄政大学校区图标注 Tate Library。',REGENTS),
 1182135382:('O','伦敦摄政大学校区图标注 Jebb。',REGENTS)
}
PEERS=re.compile(r'Birkbeck|SOAS|Regent.s University|Central Saint Martins|School of Hygiene|JCA London|Westminster|RADA|Royal Academy of Dramatic Art|NYU London|Maria Montessori|Ulster University|Fashion Retail Academy|European School of Economics|^Senate House$|King.s College')
AFFILIATIONS={'U':'UCL 相关标注','H':'医院与医疗标注','O':'其他机构标注','?':'归属待核'}
def classify(d):
    if d['id'] in REVIEW:return REVIEW[d['id']][:2]
    op=d['operator'];name=d['name']
    terms=' '.join((name,op))
    if 'University College Hospital' in terms or 'University College London Hospital' in terms:return 'H','地图名称或运营方含医院标注'
    if 'University College London' in terms or re.search(r'\bUCL\b',terms):return 'U','地图名称或运营方含 UCL 标注'
    if d['id'] in ASSOC:return 'U','另据 UCL 公开地图与院系资料关联'
    if op or PEERS.search(name):return 'O','其他运营方或机构名称'
    return '?','候选范围内的未归属轮廓'
# Human-readable Chinese labels augment the original map names. They are not
# official translations. Street and number in each record remain as mapped.
TITLES={
 'DPU':'发展规划研究所','Jill Dando Institute':'吉尔·丹多研究所','The Wolfson Centre':'沃尔夫森中心',
 'Maple House':'枫树楼','Tate Library':'泰特图书馆','University College Hospital':'大学学院医院','Drayton House':'德雷顿楼','Darwin Building':'达尔文楼',
 'Anatomy Building':'解剖学楼','Malet Place Engineering Building':'马莱特工程楼','Petrie Museum of Egyptian Archeology':'皮特里埃及考古博物馆',
 'Andrew Huxley Building':'安德鲁·赫胥黎楼','Medical Sciences Building':'医学楼','Foster Court':'福斯特庭院',
 'Institute of Child Health':'儿童健康研究所','UCL School of Pharmacy':'药学院','Christopher Ingold Building':'克里斯托弗·英戈尔德楼',
 '25 Gordon Street':'学生会与数学系','Medawar Building':'梅达沃楼','UCL Institute of Archaeology':'考古学院',
 'Gordon House':'戈登楼','Department of Anthropology':'人类学系','Campbell House West':'坎贝尔宿舍西楼',
 'Campbell House East':'坎贝尔宿舍东楼','Kathleen Lonsdale Building':'凯瑟琳·朗斯代尔楼','Lewis Building':'刘易斯楼',
 'Philips Building':'菲利普斯楼','Birkbeck College':'伯贝克学院','Courtauld Building':'考陶尔德楼',
 'Charles Bell House':'查尔斯·贝尔楼','Rockefeller Building':'洛克菲勒楼','North Wing':'北翼',
 'Chadwick Building':'查德威克楼','South Wing':'南翼','North-West Wing':'西北翼','London Centre for Nanotechnology':'伦敦纳米技术中心',
 'UCL Institute of Education':'教育学院','Schafer House':'谢弗宿舍','Advanced Centre for Biochemical Engineering':'生化工程研究中心',
 'Institute of Orthopaedics':'骨科研究所','Wellcome Trust Centre for Neuroimaging':'神经影像中心','Chandler House':'钱德勒楼',
 'Institute of Neurology':'神经病学研究所','London School of Hygiene and Tropical Medicine':'伦敦卫生与热带医学院',
 'University of the Arts London, Central Saint Martins':'中央圣马丁学院','Henry Morley Building':'亨利·莫利楼',
 'Rayne Building':'雷恩楼','Central House':'巴特利特图书馆所在楼','Bidborough House':'比德伯勒楼',
 'John Dodgson House':'约翰·道奇森宿舍','Bloomsbury Theatre':'布卢姆斯伯里剧院','The Bartlett':'巴特利特建筑学院',
 'University College Hospital at Westmoreland Street':'大学学院医院西区分院','UCL Institute of the Americas':'美洲研究所',
 'Social Science Research Unit':'社会科学研究中心','Department of Science and Technology Studies':'科学技术研究系',
 'Department of Philosophy':'哲学系','Wilkins Building':'威尔金斯主楼','Bernard Katz Building':'伯纳德·卡茨楼',
 'Student Centre':'学生中心','UCL Institute of Education Library':'教育学院图书馆','Neurology Education Unit':'神经学教学机构',
 'Queen Square Institute of Neurology':'女王广场神经病学研究所','Roberts Building':'罗伯茨楼','Engineering Front Building':'工程学院前楼',
 'Physics Building':'物理楼','South Quad Pop Up Learning Hub':'南庭学习空间','DMS Watson Building':'科学图书馆所在楼',
 'Cruciform Building':'十字楼','MRC Building':'医学研究委员会楼','College Buildings':'学院楼',
 'Slade Research Centre':'斯莱德研究中心','UCL Ian Baker Hall':'伊恩·贝克宿舍','UCL Ramsay Hall':'拉姆齐宿舍',
 'Senate House':'伦敦大学议事楼','Astor College':'阿斯特宿舍','Sainsbury Wellcome Centre for Neural Circuits and Behaviour':'塞恩斯伯里·韦尔科姆中心'}
# Part selection follows the location in the model. It is not inferred
# from GPS proximity. A visitor looking at an exterior may stand across a street.

def part(row):
    # 1618 looks down the garden trench beneath South Cloisters (81 / 03).
    # 1390 is in the theatre connection (130 / 40), before the terrace.
    if row['action'][0]==0:
        if row['key']==1618:return 'B06'
        if row['key']==1390:return 'B13'
    title=row['title'].lower()
    for code,pattern in (
        ('B01',r'wilkins building|wilkins dome|portico|corinthian'),
        ('B02',r'main quad|slade school'),
        ('B03',r'catalpa|ginkgo|south caf'),
        ('B04',r'chadwick|north-west wing|geography|drawing office|andrew huxley|astrophysics|gatehouse|south lodge|north lodge'),
        ('B05',r'main library|jeremy bentham|garden room|cloisters|octagon|flaxman|gustave tuck|whistler|yellow room|haldane|rajani|blue room|ucl art museum|graduate hub|^main refectory'),
        ('B06',r'fragments of memory|wilkins refectory|lower terrace|wilkins terrace|japanese garden|japan monument|lower refectory|terrace restaurant'),
        ('B07',r'student centre|student support|contemplation|auto.icon'),
        ('B08',r'science library|petrie|grant museum'),
        ('B09',r'^ioe|leventis|kenyon study|canteen on the concourse|newsam|archaeology|institute bar|bedford way|education library'),
        ('B10',r'cruciform|elizabeth garrett'),
        ('B11',r'mathematics|students. union|phineas|huntley|george farha|gordon.s caf|mully|hanger|advice service|social impact|volunteering'),
        ('B12',r'north junction|kathleen lonsdale|physics|klb|housman|earth sciences|massey'),
        ('B13',r'bloomsbury caf|theatre . terrace stair|bloomsbury theatre|teamucl gym|bloomsbury fitness|bloomsbury studio|fly loft|theatre caf'),
        ('B14',r'^gordon street$|bartlett|ssees|central house'),
        ('B15',r'friends house|bentham house|moot court|drayton|gordon house|christopher ingold|chemistry'),
        ('B16',r'print room|engineering|roberts|institute of making|anatomy|simpson|darwin|medical sciences|schild|hill lecture|learning hub|foster|medawar|morley|^mrc|south quad|malet place'),
        ('B17',r'waterstones|dillons|college hall|arthur tattersall|newman house|gower street|euston square|wellcome collection'),
        ('B18',r'torrington place|188 tottenham|hatter institute|roger williams|paul o.gorman|marlborough arms'),
        ('B19',r'rayne institute|indian ymca|^tottenham court road$|^the court$|sainsbury|ramsay|ian baker|astor'),
        ('B20',r'child health|queen square|pharmacy|neurology'),
        ('B21',r'science & technology|gordon square|woburn square|russell square|christ the king|of the americas|philosophy|williams.s library|soas|japanese roof|caffè tropea'),
        ('B22',r'british museum|court restaurant|round reading room'),
        ('B23',r'university college hospital|bt tower')):
        if re.search(pattern,title):return code
    return ''
ROAD_WIDTH={'trunk':1,'primary':1,'secondary':2,'tertiary':2,'primary_link':2,'residential':3,'unclassified':3,'living_street':3,
       'pedestrian':4,'service':5,'path':5,'footway':5,'cycleway':5}
LAND_NAMES={4256246:'圣潘克拉斯国际站',4960746:'尤斯顿站',5022282:'英国电信塔',5090292:'韦尔科姆楼',
    4680891:'大英图书馆',-177044:'大英博物馆',132318687:'弗朗西斯·克里克研究所',
    260720558:'国王十字站',33721672:'皇家歌剧院',-2335557:'皇家法院',633369346:'考文特花园市场'}
GARDENS={3241371:'罗素广场',3241840:'塔维斯托克广场',4075108:'林肯律师学院',4081036:'公园广场花园',4081049:'格罗夫纳广场',
         4253286:'沃本广场',4253288:'戈登广场',4253431:'贝德福德广场',4253646:'女王广场花园',4393572:'布卢姆斯伯里广场花园'}
def marker(stem):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',stem.lower()).encode('ascii','ignore').decode()).strip('-')
def get_guide(ledger):
    data=read(ledger);audit=ledger.with_name(ledger.stem+'_walk.json')
    shots=guide3.static_views(data,R,False)
    walks,excluded=guide3.walks(data,read(audit) if audit.exists()else None,False)
    places,gaps=guide3.destinations(shots,walks,'bloomsbury')
    # A handful of distant panoramic stations lie well outside their subject
    # and do not make meaningful point markers on a building inventory.
    records=[];tracks={}
    guide_file=L/'research'/'peacegarden_guide.html'
    sections=json.JSONDecoder().raw_decode(guide_file.read_text().split('const sites=',1)[1])[0] if guide_file.exists() else {}
    for p in places:
        if p['kind']=='远景':continue
        code=part(p)
        fields={k:p[k] for k in ('title','zh','kind','cat','aliases','action','at','key')}
        entry=east(p['entry']) if p.get('entry')else None
        record=dict(**fields,id='p-'+marker(p['title']),xy=east(p['at']),part=code,entry=entry)
        if p['action'][0]==0:
            for title,body in sections.items():
                if str(p['key']) in body['cams']:record['guide']=route_url(title+'/'+str(p['key']))
        if record['id']=='p-japanese-garden' and not record.get('guide') and 'garden'in sections:
            record['guide']=route_url('garden/'+str(sections['garden']['hero']))
        if 'door'in p:record['door']=p['door']
        if p.get('route')in walks:
            route=walks[p['route']];k=route['key']
            record['walk']=k
            if k not in tracks:
                tracks[k]=dict(title=route['title'],frames=route['frames'],length=route['length'],
                    path=compact(np.array(route['line']).reshape(-1,3)))
        records.append(record)
    return data,records,tracks,dict(excluded=excluded,panorama=len(places)-len(records),audit=audit.name if audit.exists()else None)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('--out',type=Path,default=D)
    args=p.parse_args()
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    master,places,tracks,guide=get_guide(args.ledger)
    cities=read(SURVEY/'city.json.gz');interest={q['id']:q for q in read(SURVEY/'institutions.json')}
    selected=[];land=[];footprint=[];classes=Counter()
    street=defaultdict(list)
    for b in cities['buildings']:
        rings=[compact(v)for v in b['rings']]
        key=b['id']
        group=''
        if key in interest or key in LAND_NAMES:
            i=interest.get(key,{})
            if i:
                group,note=classify(i);classes[group]+=1
            else:group,note='L','城市定位参照'
            title=b['name'] or ' '.join(k for k in (b['number'],b['street'])if k)or 'Unnamed footprint'
            zh=TITLES.get(b['name']) or LAND_NAMES.get(key) or ''
            coords=east(b['xy'])
            target=dict(id='m'+str(key),osm=key,title=title,zh=zh,cat=group,source=note,
               mapName=b['name'],number=b['number'],street=b['street'],operator=i.get('operator',''),kind=b['kind'],
               xy=coords,height=b['h'],basis=b['basis'],levels=b['levels'],lonLat=geographic(coords),
               contour=len(footprint))
            if key in ASSOC:target['references']=[ASSOC[key]]
            if key in REVIEW:target['references']=list(REVIEW[key][2:])
            if i:selected.append(target)
            else:land.append(target)
        footprint.append([group,round(b['h']*10),*rings])
    parks=[];roads=[]
    for key,kind,name,rings in cities['open']:
        if key in GARDENS:
            point=east(Polygon(rings[0],holes=rings[1:]).centroid.coords[0])
            land.append(dict(id='g'+str(key),osm=key,title=name,zh=GARDENS[key],cat='L',kind='garden',
                    source='城市定位参照',xy=point,lonLat=geographic(point),garden=len(parks)))
        parks.append([int(kind=='water'),*[compact(v)for v in rings]])
    for key,kind,name,line in cities['roads']:
        v=compact(line);level=ROAD_WIDTH.get(kind,4)
        if name and level<=4:street[name].append((level,v))
        roads.append([level,v])
    labels=[]
    for name,segs in street.items():
        segs=sorted(segs,key=lambda p:-LineString(unpack(p[1])).length)
        level,line=segs[0];g=LineString(unpack(line))
        m=g.length
        if m<max(14,len(name)*1.18):continue
        a,b=g.interpolate(.29,normalized=True),g.interpolate(.71,normalized=True)
        angle=round(math.degrees(math.atan2(b.y-a.y,b.x-a.x)),2)
        if angle>90:angle-=180
        if angle< -90:angle+=180
        mid=g.interpolate(.5,normalized=True)
        labels.append([name,round(mid.x,1),round(mid.y,1),angle,level,round(m)])
    labels.sort(key=lambda q:(q[-2],-q[-1]))
    assert len(selected)==len(interest)==214
    assert len({row['id'] for row in places})==len(places)
    for row in places:
        row['lonLat']=geographic(row['xy'])
        # Co-location expresses a spatial match only. It cannot confirm a
        # particular floor's function, name, ownership or public access.
    for row in selected:
        b=footprint[row['contour']]
        poly=Polygon(unpack(b[2]),[unpack(v)for v in b[3:]])
        if not poly.is_valid:poly=poly.buffer(0)
        pt=poly.representative_point();row['pin']=[round(pt.x,2),round(pt.y,2)]
        row['matches']=[p['id']for p in places if poly.covers(Point(*p['xy']))]
    summary=dict(scene=master['name'],sha256=master.get('sha256'),geographySourceSHA256=sha(SURVEY/'city.json.gz'),
        units='Metres. E positive right, S positive down. Centre on Wilkins (0,0).',originLonLat=ORIGIN['wgs84_lon_lat'],
        trueNorthUp=True,xBearing=ORIGIN['x_bearing_from_true_north_deg'],counts=dict(footprints=len(footprint),
        institutions=len(selected),categories=dict(classes),sites=len(places),routes=len(tracks),landmarks=len(land),
        parkAndWater=len(parks),roadSegments=len(roads)),guide=guide)
    if master['name']=='UCL_011':
        from joins import reconcile
        reconcile(places)
    info=dict(summary=summary,institutions=selected,sites=places,landmarks=land)
    save(out/'register.json',info,True)
    trees=args.ledger.with_name(args.ledger.stem+'_city_trees.json')
    plants=[[*east(t['placed']),round(min(11.,max(.9,float(t.get('spread') or 4)*.5)),1)] for t in read(trees)] if trees.exists()else []
    geometry=dict(footprints=footprint,parks=parks,roads=roads,streetLabels=labels,trees=plants,walks=tracks,boundary=compact(cities['boundary'][0]))
    save(out/'geometry.json',geometry)
    with (out/'institutions.csv').open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f);w.writerow(['signed_osm_id','name','zh_label','class','evidence','operator','street','number','height_estimate_m','basis',
                     'longitude_at_centroid','latitude_at_centroid','url','guide_matches','institutional_sources'])
        for row in selected:
            w.writerow([row['osm'],row['mapName'],row['zh'],AFFILIATIONS[row['cat']],row['source'],row['operator'],
                 row['street'],row['number'],row['height'],row['basis'],*row['lonLat'],osm(row['osm']),' '.join(row['matches']),' '.join(row.get('references',[]))])
    print(summary['counts'],guide,'trees',len(plants),flush=True)
    print('Sites without component',[(p['key'],p['title'])for p in places if not p['part']],flush=True)
if __name__=='__main__':main()
