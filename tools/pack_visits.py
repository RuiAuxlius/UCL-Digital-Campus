"""Prepare optional, separately loaded building studies from the release GLBs.

Requires NumPy. Run from the checkout root after "python3 tools/campus.py fetch
glb". The views start with camera set 016. The refectory eye shifts into the aisle.
The short menu labels below describe the views in English and Chinese.
"""

from pathlib import Path
import argparse
import collections
import json
import zipfile
import numpy as np
from pack_campus import (
    DEFAULT_OUT,
    ROOMS,
    DISTRICT,
    add_workshop,
    encode,
    load_catalog,
    verify,
    glb,
    parts_in_world,
    split_geometry,
    rgba,
    cut_chadwick,
    register_planes,
)

LEDGER = DEFAULT_OUT.parents[2] / '20_London/logs/UCL_016.json'
VISITS = {
    'ioe': (
        'IOE',
        'ioe',
        ['Institute of Education'],
        [
            (2300, 'Reception', '接待大厅'),
            (2308, 'Core A', 'A 区楼梯间'),
            (2301, 'First landing', '第一段平台'),
            (2302, 'Folded stair', '折返楼梯'),
            (2304, 'Level four', '四层回廊'),
            (2303, 'Library concourse', '图书馆连廊'),
            (66, 'Newsam Library', 'Newsam 图书馆'),
            (67, 'Glazed pyramids', '天窗下的书架'),
            (960, 'IOE Café', 'IOE 咖啡厅'),
            (2305, 'Bedford Way doors', '贝德福德路入口'),
            (2306, 'Concrete towers', '混凝土塔楼'),
        ],
    ),
    'maths': (
        'Mathematics',
        'union',
        ['Mathematics', 'Gordon Stair'],
        [
            (2342, 'Gordon Street', '戈登街正门'),
            (2344, 'Welcome desk', '入口接待处'),
            (2346, 'Through the lobby', '门厅通道'),
            (2347, 'Lift hall', '电梯厅'),
            (2360, 'Foot of the stair', '楼梯起点'),
            (2361, 'Blue risers', '蓝色踏步'),
            (2362, 'First floor return', '一层转角'),
            (2364, 'Fourth floor', '四楼走廊'),
            (2366, 'Towards LT 500', '去 500 教室'),
            (2367, 'Office corridor', '办公室走廊'),
            (2368, 'From level seven', '从七楼向下看'),
            (535, 'Study room 503', '503 自习室'),
            (536, 'Common room 502', '502 公共休息室'),
            (1444, 'Research library', '研究图书室'),
        ],
    ),
    'ramsay': (
        'Ramsay Hall',
        'ramsay',
        ['Ramsay Hall'],
        [
            (2322, 'Maple Street steps', '门前台阶'),
            (2323, 'Covered passage', '入口长廊'),
            (2324, 'Vestibule', '接待室门口'),
            (2325, 'Reception', '接待大厅'),
            (2326, 'Courtyard stair', '内院楼梯'),
            (2327, 'First floor passage', '一楼连廊'),
            (2328, 'Lower landing', '下层平台'),
            (747, 'Refectory', '地下餐厅'),
            (751, 'Shared kitchen', '公共厨房'),
            (754, 'Ian Baker library', 'Ian Baker 图书室'),
            (756, 'Music room', '琴房'),
            (2321, 'Maple Street', '枫树街'),
        ],
    ),
    'making': (
        'Institute of Making',
        'making',
        ['Institute of Making'],
        [
            (2452, 'Materials Library', '材料图书馆'),
            (2453, 'Ladder and gloves', '梯子和手套'),
            (2454, 'Specimen phials', '样本瓶'),
            (2455, 'Bridge crane', '桥式起重机'),
            (2456, 'Workshop floor', '工作间'),
            (2457, 'Lathe and bandsaw', '车床和带锯'),
            (2458, 'Ceramics', '陶瓷工作区'),
            (2459, 'Electronics', '电子工作区'),
            (2446, 'Engineering stair', '工程楼楼梯'),
            (2447, 'Half landing', '半层平台'),
            (2443, 'Engineering ramp', '入口坡道'),
        ],
    ),
    'darwin': (
        'Darwin Building',
        'darwin',
        ['Darwin Building'],
        [
            (2425, 'Reception', '接待大厅'),
            (2424, 'Entry gates', '入口闸机'),
            (2426, 'Lift lobby', '电梯厅'),
            (2437, 'Stairwell', '楼梯间'),
            (413, 'Darwin B40', 'B40 阶梯教室'),
            (414, 'From the platform', '从讲台回望'),
            (2423, 'Beneath the canopy', '雨棚下'),
            (2428, 'Darwin Walk', '达尔文步道'),
            (2431, 'Former porch', '旧门廊'),
            (2432, 'Incised lettering', '门楣刻字'),
            (2430, 'Gower Street', '高尔街立面'),
        ],
    ),
    'south': (
        'South Gate',
        'south',
        ['South Gate'],
        [
            (2403, 'Open leaves', '木门内侧'),
            (2404, 'Bronze and oak', '铜件和橡木'),
            (2406, 'Covered passage', '有顶通道'),
            (2407, 'Inner light', '通道尽头'),
            (2408, 'South Quad', '南院转角'),
            (2411, 'Anatomy Yard', '解剖楼庭院'),
            (2412, 'Pressed aluminium', '压花铝板'),
            (2401, 'Chiselled date', '门楣纪年'),
            (2400, 'Gower Street', '高尔街'),
        ],
    ),
    'malet': (
        'Malet Place',
        'malet',
        ['Malet Place Gates', 'Petrie and Anatomy', 'Malet Place'],
        [
            (2460, 'Gate lanterns', '门柱灯'),
            (2461, 'West wicket', '西侧边门'),
            (2463, 'Torrington corner', '托灵顿街转角'),
            (2464, 'Through the gates', '进门'),
            (2465, 'Four bollards', '四根路桩'),
            (2467, 'Steps and canopy', '台阶和雨棚'),
            (2142, 'Warehouse windows', '仓库高窗'),
            (2145, 'Warehouse door', '旧仓库门口'),
            (2474, 'At the arch', '拱门下'),
        ],
    ),
}


# Only the adjacent pieces in the original district layers. These IDs refer to
# the verified release GLBs, not to transient Blender object or collection IDs.
CONTEXT = {
    'ioe': ('B09_IOE_Archaeology', [567, 642, 1158, 1179, 1199, 1553, 1581, 1733]),
    'ramsay': ('B19_Fitzrovia', [987, 1061, 1506]),
    'maths': (
        'B11_Union_Maths',
        [
            38,
            270,
            1997,
            1998,
            1999,
            2000,
            2070,
            2171,
            2204,
            2259,
            2295,
            2296,
            2297,
            2298,
            2299,
            2303,
            2403,
            2437,
            2476,
            2502,
            2553,
            2571,
            2625,
            2668,
        ],
    ),
    'darwin': ('B16_Engineering_Medical', [279]),
    'malet': ('B16_Engineering_Medical', [587, 2218]),
}
# Local streets, measured in the export XZ plane.
WINDOWS = {
    'ioe': (353, -214, 110, 72),
    'maths': (-78, -86, 55, 56),
    'ramsay': (17, 392, 68, 67),
    'darwin': (168, 53, 76, 63),
    'making': (186, 21, 59, 52),
    'malet': (176, 8, 109, 52),
    'south': (75, 54, 44, 78),
}


def interiors(district, key, layers):
    if key not in CONTEXT:
        return 0
    name, nodes = CONTEXT[key]
    source, data = glb(district, name)
    skip = set(nodes)
    # Every selected root is already in district space. Guard against a changed export.
    for obj in source['nodes']:
        if skip.intersection(obj.get('children', [])):
            if set(obj).intersection({'matrix', 'rotation', 'scale', 'translation'}):
                raise ValueError('Parent transform for ' + name)
    source['scenes'][0]['nodes'] = nodes
    count = 0
    for names, pos, tint, faces in parts_in_world(source, data):
        if not len(faces):
            continue
        if key == 'maths' and 'Vertical circulation' in names[0]:
            # The new Gordon Stair occupies the former straight return.
            x, y, z = pos[faces].mean(axis=1).T
            faces = faces[~((x > -83) & (x < -77.6) & (z > -80.1) & (z < -73.5))]
        if len(faces):
            count += split_geometry(layers, pos, rgba(tint, len(pos)), faces, tint[3] < 0.99)
    return count


def surround(field, key, layers):
    """Keep adjoining buildings and paving, leaving the replacement envelope clear."""
    source, take = field
    cx, cz, sx, sz = WINDOWS[key]
    total, trees = 0, []
    for mesh in source['meshes']:
        name = mesh['name'][:3]
        for prim in mesh['primitives']:
            pos = take(prim['attributes']['POSITION'])
            if (
                pos[:, 0].min() > cx + sx
                or pos[:, 0].max() < cx - sx
                or pos[:, 2].min() > cz + sz
                or pos[:, 2].max() < cz - sz
            ):
                continue
            faces = take(prim['indices']).reshape(-1, 3)
            col = take(prim['attributes']['COLOR_0'])
            if key == 'south' and name == 'B04':
                pos, col, faces = cut_chadwick(pos, col, faces)
            if not prim['material'] and name in ('B24', 'B23', 'B03', 'B08', 'B16', 'B21'):
                stand = []
                faces = register_planes(pos, col, faces, stand)
                trees.extend([s for s in stand if abs(s[0] - cx) < sx and abs(s[2] - cz) < sz])
            if not len(faces):
                continue
            x, y, z = pos[faces].mean(axis=1).T
            mask = (np.abs(x - cx) < sx) & (np.abs(z - cz) < sz)
            if not mask.any():
                continue
            # The exhibition deliberately retains ground, neighbouring ranges
            # and the continuation of corridors beyond each detailed component.
            if key == 'ioe' and name == 'B09':
                mask &= (x < 296) | ((x < 363.7) & (x > 351.7) & (z > -221)) | (z > -195)
                # Field retains a blank sign board. The detailed study already
                # provides a legible, lettered board on this same approach.
                mask &= ~(
                    (x > 358.63) & (x < 358.86) & (y > 6.3) & (y < 6.98) & (z > -214.32) & (z < -210.0)
                )
            elif key == 'maths' and name == 'B11':
                mask &= (x < -92) | (x > -61) | (z > -66) | (z < -97)
            elif key == 'ramsay' and name == 'B19':
                mask &= (x < -41) | (x > 34) | (z < 354) | (z > 424)
            elif key == 'darwin' and name == 'B16':
                mask &= (z < 45.2) | (z > 69) | (x < 120) | (x > 235)
            elif key == 'making' and name == 'B16':
                mask &= (z < 9.25) | (z > 46) | (x < 171) | (x > 204.5)
            elif key == 'malet' and name == 'B16':
                mask &= (
                    ((x < 169) & (z < -1.8))
                    | ((x > 168) & (x < 203.2) & (z > 9.3))
                    | (z > 45)
                    | (x > 242)
                    | (y < 0.08)
                )
            elif key == 'south' and name == 'B16':
                mask &= ~((x > 73.4) & (x < 96) & (z > 27.5) & (z < 48.5))
            selected = faces[mask]
            if len(selected):
                total += split_geometry(layers, pos, col, selected, bool(prim['material']))
    return total, trees


def vector(a):
    return [round(q, 4) for q in (a[0], a[2], -a[1])]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--dir', type=Path, default=Path('downloads'))
    ap.add_argument('--out', type=Path, default=DEFAULT_OUT)
    ap.add_argument('--only', nargs='+', choices=VISITS, help='Rebuild selected scene banks')
    ap.add_argument('--menu-only', action='store_true', help='Change only the list of starting views')
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    cameras = json.loads(LEDGER.read_text(encoding='utf-8'))['cameras']
    menu = {}
    for key, (title, street, _, stops) in VISITS.items():
        rows = []
        for number, en, zh in stops:
            c = cameras[str(number)]
            if number == 747:
                # Frame both tables from the aisle beyond the stair enclosure.
                c = {**c, 'eye': [29.76, -408.94, -1.06], 'target': [25.0, -411.15, -1.62]}
            rows.append(
                [str(number), en, zh, vector(c['eye']), vector(c['target']), round(c['lens'], 2)]
            )
        menu[key] = {'title': title, 'street': street, 'views': rows}
    text = json.dumps(menu, ensure_ascii=False, separators=(',', ':'))
    (args.out / 'visits.js').write_text('window.uclVisits=' + text + '\n', encoding='utf-8')
    if args.menu_only:
        return
    path = args.dir / ROOMS
    verify(path, next(row for row in load_catalog()[0] if row['name'] == ROOMS))
    field_path = args.dir / DISTRICT
    verify(field_path, next(row for row in load_catalog()[0] if row['name'] == DISTRICT))
    with zipfile.ZipFile(path) as archive, zipfile.ZipFile(field_path) as district:
        field = glb(district, 'Field/Bloomsbury_Study')
        for key, (_, _, models, _) in VISITS.items():
            if args.only and key not in args.only:
                continue
            groups = collections.defaultdict(list)
            total = sum(add_workshop(groups, archive, model) for model in models)
            total += interiors(district, key, groups)
            n, trees = surround(field, key, groups)
            if encode(groups, 'visit-' + key, args.out, trees) != total + n:
                raise ValueError('Incomplete set ' + key)


if __name__ == '__main__':
    main()
