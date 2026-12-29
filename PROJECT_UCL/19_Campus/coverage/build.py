"""Generate a bilingual search index of selected destinations from the two scene logs.
Offline. Only the three generated files under coverage/ are overwritten.
"""
import argparse,csv,hashlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
C=D.parent
BASE=C.parent
MAP='https://maps.ucl.ac.uk/downloads/campus-map.pdf'
LIB='https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/'
DIR=LIB+'ucl-libraries'
EAST='https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/visit-us'
ENG='https://www.ucl.ac.uk/engage/museums-collections/'
NAMES={'B':'UCL_010','E':'UCL_East_001'}
def read(f):return json.loads(Path(f).read_text(encoding='utf-8'))
data={k:read(C/'logs'/f'{name}.json')for k,name in NAMES.items()}
audit={k:read(C/'logs'/f'{name}_walk.json')for k,name in NAMES.items()}
ways={k:{q['id']:q for q in read(C/filename)}for k,filename in [('B','geo/ways.json'),('E','east/ways.json')]}
old={q['osm_id']:q for q in read(BASE/'00_Project_Management/BUILDING_REGISTRY.json')['records'] if q.get('modeled')}
context={q['id']:q for q in read(C/'geo/index.json')['records']}
records=[]
def add(code,zh,en,also,address,grid,osm,cams,tracks,done,gap,helpful,evidence,url,doc='',area='Bloomsbury',status=None):
    k=code[0] if code[0]in NAMES else ('B' if osm else '')
    if k=='E':area='Stratford · UCL East'
    wids=[osm] if isinstance(osm,int) else list(osm)
    footprint=[]
    for i in wids:
        if i not in ways.get(k,{}) and i not in old:raise ValueError((code,i))
        obj=ways[k].get(i,{})
        footprint.append({'id':i,'name':obj.get('name') or old.get(i,{}).get('name',''),
          'url':f'https://www.openstreetmap.org/way/{i}','snapshot':('east/' if k=='E' else 'geo/')+'ways.json' if obj else 'BUILDING_REGISTRY.json'})
    if code.startswith('P'):
        if wids:assert all(i in old or i in context for i in wids),code
        status=status or ('仅建筑外观' if osm and osm in old else '仅街区体量' if osm else '未确认专门模型')
    else:status=status or ('室内局部可进' if k=='B' else '外景可达')
    scene=NAMES.get(k,'');vis=[];cameras=[]
    if k:
        lookup={v['id']:(title,v) for title,v in data[k]['tracks'].items()}
        for i in cams:cameras.append({'id':i,'title':data[k]['cameras'][str(i)]['name']})
        for i in tracks:
            title,meta=lookup[i];result=audit[k]['traces'][title]
            assert result['frames']==meta['frames'] and audit[k]['sha256']==data[k]['sha256']
            vis.append(dict(id=i,title=title,frames=meta['frames'],flags=len(result['flags'])))
    if doc:assert (C/doc).is_file()
    records.append(dict(code=code,zh=zh,en=en,also=also,area=area,address=address,grid=grid,
        status=status,scene=scene,footprints=footprint,cameras=cameras,walks=vis,modeled=done,missing=gap,
        field_priority=helpful,evidence=evidence,url=url,map_url=(MAP+'#page='+grid[0] if grid else ''),study=doc))
add('B01','主庭院、威尔金斯楼与主图书馆','Main Quad · Wilkins Building · Main Library',
    'Portico, Octagon, Flaxman Gallery, Donaldson, North Cloisters, South Cloisters, 法律阅览室, 穹顶',
    'Wilkins Building, Gower Street, WC1E 6BT','2 D3',680050665,[40,41,42,43,44,47,48,49,82],[92,93,94,96,116],
    '主庭院、门廊、南北回廊、八角厅、Flaxman Gallery、Donaldson 法律阅览室',
    '其他学科馆藏、完整后翼与地下餐厅','门廊轴线、Flaxman 天眼下方与阅览室台阶的相接关系',
    '校方场地资料、导览与改建记录，开间与楼梯推定',LIB+'main-library','Wilkins.md')
add('B02','杰里米·边沁厅','Jeremy Bentham Room','JBR, Wilkins Terrace, 讲座厅',
    'Wilkins Building, Gower Street','2 D3',680050665,[45],[95,119],
    '从八角厅进入会场、讲座布置、露台连接','其他布置与服务空间','从门内拍至讲台，反拍门与露台的位置',
    '场地说明和照片，缺尺寸图，使用宿主楼轮廓','https://studentsunionucl.org/how-to/clubs-and-societies/how-to-book-union-room','Wilkins.md')
add('B03','花园厅','Garden Room','Japanese Garden, South Cloisters, 室内乐, 日式花园',
    'Wilkins Building, South Cloisters, ground floor','',680050665,[46],[97,106],
    '花园、南回廊至琴房，音乐会布置','真实琴位、附房与完整声学构件','从南回廊拍门洞、窗高和钢琴相对位置',
    '音乐会资料，未取得带尺寸平面，轮廓仅指 Wilkins','https://www.ucl.ac.uk/chamber-music/concert-diary','Wilkins.md')
add('B04','十字楼学习中心','Cruciform Building · Cruciform Hub','图书馆, Cruciform Library, lower ground',
    'Gower Street, WC1E 6AE','2 B3',863409196,range(70,78),[90,91,117],
    '入口、下行楼梯、借阅台、安静阅览翼、部分教学座席','地上楼层与地下其他分区','门厅至地下一层的梯段与转折全景',
    '建筑师平面与剖面，地下标高推定','https://www.ucl.ac.uk/library/what-cruciform-hub','Cruciform.md')
add('B05','学生中心','Student Centre','Student Center, Gordon Street, Jeremy Bentham Auto-icon, Cafe, Roof terrace',
    '27–28 Gordon Square, WC1H 0AW · Gordon Street 一侧入口','2 D3',681098586,range(50,55),[98,99,100,107,118],
    'B2 至四层的代表空间、夹层花园入口、中庭与屋顶','局部后勤、无障碍连接、Auto-icon 实物','从夹层拍向花园，带上门槛及高差',
    '建筑师平剖面与校方介绍，楼层和座位按图拟合',LIB+'student-centre','Student_Science.md')
add('B06','科学图书馆','Science Library','DMS Watson Building, Research Grid, Maths, 数学书库',
    'DMS Watson Building, Malet Place, WC1E 6BT','2 C4',849005554,range(55,60),[101,102,109],
    '入口坡道、服务台、五层阅览空间、三层数学书库、四层 Research Grid','书架逐排定位、非公共空间及 Petrie 室内连接',
    '三层末端书架和四层门厅与楼梯的相对关系','馆藏楼层表、导览与照片，缺现状尺寸图',LIB+'science-library','Student_Science.md')
add('B07','考古学院图书馆','Institute of Archaeology Library','IoA, archaeology library, Gordon Square, 考古图书馆',
    '31–34 Gordon Square, WC1H 0PY · fifth floor','2 E4',40205772,[60,61,62,63,69],[103,107,108],
    '学院入口、上楼路径、五层阅览区和靠窗书桌','其余楼层完整房间、书库准确次序','五层楼梯平台、门口与靠窗桌连续视角',
    '学院说明和照片，楼梯尺寸与分间推定',LIB+'institute-archaeology-library','IOE_Archaeology.md')
add('B08','教育学院与纽萨姆图书馆','IOE · Newsam Library','Institute of Education, IOE Library, Bedford Way, Lasdun',
    '20 Bedford Way, WC1H 0AL','2 F7',[51517608,789265602],[64,65,66,67,68],[104,105,108],
    'Level 3 接待、Level 4 馆门、馆内三层楼梯与阅览区','其他教学侧翼、活动电梯及翻新后的陈设','入口到步行平台的高差，馆内天窗及楼梯侧视',
    '导览逐字稿、楼层说明和室内照片，三层标高推定',LIB+'ioe-library','IOE_Archaeology.md')
add('B09','皮特里博物馆','Petrie Museum of Egyptian and Sudanese Archaeology','Petrie Museum, Egyptology, Malet Place',
    'Malet Place, WC1E 6BT','2 C5',27703085,range(33,37),[109,110,111],
    '入口楼梯、陶器厅、铭文厅及简化展品','馆藏库、后楼梯、藏品复刻、与 Science Library 室内连通',
    '两厅之间的台阶和展柜轴线','参观手册与分区图，无完整尺寸图',ENG+'petrie-museum-egyptian-and-sudanese-archaeology/visit-petrie-museum','Petrie.md')
add('B10','格兰特动物博物馆','Grant Museum of Zoology','Rockefeller Building, Micrarium, Grant Museum, 标本馆',
    'Rockefeller Building, 21 University Street, WC1E 6DE','2 B4',40916732,[37,38,39],[112,113,117],
    '入口、首层主厅、教学桌、柜间通道和显微玻片墙','楼座步行、医学院其他房间和真实藏品扫描',
    '展厅前后端相向全景与玻片墙邻柜','到馆指引、门宽记录和实拍，柜列位置推定',ENG+'grant-museum-zoology/visit-grant-museum-zoology/getting-here','Grant.md')
add('B11','布鲁姆斯伯里剧院','Bloomsbury Theatre','Gordon Street, stalls, circle, 大剧场',
    '15 Gordon Street','2 D3',383553353,[78,79,88,89],[114,115,118],
    '主剧场门厅、池座、楼座、台口与舞台','Studio 小剧场、完整后台与舞台机械',
    '池座及楼座从两侧门口拍向台口','技术说明与场地资料，座席按空间拟合','https://www.ucl.ac.uk/estates/case-studies/2021/sep/bloomsbury-theatre','Theatre.md')
add('E01','马什盖特教学楼','Marshgate','UCL East Library, Waterworks River, Sidings Street',
    '7 Sidings Street, Stratford, E20 2AE','',964277509,range(40,48),[90,91,92],
    '两翼外观、入口挑台、玻璃后可见门厅、屋顶','East Library、中庭内部和教学空间','河侧阳台正视、西侧门与窗及退台',
    '建筑师平剖面与施工照片，竖肋和屋面设备推定',EAST,'east/East_Marshgate.md')
add('E02','普尔街一号','One Pool Street','1 Pool Street, Thornton Street, Stratford',
    'One Pool Street, Stratford, E20 2AF','',964277508,range(50,60),[90,93],
    '双塔、裙房、外廊与前场','宿舍和教学空间内部','前场窗组、阳台转角及裙房正立面',
    '建筑师公开资料和场地照片，转角与窗组近似',EAST,'east/East_Pool.md')
def pending(z,e,address,grid,osm,gap,photo,url=DIR,area='Bloomsbury'):
    if osm:assert osm in old or osm in context
    done='专门模型尚未确认' if not osm else '建筑外观，未建馆内' if osm and osm in old else '街区生成器的背景体量'
    add('P%02d'%(len(records)-12),z,e,'',address,grid,osm or [],[],[],done,gap,photo,
        '仅核对地址和现有覆盖，未取得竣工尺寸图',url,area=area)
pending('物理与天文学楼','Physics Building','Gower Court, off Gower Place','',847530492,'入口及教学空间','Gower Court 转角、入口楼梯','https://www.ucl.ac.uk/mathematical-physical-sciences/physics-astronomy/research/research-groups/high-energy-physics/how-find-us')
pending('凯瑟琳·朗斯代尔楼','Kathleen Lonsdale Building · KLB','5 Gower Place','',40269405,'门厅和公共楼梯','两侧入口和地坪关系','https://www.ucl.ac.uk/hazard-centre/contact-us')
pending('罗伯茨工程楼','Roberts Building','Torrington Place / Gower Street','2 C5',802236338,'教学区和连桥','塔楼与街道侧翼衔接','https://www.ucl.ac.uk/engineering/about-ucl-engineering/getting-here')
pending('斯莱德美术学院','Slade School of Fine Art','North Wing, Gower Street','',50059489,'画室和展厅','采光顶、公共展厅',MAP+'#page=2')
pending('建筑学院主楼','The Bartlett School of Architecture','22 Gordon Street','',483804431,'中庭与教学空间','入口和中庭楼梯','https://www.ucl.ac.uk/bartlett/architecture/about/locations-and-resources')
pending('巴特莱特图书馆','Bartlett Library','Central House, 14 Upper Woburn Place · ground floor','2 G2',343250647,'底层阅览室','楼门和馆门的位置')
pending('斯拉夫与东欧研究图书馆','SSEES Library','16 Taviton Street','',40253190,'中庭与阅览室','采光顶和楼梯')
pending('药学院图书馆','School of Pharmacy Library','29–39 Brunswick Square · first floor','1 F4',28270162,'图书馆、教学区','临广场一侧及门厅')
pending('语言与言语科学图书馆','Language & Speech Science Library','Chandler House, 2 Wakefield Street','1 G4',132165777,'门窗和书库','街角、馆门及楼层图')
pending('皇后广场图书馆','Queen Square Library','23 Queen Square · first floor','1 G6',None,'独立馆舍定位','门牌和公开平面',area='Queen Square')
pending('儿童健康研究所图书馆','Great Ormond Street Institute of Child Health Library','30 Guilford Street','1 G5',None,'独立馆舍定位','建筑外部和公开楼层图',area='Guilford Street')
pending('眼科联合图书馆','Joint Library of Ophthalmology','11–43 Bath Street, EC1V 9EL','',None,'馆舍建模','先复核最新馆址和公开导览',area='Bath Street')
pending('皇家自由医院医学图书馆','Royal Free Hospital Medical Library','Rowland Hill Street, NW3 2PF','',None,'图书馆与接入门厅','公开馆舍资料',area='Hampstead')
pending('惠廷顿健康图书馆','Whittington Health Library','Highgate Wing, Dartmouth Park Hill · Level 1','',None,'公共入口和馆内','馆方楼层说明',area='Archway')
pending('东伦敦协作教学区','UCL at Here East','8–9 East Bay Lane','',None,'独立场地与教学楼','场地总图和入口','https://www.ucl.ac.uk/engage/here-east/access','Here East')
pending('管理学院金丝雀码头教学点','UCL School of Management','One Canada Square, E14 5AA','',None,'学院使用的部分楼层','楼层说明和大楼外立面','https://www.mgmt.ucl.ac.uk/node/2296','Canary Wharf')
pending('伦敦大学学院天文台','UCL Observatory · UCLO','553 Watford Way, NW7 2QS','',None,'观测圆顶与参观区','各圆顶位置及标高','https://www.ucl.ac.uk/mathematical-physical-sciences/uclo/contact-us','Mill Hill')
pending('申利运动场','UCL Sports Grounds','Shenley, Hertfordshire','',None,'球场和会所','地形、球场布局','https://www.ucl.ac.uk/prospective-students/study-abroad-at-ucl/life-ucl/campus-and-facilities','Shenley')
def ids(q,k):return ' '.join(str(x['id'])for x in q[k])
def generate():
    assert all(not t['flags'] for q in records for t in q['walks'])
    for k,name in NAMES.items():
        f=BASE/'10_Master_Scenes'/(name+'.blend')
        if f.exists():
            h=hashlib.sha256()
            with f.open('rb')as fd:
                for block in iter(lambda:fd.read(1048576),b''):h.update(block)
            assert h.hexdigest()==data[k]['sha256']
    obj=dict(note='场所选录，非全校名录。仅指模型。',sha256={v:data[k]['sha256']for k,v in NAMES.items()},places=records)
    (D/'coverage.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (D/'coverage.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow('编号 中文 英文 别名 区域 地址 图幅 状态 工程 轮廓ID 静态相机 漫游相机 已建 待建 优先补拍 资料限制 来源 校园图 轮廓链接 笔记'.split())
        for q in records:
            w.writerow([q[k]for k in ('code','zh','en','also','area','address','grid','status','scene')]+
              [ids(q,k)for k in ('footprints','cameras','walks')]+[q[k]for k in ('modeled','missing','field_priority','evidence','url','map_url')]+
              [' | '.join(x['url']for x in q['footprints']),q['study']])
    print(len(records),'places')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--find');arg=parser.parse_args()
    if arg.find:
        for q in records:
            if arg.find.casefold() in (' '.join(q[x]for x in ('code','en','zh','also','address','area','modeled'))+' '+ids(q,'footprints')).casefold():
                print(q['code'],q['zh'],q['en'],q['status'],q['scene'],q['address'])
                if q['cameras']:print('  静态',ids(q,'cameras'),'漫游',ids(q,'walks'))
                print('  待核',q['missing'],'\n ',q['url'])
    else:generate()

def markdown():
    lines=['# UCL 场所覆盖与现场核对','',
      '这里列出 11 个 Bloomsbury 重点目的地、2 个 Stratford 外景和 18 个待完善地点。按目的地计数，B01 将主庭院、Wilkins 与主图书馆合列。B02、B03 是同楼内的独立房间。本表没有统计全校建筑总数或覆盖率。','',
      '[CSV 筛选表](coverage.csv) · [JSON 机位、路线与证据](coverage.json) · [生成脚本](build.py)','',
      '按英文名、中文名或缩写查找。表中数字是对应工程的相机号，切换工程后请重新查号。漫游包括连接附近建筑的街道段。通行说明只适用于模型，不能推断校方开放安排或无障碍条件。','',
      'JBR 在 Wilkins，边沁展柜在 Student Centre。建筑学院在 22 Gordon Street，Bartlett Library 位于 Central House。Petrie 和 Science Library 之间尚无室内连接。Here East 与 UCL East 的两栋外景分开记录。','']
    for letter,heading in [('B','Bloomsbury · 可进入部分室内'),('E','Stratford · 仅建筑外景'),('P','其他代表性待建地点')]:
        lines+=['## '+heading,'']
        if letter in NAMES:
            tag=NAMES[letter];lines+=[f'[{tag}.blend](../../10_Master_Scenes/{tag}.blend) · [动线检查](../logs/{tag}_walk.json)','',
                '| 场所与机构资料 | 地址与建筑底图 | 模型内可见 | 静态 / 漫游 |','|---|---|---|---|']
        else:lines+=['未确认专门模型的设施没有分配机位。附近即使有街区生成器制作的背景楼体，也未直接算作该馆。','',
            '| 场所与机构资料 | 地区、地址与底图 | 当前状态 | 待做 |','|---|---|---|---|']
        for q in records:
            if q['code'][0]!=letter:continue
            t=f"{q['code']} [{q['zh']}]({q['url']})<br>{q['en']}"
            a=(q['area']+' · ' if letter=='P' else '')+q['address']
            links=[f"[图 {q['grid']}]({q['map_url']})"] if q['grid'] else []
            links+=[f"[{x['id']}]({x['url']})"for x in q['footprints']]
            if links:a+='<br>'+' · '.join(links)
            content=q['status'] if letter=='P' else q['modeled']
            num=q['missing'] if letter=='P' else f"{ids(q,'cameras')}<br>漫游 {ids(q,'walks')}"
            lines.append(f'| {t} | {a} | {content} | {num} |')
        lines+=['']
    lines+=['## 建模边界与现场补充优先项','','先拍空间衔接，再补家具和材料。只在获准区域取景，避开访客、个人屏幕和医院诊疗空间。记录楼层、日期、方向和已知尺寸参照。','',
        '| 编号与详细笔记 | 未建或待核 | 优先资料 |','|---|---|---|']
    for q in records:
        title=q['code']+' '+q['zh']
        if q['study']:title=f"[{title}](../{q['study']})"
        note=q['missing']+'。'+q['evidence'] if q['study'] else q['missing']
        lines.append(f"| {title} | {note} | {q['field_priority']} |")
    lines+=['','## 证据与复核','',
      f'- [UCL 校园地图]({MAP}) 的 2 D3 表示第 2 幅图的 D3 分格。未确认的分格留空。地址另与 [UCL 图书馆名录]({DIR}) 和 [UCL East 访客资料]({EAST}) 对照。SSEES 旧地图写 14 Taviton Street，采用馆方名录的 16 号。学生中心保留校方 Gordon Square 门牌与 Gordon Street 临街描述。待建项目只核实场所和所在区域，本表未取得这些项目的竣工尺寸图。',
      '- 轮廓编号指 [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 的 way，遵循 [ODbL](https://opendatacommons.org/licenses/odbl/1-0/)。同楼房间只给出宿主建筑。底图说明见 [Bloomsbury](../geo/LICENSE.md) 和 [Stratford](../east/East_Pool.md)。',
      '- 相机与轨迹来自工程生成日志。脚本检查轨迹帧数和碰撞告警，工程存在时同时核验 SHA-256。仅检查选定路线。','',
      '在此目录执行 python3 build.py --find JBR 可查单个地点，或执行 python3 build.py 重新生成三份索引。依赖上层工程日志、底图和建筑台账。无需联网或启动 Blender。','']
    (D/'README.md').write_text('\n'.join(lines),encoding='utf-8')
if __name__=='__main__' and not arg.find:markdown()
