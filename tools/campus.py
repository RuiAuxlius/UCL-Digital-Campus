"""Download, verify and restore UCL Digital Campus assets. Python 3.10+, no extra packages."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

BASE = 'https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/'
DOCS = Path(__file__).resolve().parents[1] / 'docs'
BLOCK = 2 ** 20


def load_catalog():
    content = json.loads((DOCS / 'assets.json').read_text(encoding='utf-8'))
    rows = content['downloads']
    assert len({r['name'] for r in rows}) == len(rows)
    for row in rows:
        for part in [row['name'], row['tag']]:
            if not part or part in ('.', '..') or not part.isascii() or any(
                    not c.isalnum() and c not in '-_.' for c in part):
                raise ValueError('Invalid asset name')
        if row['bytes'] <= 0 or len(row['sha256']) != 64:
            raise ValueError(row['name'])
    return rows, content.get('combined', [])


def hash_file(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(BLOCK), b''):
            h.update(block)
    return h.hexdigest()


def verify(path, item):
    if path.is_symlink() or not path.is_file():
        raise FileNotFoundError(path)
    if path.stat().st_size != item['bytes'] or hash_file(path) != item['sha256']:
        raise ValueError('Incorrect size or SHA-256: ' + str(path))


def check_output(path):
    if path.exists() or path.is_symlink():
        raise FileExistsError('Will not replace ' + str(path))


def new_name(tmp, final):
    # Exclusive creation on systems with hard links. Do not overwrite user files.
    check_output(final)
    try:
        os.link(tmp, final)
    except FileExistsError:
        raise
    except OSError:
        with tmp.open('rb') as src, final.open('xb') as dst:
            shutil.copyfileobj(src, dst, BLOCK)
        shutil.copymode(tmp, final)
    tmp.unlink()


def fetch(folder, item):
    dest = folder / item['name']
    if dest.exists():
        verify(dest, item)
        print('Verified existing', dest, flush=True)
        return
    temp = dest.with_name(dest.name + '.part')
    if temp.is_symlink() or (temp.exists() and not temp.is_file()):
        raise ValueError(str(temp))
    url = BASE + item['tag'] + '/' + item['name']
    for attempt in range(6):
        offset = temp.stat().st_size if temp.exists() else 0
        if offset >= item['bytes']:
            break
        request = urllib.request.Request(url, headers={'User-Agent': 'UCL-Digital-Campus'})
        if offset:
            request.add_header('Range', f'bytes={offset}-')
        print('Downloading', dest.name, f'({offset:,} / {item["bytes"]:,} bytes)', flush=True)
        try:
            with urllib.request.urlopen(request, timeout=100) as response:
                cr = response.headers.get('Content-Range', '')
                if response.status == 206 and not cr.startswith(f'bytes {offset}-'):
                    raise ValueError('Unexpected byte range')
                mode = 'ab' if response.status == 206 else 'wb'
                with temp.open(mode) as stream:
                    for block in iter(lambda: response.read(BLOCK), b''):
                        if stream.tell() + len(block) > item['bytes']:
                            raise ValueError('Oversize response for ' + dest.name)
                        stream.write(block)
        except urllib.error.HTTPError as e:
            if (e.code < 500 and e.code not in (408, 429)) or attempt == 5:
                raise RuntimeError(f'GitHub HTTP {e.code} for {dest.name}') from None
        except (TimeoutError, ConnectionError, urllib.error.URLError):
            if attempt == 5:
                raise RuntimeError('Download interrupted. Run fetch again to resume.') from None
        if temp.exists() and temp.stat().st_size == item['bytes']:
            break
        time.sleep(2 ** attempt)
    verify(temp, item)
    new_name(temp, dest)
    print('Verified', dest.name, flush=True)


def combine(folder, item):
    final = folder / item['name']
    if final.exists():
        verify(final, item)
        return final
    with tempfile.TemporaryDirectory(dir=folder) as d:
        tmp = Path(d) / 'video'
        with tmp.open('wb') as stream:
            for name in item['parts']:
                with (folder / name).open('rb') as src:
                    shutil.copyfileobj(src, stream, BLOCK)
        verify(tmp, item)
        new_name(tmp, final)
    print('Joined and verified', final)
    return final


def target(base, rel):
    path = PurePosixPath(rel)
    if (not path.parts or '..' in path.parts or path.is_absolute() or
            any(x in rel for x in ('\\', ':', '\x00')) or
            path.parts[0] not in ('PROJECT_UCL', 'Open-House', 'UCL-Studios')):
        raise ValueError('Invalid archive entry: ' + rel)
    dest = base.joinpath(*path.parts)
    if not dest.resolve().is_relative_to(base.resolve()):
        raise ValueError('Output outside destination')
    ancestor = dest
    while ancestor != base:
        if ancestor.is_symlink():
            raise ValueError('Symbolic link in destination: ' + str(ancestor))
        ancestor = ancestor.parent
    return dest


def place(src, dest, mode=0o644):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as work:
        temp = Path(work) / 'file'
        with temp.open('wb') as stream:
            shutil.copyfileobj(src, stream, BLOCK)
        if dest.is_file() and hash_file(temp) == hash_file(dest):
            return
        temp.chmod(mode)
        new_name(temp, dest)


def install(folder, base, item):
    src = folder / item['name']
    if 'path' in item:
        with src.open('rb') as stream:
            place(stream, target(base, item['path']))
    elif src.suffix == '.zip':
        with zipfile.ZipFile(src) as z:
            for entry in z.infolist():
                if entry.is_dir():
                    continue
                name = entry.filename
                mode = entry.external_attr >> 16
                if stat.S_ISLNK(mode):
                    raise ValueError('Symlink in archive: ' + name)
                if name.startswith('UCL-Studios/') and name.endswith('.blend'):
                    name = 'PROJECT_UCL/17_Exports/London/Workshop/' + PurePosixPath(name).name
                with z.open(entry) as stream:
                    place(stream, target(base, name), 0o755 if mode & 0o111 else 0o644)
    print('Restored', item['name'], flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=['list', 'fetch', 'verify', 'join', 'restore'])
    ap.add_argument('select', nargs='*', help='Group or exact filename. Use all to select everything.')
    ap.add_argument('--dir', type=Path, default=Path('downloads'), help='Folder of original release files')
    ap.add_argument('--into', type=Path, help='Separate output folder for restore')
    args = ap.parse_args()
    rows, combinations = load_catalog()
    if not args.select and args.action != 'list':
        ap.error('Specify a group or file. See the list command.')
    wanted = set(args.select or ['all'])
    names = {r['name'] for r in rows}
    groups = {g for r in rows for g in r['groups']}
    unknown = wanted - names - groups - {'all'}
    if unknown:
        ap.error('Unrecognized selection: ' + ', '.join(sorted(unknown)))
    selected = [r for r in rows if 'all' in wanted or r['name'] in wanted or wanted.intersection(r['groups'])]
    chosen = {r['name'] for r in selected}
    if args.action == 'list':
        for r in selected:
            print(f'{r["bytes"]/1e6:8.1f} MB   {r["name"]:<43} {", ".join(r["groups"])}')
        print(f'{len(selected)} downloads, {sum(r["bytes"] for r in selected)/1e9:.3f} GB')
        return
    folder = args.dir.expanduser().resolve()
    if args.action == 'restore' and not args.into:
        ap.error('Specify --into with a separate directory for restored files')
    if args.action == 'fetch':
        folder.mkdir(parents=True, exist_ok=True)
    for item in selected:
        if args.action == 'fetch':
            fetch(folder, item)
        else:
            verify(folder / item['name'], item)
            print('Verified', item['name'], flush=True)
    if args.action in ('join', 'restore'):
        pairs = [c for c in combinations if set(c['parts']).issubset(chosen)]
        if args.action == 'join' and not pairs:
            ap.error('Select a complete set of volumes. Try join masters.')
        for item in pairs:
            combine(folder, item)
        if args.action == 'restore':
            out = args.into.expanduser().resolve()
            for item in selected + pairs:
                if item.get('volume'):
                    if not any(item['name'] in c['parts'] for c in pairs):
                        raise ValueError('Restore requires all parts of ' + item['name'])
                else:
                    install(folder, out, item)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, ValueError, OSError, zipfile.BadZipFile) as exc:
        sys.exit(str(exc))
