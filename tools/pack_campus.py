"""Build the walkable web edition from the two London GLB release archives.

Run from the repository root after "python3 tools/campus.py fetch glb".
The axes are glTF X right, Y up and Z back, in metres. NumPy is needed only to
rebuild these tiles. All draw data is already included in a regular checkout.
"""

from pathlib import Path
import argparse
import base64
import collections
import gzip
import json
import math
import struct
import zipfile

import numpy as np

from campus import load_catalog, verify

DEFAULT_OUT = Path(__file__).resolve().parents[1] / 'PROJECT_UCL/guide/campus/data'
N = 48
BASE = 'PROJECT_UCL/17_Exports/London/'
DISTRICT = 'UCL-District-GLB.zip'
ROOMS = 'UCL-Rooms-GLB.zip'


def glb(archive, name):
    payload = archive.read(BASE + name + '.glb')
    if payload[:4] != b'glTF' or struct.unpack_from('<I', payload, 4)[0] != 2:
        raise ValueError(name)
    count = struct.unpack_from('<I', payload, 12)[0]
    doc = json.loads(payload[20 : 20 + count])
    blob = memoryview(payload)[28 + count :]

    def take(i):
        a = doc['accessors'][i]
        b = doc['bufferViews'][a['bufferView']]
        dtype = {5123: '<u2', 5125: '<u4', 5126: '<f4', 5121: 'u1'}[a['componentType']]
        dims = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        if b.get('byteStride') or dims * np.dtype(dtype).itemsize * a['count'] != b['byteLength']:
            raise ValueError('Unsupported source layout')
        return np.frombuffer(
            blob, dtype=dtype, count=a['count'] * dims, offset=b.get('byteOffset', 0)
        ).reshape(-1, dims)

    return doc, take


def parts_in_world(gltf, take):
    """Yield collection names and geometry placed by the glTF node hierarchy."""

    def visit(idx, parent, names):
        node = gltf['nodes'][idx]
        if 'matrix' in node:
            mat = np.array(node['matrix']).reshape(4, 4).T
        else:
            x, y, z, w = node.get('rotation', (0, 0, 0, 1))
            mat = np.eye(4)
            mat[:3, :3] = np.array(
                [
                    [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                    [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                    [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
                ]
            ) * np.array(node.get('scale', (1, 1, 1)))
            mat[:3, 3] = node.get('translation', (0, 0, 0))
        m = parent @ mat
        names = names + (node.get('name', ''),)
        if 'mesh' in node:
            for pr in gltf['meshes'][node['mesh']]['primitives']:
                pos = take(pr['attributes']['POSITION'])
                pts = (pos @ m[:3, :3].T + m[:3, 3]).astype('<f4')
                mat = gltf['materials'][pr['material']]
                tint = mat['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1])
                yield names, pts, tint, take(pr['indices']).reshape(-1, 3)
        for child in node.get('children', ()):
            yield from visit(child, m, names)

    for root in gltf['scenes'][gltf.get('scene', 0)]['nodes']:
        yield from visit(root, np.eye(4), ())


def rgba(tint, size):
    return np.tile(np.clip(np.rint(np.array(tint) * 255), 0, 255).astype('u1'), (size, 1))


def split_geometry(groups, points, colours, faces, glass):
    if not len(faces):
        return 0
    centres = points[faces].mean(axis=1)
    coords = np.floor(centres[:, [0, 2]] / N + 0.5).astype(np.int32)
    keys = coords[:, 0] * 1024 + coords[:, 1]
    order = np.argsort(keys, kind='stable')
    cuts = 1 + np.where(np.diff(keys[order]))[0]
    for ids in np.split(order, cuts):
        xx, zz = map(int, coords[ids[0]])
        used, indices = np.unique(faces[ids].ravel(), return_inverse=True)
        groups[(xx, zz, glass)].append((points[used], colours[used], indices.ravel()))
    return len(faces)


def cut_chadwick(points, colours, faces):
    """Keep the original Chadwick wall up to the jamb of the 015 end bay.

    The field export combines many buildings into one mesh. Restrict the plane
    operation to the return at Gower Street so it never cuts the other blocks.
    """
    tri = points[faces]
    end = (tri[:, :, 2].min(axis=1) > 46.3) & (tri[:, :, 0].max(axis=1) < 77.1)
    # The 014 iron fence ends just beyond the Portland return.
    rail = (tri[:, :, 2].min(axis=1) > 65.4) & (tri[:, :, 1].max(axis=1) < 3)
    plane = np.where(rail, 73.253, 73.33)
    test = tri[:, :, 0] <= plane[:, None]
    keep = faces[~end | test.all(axis=1)]
    extra, shades, polys = [], [], []
    for f in np.where(end & test.any(axis=1) & ~test.all(axis=1))[0]:
        row = []
        for i in range(3):
            j = (i + 1) % 3
            if test[f, i]:
                row.append(int(faces[f, i]))
            if test[f, i] != test[f, j]:
                a, b = tri[f, i].astype('f8'), tri[f, j].astype('f8')
                row.append(len(points) + len(extra))
                extra.append(a + (b - a) * ((plane[f] - a[0]) / (b[0] - a[0])))
                shades.append(colours[faces[f, i]])
        for j in range(2, len(row)):
            polys.append((row[0], row[j - 1], row[j]))
    if not extra:
        return points, colours, keep
    return (
        np.concatenate([points, np.array(extra, 'f4')]),
        np.concatenate([colours, np.array(shades, 'u1')]),
        np.concatenate([keep, np.array(polys, 'i4')]),
    )


def register_planes(points, colours, faces, trees):
    """Identify the two caps and three hexagonal rings from exchange/lite.py.

    Record each surveyed placement before removing its simple crown. Preserve
    ambiguous and clipped geometry. Avoid selecting trees by colour alone.
    """
    shade = np.arange(-2, 3) * 0.013
    palette = np.rint(
        255 * np.stack([0.127 + shade, 0.182 + shade, 0.072 + 0.671 * shade], axis=1)
    ).astype('u1')
    green = np.logical_or.reduce([np.all(colours[:, :3] == q, axis=1) for q in palette])
    idx = np.where(
        green[:-1]
        & green[1:]
        & (np.abs(np.diff(points[:, 0])) < 0.002)
        & (np.abs(np.diff(points[:, 2])) < 0.002)
        & (np.diff(points[:, 1]) > 0.34)
    )[0]
    remove = np.zeros(len(points), dtype=bool)
    for i in idx:
        if i + 20 > len(points) or not green[i : i + 20].all():
            continue
        x, y, z = points[i].astype('f8')
        h = (points[i + 1, 1] - y) / 0.647
        y -= 0.315 * h
        ring = points[i + 2 : i + 20].reshape(3, 6, 3)
        expected = y + h * np.array([0.365, 0.622, 0.871])
        if np.max(np.abs(ring[:, :, 1] - expected[:, None])) > 0.004:
            continue
        radii = np.hypot(ring[1, :, 0] - x, ring[1, :, 2] - z)
        radius = float(radii.max())
        if not 0.07 < radius / h < 0.8 or radii.min() < radius * 0.22:
            continue
        trees.append([round(float(a), 3) for a in (x, y, z, h, radius)])
        remove[i : i + 20] = True
    # Compact trunk rings in the scale study are only a few cm across.
    # Retain them as the cores of their respective new trunks.
    return faces[~remove[faces].any(axis=1)]


def group_triangles(archive, name):
    gltf, take = glb(archive, 'Field/' + name + '_Study')
    if any(
        set(node).intersection(('matrix', 'translation', 'rotation', 'scale')) for node in gltf['nodes']
    ):
        raise ValueError('Expected pre-transformed geometry')
    groups, trees, nfaces = collections.defaultdict(list), [], 0
    for mesh in gltf['meshes']:
        for primitive in mesh['primitives']:
            attr = primitive['attributes']
            points = take(attr['POSITION'])
            colours = take(attr['COLOR_0'])
            faces = take(primitive['indices']).reshape(-1, 3)
            glass = bool(primitive['material'])
            if not glass:
                faces = register_planes(points, colours, faces, trees)
            if mesh['name'] == 'B04_Gates_Teaching' and name == 'Bloomsbury':
                points, colours, faces = cut_chadwick(points, colours, faces)
            nfaces += split_geometry(groups, points, colours, faces, glass)
    return groups, nfaces, trees


def add_workshop(groups, rooms, name, include=None):
    """Place a detailed assembly, retaining original node transforms and glazing."""
    count = 0
    for names, pos, tint, faces in parts_in_world(*glb(rooms, 'Workshop/' + name)):
        if include and not include(names):
            continue
        colour = rgba(tint, len(pos))
        if len(pos) > 65000 or np.max(np.ptp(pos, axis=0)) > N:
            count += split_geometry(groups, pos, colour, faces, tint[3] < 0.99)
            continue
        a, b = np.floor(pos[:, [0, 2]].mean(axis=0) / N + 0.5).astype(int)
        groups[(int(a), int(b), tint[3] < 0.99)].append((pos, colour, faces.ravel().astype('i4')))
        count += len(faces)
    return count


def tree_assets(archive):
    """Two actual plane tree meshes at two levels of detail plus a far silhouette."""
    gltf, take = glb(archive, 'B24_Trees')
    groups = collections.defaultdict(list)
    for index, src in enumerate([13, 14, 10, 12]):
        mesh = gltf['meshes'][src]
        if not mesh['name'].startswith('Plane'):
            raise ValueError('Expected London planes')
        parts = []
        for pr in mesh['primitives']:
            tint = gltf['materials'][pr['material']]['pbrMetallicRoughness']['baseColorFactor']
            pos = take(pr['attributes']['POSITION'])
            parts.append((pos, rgba(tint, len(pos)), take(pr['indices']).ravel().astype('i4')))
        p, c, f = combine(parts)
        # Common ten metre reference height preserves the millimetre resolution.
        p[:, 1] -= p[:, 1].min()
        p[:, 1] *= 10 / p[:, 1].max()
        p[:, [0, 2]] *= 5.0 / np.hypot(p[:, 0], p[:, 2]).max()
        groups[(index, 0, False)].append((p, c, f))

    # Merge the canopy into a few offset octahedra at street-map scale.
    octa = np.vstack([np.eye(3), -np.eye(3)])
    faces = np.array([(i, j, k) for i in (0, 3) for j in (1, 4) for k in (2, 5)], 'i4').ravel()
    for i in range(10):
        a = math.tau * i / 9
        centre = [2.68 * math.cos(a), 6.45 + 0.55 * math.sin(a * 3.1), 2.68 * math.sin(a)]
        if i == 9:
            centre = [0, 7.45, 0]
        pos = octa * [2.48, 2.5, 2.54] + centre
        shade = (0.78, 0.93, 1.13, 1.02)[i % 4]
        c = rgba([0.13 * shade, 0.185 * shade, 0.044 * shade, 1], len(pos))
        groups[(4, 0, False)].append((pos, c, faces))
    return groups


def combine(rows):
    v, c, i, n = [], [], [], 0
    for points, colours, indices in rows:
        v.append(points)
        c.append(colours)
        i.append(indices + n)
        n += len(points)
    return np.concatenate(v), np.concatenate(c), np.concatenate(i)


def chunk(rows):
    part, count = [], 0
    for item in rows:
        if count + len(item[0]) > 65535 and part:
            yield combine(part)
            part, count = [], 0
        part.append(item)
        count += len(item[0])
    if part:
        yield combine(part)


def encode(grps, which, out, trees=()):
    meta, buf, triangles = [], bytearray(), 0
    # Aligned 10-byte vertex. Position in millimetre multiples and linear RGBA.
    dtype = np.dtype([('p', '<u2', (3,)), ('c', 'u1', (4,))])
    for key in sorted(grps, key=lambda k: (k[2], k[0] ** 2 + k[1] ** 2, k[0], k[1])):
        for pos, colour, indices in chunk(grps[key]):
            if len(pos) > 65535 or indices.max() >= len(pos):
                raise ValueError('Invalid index count')
            lo = pos.min(axis=0).astype(np.float64)
            hi = pos.max(axis=0).astype(np.float64)
            step = np.maximum(1, np.ceil((hi - lo) * 1000 / 65533)) * 0.001
            org = np.floor(lo / step) * step
            vertices = np.empty(len(pos), dtype)
            vertices['p'] = np.rint((pos - org) / step).astype('<u2')
            vertices['c'] = colour
            if np.max(np.abs((vertices['p'] * step + org) - pos) / step) > 0.501:
                raise ValueError('Quantisation outside expected tolerance')
            meta.append(
                [
                    len(pos),
                    len(indices),
                    int(key[2]),
                    *org.round(4).tolist(),
                    *step.round(4).tolist(),
                    *hi.round(3).tolist(),
                ]
            )
            buf.extend(vertices.tobytes())
            buf.extend(indices.astype('<u2').tobytes())
            triangles += len(indices) // 3
    compressed = gzip.compress(buf, compresslevel=6, mtime=0)
    text = 'window.uclTiles("' + which + '",' + json.dumps(meta, separators=(',', ':')) + ',"'
    dest = out / (which + '.js')
    placements = json.dumps(trees, separators=(',', ':'))
    dest.write_text(
        text + base64.b64encode(compressed).decode('ascii') + '",' + placements + ');\n',
        encoding='ascii',
    )
    print(
        which,
        len(meta),
        'draw groups,',
        triangles,
        'triangles,',
        len(trees),
        'trees,',
        dest.stat().st_size,
        'download bytes',
        flush=True,
    )
    return triangles


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--dir', type=Path, default=Path('downloads'))
    ap.add_argument('--out', type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    for name in (DISTRICT, ROOMS):
        verify(args.dir / name, next(r for r in load_catalog()[0] if r['name'] == name))
    args.out.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(args.dir / DISTRICT) as archive, zipfile.ZipFile(args.dir / ROOMS) as rooms:
        encode(tree_assets(archive), 'grove', args.out)
        for name in ('East', 'Bloomsbury'):
            groups, total, trees = group_triangles(archive, name)
            if name == 'East':
                n = encode(groups, 'east', args.out, trees)
            else:
                total += add_workshop(
                    groups, rooms, 'South Gate', lambda k: 'punched screen' not in k[2]
                )
                total += add_workshop(
                    groups, rooms, 'Bloomsbury Theatre', lambda k: k[2][:2] in {'01', '04'}
                )
                near, far = {}, {}
                for k, rows in groups.items():
                    (near if max(abs(k[0]), abs(k[1])) <= 2 else far)[k] = rows
                inner, outer = [], []
                for tree in trees:
                    (inner if max(abs(tree[0]), abs(tree[2])) < 2.5 * N else outer).append(tree)
                n = encode(near, 'quad', args.out, inner) + encode(far, 'london', args.out, outer)
            if n != total:
                raise ValueError('Incomplete district')


if __name__ == '__main__':
    main()
