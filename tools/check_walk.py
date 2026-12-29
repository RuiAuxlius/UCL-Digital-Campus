"""Validate browser geometry and viewpoint links with the standard library."""
from pathlib import Path
import argparse
from array import array
import base64
import gzip
import json
import math
import re
import sys

DEFAULT = Path(__file__).resolve().parents[1] / 'PROJECT_UCL'


def check_bank(file):
    name = file.stem
    text = file.read_text(encoding='ascii').strip()
    if not text.startswith('window.uclTiles(') or not text.endswith(');'):
        raise ValueError(file)
    key, tiles, encoded, trees = json.loads('[' + text[len('window.uclTiles('):-2] + ']')
    if key != name or not tiles:
        raise ValueError(name)
    buf = memoryview(gzip.decompress(base64.b64decode(encoded, validate=True)))
    offset, triangles = 0, 0
    for v, n, glass, x, y, z, a, b, c, hx, hy, hz in tiles:
        if not (0 < v <= 65535 and n > 0 and n % 3 == 0 and glass in (0, 1)):
            raise ValueError((file, offset, v, n, glass))
        if not (min(a, b, c) > 0 and x <= hx + .001 and y <= hy + .001 and z <= hz + .001):
            raise ValueError((file, offset, 'bounds'))
        offset += 10 * v
        ids = array('H')
        ids.frombytes(buf[offset:offset + 2 * n])
        if sys.byteorder == 'big':
            ids.byteswap()
        if len(ids) != n or max(ids) >= v:
            raise ValueError((file, offset, 'out of range'))
        triangles += n // 3
        offset += 2 * n
    if offset != len(buf) or (name == 'grove' and len(tiles) != 5):
        raise ValueError((file, offset, 'length'))
    for x, y, z, height, radius in trees:
        if not (all(map(math.isfinite, (x, y, z))) and .01 < radius < height < 100):
            raise ValueError((file, x, y, z, height, radius))
    print(f'{name:>10} {len(tiles):>4} groups  {triangles:>9,} triangles  {len(trees):>5,} trees')
    return triangles, len(trees)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root', nargs='?', type=Path, default=DEFAULT, help='PROJECT_UCL or exported web root')
    root = ap.parse_args().root
    viewer = root / 'guide' / 'campus'
    code = (viewer / 'walk.js').read_text(encoding='utf-8')
    views = re.findall(r"^    \['([a-z0-9-]+)','[^']+',\[[^\]]+\],\[[^\]]+\],'(\w+)'\]", code, re.M)
    links = dict(re.findall(r"^    (\w+):\['([^']+\.html[^']*)',", code, re.M))
    if not views or len(set(i for i, _ in views)) != len(views):
        raise ValueError('Missing or duplicate viewpoint')
    for key, link in views:
        if not (root / links[link].split('#')[0]).is_file():
            raise FileNotFoundError((key, links[link]))
    for key in ('quad', 'south', 'ioe', 'student', 'east'):
        if key not in dict(views):
            raise ValueError('Missing public viewpoint ' + key)
    print(len(views), 'unique starting views and', len(links), 'destinations')
    for name in ('grove', 'quad', 'london', 'east'):
        check_bank(viewer / 'data' / (name + '.js'))


if __name__ == '__main__':
    main()
