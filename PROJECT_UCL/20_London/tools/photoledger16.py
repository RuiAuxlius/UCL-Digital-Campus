"""Build or check the local South, Three Halls and optical-study source list.

No network or external programs. Use only recorded public URLs and local evidence.
The published files are metadata, never image data or PDF contents.
"""
import argparse
import hashlib
import json
import mmap
from pathlib import Path
import re
import struct
import sys
from collections import Counter
from urllib.parse import urldefrag, urlsplit

D = Path(__file__).resolve().parents[1]
OUT = D / 'research/Sources16.json'
DOC = OUT.with_suffix('.md')
REG = 'fronts/Registration.js'
CENTRE = 'fronts/student16_refs.json'
ROOM = 'fronts/bentham16_references.json'
HOUSE = 'fronts/theatre16_views.json'
ARCH = 'fronts/bentham16_arc.json'
THEATRE = 'fronts/theatre16_arc.json'
CIRCLE = 'tests/HouseReview17/CircleCamera.json'
PLAN = 'fronts/forum_plan16.json'
SECTION = 'fronts/forum_section16.json'
RECESS = 'logs/Halls16/Recess.json'
ANGLES = 'logs/Halls16/Resections.json'
PUBLIC = 'tests/Bentham16/public.json'
DARWIN = 'research/darwin15/references.json'
LANE = 'research/lane15/'
MAKING = 'research/making15/'
SOUTH = '015 · 南门与 Malet Place'
SC = '016 · Student Centre'
JB = '016 · Jeremy Bentham Room'
BT = '016 · Bloomsbury Theatre'
PRIMARY = '机位参照'
STUDY = '专项研究'
MORE = '辅助资料'
SURVEY = 'UCL Press · Survey of London 19'
NHA = 'Nicholas Hare Architects'
UCL = 'UCL Estates'
MARKET = 'EAST2046 · 2026 年 6 月 14 日'
GUIDE = 'Bloomsbury Theatre · Visual Story'
MUSEUM = 'Institute of Making'
STORY = 'tests/we_story.pdf'
CAMDEN = 'tests/Before15/circle16.pdf'
CASE = 'tests/HouseReview17/Our-Seats.pdf'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def local(name, folder=''):
    """Use the manifest's own base. Never resolve a reference outside this project."""
    return (D / folder / name).resolve().relative_to(D).as_posix()


def data(name):
    return json.loads((D / name).read_text(encoding='utf-8'))


def address(url):
    u = urlsplit(url)
    check(u.scheme in ('http', 'https') and u.hostname and not u.username
          and not u.password and not re.search(r'[\s<>]', url), f'来源地址不完整 {url}')
    return url


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for buf in iter(lambda: f.read(256 * 1024), b''):
            h.update(buf)
    return h.hexdigest()


def jpeg_size(f):
    """Skip EXIF thumbnail and metadata segments. Read the main frame."""
    f.seek(2)
    while f.read(1) == b'\xff':
        m = f.read(1)
        while m == b'\xff':
            m = f.read(1)
        if not m or m in (b'\xd9', b'\xda'):
            break
        n = int.from_bytes(f.read(2), 'big')
        check(n >= 2, 'JPEG 标记段长度异常')
        if 0xc0 <= m[0] <= 0xcf and m[0] not in (0xc4, 0xc8, 0xcc):
            h, w = struct.unpack('>xHH', f.read(5))
            return [w, h]
        f.seek(n - 2, 1)
    raise ValueError('未找到 JPEG 主画幅')


def webp_size(b):
    if b[12:16] == b'VP8X':
        return [int.from_bytes(b[n:n+3], 'little') + 1 for n in (24, 27)]
    if b[12:16] == b'VP8 ' and b[23:26] == b'\x9d\x01\x2a':
        return [n & 16383 for n in struct.unpack_from('<HH', b, 26)]
    if b[12:16] == b'VP8L' and b[20] == 47:
        n = int.from_bytes(b[21:25], 'little')
        return [(n & 16383) + 1, ((n >> 14) & 16383) + 1]
    raise ValueError('未识别 WebP 头')


def pdf_info(f):
    """These seven PDFs have explicit page dictionaries and one MediaBox per page.
    Fail on other layouts instead of estimating page order from object order.
    """
    with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as b:
        count = len(re.findall(rb'/Type\s*/Page\b', b))
        rects = re.findall(rb'/MediaBox\s*\[([.0-9\s+-]+)\]', b)
        rotations = re.findall(rb'/Rotate\s*([0-9]+)', b)
    check(count > 0 and count == len(rects), f'{f.name} 需另核页数与纸张尺寸')
    dims = Counter()
    for s in rects:
        x0, y0, x1, y1 = map(float, s.split())
        dims[round(x1-x0, 4), round(y1-y0, 4)] += 1
    check(len(rotations) in (0, count) and len(set(rotations)) <= 1, f'{f.name} 页面角度不一致')
    return dict(format='PDF', page_count=count,
                media_boxes=[dict(size_pt=[w, h], count=n) for (w, h), n in dims.most_common()],
                rotation_deg=int(rotations[0]) if rotations else 0)


def measure(path):
    with path.open('rb') as f:
        b = f.read(40)
        if b.startswith(b'%PDF-'):
            return pdf_info(f)
        if b.startswith(b'\xff\xd8'):
            fmt, size = 'JPEG', jpeg_size(f)
        elif b.startswith(b'\x89PNG\r\n\x1a\n') and b[12:16] == b'IHDR':
            fmt, size = 'PNG', list(struct.unpack_from('>II', b, 16))
        elif b.startswith(b'RIFF') and b[8:12] == b'WEBP':
            fmt, size = 'WebP', webp_size(b)
        else:
            raise ValueError(f'尚未识别 {path.name} 的实际格式')
    check(min(size) > 0, f'异常尺寸 {path.name}')
    return dict(format=fmt, size_px=size)


def source_page(url, page):
    check(urlsplit(url).fragment == f'page={page}', f'页码和链接不符 {url}')
    return urldefrag(url)[0]


class ListOfSources:
    def __init__(self):
        self.files = {}
        self.groups = []
        self.links = []

    def record(self, path, place, kind, title, url, credit, use, limit, via, *,
               digest=None, size=None, direct=None, **fields):
        path = local(path)
        check(path not in self.files, f'重复记录 {path}')
        p = D / path
        row = dict(path=path, place=place, type=kind, title=title, url=address(url),
                   credit=credit, use=use, limit=limit, evidence=[via],
                   bytes=p.stat().st_size, sha256=sha(p), **measure(p), **fields)
        if direct:
            row['asset_url'] = address(direct)
        self.files[path] = row
        self.verify(path, via, digest, size)
        if 'page_count' in row:
            check(all(1 <= n <= row['page_count'] for n in row['pages']), f'页码越界 {path}')
        return row

    def verify(self, path, via, digest=None, size=None):
        row = self.files[path]
        if digest is not None:
            check(row['sha256'] == digest, f'{path} 与 {via} 的 SHA-256 不一致')
            checks = row.setdefault('checked_hashes', [])
            if via not in checks:
                checks.append(via)
        if size is not None:
            check(row['size_px'] == size, f'{path} 与 {via} 的图像尺寸不一致')
        if via not in row['evidence']:
            row['evidence'].append(via)
        return row

    def link(self, place, title, url, use):
        self.links.append(dict(place=place, title=title, url=address(url), use=use))

    def series(self, place, title, url, credit, use, limit, via, items):
        # Direct source links stay in the JSON for each individual working file.
        paths = []
        for name, direct in items:
            path = local(name)
            if path in self.files:
                r = self.verify(path, via)
                check(r.get('asset_url', direct) == direct, f'来源不同 {path}')
                r['asset_url'] = address(direct)
                continue
            self.record(path, place, MORE, title, url, credit, use, limit, via, direct=direct)
            paths.append(path)
        check(paths, f'{title} 清单为空')
        self.groups.append(dict(place=place, title=title, url=url, use=use, limit=limit, files=paths))

    def result(self):
        rows = list(self.files.values())
        primary = Counter(r['place'] for r in rows if r['type'] == PRIMARY)
        check(primary == {SOUTH:9, SC:7, JB:4, BT:4}, '主参考清单条目有变化')
        ids = [r['camera'] for r in rows if r['type'] == PRIMARY]
        check(len(set(ids)) == len(ids), '主参考机位重复')
        for r in rows:
            if 'parent_pdf' in r:
                pdf = self.files[r['parent_pdf']]
                check(r['page'] in pdf['pages'], f'未列入来源文档 {r["path"]}')
                check(source_page(r['url'], r['page']) == pdf['url'], f'来源文档不同 {r["path"]}')
        counts = dict(files=len(rows), distinct_sha256=len({r['sha256'] for r in rows}),
                      primary_by_place=dict(primary), formats=dict(Counter(r['format'] for r in rows)),
                      verified_against_existing_hash=sum('checked_hashes' in r for r in rows),
                      optical_resections=len(data(ANGLES)['plates']), circle_inputs=len(data(CIRCLE)['sources']))
        return dict(schema=1, root='PROJECT_UCL/20_London',
                    note='本机文件的尺寸和 SHA-256。公开网页可能更新。仅收录来源与观察记录，不附参考图片或图纸。',
                    counts=counts, files=rows, series=self.groups, related_pages=self.links)


def south(book):
    # Parse just the data literal. Registration.js is never evaluated.
    js = (D / REG).read_text(encoding='utf-8')
    assignment = re.search(r'\bconst\s+PLATE_BOOK\s*=\s*', js)
    check(assignment, '未找到南区对照表')
    rows, _ = json.JSONDecoder().raw_decode(js, assignment.end())
    notes = {
        2520: ('石墩、檐口与镂空门扇', '防护网、路障和五金随年代变化。'),
        2521: ('门柱、车道和工程楼墙角', '截取远处铁门，与 2522 联合估计。'),
        2522: ('另一侧的铰轴及灯柱位置', '仅用街景左下区域，门扇角度会变。'),
        2523: ('砖拱、檐线与展示窗', '七个轮廓点均参与建模。'),
        2524: ('主入口的门扇与踏步', '分辨率低，踏步进深和廊高为估计。'),
        2525: ('长梯、矮柜和行车', '展品、反射和照明由场景设计。'),
        2526: ('坡道扶手、灯圈与检修盖', '盖板位置也参考了本图。'),
        2527: ('临街石框、铭刻与门扇', '徽章和雕塑只取主要形体。'),
        2528: ('四格展柜和两只手套', '样本种类与排列未经逐件核实。')}
    check({r['id'] for r in rows} == set(notes), '南区九个机位有变化')
    gate = data(LANE+'gate.json')
    detail = data(LANE+'details.json')
    for r in rows:
        i = r['id']
        path = local(r['ref'], 'fronts')
        use, limit = notes[i]
        direct = gate.get(Path(path).name, detail.get(Path(path).name))
        row = book.record(path, SOUTH, PRIMARY, r['title'], r['photo'], r['author'], use, limit, REG,
                          camera=i, crop_normalized=r['crop'], comparison_px=[r['width'], r['height']],
                          direct=direct, control_count=r['count'])
        x,y,w,h = r['crop']
        check(min(x,y) >= 0 and min(w,h) > 0 and max(x+w,y+h) <= 1.00001, f'裁幅超界 {i}')
        a,b = row['size_px']
        check(abs((a*w)/(b*h)-r['width']/r['height']) < 0.005, f'裁幅比例不符 {i}')
    survey = urldefrag(data(ARCH)['map'])[0]
    book.record('research/bartlett_survey.pdf', SOUTH, STUDY, 'University College London · The Bloomsbury Campus',
                survey, SURVEY, '核对南门、Darwin、Wilkins 及剧场在不同年代的平面和剖面。',
                '图 117 为历史平面，图 59 早于新门厅改造。图纸与照片的年份需分开看。',
                'fronts/south15.md', pages=[109,179,189,190,191,193,271,272],
                figures={'109':[59], '179':[112], '189':[117], '191':[119], '271':[168], '272':[169]},
                related_places=[JB,BT])
    for name, title, page, fig, use in [
        ('threshold179','南门与 Anatomy 街墙',179,112,'邻楼开间和南门门心'),
        ('gateway189','1924 年平面',189,117,'历史平面中的入口位置'),
        ('panel191','Anatomy Yard 屏风',191,119,'金属板折线、开孔节奏与后方烟囱')]:
        book.record('research/south15/'+name+'.png', SOUTH, STUDY, title, survey+f'#page={page}',
                    SURVEY, use, '局部工作图，未按像素推算实物尺寸。', 'fronts/south15.md',
                    parent_pdf='research/bartlett_survey.pdf', page=page, figure=fig)

    dar = data(DARWIN)['sources']
    for r in dar:
        path = local(r['file'], 'research/darwin15')
        if path in book.files:
            same = book.verify(path, DARWIN, r['sha256'], r['size_px'])
            check(same['url'] == r['page'], f'{path} 的出处冲突')
            continue
        if r['file'].startswith('base'):
            n = {'base1.jpg':('Pi Media','Darwin 正立面','临街立面的窗列与墙面比例'),
                 'base2.jpg':('UCL · Life Sciences','Darwin 旧入口门扇','石框、铜色推板与门扇分格'),
                 'base3.jpg':('UCL · GEE','Biological Sciences 门楣','金属铭刻、玻璃反射与门扇上的展板'),
                 'base4.jpg':('UCL · Faces of UCL','Darwin 玻璃展柜','半身像、窗侧标牌与石材分缝'),
                 'base10.jpg':('Historical Marker Database','Darwin 蓝牌','核对纪念牌所在墙段')}
            credit,title,use = n[r['file']]
            limit = '门廊进深、构件厚度和纪念牌定位仍有估算。'
        else:
            credit,title,use = 'AccessAble','Darwin 到达路线','辨认主入口及内部通行构件'
            limit = '通行照片只显示局部，楼梯和连廊依模型衔接。'
        book.record(path,SOUTH,MORE,title,r['page'],credit,use,limit,DARWIN,digest=r['sha256'],size=r['size_px'])

    def lane(index, prefix, url, title, use):
        via = LANE + index + '.json'
        book.series(SOUTH,title,url,'AccessAble',use,'局部视图不能确定完整平面和当前通行条件。',via,
                    [(LANE+k,v) for k,v in sorted(data(via).items()) if k.startswith(prefix) and k.endswith('.jpg')])
    lane('route','lane','https://www.accessable.co.uk/ucl/ucl/access-guides/route-2-quad-to-malet-place',
         'Malet Place 步行路线','入口、门柱和步行边界')
    pages = data(LANE+'Roberts.json')
    for prefix,page,title,detail in [('efb','efb','Engineering Front Building','工程楼临街入口'),
                                   ('pet','petrie','Petrie Museum','博物馆入口与前院'),
                                   ('dms','watson','DMS Watson','科学图书馆入口')]:
        lane('entrances',prefix,pages[page+'.html'],title,detail)
    drawings = data(MAKING+'geometry_sources.json')
    book.series(SOUTH,'Malet Place Engineering 楼宇指南',
                'https://www.accessable.co.uk/ucl/access-guides/malet-place-engineering-building',
                'AccessAble','坡道、扶手及闸机','楼梯与连廊的完整关系由模型补齐。',MAKING+'geometry_sources.json',
                [(MAKING+k,v) for k,v in sorted(drawings.items()) if k.startswith('a')])
    book.series(SOUTH,'Grimshaw 工程楼图集','https://grimshaw.global/projects/education-and-science/ucl-new-engineering-building/',
                'Grimshaw','以 N78 识别立面，其他图像作设计背景。','图集早于材料库改造，首层另参照近照。',
                MAKING+'geometry_sources.json',[(MAKING+k,v) for k,v in sorted(drawings.items()) if k.startswith('99058-')])
    for path,r in book.files.items():
        if path.startswith(MAKING+'99058-'):
            r['drawing_file_id'] = Path(path).name.split('-')[1].upper()
    book.record(MAKING+'making.webp',SOUTH,MORE,'Bloomsbury 所在地',
                'https://www.instituteofmaking.org.uk/about/locations/bloomsbury',MUSEUM,
                '材料库对外入口','照片只覆盖临街一面。',MAKING+'geometry_sources.json',direct=drawings['making.webp'])
    for is_shop,title,section,use,limit in [
        (False,'材料库展柜','materials-library','玻璃瓶、木柜和活动梯','样本身份与摆放顺序为推断。'),
        (True,'Bloomsbury 工坊','workshop','车床、陶艺区、带锯和工具墙','机床布局、高差和夹层深度为估计。')]:
        via = MAKING+'room_refs.json'
        book.series(SOUTH,title,'https://www.instituteofmaking.org.uk/'+section+'/about',MUSEUM,use,limit,via,
                    [(MAKING+k,v) for k,v in sorted(data(via).items()) if k.startswith('Bloom-') == is_shop])
    # The archive has repeated photography under several working names. Keep the
    # primary copy for each view. These three additional images have named sources.
    for index, filename, credit in [('detailspages','laneDetail3.webp','The Heritage Guide'),
                                   ('detailspages','laneDetail10.jpg','UCL Museums'),
                                   ('anatomyYardpages','anatomyYard151.jpg','WhichMuseum')]:
        via = LANE+index+'.json'
        r = data(via)[filename]
        book.record(LANE+filename,SOUTH,MORE,'Petrie Museum 补充视角',r['source'],credit,
                    '入口与标识的背景参照','拍摄时间与临时标识未核实。',via,direct=r['url'])


def student(book):
    meta,plan,section = data(CENTRE),data(PLAN),data(SECTION)
    pdf, url = meta['source_file'],meta['source_url']
    title = 'UCL Student Centre 项目图册'
    book.record(pdf,SC,STUDY,title,url,meta['credit'],'追溯街面、阶梯、采光顶与学习空间的照片。',
                '第 4、5 页为一张跨页照，单侧画面不含完整开间。',CENTRE,
                digest=meta['source_sha256'],pages=[4,5,6,10,11,13,14,16,18,20])
    details = {
        6:('三开间、斜通风板与高窗折面','竖线经过校正，模型机位的仰角不同。'),
        5:('右半幅的木席、插座、栏杆和吊灯','早期模型为 18 级，后续剖面研究另计。'),
        4:('左半幅的悬梯折板与靠墙长凳','与第 5 页合读才覆盖主阶梯。'),
        14:('采光顶、木格栅和桥上栏杆','原相机更高，梁底截面依照片推定。'),
        16:('电脑桌、刃墙和屏幕悬臂','桌位按建模空间重排。'),
        18:('庭院玻璃、窄窗与压顶','后门地坪和雨篷保留局部简化。'),
        11:('圆灯、吸音木条和软包','可辨认构造，无法核定桌椅所在楼层。')}
    for r in meta['references']:
        n = r['page']
        title = r['title'] if n != 5 else '论坛大阶梯与木席'
        book.record(r['photo'],SC,PRIMARY,title,r['url'],r['credit'],*details[n],CENTRE,
                    digest=r['sha256'],size=r['size_px'],page=n,camera=r['camera'],
                    alternate_cameras=r['alternatives'],parent_pdf=pdf)
    for n,title in [(6,'Gordon Street 小样'),(10,'叠跑楼梯底板与扶手'),(13,'绿色软包、吊灯与木格栅'),(20,'半平台与木席俯视')]:
        book.record(f'tests/learn_ref-{n:02}.jpg',SC,MORE,title,url+f'#page={n}',meta['credit'],
                    '与图册相邻视角交叉观察','缩略工作图，接缝和五金取同类构造。','fronts/student16.md',
                    parent_pdf=pdf,page=n)
    drawings = 'research/Learn_sc_plan.pdf'
    plan_url = source_page(plan['source'],1)
    check(plan_url == source_page(section['source'],2), '论坛平面与剖面来源不同')
    check(section['photo'] == url+'#page=5','论坛剖面照片来源不同')
    book.record(drawings,SC,STUDY,'论坛平面与环境剖面',plan_url,NHA+' · Architecture Today',
                '第 1 页核对座阶和平台进深，第 2 页辨认两跑的级数。',
                '剖面含楼板交界短线，末级高度和平台宽度仍需推定。',PLAN,
                digest=plan['sha256'],pages=[1,2],going_intervals=plan['ordinary_intervals'],
                section_risers=[section['lower'],section['upper']],section_total=section['risers'])
    check(section['lower']+section['upper'] == section['risers'],'论坛阶梯分段不符')
    book.verify(drawings,SECTION,section['sha256'])
    book.link(SC,'建筑师的项目与摄影署名',meta['credit_url'],'对照建筑师及摄影者信息。')
    book.link(SC,'幕墙与开启扇',next(u for r in meta['references'] for u in r['other_sources'] if 'schueco' in u),
              '核对青铜色窗框、金属网与通风板。')
    book.link(SC,'UCL Estates 案例',section['public'],'复核项目背景和中庭用途。')
    book.link(SC,'Dane Architectural','https://danearchitectural.co.uk/projects/ucl-new-student-centre',
              '辨认楼梯扶手、栏杆和梯底金属板材料。')


def bentham(book):
    refs,links,arc,recess = data(ROOM),data(PUBLIC),data(ARCH),data(RECESS)
    names = {2646:('双层门套、展柜及托座','器皿为自绘，展品与柜位的对应为推断。'),
             2645:('中央两跨的起拱线与窗格','临时横幅和边跨细节没有照搬。'),
             2643:('铜门套、按钮和弧形护板','井道尺寸与楼梯转向未经实测。'),
             2661:('方柱、吸声板和活动摊桌','市集布置与影片讲座不同。')}
    for r in refs:
        i,k = r['camera'],Path(r['photo']).stem
        reg = r.get('registration')
        size = [reg['width'],reg['height']] if reg else None
        book.record(r['photo'],JB,PRIMARY,r['label'],r['url'],r['credit'],*names[i],ROOM,
                    digest=r['sha256'],size=size,camera=i,direct=links[k])
        book.verify(r['photo'],PUBLIC)
    check(links['lift3'] == recess['url'],'升降机图源冲突')
    book.record('tests/Bentham16/lift3.jpg',JB,STUDY,'中央升降机与弧窗',recess['url'],UCL,
                '镜头 2905 以门套和窗弧取点，与 2703 对照。','门洞进深、墙角及画外走廊均为估算。',
                RECESS,digest=recess['photo'],size=recess['size'],camera=2905)
    book.verify('tests/Bentham16/lift3.jpg',PUBLIC)
    book.record('tests/Bentham16/dinner.jpg',JB,STUDY,'2015 年 Bentham Association 晚宴',
                arc['source'],'UCL Laws','镜头 2804 对照内拱轮廓、外层扇窗与银色碗灯。',
                '左侧两跨有轮廓依据，其他开间与灯位为外推。宴会陈设只适用于当晚。',
                ARCH,digest=arc['ref_archive'],size=arc['mosaic'],direct=links['dinner'],camera=2804)
    book.verify('tests/Bentham16/dinner.jpg',PUBLIC)
    check(arc['modern']==book.files['tests/Bentham16/event0.jpg']['url'],'市集来源不同')
    book.verify('tests/Bentham16/event0.jpg',ARCH)
    book.series(JB,'EAST2046 市集细部',arc['modern'],MARKET,'摊桌、浅色椅背与桌缘纸张',
                '活动配置会变，画面亮度不能换算为照度。',PUBLIC,
                [(f'tests/Bentham16/event{i}.jpg',links[f'event{i}']) for i in (1,2,3)])
    book.record('tests/maps_earth_p109.jpg',JB,STUDY,'Wilkins Building 2023 平面',arc['map'],
                SURVEY,'图 59 下图，核对两列矩形墩与入口横梁下的两根小柱。',
                '图纸早于新门厅改造，旧厨房与服务区没有逐室建模。',ARCH,
                page=109,printed_page=90,figure=59,parent_pdf='research/bartlett_survey.pdf')
    book.link(JB,'UCL Art Museum · LDUCS-5616.g',next(r['accession_url']for r in refs if 'accession_url'in r),
              '比对壁画板尺寸，展柜与藏品的对应仍属推断。')
    book.link(JB,'学生会场地表 · 2023–24 第二学期',
              'https://studentsunionucl.org/sites/default/files/inline-files/Club%20and%20Society%20Block%20Room%20Bookings%2023-24%20Term%202.pdf#page=2',
              '第 2 页列木地面、活动桌椅和投影设备，未给出固定讲台式样。')


def theatre(book):
    arc, circle = data(THEATRE), data(CIRCLE)
    inputs = {x['path']:x for x in circle['sources']}
    check(len(inputs) == len(circle['sources']) == 5, '请复核楼座研究的五项输入')
    book.record(STORY,BT,STUDY,'剧院图像导览',inputs[STORY]['url'],GUIDE,
                '街面、楼梯、售票厅、观众厅及两层座位图。','标记数对应图示席位，实际演出可调整配置。',
                CIRCLE,digest=inputs[STORY]['sha256'],pages=[4,5,6,7,8,9,11,12,13])
    check(arc['pages'] == [3,5], 'Camden 图册的引用页有变化')
    book.record(CAMDEN,BT,STUDY,'Current Plans · 2018',arc['sheet'],'Camden',
                '第 3 页读池座与台口，第 5 页读楼座栏板和侧座回折。',
                '线间标高靠插值，侧座步高另据照片推断。',THEATRE,digest=arc['sha'],pages=arc['pages'],
                drawing_scale=arc['scale'])
    book.record(CASE,BT,STUDY,'Our Seats',inputs[CASE]['url'],'Bloomsbury Theatre',
                '第 2 页核对楼座靠背高度、侧座宽度和独立旋转底座。','转角由实景估计，未据此改变座位数量。',
                CIRCLE,digest=inputs[CASE]['sha256'],pages=[2])
    tech = ('https://www.bloomsburytheatre.com/sites/default/files/2026-08/'
            'Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf')
    book.record('research/recital_tech.pdf',BT,STUDY,'Technical Specifications · K (003)',tech,
                'Bloomsbury Theatre','第 7 页核对台口与前台，另查照明、乐器和舞台资料。',
                '乐池地坪、灯位和演奏道具包含推断，具体场次并不固定。','research/Recital.md',pages=[7,8,10,11])
    notes = {4:('门楣、分片玻璃雨棚和升降平台','竖幅参照，横幅保留了更多街景。'),
             5:('粉红灯箱、传递槽和格栅','票务道具、柜台进深和后墙位置为推定。'),
             7:('红色椅壳、楼座弧板和灯点','模型采用全乐池配置，移去前两排。'),
             8:('侧座、黄铜扶手和木质台口','布景与照片不同，侧座落差不可仅凭一图认定。')}
    for r in data(HOUSE):
        n = r['page']
        book.record(r['photo'],BT,PRIMARY,r['title'],r['url'],r['source'],*notes[n],HOUSE,
                    digest=r['sha256'],page=n,pdf_image=r['pdf_image'],camera=r['camera'],parent_pdf=STORY)
    for i,s in enumerate(circle['sources'],1):
        row = book.verify(s['path'],CIRCLE,s['sha256'])
        check((source_page(s['url'],5) if s['path']==CAMDEN else s['url']) == row['url'],
              f'楼座研究来源冲突 {i}')
        row['circle_input']=i
    for k in ('Slips','Portal'):
        via = f'tests/HouseReview17/{k}.json'
        item = data(via)
        check(urldefrag(item['source'])[0] == arc['sheet'], '侧座和台口图纸不一致')
        book.verify(CAMDEN,via,item['sha256'])
    via = 'tests/HouseReview17/Pivots.json'
    pivots = data(via)
    for k in ('source','seat_guide','plan'):
        row = pivots[k]
        check(row == inputs[row['path']], f'座椅安装依据与楼座研究不符 {k}')
        book.verify(row['path'],via,row['sha256'])
    via = 'tests/HouseReview17/Light.json'
    light = data(via)
    book.verify(light['photo'],via)['light_comparison_px'] = light['size']
    for p in [12,13]:
        book.record(f'tests/we_plan-{p}.png',BT,MORE,('池座' if p==12 else '楼座')+'席位图局部',
                    inputs[STORY]['url']+f'#page={p}',GUIDE,'逐个核对平面座位符号',
                    '仅供计数，不按绝对页幅推算排距。','tests/we_count.py',page=p,parent_pdf=STORY)
    for n,desc in [(6,'入口楼梯与黄铜扶手'),(9,'Studio 门厅与灵活座席'),(11,'地下层动线示意图')]:
        book.record(f'tests/we_st-{n:02}.jpg',BT,MORE,desc,inputs[STORY]['url']+f'#page={n}',
                    GUIDE,'对照导览各页的观察顺序','此类缩略页不作尺寸定标。','research/westend.md',page=n,parent_pdf=STORY)
    survey = urldefrag(data(ARCH)['map'])[0]
    for n,fig,label,name in [(271,168,'门厅平面','floor'),(272,169,'剧场剖面','section')]:
        book.record(f'tests/we_{name}-{n}.jpg',BT,MORE,label,survey+f'#page={n}',SURVEY,
                    '核对门厅、观众厅与舞台塔的高差关系','沿用原楼层标高，局部构造有简化。',
                    'research/Gym.md',page=n,figure=fig,printed_page=n-19,parent_pdf='research/bartlett_survey.pdf')
    book.link(BT,'剧场改造 · Nicholas Hare Architects','https://www.nicholashare.co.uk/projects/view/bloomsbury-theatre',
              '比对观众厅与台口的材料。')
    book.link(BT,'门厅与咖啡厅 · Nicholas Hare Architects',
              'https://www.nicholashare.co.uk/projects/view/bloomsbury-theatre-foyer-and-bloomsbury-caf%C3%A9',
              '区分门厅和剧场的改造阶段。')
    book.link(BT,'UCL 开放报道',
              'https://www.ucl.ac.uk/news/2019/feb/bloomsbury-theatre-reopens-following-major-renovation',
              '核对黑漆木衬、胡桃木栏板和黄铜件。')
    book.link(BT,'Charcoalblue','https://www.charcoalblue.com/portfolio/bloomsbury-theatre/',
              '对照吸声衬面、反射板和剧院技术更新。')


def optics(book):
    # Authenticate both halves of 2702 individually. No crops or composites are written.
    views = data(ANGLES)['plates']
    check(sorted(r['id'] for r in views)==list(range(2701,2708)),'七个透视机位有变化')
    for view in views:
        width, height = view['size']
        parts = view['photos']
        check(width == sum(p['wh'][0] for p in parts) and all(h['wh'][1]==height for h in parts),
              f'拼页与机位尺寸不符 {view["id"]}')
        for image in parts:
            path = local(image['ref'],'fronts')
            r = book.verify(path,ANGLES,image['sha'],image['wh'])
            check(r['url']==view['url'] or (view['id']==2702 and r.get('page')==4),
                  f'相机与出处不符 {path}')
            r['resection_camera'] = view['id']
            r['resection_plate_px'] = view['size']
    via = 'logs/Halls16/ArcPrint.json'
    book.verify('tests/Bentham16/dinner.jpg',via,data(via)['source'])
    check(data(RECESS)['paired'] == sha(D/ANGLES), '门厅研究与七机位记录的版本不同')
    check(data('logs/Halls16/MezzanineLens.json')['reference'] == sha(D/ANGLES),
          '论坛研究与七机位记录的版本不同')


def catalogue():
    book = ListOfSources()
    for collect in (south,student,bentham,theatre,optics):
        collect(book)
    return book.result()


def dimensions(size):
    return ' × '.join(str(c) for c in size)


def label(r):
    where = ''
    if 'page' in r:
        where += f' · 第 {r["page"]} 页'
    if 'figure' in r:
        where += f' · 图 {r["figure"]}'
    if 'pdf_image' in r:
        where += f' · 图像对象 {r["pdf_image"]}'
    return f'[{r["title"]}{where}]({r["url"]})'


def digest_label(r):
    return '`'+r['sha256'][:12]+'`'


def markdown(d):
    counts = d['counts']
    rows = d['files']
    study = next(x for x in rows if 'section_risers' in x)
    low, high = study['section_risers']
    hashes = counts['verified_against_existing_hash']
    text = [
        '# UCL Bloomsbury 建筑摄影与图纸来源',
        '',
        '015 南区与 016 三厅分别选取 9 张和 15 张主参考照片。'
        '下表按建筑列出观测对象和可确认的范围。斜线前后分别是原机位和透视复核机位。页码从 PDF 首页起算，剧院的图像对象号沿用原文件编号。',
        '',
        f'[完整清单](Sources16.json) 记录 {counts["files"]} 个本机文件，按 SHA-256 去重后为 '
        f'{counts["distinct_sha256"]} 份，其中 {counts["formats"]["PDF"]} 份是 PDF。'
        f'{hashes} 个文件与工程已有的校验值相符，其余校验值由本次整理建立。下表仅展示前 12 位。',
        '',
        '参考原件只在本机用于观察、取点与核对，没有随清单分发。'
        '部分网址指向文章或图册，线上内容、裁幅和压缩方式可能变化。文件校验只能确认本地版本，无法证明现场尺寸精度。',
    ]
    for place in (SOUTH,SC,JB,BT):
        text += ['',f'## {place}','']
        if place==SOUTH:
            text += ['尺寸先列原文件，再列对照画幅。2521 与 2522 使用街景局部，图像的裁切比例见完整清单。','']
        if place==SC:
            text += ['图册由 Nicholas Hare Architects 发布，项目页署名摄影 Alan Williams。'
                     '机位 2702 将第 4、5 页左右相接，合幅为 1076 × 760 像素。','']
        if place==JB:
            text += ['2015 年晚宴照片可辨认内拱和窗格，2026 年市集照片提供了近景。'
                     '白色方柱、吸声板及桌边印刷品以近年照片为主。','']
        if place==BT:
            text += ['四幅主参考来自剧院的《Visual Story》。舞台、乐池和临时座席按影片演出配置呈现。','']
        text += ['| 机位 | 来源 | 像素与 SHA-256 | 观察用途与局限 |',
                 '|---|---|---|---|']
        for r in rows:
            if r['type']!=PRIMARY or r['place']!=place:
                continue
            size = dimensions(r['size_px'])
            if r.get('comparison_px',r['size_px']) != r['size_px']:
                size += ' → '+dimensions(r['comparison_px'])
            source = label(r)
            if place in (SOUTH,JB):
                source += ' · '+r['credit']
            cameras = str(r['camera'])
            if 'resection_camera' in r:
                cameras += f' / {r["resection_camera"]}'
            text.append(f'| {cameras} | {source} | {size} · {digest_label(r)} | {r["use"]}。{r["limit"]} |')
    text += ['', '## 专项研究与图纸', '',
             '| 资料 | 图页或像素 | SHA-256 | 采用范围与限制 |',
             '|---|---|---|---|']
    for r in rows:
        if r['type']!=STUDY:
            continue
        if 'pages' in r:
            info = f'共 {r["page_count"]} 页，用第 '+ '、'.join(map(str,r['pages']))+' 页'
        else:
            info = dimensions(r['size_px'])
        use = r['use'].rstrip('。')
        text.append(f'| {label(r)} · {r["credit"]} | {info} | {digest_label(r)} | {use}。{r["limit"]} |')
    text += [
        '',
        f'- **论坛阶梯**在早期室内模型中保留 18 级。后续剖面研究将一处楼板交界短线计入，读作下跑 {low} 级、上跑 {high} 级。剖面图只能约束相对比例。',
        '- **Wilkins Building** 的 2703 与 2905 机位分别观察铜门和弧窗。2804 以晚宴照片左侧的两层开口取点，'
        '照片不足以确定整座讲堂的灯位或右侧墙面透视。',
        '- **剧场侧座**研究核对了五项来源，分别为剧院图像导览、其中第 7 页与第 8 页照片、'
        '《Our Seats》以及 Camden 许可图册第 5 页。第 3 页另用于池座与台口交叉核对。'
        '侧座高度依赖照片投影和扶手高度假设。',
        '',
        '## 辅助参照',
        '',
        '同一组照片按出处合并。完整清单保留逐文件的本机相对路径、尺寸、公开出处和校验值。'
        '同一文件若被多个机位引用，只登记一次。相同内容沿用不同文件名时，按路径分别登记。',
        '',
    ]
    groups = {}
    for r in rows:
        if r['type']!=MORE:
            continue
        url = urldefrag(r['url'])[0]
        groups.setdefault((r['place'],url),[]).append(r)
    for place in (SOUTH,SC,JB,BT):
        text += [f'### {place.split(" · ",1)[-1]}','']
        for (area,url), group in groups.items():
            if area!=place:
                continue
            x = group[0]
            pages = sorted({a['page'] for a in group if 'page' in a})
            title = '、'.join(dict.fromkeys(a['title'] for a in sorted(group,key=lambda z:z.get('page',0))))
            if x.get('parent_pdf') == STORY:
                title = '门厅、Studio 与座位图'
            if x.get('parent_pdf') == 'research/Learn_sc.pdf':
                title = '街面、悬梯、软包与木席'
            description = f'{len(group)} 份'
            if pages:
                description += '，第 '+'、'.join(map(str,pages))+' 页'
            text.append(f'- [{title}]({url}) · {x["credit"]}，{description}。')
        for item in d['related_pages']:
            if item['place']==place:
                text.append(f'- [{item["title"]}]({item["url"]})。{item["use"]}')
        text.append('')
    text += ['## 离线复核','',
             '在保有研究原件和相关记录的 `20_London` 目录执行以下命令。脚本只使用 Python 标准库。'
             '检查模式按文件头读取图像尺寸，核对 PDF 的页数和纸张范围，重算各项 SHA-256，并逐字节比对两份清单。'
             '它不会联网、解包照片或启动 Blender。单列的延伸阅读页面只核对出处记录。','',
             '~~~sh','python3 -B tools/photoledger16.py --check','~~~','',
             '移除 `--check` 可依据当前本机研究文件重新生成两份清单。']
    return '\n'.join(text)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='只读复核本地原件和两份来源清单')
    args = parser.parse_args()
    d = catalogue()
    contents = {OUT:json.dumps(d,ensure_ascii=False,indent=2)+'\n',DOC:markdown(d)}
    for p,text in contents.items():
        expected = text.encode('utf-8')
        if args.check:
            have = p.read_bytes()
            if have!=expected and p==OUT:
                old = {r['path']:r for r in json.loads(have)['files']}
                changed = [r['path'] for r in d['files'] if old.pop(r['path'],None)!=r] + list(old)
                if changed:
                    raise ValueError('文件或来源记录有变化 '+', '.join(changed[:12]))
            check(have==expected, f'{p.name} 与重算内容不同')
        else:
            p.write_bytes(expected)
    c = d['counts']
    print('复核通过' if args.check else '已生成两份清单',
          f'{c["files"]} 个文件，{c["distinct_sha256"]} 个不同校验值，'
          f'{sum(c["primary_by_place"].values())} 个主机位，{c["optical_resections"]} 个透视复核机位，'
          f'{c["circle_inputs"]} 项楼座研究输入。')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, struct.error) as e:
        print(f'复核未通过。{e}',file=sys.stderr)
        sys.exit(1)
