"""Build the offline place index of Between Lectures from its camera log.

Run 'python -B video/lecture_places15.py' to publish the two text files.
Add --check to compare the published index to the edit without writing files.
The shot times use the one-based output timeline, never the weather or sound cue.
All external links are references for readers. Generation never fetches a page.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

VIDEO = Path(__file__).resolve().parent
from venue_plan16 import logdir
INPUT = logdir(VIDEO.parent / 'logs') / 'LectureCameras15.json'
OUT = VIDEO / 'Campus'
PREFIX = 'window.LECTURE_PLACES='

LINES = {
    1: '从拉姆齐宿舍的蓝门出发，经过红砖十字楼，走到高尔街的钟下。',
    2: '两棵树之间，雨水映出柱廊。抬起头，能看清柱头一层层的叶子。',
    3: '从圆形雕塑台望向穹顶，穿过红毯书廊，一直走到挂钟下。',
    4: '黑板上还留着角动量公式。拐上数学系的楼梯，下一堂课讲三叶结。',
    5: '午餐后去花园厅看一眼钢琴，再从红砖墙上方找那座熟悉的穹顶。',
    6: '推开高尔街的南门，穿过砖拱和雨后的窄巷，沿楼梯下到讲堂。',
    7: '顺着橙色招牌找到博物馆，再去工坊的玻璃柜里找那双绿色手套。',
    8: '从戈登广场的老排屋走到贝德福德路，两座图书馆藏在这一路上。',
    9: '从学生中心的楼梯向上看，再去建筑学院看看桌上的小楼。',
    10: '河的两边各有一座校舍。穿过悬着地球的中庭，过桥去看另一座。',
    11: '先在壁炉旁坐一会儿，经过酒吧的小舞台，再去看剧院亮起的招牌。',
    12: '乐池里的琴谱已经翻开。从舞台回到穹顶下，最后再看一眼主庭院。',
}


@dataclass(frozen=True)
class Entry:
    key: str       # English part of the label in the camera log
    url: str
    detail: str    # A short observation for the reading edition
    en: str = ''   # Only when a short caption needs expansion
    zh: str = ''


# The closing view and reprise have no on-screen text. All other bookmarks
# are bound to a public caption, so a change of subject requires review.
CODA = {6126, 6127}
PLACES = {

    6011: Entry('Bloomsbury',
        'https://www.ucl.ac.uk/study/prospective-students/campus-tours/about-self-guided-campus-tours',
        '从伦敦布卢姆斯伯里上空望下去，最容易认出的是穹顶前的长方形庭院。'),
    6012: Entry('Ramsay Hall',
        'https://www.ucl.ac.uk/study/ramsay-hall',
        '宿舍在梅普尔街 20 号（20 Maple Street）。入口处的雨篷与蓝色栅栏相邻。'),
    6013: Entry('Huntley Street',
        'https://historicengland.org.uk/listing/the-list/list-entry/1113060',
        '门楣上的 Nurses Home 留下了旧用途的线索。这里是亨特利街上的原护士宿舍。'),
    6014: Entry('Cruciform Building',
        'https://www.ucl.ac.uk/medical-sciences/divisions/wolfson-institute-biomedical-research/cruciform-building',
        '阿尔弗雷德·沃特豪斯设计的红砖医院于 1906 年落成，今天楼内有生物医学研究机构。'),
    6016: Entry('Grant Museum',
        'https://www.ucl.ac.uk/engage/museums-collections/grant-museum-zoology',
        '格兰特动物学博物馆位于大学街 21 号，馆藏自 1828 年起用于教学和研究。',
        en='Grant Museum of Zoology', zh='格兰特动物学博物馆'),
    6017: Entry('Gower Street',
        'https://www.ucl.ac.uk/study/prospective-students/campus-tours/plan-your-visit',
        '高尔街把十字楼和主庭院入口隔在两边。街角小屋顶上的钟已经入镜。'),

    6021: Entry('Main Quad',
        'https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade',
        '两棵树之间，主楼倒映在铺石上。影片中的紫色旗幡呼应 UCL 建校二百周年。'),
    6022: Entry('Wilkins Building',
        'https://www.ucl.ac.uk/news/2026/may/ucl-completes-main-quad-and-wilkins-building-transformation-part-bicentennial-physical-legacy',
        '威廉·威尔金斯于 1827 年设计这座主楼。穹顶从三角山墙后露出，旗杆立在正中。'),
    6024: Entry('The Portico',
        'https://www.ucl.ac.uk/estates/our-services/room-bookings/wilkins-flexible-spaces/portico',
        '侧看柱列后，镜头停在一枚科林斯柱头上。卷涡下方是层层叠起的叶饰。'),

    6031: Entry('Flaxman Gallery',
        'https://www.ucl.ac.uk/library/flaxman-gallery-oculus-and-new-exhibition-gallery',
        '圣米迦勒雕像立在圆形玻璃基座上。这处采光口连接了雕塑廊与下层的八角展厅。',
        zh='弗拉克斯曼雕塑廊'),
    6032: Entry('North Cloisters',
        'https://www.ucl.ac.uk/estates/our-services/room-bookings/wilkins-flexible-spaces/north-cloister',
        '沿着高拱窗向前，墙上排列着一块块展板。校方场地目录也把这里写作 North Cloister。'),
    6033: Entry('The Octagon',
        'https://www.ucl.ac.uk/engage/museums-collections/programmes-and-exhibitions/octagon-gallery/visit-octagon-gallery',
        '八角展厅位于南北回廊之间。注意展柜上方的圆形开口，下一镜将抬头看穹顶。',
        en='Octagon Gallery', zh='八角展厅'),
    6034: Entry('Inner Dome',
        'https://www.ucl.ac.uk/engage/museums-collections/ucl-art-museum/about-ucl-art-museum',
        '弗拉克斯曼雕塑廊位于主楼穹顶下。仰望时，红白相间的花饰围成一圈。',
        en='Flaxman Gallery · Inner Dome', zh='雕塑廊内穹顶'),
    6035: Entry('Main Library',
        'https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/main-library',
        '主图书馆在威尔金斯楼地面层的上一层（First Floor）。两排木书架夹着一条红毯。'),
    6037: Entry('Donaldson Reading Room',
        'https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/main-library',
        '1849 年，主图书馆最早在这里开放。沿木桌看过去，门楣上方挂着一只钟。'),

    6041: Entry('Physics & Astronomy',
        'https://www.ucl.ac.uk/mathematical-physical-sciences/physics-astronomy/research/research-groups/high-energy-physics/how-find-us',
        '这扇门面向高尔庭院（Gower Court）。Physics Building 字样下是一道橙色横条。'),
    6043: Entry('Harrie Massey E28',
        'https://www.ucl.ac.uk/bartlett/events/2026/jun/bartlett-architecture-part-3-valedictory-lecture-neba-sere',
        'E28 讲堂的登记地址是戈登街 25 号。讲台上的轮子用来演示黑板上的角动量公式。',
        en='Harrie Massey Lecture Theatre (E28)', zh='马西讲堂（E28）'),
    6045: Entry('25 Gordon Street',
        'https://www.ucl.ac.uk/mathematical-physical-sciences/maths/contact-information/how-find-us',
        '这栋楼同时容纳学生会和数学系。下课后，镜头还会回到同一栋楼。'),
    6046: Entry('Mathematics',
        'https://www.ucl.ac.uk/mathematical-physical-sciences/maths/about/history',
        '数学系位于戈登街与 Gower Place 交会处。电梯旁的竖排字标出了院系名称。'),
    6048: Entry('Mathematics 706',
        'https://www.homepages.ucl.ac.uk/~ucahoan/geometry.html',
        '数学系曾在 706 室举办几何与拓扑研讨会。这堂课的线索是黑板上的黄色三叶结。',
        zh='数学系 706 研讨室'),

    6051: Entry('Jeremy Bentham Room',
        'https://www.ucl.ac.uk/mathematical-physical-sciences/events/2026/jun/past-present-and-future-conference-physics-and-astronomy',
        '边沁厅在威尔金斯楼内，靠近主图书馆。镜头沿两排座椅之间的过道走向讲台。'),
    6052: Entry('Lower Refectory',
        'https://www.ucl.ac.uk/estates/case-studies/2021/aug/wilkins-terrace',
        '餐厅与威尔金斯露台的下层相连。环形吊灯、红色卡座和餐盘依次入镜。',
        zh='威尔金斯楼下层餐厅'),
    6054: Entry('Garden Room',
        'https://www.ucl.ac.uk/chamber-music/piano-hire',
        '花园厅也是室内乐演出的场地。UCL 室内乐社在这里放置了一台施坦威钢琴。'),
    6056: Entry('Japanese Garden',
        'https://www.ucl.ac.uk/estates/case-studies/2021/jun/ucl-student-centre',
        '这片庭园连接威尔金斯楼和学生中心。从红砖墙与树枝之间，还能看见刚才的穹顶。',
        zh='日式庭园'),

    6061: Entry('South Gate',
        'https://uclpress.co.uk/book/university-college-london/',
        '高尔街南门的门楣上刻着 MCMXXIII，即 1923 年。可对照《伦敦建筑调查》UCL 校园专卷图 117 和第 171 页。'),
    6063: Entry('Malet Place',
        'https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/science-library',
        '从南院的砖拱向马利特巷望去，右侧的橙色招牌属于皮特里博物馆。',
        zh='马利特巷 · 南院拱门'),
    6064: Entry('Darwin Walk',
        'https://www.ucl.ac.uk/life-sciences/smb/contact-us',
        '这条窄路从马利特巷通往达尔文楼前台。片中雨水积在砖墙与灰色百叶之间。'),
    6065: Entry('Darwin Building',
        'https://www.ucl.ac.uk/estates/our-services/area-facilities-management',
        '门前的几级台阶通向达尔文楼。下一镜沿着 B40 的蓝绿色标牌下楼。'),
    6067: Entry('Darwin Lecture Theatre',
        'https://www.ucl.ac.uk/life-sciences/events/2026/jun/ismb-seminar-dimitrios-anastasiou-ucl-ildh',
        'B40 是达尔文讲堂的房间编号。成排蓝色座椅一路向幕布方向降低。',
        en='Darwin Lecture Theatre (B40)', zh='达尔文讲堂（B40）'),

    6071: Entry('Petrie Museum',
        'https://www.ucl.ac.uk/engage/museums-collections/petrie-museum-egyptian-and-sudanese-archaeology/visit-petrie-museum',
        '皮特里埃及与苏丹考古博物馆在马利特巷。镜头留在门外，橙色招牌从砖墙上挑出。',
        zh='皮特里考古博物馆'),
    6072: Entry('Science Library',
        'https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/science-library',
        '科学图书馆位于 DMS Watson 楼。越过入口的坡道，镜头切到夹层书架旁。'),
    6074: Entry('Institute of Making',
        'https://www.instituteofmaking.org.uk/about/locations/bloomsbury',
        '镜头来到布卢姆斯伯里的工坊。材料样本库和开放式加工区共用一处空间。',
        zh='材料与制作工坊'),
    6076: Entry('Materials Library',
        'https://www.instituteofmaking.org.uk/materials-library/about',
        '在背光陈列柜前找一双绿色手套。片中样本的陈列方式是为场景设计的。',
        zh='材料样本库'),
    6078: Entry('Malet Place Gates',
        'https://www.ucl.ac.uk/engineering/about-ucl-engineering/getting-here',
        '马利特巷的铁门朝向托灵顿街（Torrington Place）。镜头从门灯向巷子里望去。',
        zh='马利特巷 · 托灵顿街入口'),

    6081: Entry('Gordon Square',
        'https://historicengland.org.uk/listing/the-list/list-entry/1113029',
        '镜头扫过戈登广场 20、21 号。它们所在的 16 至 25 号联排住宅建于 19 世纪中叶。'),
    6082: Entry('Institute of Archaeology',
        'https://www.ucl.ac.uk/social-historical-sciences/archaeology/about-us/history-institute-archaeology',
        '考古学院于 1958 年迁至戈登广场。入口雨篷下可看到 31–34 号门牌。'),
    6083: Entry('Archaeology Library',
        'https://www.ucl.ac.uk/social-historical-sciences/archaeology/about-us/institute-archaeology-library',
        '考古学院图书馆位于该楼五层。近看木书架端头，深蓝色牌上写着 322。',
        en='Institute of Archaeology Library', zh='考古学院图书馆'),
    6085: Entry('20 Bedford Way',
        'https://www.ucl.ac.uk/ioe/about-ioe/contact-ioe',
        '贝德福德路 20 号是教育学院的地址。沿街看过去，几座混凝土塔楼从长排玻璃窗之间向外突出。',
        zh='贝德福德路 20 号'),
    6086: Entry('Institute of Education',
        'https://www.ucl.ac.uk/ioe',
        'IOE 是伦敦大学学院教育学院的简称。镜头越过大厅的闸机，转向图书馆。',
        en='UCL Institute of Education', zh='教育学院（IOE）'),
    6087: Entry('Newsam Library',
        'https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/ioe-library',
        '校方将这里的图书馆与档案馆合称 Newsam Library and Archives。白色栏杆围着贯通楼层的楼梯。'),

    6091: Entry('Student Centre',
        'https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/student-centre',
        '学生中心设有个人自习区和小组学习空间。镜头从树下看向高窗。'),
    6093: Entry('Central Staircase',
        'https://www.ucl.ac.uk/estates/case-studies/2021/jun/ucl-student-centre',
        '木色的阶梯一半用来通行，另一半成了可以坐下来歇脚的座位。'),
    6095: Entry('The Bartlett',
        'https://www.ucl.ac.uk/bartlett/architecture/about/locations-and-resources',
        '戈登街 22 号原名 Wates House。镜头从建筑学院的方格立面移到一张模型桌。',
        en='Bartlett School of Architecture'),

    6101: Entry('UCL East',
        'https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east',
        '斯特拉特福德的伊丽莎白女王奥林匹克公园内，两座校舍隔河相望。马什盖特于 2023 年秋启用。'),
    6102: Entry('Marshgate',
        'https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/visit-us',
        '马什盖特位于 Sidings Street 7 号。隔着河岸看，竖向肋条沿着整面外墙排开。'),
    6103: Entry('Gaia',
        'https://www.ucl.ac.uk/engage/public-art-cultural-and-community-engagement/public-art/public-art-commissions/gaia',
        '中庭里悬着一颗地球，原作是艺术家 Luke Jerram 的公共艺术装置《盖娅》。'),
    6104: Entry('Waterworks River',
        'https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/beginnings-ucl-bloomsbury-some-parallels-ucl-east',
        '镜头从桥上望向河对岸的普尔街一号。早期规划资料曾把那块用地称作 Pool Street West。',
        zh='水厂河'),
    6105: Entry('One Pool Street',
        'https://www.ucl.ac.uk/news/2022/dec/ucl-east-campus-will-make-extraordinary-contribution-london-and-world',
        '普尔街一号于 2022 年启用，兼具教学与住宿功能。旋转门后是一圈彩色装饰。'),

    6111: Entry('Back in Bloomsbury',
        'https://historicengland.org.uk/listing/the-list/list-entry/1322168',
        '两栋浅色房屋之间的红砖立面，原属 1896 年翻建的 Barleycorn 酒馆。',
        en='23 Gower Place', zh='回到布卢姆斯伯里'),
    6112: Entry('The Huntley',
        'https://studentsunionucl.org/eat-drink-shop/bars/huntley',
        '上一镜取的是 Gower Place 一侧的街景。学生会列出的酒吧地址是 Lewis Building，134–136 Gower Street。'),
    6113: Entry('Phineas',
        'https://studentsunionucl.org/eat-drink-shop/bars/phineas',
        '回到上午见过的戈登街 25 号。学生会把这间酒吧设在三层，镜头从吧台移向麦克风。'),
    6115: Entry('Bloomsbury Theatre',
        'https://www.bloomsburytheatre.com/about-us',
        '剧院位于戈登街 15 号，1968 年开幕，1982 年改用现在的名字。'),

    6121: Entry('Orchestra Pit',
        'https://www.bloomsburytheatre.com/venue-hire',
        '乐池在观众席和舞台之间。弦乐器与电子键盘摆在池内，三角钢琴留在舞台上。',
        zh='布卢姆斯伯里剧院乐池'),
    6126: Entry('',
        'https://historicengland.org.uk/images-books/photos/item/MBW02/027',
        '最后一次抬头看主楼。紫旗在山墙上方飘动，穹顶的轮廓从后方升起。',
        en='Wilkins Dome', zh='威尔金斯楼穹顶'),
    6127: Entry('',
        'https://www.ucl.ac.uk/estates/our-services/room-bookings/wilkins-flexible-spaces/main-quad',
        '镜头切回主庭院。两棵树再次框住柱廊，和进校时的视角呼应。',
        en='Main Quad · Reprise', zh='重回主庭院'),
}

# Optional second source for very specific naming, address and year details.
EXTRA = {
    6013: ('校方地址簿', 'https://www.ucl.ac.uk/estates/our-services/area-facilities-management'),
    6024: ('柱廊与主庭院', 'https://blogs.ucl.ac.uk/survey-of-london/category/ucl/'),
    6046: ('数学系楼层', 'https://www.ucl.ac.uk/mathematical-physical-sciences/maths/contact-information/how-find-us'),
    6061: ('南门旧照', 'https://commons.wikimedia.org/wiki/File:South_Gate,_Univ_Lond_Univ_Coll.jpg'),
    6082: ('学院地址', 'https://www.ucl.ac.uk/social-historical-sciences/archaeology/about-us/institute-archaeology-library'),
    6111: ('沿革与立面，图 137', 'https://uclpress.co.uk/book/university-college-london/'),
    6113: ('学生会场地地址', 'https://studentsunionucl.org/whats-on/bars/karaoke-phineas-bar'),
    6115: ('剧院地址', 'https://www.bloomsburytheatre.com/your-visit/find-us'),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_url(url):
    u = urlsplit(url)
    require(u.scheme == 'https' and u.hostname and u.path and not any(ch.isspace() for ch in url),
            f'Bad reference URL {url!r}')


def index(plan):
    """Read by shot number, preserving the actual order of the camera edit."""
    chapters, rows, rate = plan['chapters'], plan['items'], plan['rate']
    require([ch['id'] for ch in chapters] == list(LINES), 'Chapter list changed')
    require(rate > 0 and rows, 'Empty edit or invalid frame rate')
    require([row['shot'] for row in rows] == [k for ch in chapters for k in ch['shots']],
            'Chapter and shot lists disagree')
    shots = {row['shot']: row for row in rows}
    require(len(shots) == len(rows), 'Duplicate shot number')
    wanted = {row['shot'] for row in rows if row['label'].strip()} | CODA
    require(wanted == set(PLACES) and wanted <= shots.keys(),
            f'Review missing or moved captions {sorted(wanted ^ set(PLACES) | (wanted - shots.keys()))}')
    require(EXTRA.keys() <= wanted, 'Unused secondary reference')
    for _, url in EXTRA.values():
        check_url(url)

    result, seen = [], set()
    next_frame = 1
    for ch in chapters:
        k = ch['id']
        en, zh = ch['name']
        line = LINES[k]
        require(20 <= len(line) <= 40, f'Check chapter {k} introduction length')
        places = []
        for shot in ch['shots']:
            row = shots[shot]
            first, size = row['first'], row['end'] - row['start'] + 1
            require(row['section'] == k and first == next_frame and size > 0,
                    f'Broken timeline at shot {shot}')
            next_frame += size
            if shot not in PLACES:
                continue
            card = PLACES[shot]
            a, _, b = row['label'].strip().partition('|')
            require(a == card.key and (shot in CODA or a and b),
                    f'Review place for shot {shot} with caption {row["label"]!r}')
            name, local = card.en or a, card.zh or b
            require(name and local and name.casefold() not in seen,
                    f'Missing name or repeated English entry at shot {shot}')
            seen.add(name.casefold())
            check_url(card.url)
            places.append(dict(shot=shot, at=(first - 1) / rate, en=name, zh=local, url=card.url))
        require(places, f'Empty chapter {k}')
        result.append(dict(id=k, zh=zh, en=en, line=line, places=places))
    require(next_frame - 1 == plan['frames'], 'Duration disagrees with edit')
    return result


def stamp(s):
    m, tick = divmod(round(100 * s), 6000)
    return f'{m:02d}:{tick / 100:05.2f}'.removesuffix('.00')


def markdown(chapters, plan):
    total = stamp(plan['frames'] / plan['rate'])
    count = sum(len(c['places']) for c in chapters)
    page = [
        '# 课间 · Between Lectures',
        '',
        f'**UCL 校园散步**　{total}　·　{len(chapters)} 章　·　{count} 个观看时点',
        '',
        '从拉姆齐宿舍的蓝色栅栏到剧院乐池的红色座椅，跟着镜头在伦敦度过一天。'
        '时间从片头算起，点击英文地名可查看校方、场馆或建筑档案资料。',
        '',
        '这是三维重建的校园。镜头跨越街区、楼层和两座校区，剪辑顺序不能用来导航。'
        '课程内容、展陈细节和乐器摆放为影片设计，实际开放安排以校方及场馆为准。',
    ]
    starts = {row['shot']: (row['first'] - 1) / plan['rate'] for row in plan['items']}
    for c, chapter in zip(chapters, plan['chapters']):
        t = stamp(starts[chapter['shots'][0]])
        page.extend([
            '',
            f'## {c["id"]:02d}　{c["zh"]} · {c["en"]}　{t}',
            '',
            c['line'],
            '',
            '| 时间 | 地点与出处 | 画面里的线索 |',
            '|---|---|---|',
        ])
        for p in c['places']:
            k = p['shot']
            name = f'{p["zh"]} · [{p["en"]}]({p["url"]})'
            detail = PLACES[k].detail
            if k in EXTRA:
                label, url = EXTRA[k]
                detail += f' [{label}]({url})'
            page.append(f'| {stamp(p["at"])} | {name} | {detail} |')
    page.extend(['', '中文地名为影片译名。地点与用途据 2026 年 12 月核对的公开资料整理。', ''])
    return '\n'.join(page)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check', action='store_true',
                    help='Check cue times, coverage, captions and both exports without writing or going online.')
    args = ap.parse_args()
    try:
        plan = json.loads(INPUT.read_text(encoding='utf-8'))
        chapters = index(plan)
        expected = {
            OUT / 'places.js': PREFIX + json.dumps(chapters, ensure_ascii=False, indent=2) + '\n',
            OUT / '沿途地点.md': markdown(chapters, plan),
        }
        stale = {p for p, body in expected.items() if not p.is_file() or p.read_bytes() != body.encode('utf-8')}
        if args.check:
            require(not stale, 'Stale or missing ' + ', '.join(sorted(p.name for p in stale)))
        else:
            OUT.mkdir(parents=True, exist_ok=True)
            for path in stale:
                path.write_bytes(expected[path].encode('utf-8'))
        print('Checked' if args.check else 'Generated', len(chapters), 'chapters,', len(PLACES),
              'cues,', plan['frames'], 'frames at', plan['rate'], 'fps')
    except (ValueError, KeyError, TypeError, OSError) as exc:
        ap.error(str(exc))


if __name__ == '__main__':
    main()
