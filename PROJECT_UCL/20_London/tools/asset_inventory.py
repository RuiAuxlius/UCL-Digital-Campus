"""Evidence ledger for the London and East campus releases.

Default and --check operate on metadata with standard-library Python only.
Only explicit --probe UCL_East_002 (or UCL_011) opens one matching file in
Blender. Nothing is saved to the .blend file, and script execution is off.
"""
from pathlib import Path
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
import re

D = Path(__file__).resolve().parents[1]
ROOT = D.parent
PM = ROOT/'00_Project_Management'
LONDON, EAST = 'UCL_011', 'UCL_East_002'
LOG = {LONDON:D/'logs/UCL_011.json', EAST:D/'east/logs/UCL_East_002.json'}


def read(p):
    with p.open(encoding='utf-8') as f:
        return json.load(f)


def text(p):
    return p.read_text(encoding='utf-8')


def rel(p):
    return p.relative_to(ROOT).as_posix()


def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while part:=f.read(131072):
            h.update(part)
    return h.hexdigest()


def output(p,s):
    if not p.exists() or text(p)!=s:
        p.write_text(s,encoding='utf-8')


def encode(d):
    return json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n'


def probe_path(name):
    return D/'logs'/(name+'_assets.json')


def probe(name):
    # Explicit optional action for the release operator, one scene at a time.
    from time import monotonic
    import resource
    t=monotonic()
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
        os.environ[k]='1'
    p=ROOT/'10_Master_Scenes'/(name+'.blend')
    expected=read(LOG[name])
    digest=sha(p)
    if digest!=expected['sha256']:
        raise ValueError('Release digest mismatch: '+p.name)
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    d=bpy.data
    used={s.material.name for obj in d.objects for s in obj.material_slots if s.material}
    slots=Counter()
    for obj in d.objects:
        for s in obj.material_slots:
            if s.material:
                slots[s.material.name]+=1
    def bindings(tree,visited):
        if tree is None or tree.name in visited:
            return set()
        visited.add(tree.name)
        result=set()
        for n in tree.nodes:
            if n.type in ('TEX_IMAGE','TEX_ENVIRONMENT') and n.image:
                result.add(n.image.name)
            elif n.type=='GROUP' and n.node_tree:
                result.update(bindings(n.node_tree,visited))
        return result
    materials={}
    for m in sorted(d.materials,key=lambda x:x.name):
        imgs=sorted(bindings(m.node_tree,set()))
        row=dict(objectSlots=slots[m.name],nodes=len(m.node_tree.nodes) if m.node_tree else 0)
        if imgs:
            row['images']=imgs
        materials[m.name]=row
    packed={}
    missing=[]
    for im in sorted(d.images,key=lambda x:x.name):
        f=im.packed_file
        if not f:
            if im.source=='FILE':
                missing.append(im.name)
            continue
        # The digest refers to Blender's embedded encoded bytes, not pixels.
        packed[im.name]=dict(filename=Path(im.filepath).name,bytes=f.size,
                             sha256=hashlib.sha256(f.data).hexdigest(),
                             colorspace=im.colorspace_settings.name)
    data=dict(scene=name,sha256=digest,blender=bpy.app.version_string,objects=len(d.objects),
              libraries=len(d.libraries),sounds=len(d.sounds),missing=missing,
              materialCount=len(d.materials),usedMaterialCount=len(used),
              materials=materials,packed=packed)
    if len(packed)!=expected['packed_images'] or data['objects']!=expected['objects'] or missing:
        raise ValueError('Release inventory mismatch')
    if name==LONDON and (sorted(packed)!=expected['packed_inventory'] or
                      data['materialCount']!=expected['materials_total']):
        raise ValueError('Image or material name mismatch')
    dst=probe_path(name)
    output(dst,encode(data))
    print('Read-only audit',rel(dst),len(packed),'images',len(materials),'materials',
          'seconds',round(monotonic()-t,2),'peak RSS (native units)',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


# Rights below report the source ledgers. They are neither a blanket licence
# for the assembled product nor clearance of third-party identities and art.
RIGHTS={
 'osm':dict(status='recorded',credit='© OpenStreetMap contributors',terms='ODbL 1.0',
    source='https://www.openstreetmap.org/copyright',url='https://opendatacommons.org/licenses/odbl/1-0/',
    scope='OSM 图形、投影摘录和已声明的衍生地理数据库。署名及数据库说明见 CORE。'),
 'ea':dict(status='recorded',credit='© Environment Agency copyright and/or database right 2022. All rights reserved.',
    terms='Contains public sector information licensed under the Open Government Licence v3.0.',
    url='https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/',
    scope='1 m 复合 DTM 和末次回波 DSM，源调查年份不完全相同。'),
 'os':dict(status='credit-recorded',credit='Contains OS data © Crown copyright and database right.',
    source='https://cdn.proj.org/uk_os_README.txt',scope='OSTN15 网格用于栅格采样坐标配准，转交原文件时复核其随附条款。'),
 'camden':dict(status='recorded',credit='© London Borough of Camden',
    terms='Contains public sector information licensed under the Open Government Licence v3.0.',
    url='https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/',
    source='https://opendata.camden.gov.uk/d/csqp-kdss',scope='市政树点和调查字段，未覆盖全部校园绿植。'),
 'polyhaven':dict(status='recorded',credit='Poly Haven · individual authors in the map ledgers',terms='CC0-1.0',
    url='https://polyhaven.com/license',scope='通用地表和天空扫描，未在 UCL 原址采样。'),
 'hsrd':dict(status='recorded',credit='Digital Reality Lab · HSRD-100',terms='CC BY 4.0',
    source='https://huggingface.co/datasets/digitalrealitylab/HSRD-100',
    revision='d4d8029fd97e4823573555a5812743d21553693a',
    url='https://creativecommons.org/licenses/by/4.0/',local='20_London/research/hsrd.txt',
    changes='LOD2 网格修补、姿态与关节调整、服装 UV 缩放和调色、道具、动作及角色编排。'),
 'bigsoundbank':dict(status='recorded',credit='Joseph Sardin • BigSoundBank',terms='CC0-1.0',
    url='https://bigsoundbank.com/',note='六段 CC0 源录音，另有剪辑脚步和环境循环的清单。'),
 'versilian':dict(status='recorded',credit='Versilian Studios · VSCO 2 Community Edition. Recorded by Sam Gossner and Simon Dalzell. Sample cutting by Elan Hickler / Soundemote.',
    terms='CC0-1.0',url='https://versilian-studios.com/vsco-community/',
    source='https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e',
    local='20_London/score/library/VSCO/LICENSE',notes='保留 README.md 和 Readme.txt 的原作者署名及样本使用说明。适用范围为录音采样。'),
 'dm':dict(status='recorded',credit='Copyright 2014 The DM Sans Project Authors',terms='SIL OFL 1.1',
    source='https://github.com/googlefonts/dm-fonts',local='20_London/data/type/OFL.txt'),
 'shippori':dict(status='recorded',credit='Copyright 2021 The Shippori Mincho Project Authors',terms='SIL OFL 1.1',
    source='https://github.com/google/fonts/tree/main/ofl/shipporimincho',local='20_London/research/peacegarden_OFL.txt'),
 'earth':dict(status='credit-recorded',credit='Reto Stockli · NASA/GSFC · NASA Earth Observatory, NASA Scientific Visualization Studio',
    source='https://svs.gsfc.nasa.gov/2915',scope='The Blue Marble，复核原图再发布条款与署名。'),
 'cloud':dict(status='credit-recorded',credit='NOAA Climate Prediction Center · NASA Scientific Visualization Studio',
    source='https://svs.gsfc.nasa.gov/4439',scope='合成云图，复核原图再发布条款与署名。'),
 'identity':dict(status='review',credit='UCL、交通与场馆标识及作品归各权利人',
    scope='按现场推演的标志、铭文、宣传字样、人物肖像与公共艺术可能另有权利限制。未取得独立授权或认可证明。'),
 'openmeteo':dict(status='optional-service',credit='Weather data by Open-Meteo.com',
    source='https://open-meteo.com/en/docs',url='https://open-meteo.com/en/terms',
    scope='应用中主动请求的气象格点值。静态母版没有将该接口作为加载条件。'),
 'study':dict(status='project-work',credit='PROJECT UCL',
    scope='项目原创建模、程序纹理、摄影机、动作、模拟、配器和拟音。未提供覆盖全部成果的开放授权。'),
 'reference':dict(status='research-only',credit='作品归相应作者，逐项见研究页',
    scope='摄影、视频、网页和图纸用于取证、对照或比例标定。不据此推定成品包含原文件或有再分发许可。')
}


def local_file(p):
    # Resolve only project-relative paths to avoid writing personal machine
    # paths, unrelated data, or archive traversal into the public index.
    q = (ROOT/p).resolve()
    if not q.is_relative_to(ROOT.resolve()):
        raise ValueError('Not a project path')
    return q


def recorded_hash(h):
    if not re.fullmatch('[a-f0-9]{64}',h):
        raise ValueError('Invalid recorded SHA-256')
    return h


def small(p):
    if not p.is_file():
        raise FileNotFoundError(rel(p))
    return dict(path=rel(p),bytes=p.stat().st_size,localSHA256=sha(p))


def sized(p):
    if not p.is_file():
        raise FileNotFoundError(rel(p))
    return dict(path=rel(p),bytes=p.stat().st_size)


def ensure(condition,why):
    if not condition:
        raise ValueError(why)


def geographic():
    old=ROOT/'19_Campus'
    g=read(ROOT/'02_GIS/transform.json')
    rows=[dict(**sized(ROOT/'02_GIS/campus.osm'),evidence='02_GIS/transform.json',
        recordedSHA256=recorded_hash(g['snapshot_sha256']),url=g['url'],rights='osm',site=LONDON)]
    for folder,snapshot,md,name in [('geo','bloomsbury.osm','LICENSE.md',LONDON),('east','park.osm','README.md',EAST)]:
        p=old/folder
        desc=text(p/md)
        rows.append(dict(**sized(p/snapshot),evidence=rel(p/md),
           recordedSHA256=recorded_hash(re.search('[a-f0-9]{64}',desc)[0]),
           url=re.search(r'https://api.openstreetmap.org/api/[^)\s]+',desc)[0],rights='osm',site=name))
    for tag,filename,terms in [('london','london.osm.pbf','osm'),('dsm','dsm.tif','ea'),('dtm','dtm.tif','ea'),
                              ('OSTN15','OSTN15.tif','os'),('camden','camden.json','camden')]:
        y=D/'survey'/(tag+'.source.json')
        r=read(y)
        p=y.with_name(filename)
        rows.append(dict(path=rel(p),available=p.is_file(),evidence=rel(y),rights=terms,
            site='both' if tag=='london' else LONDON,recordedSHA256=recorded_hash(r['sha256']),
            url=r.get('source',r.get('url')),bounds=r.get('bounds')))
    return dict(bloomsbury={k:g[k]for k in ('wgs84_lon_lat','metres_per_degree','y_bearing_from_true_north_deg','units')},
        sources=rows,
        derived=[
          dict(site=LONDON,inputs='02_GIS/campus.osm, 19_Campus/geo/bloomsbury.osm',
               scripts=['02_GIS/survey.py','19_Campus/geo/parse.py'],result='19_Campus/geo/ways.json'),
          dict(site=LONDON,inputs='EA 1 m DSM / DTM, OSTN15, Greater London OSM 2026-12-14',
               scripts=['20_London/survey/'+n+'.py' for n in ('download','topography','metropolis','tiles','field')],
               outputs=['20_London/survey/'+n for n in ('london.json.gz','city.json.gz','field.npz','levels.json')]
                   +['20_London/logs/UCL_011_district.json.gz'],rights=['osm','ea','os']),
          dict(site=LONDON,inputs='Camden survey and map layers',
               scripts=['20_London/survey/trees.py','20_London/survey/outer_trees.py','20_London/architecture/botanic.py'],
               outputs=['20_London/survey/trees.camden.json','20_London/survey/outer_trees.gz'],rights=['camden','osm']),
          dict(site=EAST,inputs='19_Campus/east/park.osm, Greater London OSM 2026-12-14',
               scripts=['19_Campus/east/parse.py','20_London/east/stratford_survey.py'],
               outputs=['19_Campus/east/ways.json','19_Campus/east/points.json','20_London/east/assets/stratford.json.gz'],rights=['osm'])])


def polyhaven():
    # Keep the previous volume authoritative for its 21 maps. Only a map
    # present in the saved-image list is counted in the given .blend.
    old=read(PM/'ASSET_REGISTRY.json')
    look={}
    for file,row in old['source_maps'].items():
        ensure(row['licence']=='CC0-1.0',file)
        look[file]=(ROOT/'08_Textures'/file,row,'00_Project_Management/ASSET_REGISTRY.json#/source_maps/'+file)
    for p in sorted((D/'textures').glob('*.json')):
        for i,row in enumerate(read(p)):
            ensure(row['rights']=='CC0-1.0',rel(p))
            name=row['file']
            ensure(name not in look,name)
            look[name]=(p.with_name(name),row,rel(p)+'#/'+str(i))
    return look


def map_record(file,maps):
    p,row,source=maps[file]
    return dict(**sized(p),role='sky' if file.endswith('.hdr') else 'surface',
                rights='polyhaven',channel=file.rsplit('_',1)[-1].split('.')[0],
                recordedSHA256=recorded_hash(row['sha256']),source=row['source'],
                ledger=source,authors=row['authors'],sourceTileMM=row.get('mm'))


def image_record(label,path_hint,maps,meta,casts):
    name=path_hint if path_hint in maps else label
    if name in maps:
        return map_record(name,maps)
    if label.startswith(('April cloth · ','Wardrobe ')):
        code=label.split()[-1]
        folder=D/'data'/('recess' if label.startswith('April') else 'performers')
        evidence=folder/(code+'.json')
        source=read(evidence)
        ensure(source['licence']=='CC BY 4.0' and RIGHTS['hsrd']['revision'] in source['locator'],label)
        slots=Counter()
        for group,field in [('actors','role'),('seated','code'),('cycles','people'),('recess','code')]:
            slots[group]=sum(str(q[field])==code for q in meta[group])
        geometry=sized(evidence.with_suffix('.npz'))
        info=dict(pose=source['pose'],locator=source['locator'],ledger=rel(evidence),
            recordedArchiveSHA256=recorded_hash(source['sha256']),counts=dict(slots),geometryInput=geometry)
        if slots['recess']:
            info['staticPoseInput']=sized(D/'data/recess'/(code+'_pose.npz'))
        if code=='023046':
            info['repair']='第二个 UV 区域缺少漫反射图，按 OBJ 角点色回填，见 research/recess.md。'
        casts[code]=info
        return dict(**sized(evidence.with_suffix('.jpg')),role='wardrobe',rights='hsrd',
                    code=code,ledger=rel(evidence),hashScope='Source archive digest in cast, not the resized UV map')
    if label.startswith('West Front · panel '):
        p=D/'textures/hangings'/(label[-2:]+'.png')
        return dict(**small(p),role='banner',rights=['study','dm','identity'],
                    generator='20_London/tools/bunting.py',binding='20_London/architecture/civic.py')
    for file,credit in [('bluemarble-2048.png','earth'),('cpc-clouds.jpg','cloud')]:
        if file in (label,path_hint):
            p=D/'east/assets'/file
            return dict(**small(p),role='globe',rights=credit,
                        binding='20_London/east/mg_art.py',source=RIGHTS[credit]['source'])
    raise ValueError('Unclassified embedded image: '+label)


def images(name,meta,maps,casts):
    extra=probe_path(name)
    probe_log=read(extra) if extra.exists() else {}
    if probe_log:
        ensure(probe_log['scene']==name and probe_log['sha256']==meta['sha256'] and
               probe_log['objects']==meta['objects'] and not probe_log['missing'],rel(extra))
    packed=probe_log.get('packed',{})
    if 'packed_inventory'in meta:
        labels=meta['packed_inventory']
        if packed:
            ensure(sorted(packed)==sorted(labels),name)
    elif packed:
        labels=sorted(packed)
    else:
        # Only the two Gaia sources are explicitly traceable in the core
        # East build log. Never fill the rest by copying the old image list.
        labels=['bluemarble-2048.png','cpc-clouds.jpg']
    result={}
    for label in labels:
        observed=packed.get(label)
        entry=image_record(label,observed['filename'] if observed else None,maps,meta,casts)
        if observed:
            ensure(observed['bytes']==entry['bytes'],label+' payload size')
            expected=entry.get('localSHA256',entry.get('recordedSHA256'))
            if expected:
                ensure(expected==observed['sha256'],label+' digest')
            entry.update(embeddedSHA256=observed['sha256'],colorspace=observed['colorspace'])
        result[label]=entry
    remaining=meta['packed_images']-len(result)
    ensure(remaining>=0 and (not packed or not remaining),name+' packed count')
    out=dict(reported=meta['packed_images'],identified=len(result),unidentified=remaining,
             proof=rel(extra) if probe_log else rel(LOG[name]),roles=dict(Counter(r['role']for r in result.values())),images=result)
    if probe_log:
        out['probe']={k:probe_log[k] for k in ('materialCount','usedMaterialCount','libraries','sounds','missing','blender')}
        material_log=probe_log['materials']
        bindings=defaultdict(list)
        for key,v in material_log.items():
            for label in v.get('images',[]):
                ensure(label in packed,'Unknown material binding '+label)
                bindings[label].append(key)
        ensure(len(material_log)==probe_log['materialCount'] and
               sum(bool(v['objectSlots']) for v in material_log.values())==probe_log['usedMaterialCount'],
               'Material counts '+name)
        out['probe']['evidence']=rel(extra)+'#/materials'
        out['probe']['byImage']=dict(sorted(bindings.items()))
    return out
# Evidence grades apply to geometry or source identity. They do not turn
# visually tuned colour, index of refraction or roughness into a measurement.
STUDIES=(
 ('Wilkins 柱廊与檐口','Order cornice Axis','acanthus ashlar stonework raking cornice_materials fenestration',
  '按影像和比例提取柱式、分缝、窗扇及板缝，露石、滴水痕与氧化层来自几何属性和纹理。',
  'B / C','浅绿色表面的合金、氧化深度和反射参数待测，照片不能确认具体石种。'),
 ('庭院与街面','Axis Terrace','axis medallion masonry showers streets',
  '纪念石、弧线及切板按多角度影像约束。柏油与混凝土使用颗粒扫描、凹凸、粗糙度和水膜。',
  'B / C','雨水覆层 IOR 1.333。水膜分布和深度按画面设计，未测排水坡度。'),
 ('回廊与主图书馆','gallery','gallery gallery_law gallery_cinema gallery_lantern gallery_joinery',
  '按校方照片制作拱顶、石膏、木作、灯具、书架和书桌。书脊、纸面、反光及光输出为场景设定。',
  'B / C','没有逐件复制馆藏，局部艺术陈设是空间转译。'),
 ('Cruciform 与旧砖楼','cruciform_waterhouse cruciform','cruciform_detail cruciform_waterhouse masonry',
  '立面照片与屋面高程约束塔楼、烟道、百叶及檐口。按墙面切向排砖并加入湿润和积雪控制。',
  'B / C','砖缝损耗、室内亮度和釉面效果未实测。'),
 ('数学物理与教学楼','north teaching maps_faculty maps_earth','north teaching maps_faculty maps_earth',
  '从楼层表、照片和教学空间记录还原入口、典型阶梯教室、座席、台面和设备轮廓。',
  'B / C','家具、展品与隔断为局部近似，未取得逐室材料表。'),
 ('树冠与庭园','grove pollinators PeaceGarden','botanic grove parkland pollinators peacegarden',
  '树的位置和尺度参考市政树点、树高和冠幅。树皮来自通用扫描，树冠、草和花序为程序几何。',
  'A / C','档案属性不等于现状。枝梢、叶量、开花时刻及风动均为推演。'),
 ('剧院与乐池','Pit Recital PitKeys PitStrings','westend westend_house pit_shell pit_play pit_strings pit_keys recital',
  '技术说明与许可图约束台口和两条圆弧。木漆、铜管和天鹅绒使用程序纹理、金属和涂层参数。',
  'A / B / C','台面行程、速度、乐器摆位、琴键回弹和演出灯光属于排演设计。'),
 ('城市背景','CORE','city skyline transport euston',
  '以实有地块及高程生成墙体和退台，按轮廓与层数布置远景开窗。',
  'A / C / D','外围部分仅有体量。立面类型和开窗不是逐栋核实的资产。'),
 ('Marshgate 与 One Pool Street','East','east/east_parts east/mg east/ops east/mg_library east/ops_home',
  '按建筑师平剖面、校方介绍与实景组织中庭、混凝土、木饰面、金属和织物。噪声与凹凸按米取样。',
  'B / C','金属粗糙度 0.312、织物 0.86 是局部材质程序参数。住宅只有一个示例层片段。'),
 ('地球与公共艺术','East','east/mg_art east/ops_hall',
  '地球使用两幅有署名的天然地表与云层图，配有经纬 UV、云层混合和 gaia_rgb 顶点色。艺术装置用几何重画。',
  'A / B / C','直径约 7 米，安装高度与转速待测。未取用现场影片或声轨。'),
 ('东区河道与远景','East','east/river_detail east/riverside_landmarks east/stratford',
  '水岸位置参考地图，短波纹由两档噪声控制。场馆和远处城市由程序壳体组成。',
  'B / C / D','水面为局部 −4.21 m 的视觉设定，未使用现场潮位、流量或反射测量。')
)


def studies():
    def doc(key):
        if key=='CORE': return '20_London/CORE.md'
        if key=='East': return '20_London/east/README.md'
        return '20_London/research/'+key+'.md'
    def script(key):
        return '20_London/'+(key if '/' in key else 'architecture/'+key)+'.py'
    result=[]
    for title,evidence,sources,description,grade,limit in STUDIES:
        notes=[doc(x) for x in evidence.split()]
        scripts=[script(x) for x in sources.split()]
        for x in notes+scripts:
            ensure(local_file(x).is_file(),x)
        result.append(dict(area=title,grades=grade,evidence=notes,generators=scripts,
                           method=description,limit=limit))
    return result


def layer_files(name,meta):
    base=ROOT/'04_Scripts'
    core=ROOT/'19_Campus'
    if name==LONDON:
        out=dict(entry=small(D/'studio.py'),include=','.join(meta['modules'][9:]),
           base=[rel(base/(key+'.py')) for key in
                 ('ground','wings','portico','cruciform','lodges','life','central','district','malet_vista')],
           pipeline=['04_Scripts/geo.py','04_Scripts/finishes.py','04_Scripts/weather.py',
                     '19_Campus/campus_api.py','19_Campus/interiors.py','19_Campus/walk.py',
                     '20_London/reel.py','20_London/wind.py'],
           modules=[])
        for key in meta['modules']:
            path=next(p for p in ((core/(key+'.py')),(D/'architecture'/(key+'.py'))) if p.is_file())
            out['modules'].append(dict(**small(path),sourceFaceDelta=meta['layer_delta'][key]))
        out['note']='顺序来自本版生成日志。sourceFaceDelta 仅是该模块 build 前后差量，后置处理、实例和共享库另计。源码 SHA 为登记时的内容。'
    else:
        inputs=meta['inputs']
        for path,digest in inputs.items():
            ensure(sha(local_file(path))==digest,'East input has changed: '+path)
        out=dict(entry=small(D/'east/build_east.py'),
                 verifiedInputCount=len(inputs),inputSHA256=rel(LOG[EAST])+'#/inputs',
                 modules=[next(x for x in inputs if x.endswith('/'+k+'.py'))for k in meta['modules']],
                 note='按东区生成记录逐个哈希复核源码、地理表和卫星输入。共用的 08_Textures 另按图像登记。')
    return out


def geometry_palette(materials):
    # This is a text concordance for finding authoring code. Never resolve
    # variable names with eval or import the actual Blender generators here.
    wanted=set(materials)
    pattern=re.compile(r"""(?:\b([a-zA-Z_]\w*)\s*=|["']([a-zA-Z_]\w*)["']\s*:)\s*["']#?([0-9a-fA-F]{6})["']""")
    candidates=defaultdict(list)
    paths=[ROOT/'04_Scripts/finishes.py',ROOT/'19_Campus/interiors.py']
    paths+=sorted((ROOT/'19_Campus').glob('*.py'))+sorted((D/'architecture').glob('*.py'))
    for path in dict.fromkeys(paths):
        for line,src in enumerate(text(path).splitlines(),1):
            for a,b,hexval in pattern.findall(src):
                key=a or b
                if key in wanted:
                    candidates[key].append([rel(path),line,hexval.upper()])
    return dict(keyCount=len(wanted),source='20_London/logs/UCL_011.json#/materials',
        note='只针对编译前 geo.DATA 键。每条候选为 [当前脚本,行号,十六进制基色]。仅做文本检索，动态生成、后置覆盖、纹理和光照都会改变最终效果。',
        matched=len(candidates),candidates=dict(sorted(candidates.items())),
        dynamicOrNotLocated=sorted(wanted-set(candidates)))


def scene(name,m,maps,casts):
    walk_path=LOG[name].with_name(name+'_walk.json')
    walk=read(walk_path)
    ensure(walk['sha256']==m['sha256'] and not walk['unpacked'] and
           not walk['events'] and walk.get('packed',m['packed_images'])==m['packed_images'],name+' walk')
    ensure(set(walk['traces'])==set(m['tracks']),name+' walks and generated routes')
    rows=images(name,m,maps,casts)
    out=dict(**sized(ROOT/'10_Master_Scenes'/(name+'.blend')),recordedSHA256=recorded_hash(m['sha256']),
             log=rel(LOG[name]),walkAudit=rel(walk_path),objects=m['objects'],sourceFaces=m['source_faces'],
             registeredTracks=len(m['tracks']),walkSamples=walk['sample_count'],auditUsedFullBevel=walk['full_bevel'],
             unpackedFileImages=walk['unpacked'],layers=layer_files(name,m),packed=rows)
    if name==LONDON:
        opened=read(D/'logs/UCL_011_open.json')
        ensure(opened['sha256']==m['sha256'] and opened['packed']==m['packed_images']
             and not opened['missing'] and not m['linked_ids'] and not opened['library_links'],name+' open')
        motion=read(D/'logs/UCL_011_motion.json')
        ensure(motion['sha256']==m['sha256'] and not motion['flags'],name+' motion')
        out.update(blender=opened['Blender'],meshPolygons=m['unique_mesh_polygons'],meshes=opened['meshes'],
            originalCamera=opened['original_camera'],motion=motion,motionLog='20_London/logs/UCL_011_motion.json',
            audit='20_London/logs/UCL_011_open.json',appendedLibraries=m['append_sources'],
            externalLibraries=opened['library_links'],materialCount=opened['materials'],
            materialsInObjectSlots=m['used_datablocks']['materials'],materialsBeforeCompilation=len(m['materials']),
            cameras=opened['cameras'],lighting=opened['lights'],embeddedScripts=opened['scripts'],
            district=m['district'],terrain=m['terrain'])
        env=m['atmosphere']
        controls=[]
        for key,state in env['states'].items():
            file=env['sky_files'][state[2]]+'_hdri.hdr'
            ensure(file in rows['images'],file)
            controls.append(dict(setting=key,sky=file,dayOfYear=state[0],hourUTC=state[1],
                        skyFlux=state[3],beam=state[4],sunAngleRad=state[5],EV=state[6],
                        depthScaleM=state[9],cameraChecks=sum(x['sky']==key for x in opened['scenarios'])))
        out['weather']=dict(default=env['base_weather'],states=controls,embeddedSkies=env['sky_files'],
             evidence=rel(LOG[name])+'#/atmosphere',program='20_London/architecture/optics.py',
             note='读自实建灯光日志。dayOfYear 和 hourUTC 是光照模型的输入，未接入实时气象。可用 HDR 环境和预设不是一一对应。')
    else:
        out.update(grid=m['grid'],gaia=m['gaia'],placements=m['placements'],cameras=len(m['cameras']),
            registeredLights=len(m['lighting']),weather=dict(default=m['sky'],base='04_Scripts/weather.py',
            program='20_London/east/build_east.py',note='通过全局太阳向量旋转调整当地朝向，夏季有专用强度。'))
    return out
def program(*names):
    paths=[D/n for n in names]
    for f in paths:
        ensure(f.is_file(),rel(f))
    return [rel(f) for f in paths]


def cinema_scores():
    # Read the declared cut-to-score map without importing the renderer.
    import ast
    by_score=defaultdict(list)
    for n in ast.walk(ast.parse(text(D/'video/campus.py'))):
        if not isinstance(n,ast.Call) or getattr(n.func,'id',None)!='Film':
            continue
        for k in n.keywords:
            if k.arg=='score':
                title=ast.literal_eval(n.args[0])
                file=ast.literal_eval(k.value)
                ensure(file.endswith('.wav') and Path(file).name==file,'Unexpected music asset '+file)
                by_score[file[:-4]].append(title)
    return by_score


def ambience():
    folder=D/'score/library/Ambience'
    index=read(folder/'index.json')
    src=index['sources']
    ensure(len(src)==6 and len(set(r['id'] for r in src))==6,'Ambience source count')
    for rec in src:
        p=local_file('20_London/'+rec['path'])
        ensure(p.parent==folder and rec['license']=='CC0-1.0','Recording identity')
        ensure(p.stat().st_size==rec['bytes'] and sha(p)==rec['sha256'],rel(p))
        rec['path']=rel(p)
    package=small(local_file('20_London/'+index['bank']))
    ensure(package['localSHA256']==index['sha256']and package['bytes']==index['bytes'],'Ambience pack')
    steps=[v for v in index['segments'] if v['kind']>=3]
    backgrounds=[v for v in index['segments'] if v['kind']<3]
    ensure(len(steps)==84 and len(backgrounds)==3,'Recording layout')
    return dict(rights='bigsoundbank',index=small(folder/'index.json'),recordings=src,package=package,
        generators=program('score/walk_banks.py','score/library/Ambience/README.md'),steps=len(steps),
        layers=backgrounds,monoHz=48000,stereoHz=24000)

def music():
    import wave
    base=D/'score'
    archive=read(base/'library/versilian.json')
    ensure(not archive['truncated'] and archive['sha'] in RIGHTS['versilian']['source'],'VSCO manifest revision')
    repo={e['path']:e for e in archive['tree'] if e['type']=='blob'}
    samples={}
    for table in ('instruments','chamber','pit_band'):
        file=base/(table+'.json')
        for i,row in enumerate(read(file)):
            key=row['file']
            loc=key.removeprefix('../Chamber/')
            p=local_file(Path('20_London/score/library/VSCO')/key)
            blob=repo[loc]['sha']
            ensure(key not in samples and p.stat().st_size==repo[loc]['size'] and
                   row.get('blob',blob)==blob,'VSCO entry '+key)
            samples[key]=dict(**sized(p),sourcePath=loc,gitBlobSHA1=blob,
                              ledger=rel(file)+'#/'+str(i),references={})
    results={}
    films=cinema_scores()
    titles=[
        ('Borrowed Light',['After the Shower','Recital','Orchestra']),
        ('Before the Call',['Before the Call','WebGL2 theatre']),
        ('Meridian',[]),('College Air',[])]
    known={t for t,_ in titles}
    titles.extend((file.name[:-11],[]) for file in sorted(base.glob('*.print.json')) if file.name[:-11] not in known)
    titles.extend([
        ('Rain • ambience',['After the Shower']),
        ('After the Shower',['After the Shower'])])
    for name,uses in titles:
        uses.extend(films.get(name,[]))
        wav=base/(name+'.wav')
        with wave.open(str(wav),'rb') as f:
            n,byte_width,hz,frames,ctype,_=f.getparams()
        ensure((n,byte_width,hz,ctype)==(2,3,48000,'NONE'),name+' PCM format')
        entry=results[name]=dict(pcm=dict(**sized(wav),rate=hz,channels=n,bits=byte_width*8,sampleFrames=frames),
            seconds=round(frames/hz,6),intendedUse=uses,rights=['study','versilian'])
        if name!='Rain • ambience':
            entry['listeningCopy']=small(base/(name+'.m4a'))
        else:
            entry['rights']=['study']
        if name in ('Rain • ambience','After the Shower'):
            entry['generators']=program('score/mise.py','video/edition.py')
            entry['inputs']=['20_London/score/foley.json'] if name.startswith('Rain') else [
                'Borrowed Light','Rain • ambience']
            continue
        events_file=base/('cues.json' if name=='Borrowed Light' else name+'.performance.json')
        events=read(events_file)
        sources=Counter(e.get('file',e.get('source')) for e in events)
        for src,count in sources.items():
            samples[src]['references'][name]=count
        entry.update(midi=small(base/(name+'.mid')),sheet=small(events_file),events=len(events),
                     tracks=len({e['part'] for e in events}),citedSamples=len(sources))
        if name=='Borrowed Light':
            entry['generators']=program('score/intonation.py','score/borrowed_light.py','score/performance.py','score/mise.py')
        else:
            code=['score/air.py','score/chamber_play.py']
            if name=='The Weatherglass':
                code.insert(0,'score/weather_glass.py')
            entry['generators']=program(*code)
            entry['composition']=small(base/(name+'.json'))
            report_file=base/(name+'.print.json')
            report=read(report_file)
            ensure((report['samples'],report['rate'],report['events'],report['tracks'])==
                   (frames,hz,len(events),entry['tracks']),name+' timing')
            entry.update(printReport=rel(report_file),levels=report['levels'])
            entry['pcm']['recordedSHA256']=recorded_hash(report['sha256'])
    return dict(filmScores=films,awaitingPrint=sorted(set(films)-set(results)),
        sources=dict(rights='versilian',revision=archive['sha'],tree=small(base/'library/versilian.json'),
        selection=program('score/sample_set.py','score/chamber.py','score/pit_band.py'),
        catalogued=len(samples),referenced=sum(bool(e['references']) for e in samples.values()),
        note='按固定版本 Git 树、采样表和磁盘长度核对。gitBlobSHA1 指含 Git 对象头的散列值。references 为演奏事件直接点名的次数。',
        files=list(samples.values())),
        tracks=results,notes='乐谱、演奏调度、空间混音与拟音为项目创作。用途来自脚本，不代表相关影片已全部输出。WAV 仅检查头部，散列引用录音导出日志。',
        synchronisation=program('score/pianola.py','video/campus.py','video/edition.py','video/call.py'),
        soundwalk=ambience(),
        soundDesign=[
          dict(kind='film',rights='study',sources=program('score/mise.py','score/foley.json','score/README.md'),
               note='水滴、风、脚步、车流、纸页和台口动静与镜头同步，以振荡、噪声和包络合成。'),
          dict(kind='realtime',rights='study',sources=program('viewer/sound3.hpp','viewer/sound3.md','viewer/foley3.hpp','viewer/hearing3.hpp','viewer/hearing_check.py','viewer/hearing_check.cpp','video/stroll.cpp','video/campus.py'),
               note='实时引擎按坐标、天气、朝向、遮蔽和步距混合录音与合成声，亦可供影片离线调用。数值模式中的露天听点还使用实时风场与太阳高度。未以现场声学测量校准。')])
def derived(scenes,audio):
    base=ROOT/'17_Exports/London'
    desk={}
    for file,log,code in [
        ('Recital','recital_open',['tools/recital_shop.py','architecture/recital.py']),
        ('Orchestra','Orchestra',['tools/pit_studio.py','tools/pit_release.py']),
        ('Before the Call','Before_the_Call',['video/call.py']),
        ('Quad Clock','Quad_Clock',['climate/day_blend.py'])]:
        report=D/'logs'/(log+'.json')
        info=read(report)
        row=desk[file]=dict(**sized(base/'Workshop'/(file+'.blend')),
                          recordedSHA256=recorded_hash(info['sha256']),audit=rel(report),scripts=program(*code))
        if file in ('Recital','Orchestra'):
            row['input']='Theatre geometry modules + Borrowed Light'
        if file=='Before the Call':
            ensure(info['source_hash']==desk['Orchestra']['recordedSHA256'] and
                   info['score_sha256']==audio['tracks'][file]['pcm']['recordedSHA256'],file)
            row['input']='Orchestra.blend + Before the Call.wav'
        if file=='Quad Clock':
            ensure(info['model']==scenes[LONDON]['recordedSHA256'],file)
            row.update(input='climate/checks/day',scene=LONDON,markers=info['marker_count'])
    air=base/'Workshop/Air over the Portico.blend'
    r=D/'logs/Air.json'
    if air.is_file() and r.is_file():
        audit=read(r)
        flow=D/'wake'
        study=read(flow/'audit.json')
        paths=read(flow/'paths.json')
        ensure(audit['data']==study['sha256']==paths['source'] and
               audit['source']==study['model_sha256']==scenes[LONDON]['recordedSHA256'],'Air study input')
        ensure(study['solver']['alarms']==study['checks']['crossings']==study['checks']['surface_nodes']==0,'Air paths')
        ensure(paths['decoded_samples']==audit['paths']*audit['frames'],'Air samples')
        desk['Air over the Portico']=dict(**sized(air),recordedSHA256=recorded_hash(audit['sha256']),
            audit=rel(r),scene=LONDON,frames=audit['frames'],trajectories=paths['segments'],
            input='quad.grid, 235.7 degrees, 3.78 m/s',files=[small(flow/name) for name in
                ('probes.csv','paths.csv','paths.json','audit.json','tracks.js','portico.js','lattice.js')],
            scripts=program('climate/pathlines.mm','climate/wake_blend.py','climate/wake_geometry.py',
                  'climate/wake_pack.py','climate/wake_study.py','wake/gpu.js','wake/flight.js'))
    p=base/'Workshop/Wilkins.blend'
    report=D/'logs/Wilkins.json'
    if report.is_file() and p.is_file():
        info=read(report)
        ensure(p.stat().st_size==info['bytes'] and not info['missing'] and not info['library_count'],'Wilkins workshop')
        desk['Wilkins']=dict(**sized(p),recordedSHA256=recorded_hash(info['sha256']),audit=rel(report),
            scripts=program('tools/mason_shop.py'),assets=info['assets'],packed=info['packed'],materials=info['materials'])
    s=D/'stage'
    checks=read(s/'checks.json')
    manifest=json.loads(text(s/'manifest.js').split('=',1)[1].strip().rstrip(';'))
    for rec in manifest['sources']:
        label=rec['name']
        match=desk[Path(label).stem]['recordedSHA256'] if label.endswith('.blend') else (
            audio['tracks'][Path(label).stem]['listeningCopy']['localSHA256'])
        ensure(rec['sha256']==match,label+' stage source')
    stage=dict(mode='WebGL 2',sources=manifest['sources'],manifest=small(s/'manifest.js'),audit=small(s/'checks.json'),
        payload=sized(s/'geometry.b64.js'),decodedSHA256=recorded_hash(checks['payloadSHA256']),
        code=program('stage/export_pit.py','stage/stageio.py','stage/check_pit.py'),
        motion=checks['motion'],materials=checks['materials'],trianglesByState=checks['trianglesByState'],
        note='解码后几何的散列来自 CPU 校验文件。颜色、粗糙度与金属度在导出时简化。')
    exchange=[]
    for folder in (base,base/'Field'):
        index=folder/'index.json'
        pieces=read(index)['parts']
        for item in pieces:
            p=local_file(folder/item['file'])
            ensure(p.parent==folder.resolve() and p.stat().st_size==item['bytes'],item['file'])
            recorded_hash(item['sha256'])
        exchange.append(dict(index=small(index),files=len(pieces),sites=dict(Counter(x['site'] for x in pieces)),
            bytes=sum(x['bytes'] for x in pieces)))
    gltf=dict(exports=exchange,scripts=program('exchange/build.py','exchange/exchange_glb.py',
        'exchange/bloomsbury_materials.py','exchange/lite.py','exchange/README.md'),
        note='按现有分件索引核对文件与长度。独立生成的静态分件采用 glTF 材质近似。每件散列、集合与坐标转换保留于原表。')
    viewers={}
    for name,key in [(LONDON,'bloomsbury'),(EAST,'east')]:
        path=D/'viewer/build'/key/'scene.json'
        report=read(path)
        ensure(report['sha256']==scenes[name]['recordedSHA256'],name+' viewer')
        viewers[name]=dict(manifest=small(path),materials=len(report['materials']),
            rgbTags=rel(path)+'#/materials',triangles=report['triangles'],skipBevel=report['skip_bevel'],
            atlas=sized(path.with_name('atlas.ucl')),skies=sized(path.with_name('skies.ucl')))
    viewer=dict(releases=viewers,generators=program('viewer/export3.py','viewer/surface3.metal'),
        diffuse=[x+'_Diffuse.jpg' for x in ('old_sandstone_02','asphalt_02','mixed_brick_wall','tree_bark_03','worn_mossy_plasterwall')],
        hdr=[x+'_hdri.hdr' for x in ('kloofendal_overcast_puresky','qwantani_dusk_2_puresky','kloofendal_38d_partly_cloudy_puresky')],
        note='两区各选 5 张通用漫反射和 3 张 HDR，经缩放和亮度归一化写入独立数组。主校区另含 6 幅挂画。')
    folder=D/'climate'
    data=folder/'checks/day'
    surface=read(folder/'assets/surface.json')
    geom=read(data/'geometry.json')
    run=read(data/'run.json')
    ensure(geom['sha256']==surface['sha256']==scenes[LONDON]['recordedSHA256'],'field geometry')
    climate=dict(site=LONDON,projection=rel(folder/'assets/surface.json'),geometry=small(data/'geometry.json'),
        solver=program('climate/project.py','climate/physics.hpp','climate/compute.metal','climate/solar_day.mm',
            'climate/day_pack.py','climate/day_blend.py','climate/Validation.md','climate/README.md'),
        sample=small(data/'run.json'),settings={k:run[k] for k in (
            'year','doy','wind_10m','wind_from','cloud','air','room','ground','snap_min','thermal_dt_s','samples')},
        optionalWeather='openmeteo',
        note='投影自 011 表面。整日算例采用给定边界和材料热参数，未作校园传感器标定。程序可独立运行，使用者可另行请求天气数据。')
    guide=read(D/'research/access.json')
    atlas=read(D/'atlas/register.json')['summary']
    ensure(atlas['sha256']==scenes[LONDON]['recordedSHA256'] and
           {x['scene_sha256'] for x in guide['scenes'].values()}=={v['recordedSHA256'] for v in scenes.values()},'place registers')
    return dict(workshop=desk,stage=stage,exchange=gltf,viewer=viewer,climate=climate,
        places=dict(index='20_London/research/access.json',places=len(guide['places']),
                    atlas='20_London/atlas/register.json',counts=atlas['counts']))


def special(casts):
    f=read(D/'research/pit_fit.json')
    figures=read(D/'data/cast/index.json')
    studies=[dict(name=r['name'],url='https://tevy.dev/models/'+r['slug'],terms=r['license']) for r in figures]
    return dict(
        figures=dict(rights='hsrd',sources=casts,roles='20_London/logs/UCL_011.json',
            archives=[sized(D/'data/cast'/(name+'.blend'))for name in ('Rehearsal','Break','Runners','Pages')],
            preparation=program('tools/scan_metadata.py','tools/obtain_scans.py','tools/company.py',
                'tools/seating.py','tools/cycling.py','tools/reading.py','tools/recess_bake.py',
                'architecture/gait.py','architecture/fitting.py','architecture/study_pose.py'),
            staging=program('architecture/people.py','architecture/study_break.py','architecture/readers.py',
                'architecture/cyclesport.py','architecture/recess.py','architecture/roster.py','research/recess.md'),
            note='四组动作库作为构建输入追加到场景。counts 指对应日志字段逐条计数，非人数。档案散列不等同于加工后的服装贴图散列。'),
        fonts=[
          dict(rights='dm',input=small(D/'data/type/DM_Sans.ttf'),scripts=program('tools/bunting.py',
            'architecture/civic.py','architecture/medallion.py'),use='西立面挂画字样与石刻轮廓'),
          dict(rights='shippori',input=sized(D/'research/peacegarden_ShipporiMincho-Regular.ttf'),
            scripts=program('tools/peacegarden_glyphs.py','architecture/peacegarden_inlay.py','architecture/peacegarden.py'),
            use='纪念碑字形转为可编辑网格，成品不要求另装此字体')],
        artworks=dict(rights=['identity','study'],evidence='20_London/east/README.md',
            credits=['Luke Jerram · Gaia','Larry Achiampong and David Blandy · Trēow of Time','Emma Hart · Hear Now'],
            note='作品部件、表面与位置为项目空间研究，未复制原作影片或录音。地球与云层图另列原始来源。'),
        researchOnly=[
          dict(rights='reference',name='实地照片、图纸、档案网页与摄影对照',sources=[
            '01_Research/RESEARCH_DATABASE.md','20_London/research/Axis.md','20_London/research/Order.md',
            '20_London/research/cornice.md','20_London/research/Access.md','20_London/east/README.md'],
            note='用于透视标定、细部观察、尺度和功能核实。研究目录或图版可能另存对照图，未列为母版打包纹理。'),
          dict(rights='reference',name='Wilkins · Corinthian capital',
            credit='orangeaurochs, 2011',terms='CC BY 2.0',use='研究图局部裁切与缩放',
            source='https://commons.wikimedia.org/wiki/File:Corinthian_capital,_University_College_London.jpg',
            url='https://creativecommons.org/licenses/by/2.0/',evidence='20_London/research/Order.md'),
          dict(rights='reference',name='University College London 2026-04-27',
            credit='Matt Brown, 2026',terms='CC BY 4.0',use='研究图局部裁切与缩放',
            source='https://commons.wikimedia.org/wiki/File:University_College_London_2026-04-27.jpg',
            url='https://creativecommons.org/licenses/by/4.0/',evidence='20_London/research/cornice.md'),
          dict(rights='reference',name='Camden · Bloomsbury Theatre Current Plans',source=f['sheet'],
            recordedSHA256=recorded_hash(f['source_sha']),calibration='20_London/research/pit_fit.json',marks=f['marks'],
            note='PDF 第三页的曲线拟合，导入参数构造舞台轮廓。'),
          dict(name='tevy · 5 组适配测试',credit='tevy',ledger='20_London/data/cast/index.json',references=studies,
            note='按 CORE 区分试用模型与最终 HSRD 角色来源。未将这些测试文件计作已嵌入的角色。')])
def inventory():
    common=polyhaven()
    casts={}
    scenes={}
    for key,p in LOG.items():
        m=read(p)
        scenes[key]=scene(key,m,common,casts)
        if key==LONDON:
            palette=geometry_palette(m['materials'])
        del m
    ensure('probe'in scenes[EAST]['packed'],'The East inventory requires logs/UCL_East_002_assets.json')
    ensure(all(not x['packed']['unidentified'] for x in scenes.values()),'Unclassified packed images')
    # These categories are intentionally disjoint. A map used by the viewer
    # can be absent from both .blend payloads.
    audio=music()
    products=derived(scenes,audio)
    in_blend={file for x in scenes.values() for file,e in x['packed']['images'].items() if e['rights']=='polyhaven'}
    viewer=set(products['viewer']['diffuse']+products['viewer']['hdr'])
    ensure(viewer<=set(common),'viewer map')
    map_status=dict(known=len(common),inEitherBlend=len(in_blend),rights='polyhaven',
        importScripts=['04_Scripts/assets.py','20_London/tools/extra_scans.py'],
        viewerOutsideBoth=[map_record(f,common) for f in sorted(viewer-in_blend)],
        outsideBothAndViewer=[dict(file=f,ledger=common[f][2]) for f in sorted(set(common)-viewer-in_blend)],
        note='按文件名对两个母版合集去重。未使用清单不判断其他工作文件、分件或旧版。')
    versions={v.split('==')[0]:v.split('==')[1]for v in text(D/'requirements-apple.txt').splitlines() if '=='in v}
    deps=dict(platform='macOS arm64 / Python 3.13.3',versions=versions,
        manifest=small(D/'requirements-apple.txt'),instructions=program('Rebuild.md','east/README.md'),
        projectPaths=['02_GIS','04_Scripts','08_Textures','19_Campus','20_London'],
        external=['macOS 13+, Xcode Command Line Tools, Metal, AVFoundation for native applications',
             'sips for rebuilding texture reductions from the original scan archives',
             'curl for fetching missing instrument samples',
             'Browser with WebGL 2 for theatre', 'Node.js for selected release checks',
             'FFmpeg via imageio-ffmpeg for films and mixes', 'pypdfium2 for optional plan digitisation'],
        notes='本工具默认只依赖 Python 标准库。网页和 Mac 应用各有导出数据。查看已打包的 Blender 工程无需单独安装建模环境。')
    out=dict(schema='PROJECT_UCL/london-assets/1',root='PROJECT_UCL',
        sourceRegisters=[
            '00_Project_Management/ASSET_REGISTRY.json','00_Project_Management/PROJECT_BRIEF.md',
            '01_Research/RESEARCH_DATABASE.md','20_London/CORE.md','20_London/east/README.md',
            '20_London/research/Access.md','20_London/score/README.md'],
        audit=dict(tool='20_London/tools/asset_inventory.py',
            localSHA256='本次对小型本地文件计算的 SHA-256，源码取登记时内容。',
            recordedSHA256='引自发布、下载或导出日志。默认登记不会重读母版、大型图像库、GIS 或录音母带。',
            embeddedSHA256='指定版本母版探针读取的图像编码字节摘要，未解码像素。材料图绑定包含节点引用，不等于实际可见。',
            recordedArchiveSHA256='来自数据集下载记录。原始归档和再加工文件不同。',
            gitBlobSHA1='来自固定版本 Git 文件树。校验长度和采样索引，未重新读取录音库。'),
        rights=RIGHTS,geography=geographic(),scenes=scenes,textureLibrary=map_status,
        evidenceGrades=dict(A='官方资料或可靠测量',B='多来源交叉对照',C='照片比例推估及设计值',D='占位'),
        materialStudies=studies(),bloomsburyPalette=palette,**special(casts),audio=audio,products=products,dependencies=deps)
    verify_paths(out)
    return out


def verify_paths(data):
    seen=set()
    def visit(v):
        if isinstance(v,dict):
            for item in v.values():visit(item)
        elif isinstance(v,(list,tuple)):
            for item in v:visit(item)
        elif isinstance(v,str):
            ensure('/Users/' not in v and '/private/' not in v,'Machine-specific text in registry')
            if re.match(r'^\d\d_[A-Za-z_]+/',v):
                path=v.split('#/')[0]
                if ', ' not in path and path not in seen:
                    seen.add(path)
                    ensure(local_file(path).is_file(),path)
    visit(data)
def markdown(d):
    west,east=d['scenes'][LONDON],d['scenes'][EAST]
    ep=east['packed']['probe']
    prod=d['products']
    glbs=prod['exchange']['exports']
    climate=prod['climate']['settings']
    mat=d['bloomsburyPalette']
    sound=d['audio']
    music=sound['tracks']
    lib=d['textureLibrary']
    sc=d['materialStudies']
    mapnames={name:v['packed']['roles'] for name,v in d['scenes'].items()}
    direct=bool(west['packed'].get('probe'))
    recording=sound['sources']
    def link(title,path):
        return '['+title+'](../'+path.replace(' ','%20')+')'
    chunks=[]
    add=chunks.append
    add(f"""# PROJECT UCL · 伦敦双校区资产与材质登记

本卷记录 {link(LONDON,west['path'])} 和 {link(EAST,east['path'])} 中实际保存的资源，并把构建原料、研究图版与独立衍生作品分开。逐项文件名、作者、许可、材质键及校验依据见 [机器可读清单](LONDON_ASSET_REGISTRY.json)。此前 UCL_008 的数据保留在[原登记](ASSET_REGISTRY.json)。

[空间索引](../20_London/research/Access.md)可查 {prod['places']['places']} 处空间的入口、机位、路线和未完成范围。条目按空间划分，一栋楼可能占多项。所有室内均为局部还原。[建模资料](../20_London/CORE.md)和[东校区说明](../20_London/east/README.md)提供原始出处。

## 两份母版能核实什么

| 工程 | 对象 | 相机 | 路线 | 材质数据块 | 有对象槽引用 | 打包图像 |
|---|---:|---:|---:|---:|---:|---:|
| Bloomsbury | {west['objects']:,} | {west['cameras']:,} | {west['registeredTracks']} | {west['materialCount']:,} | {west['materialsInObjectSlots']:,} | {west['packed']['reported']} |
| Stratford | {east['objects']:,} | {east['cameras']:,} | {east['registeredTracks']} | {ep['materialCount']} | {ep['usedMaterialCount']} | {east['packed']['reported']} |

两份工程各有一套坐标，单位为米。Bloomsbury 的 Y 轴从真北顺时针转 55.7°，东区的 Y 轴指北。两份工程均无外链 Blender 库，未发现缺失的文件图像。机位和路线编号在两份工程中各自使用。

- 主校区的[生成记录](../20_London/logs/UCL_011.json)、[复开检查](../20_London/logs/UCL_011_open.json)和[轨迹检查](../20_London/logs/UCL_011_walk.json)指向同一母版。轨迹检查共 {west['walkSamples']:,} 个采样，省略了部分倒角计算。[动态物体检查](../20_London/logs/UCL_011_motion.json)另存。
- 东区的[生成记录](../20_London/east/logs/UCL_East_002.json)、[轨迹检查](../20_London/east/logs/UCL_East_002_walk.json)和[逐材质读取结果](../20_London/logs/UCL_East_002_assets.json)一致。轨迹检查包含倒角，共 {east['walkSamples']:,} 个采样。重算的 {east['layers']['verifiedInputCount']} 项构建输入摘要全部匹配。
- 两组轨迹检查均未记录碰撞事件。检查只针对保存的摄影机路线和相应模型版本，无法证明其他位置可通行，也不能替代实际场地指引。

## 材质与纹理

| 图像用途 | Bloomsbury | Stratford | 实际材料来源 |
|---|---:|---:|---|
| 表面通道 | {mapnames[LONDON]['surface']} | {mapnames[EAST]['surface']} | 通用实物扫描，分漫反射、粗糙度和位移通道 |
| 环境光 | {mapnames[LONDON]['sky']} | {mapnames[EAST]['sky']} | 通用 HDR 天空 |
| 服装与人物表面 | {mapnames[LONDON]['wardrobe']} | 0 | HSRD 扫描的缩小版 UV 贴图 |
| 西立面展旗 | {mapnames[LONDON]['banner']} | 0 | 五幅程序图案与一幅标记图 |
| 地球和云层 | 0 | {mapnames[EAST]['globe']} | NASA 与 NOAA 图像 |

通用图像库的 {lib['known']} 个文件中，两个母版按名称去重后共打包 {lib['inEitherBlend']} 个。清单中 scenes → 版本 → packed → images 分别标注通用纹理的作者、原始图像页和素材台账。图像数量按文件计，一种表面可有多张纹理。HDR 为照明来源，不包含模拟校园立面的摄影背景。

东区 {east['packed']['reported']} 张图像的嵌入字节摘要全部匹配来源记录。节点中可直接看到，名为 granite 的材质引用 rough_plaster_03，铺面和人行道的一组材质则引用 old_sandstone_02。两组贴图借用的是颗粒和凹凸特征。仅凭材质名称或图像名称无法确定现场岩性。""")
    if direct:
        add('主校区另有[逐材质读取结果](../20_London/logs/UCL_011_assets.json)，含节点引用与图像嵌入字节的 SHA-256。')
    else:
        add('主校区按打包图像名称、来源台账和复开计数对应。此处未逐张重读嵌入字节。HSRD 的下载散列只代表加工前的档案。')
    add(f"""[基础材质](../04_Scripts/finishes.py)与[完成面程序](../20_London/architecture/masonry.py)将颜色、空间采样、凹凸、湿度和积雪输入着色器。bloomsburyPalette 把建模前的 {mat['keyCount']:,} 个材质键对照当前源码，其中 {mat['matched']:,} 个查到静态十六进制色值，另 {len(mat['dynamicOrNotLocated'])} 个动态或未定位的键单独列出。候选值可能被节点逻辑覆盖。后置材质、几何节点和动作库还会改变发布版的数据块数量。

## 真实程度的边界

依[项目原始分级](PROJECT_BRIEF.md)记录。A 有官方资料或可靠测量，B 有多项来源支持，C 为估算或设计值，D 为占位。一行内可并存多个等级。即使尺寸有明确记录，色差、磨损和反射参数仍须分别验证。

| 区域与依据 | 等级 | 如何制作 | 仍待核实 |
|---|---|---|---|""")
    chunks[-1]+='\n'+'\n'.join('| '+link(item['area'],item['evidence'][0])+' | '+item['grades']+' | '+
        item['method']+' | '+item['limit']+' |' for item in sc)
    add(f"""## 地形、天空和热环境

- **形状与位置**　© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。原校园摘录、[Bloomsbury 扩区](../19_Campus/geo/LICENSE.md)、[东区公园](../19_Campus/east/README.md)和 2026 年 12 月 14 日 [Geofabrik Greater London](../20_London/survey/london.source.json)分批投影。衍生数据库范围及版本说明见 [CORE](../20_London/CORE.md)。中心城区远景中有 {west['district']['block']:,} 个建筑体量，实际开窗、贴面和用途未逐个调查。
- **高程与绿化**　[DSM](../20_London/survey/dsm.source.json) 和 [DTM](../20_London/survey/dtm.source.json) 是 1 米复合栅格，来源调查日期不同。© Environment Agency copyright and/or database right 2022. All rights reserved. [树点](../20_London/survey/camden.source.json) © London Borough of Camden. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). [OSTN15](../20_London/survey/OSTN15.source.json) 用于配准。Contains OS data © Crown copyright and database right.
- **渲染天气**　[主校区光学程序](../20_London/architecture/optics.py)有 {len(west['weather']['states'])} 组灯光状态，默认 {west['weather']['default']}。逐项列于 scenes → UCL_011 → weather，含日序、UTC 小时、光束、天空、曝光和空气衰减尺度。[东区生成器](../20_London/east/build_east.py)调整太阳方位及夏季亮度，默认 {east['weather']['default']}。两校区均以选定光照模拟建筑氛围。
- **数值算例**　[Field Lab](../20_London/climate/README.md)从主校区模型取表面与树冠。[离线算例](../20_London/climate/checks/day/run.json)选择 {climate['year']} 年第 {climate['doy']} 天，10 米风速 {climate['wind_10m']:.1f} m/s、来向 {climate['wind_from']}°、云量 {climate['cloud']:.0%}，每 {climate['snap_min']} 分钟输出。热参数和边界是情景假设，未接校园传感器。[数值验证](../20_London/climate/Validation.md)记录受控试验。应用可另行请求 [Weather data by Open-Meteo.com](https://open-meteo.com/)，属于可选的格点天气数据，使用时另查[服务条款](https://open-meteo.com/en/terms)。

## 人物、字体与研究图版

1. **扫描人物**　[Digital Reality Lab · HSRD-100](https://huggingface.co/datasets/digitalrealitylab/HSRD-100)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[{len(d['figures']['sources'])} 份扫描来源](../20_London/research/hsrd.txt)按姿态编号与固定版本定位。项目修改底网、关节、贴图、动作和道具，以四套动作库追加角色。另有[课间摆姿](../20_London/research/recess.md)。同一角色可出现在多处，未按 UCL 师生本人制作。扫描 023046 的第二个 UV 区域缺少漫反射图，该处采用原始 OBJ 顶点色回填。另有五组 [tevy](../20_London/data/cast/index.json) 模型标注 CC0，供适配试验使用。
2. **图案和文字**　[展旗脚本](../20_London/tools/bunting.py)重新绘制图案与标记。[DM Sans](../20_London/data/type/OFL.txt) 用于展旗文字和石刻轮廓，[Shippori Mincho](../20_London/research/peacegarden_OFL.txt) 用于[纪念碑字形](../20_London/tools/peacegarden_glyphs.py)。两套字体的原许可均为 SIL OFL 1.1。
3. **研究资料**　[柱头研究](../20_London/research/Order.md)的局部对照来自 orangeaurochs，2011，CC BY 2.0。[回廊图版](../20_London/research/cornice.md)局部来自 Matt Brown，2026，CC BY 4.0。两处均作了裁切与缩放。校方、建筑师和承包商实景图用于辨形及[视点标定](../20_London/research/Axis.md)。[剧院图纸](../20_London/research/pit_fit.json)取 {d['researchOnly'][3]['marks']} 个标记用于曲线拟合。以上图版与原图均未列入两份母版的表面纹理。
4. **公共艺术**　[东校区说明](../20_London/east/README.md)列出 Luke Jerram 的 Gaia、Larry Achiampong 和 David Blandy 的 Trēow of Time、Emma Hart 的 Hear Now。模型独立制作空间与装置几何，未取用现场影片或声轨。地球纹理由 [The Blue Marble](https://svs.gsfc.nasa.gov/2915) 和 [合成云图](https://svs.gsfc.nasa.gov/4439) 组合，分别署名 Reto Stockli、NASA/GSFC、NASA Earth Observatory 与 NOAA Climate Prediction Center、NASA Scientific Visualization Studio。

## 配乐和声音

[配乐说明与曲谱](../20_London/score/README.md)记录写作与混音。下表按脚本的剪辑用途列示，影片交付情况另查成片记录。WAV 母带均为 48 kHz、双声道、24 位 PCM。

| 作品 | 秒 | 音符 | 演奏轨 | 直接引用采样 | 设定用途 |
|---|---:|---:|---:|---:|---|""")
    chunks[-1]+='\n'+'\n'.join(f"| {link(name,row['pcm']['path'])} | {row['seconds']:g} | {row.get('events','—')} | "+
        f"{row.get('tracks','—')} | {row.get('citedSamples','—')} | {'、'.join(row['intendedUse'])} |" for name,row in music.items())
    if sound['awaitingPrint']:
        add('下列已分配给剪辑的曲目尚未读到导出报告。'+ '、'.join(sound['awaitingPrint']))
    add(f"""[VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) 由 Versilian Studios 发布，Sam Gossner 和 Simon Dalzell 录音，Elan Hickler / Soundemote 剪辑。[随库许可](../20_London/score/library/VSCO/LICENSE)标注 CC0 1.0。固定版本采样表共 {recording['catalogued']} 项，逐音事件直接点名其中 {recording['referenced']} 项。audio → sources → files 保留 Git 对象摘要、索引与每曲引用次数。作曲、配器、演奏调度、空间反射和混音由项目脚本完成。

[影片拟音](../20_London/score/mise.py)按镜头合成雨水、鞋底、车辆与纸声等。[实时声音](../20_London/viewer/sound3.md)将 Joseph Sardin 的 [6 段 CC0 录音](../20_London/score/library/Ambience/README.md) 制成 84 个单声道脚步片段和 3 层双声道环境音，按天气、位置、遮蔽、朝向和步距与合成声混合。气候模式下方位与力度另取决于耳边气流。录音和音色库摘要见 audio → soundwalk。亦可由 [stroll.cpp](../20_London/video/stroll.cpp) 离线输出。两套声音均未使用 UCL 实地录音。

## 其他交付格式

- [Workshop](../17_Exports/London/Workshop/) 登记 {'、'.join(prod['workshop'])}。各工程的脚本、日志与摘要见 products → workshop。[乐池剖视台](../20_London/stage/index.html)使用 Orchestra 与 Before the Call 的几何和动作，并对齐对应曲目的 AAC 副本。[CPU 校核](../20_London/stage/checks.json)验证了 {prod['stage']['motion']['frames']} 帧的升降及 {prod['stage']['motion']['pianoAttacks']} 次钢琴击键。
- [分区交换索引](../17_Exports/London/index.json)有 {glbs[0]['files']} 件，[Field](../17_Exports/London/Field/index.json) 有 {glbs[1]['files']} 件。文件长度全部核对，逐件摘要保留在原索引。[转换说明](../20_London/exchange/README.md)列出 glTF 对材质及几何的简化。
- [Metal 导出器](../20_London/viewer/export3.py)使用漫反射图集、三张天空和运行时材质标签。标签与颜色见 [Bloomsbury](../20_London/viewer/build/bloomsbury/scene.json) 和 [East](../20_London/viewer/build/east/scene.json)。两区对应 {prod['viewer']['releases'][LONDON]['materials']:,}、{prod['viewer']['releases'][EAST]['materials']:,} 项。两份母版都未打包的 mixed_brick_wall_Diffuse.jpg 也会进入实时查看器图集。转换会改变微表面、透明和程序纹理表现。

## 许可范围与待确认事项

[Poly Haven](https://polyhaven.com/license) 通用图像、VSCO 录音采样、字体、地理数据库与扫描人物各自遵循来源说明。清单的 rights 字段按本地档案记录对应范围。未找到将整套工程、剧本、原创曲目与全部第三方作品统一开放的声明。

准备公开发布前，请分别确认图版与实景照片的传播权限、NASA 与 NOAA 各原文件的转发条件、OSTN15 随附条款、演员肖像、UCL 和交通标记、展旗宣传文字与现代艺术作品的使用范围。署名不代表机构、演员或作者认可这次建模。

## 重建与核对

[重建说明](../20_London/Rebuild.md)与[环境锁定表](../20_London/requirements-apple.txt)记录工具链。建模使用 Python 3.13.3、bpy 5.2.5、NumPy、SciPy、Shapely、Pillow、fontTools 等。重提地图需要 osmium 与 pyproj，混音与编码调用 FFmpeg。原生应用另需 Apple Silicon、Metal 与 Xcode 命令行工具，乐池网页要求 WebGL 2。请保留 04_Scripts、08_Textures、19_Campus 与 20_London 的原相对路径。

London 的 {len(west['layers']['modules'])} 个主模块按日志顺序登记。scenes → UCL_011 → layers → include 保留前九个基础模块之后的完整扩展参数。东区各输入的 SHA-256 单独保留在[生成记录](../20_London/east/logs/UCL_East_002.json)。重建时请使用新版本名。

在完整制作目录 PROJECT_UCL/20_London 下运行。第一条只读核对，第二条依据现有日志刷新本卷两个文件。两条命令均仅用 Python 标准库。

    python3 -B tools/asset_inventory.py --check
    python3 -B tools/asset_inventory.py

默认核对会比对原始日志、登记文件、关键输入摘要和文件长度。localSHA256 表示此次重算的小文件摘要，recordedSHA256 表示来源记录中的摘要，embeddedSHA256 表示先前从指定母版探针取出的编码字节摘要。默认核对会重读漫游的六段原始录音和音色库，不重读整套母版、地理栅格、GLB、乐器采样库或成品配乐 WAV 载荷。若要逐字节复核某个大文件，请将其 SHA-256 与清单或对应日志比对。""")
    return '\n\n'.join(chunks)+'\n'
def generate(check):
    data=inventory()
    doc=markdown(data)
    targets={PM/'LONDON_ASSET_REGISTRY.json':encode(data),PM/'LONDON_ASSETS.md':doc}
    for ref in re.findall(r'\]\(([^)]+)\)',doc):
        if not ref.startswith('https://'):
            p=PM/ref.replace('%20',' ')
            ensure(p in targets or p.exists(),'Local link target not found '+ref)
    if check:
        stale=[rel(file) for file,contents in targets.items() if not file.is_file() or text(file)!=contents]
        if stale:
            raise SystemExit('Missing or out-of-date ledger: '+', '.join(stale))
    else:
        for p,s in targets.items():output(p,s)
    print('Verified' if check else 'Wrote',', '.join(rel(p) for p in targets))
    for name,s in data['scenes'].items():
        r=s['packed']
        print(name,r['identified'],'packed images',r['roles'])
    audio=data['audio']
    print('Workshop',', '.join(data['products']['workshop']))
    print('Scores',', '.join(name for name,r in audio['tracks'].items() if 'events' in r),
          '· referenced samples',audio['sources']['referenced'],'of',audio['sources']['catalogued'])
    if audio['awaitingPrint']:
        print('No completed audio export report yet:',', '.join(audio['awaitingPrint']))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--probe',choices=(EAST,LONDON),help='Optional Blender audit of exactly one version')
    modes.add_argument('--check',action='store_true',help='Verify current registry without rewriting it')
    args=parser.parse_args()
    if args.probe:
        probe(args.probe)
    else:
        generate(args.check)


if __name__=='__main__':
    main()
