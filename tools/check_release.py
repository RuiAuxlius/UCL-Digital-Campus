"""Check release metadata and navigation, with an optional saved GitHub JSON response."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from campus import BASE, DOCS, load_catalog, hash_file

ROOT = DOCS.parent
PROJ = ROOT / 'PROJECT_UCL'
REPO = 'https://github.com/RuiAuxlius/UCL-Digital-Campus'
TAG = 'v1.1.0'


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def local_links(name, files):
    source = ROOT / name
    body = source.read_text(encoding='utf-8')
    for ref in re.findall(r'\]\(([^)]+)\)', body):
        value = ref.strip('<>')
        if value.startswith(BASE):
            tag, key = value[len(BASE):].split('/', 1)
            require(tag == TAG and key in files, value)
        url = urlsplit(value)
        if url.scheme or url.netloc or not url.path:
            continue
        target = (source.parent / unquote(url.path)).resolve()
        require(target.is_relative_to(ROOT) and target.exists(), (name, value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--github', type=Path, help='Saved public release API JSON')
    args = parser.parse_args()
    rows, combined = load_catalog()
    files = {row['name']: (row['bytes'], row['sha256']) for row in rows}
    require(len(rows) == len(files) == 59, 'File count')
    full = DOCS / 'SHA256SUMS-All.txt'
    sums = dict(reversed(line.split('  ', 1)) for line in full.read_text().splitlines())
    require(sums == {name: val[1] for name, val in files.items()}, 'Checksum manifest')
    files[full.name] = (full.stat().st_size, hash_file(full))
    for entry in combined:
        require(sum(files[p][0] for p in entry['parts']) == entry['bytes'], entry['name'])
    require(len(combined) == 2, 'Number of split films')
    inventory = json.loads((DOCS / 'contents.json').read_text(encoding='utf-8'))
    require(all(name in files for name in inventory), 'Archive list')
    opened = json.loads((DOCS / 'blender-checks.json').read_text(encoding='utf-8'))
    inspected = json.loads((DOCS / 'blender-libraries.json').read_text(encoding='utf-8'))
    for entry in inspected:
        require(entry['path'] in inventory[entry['archive']]['paths'], entry['path'])
    require(len({e['sha256'] for e in opened + inspected}) == 81, 'Blender inventory')
    glbs = [p for key in ('UCL-District-GLB.zip','UCL-Rooms-GLB.zip')
            for p in inventory[key]['paths'] if p.lower().endswith('.glb')]
    require(len(set(glbs)) == 63, 'GLB inventory')
    doc = (PROJ / 'guide/films.js').read_text(encoding='utf-8')
    films = json.loads(doc.partition('=')[2].strip().rstrip(';'))
    want = {e['name'] for e in rows if 'cinema' in e['groups'] and not e.get('volume')}
    links = [s for f in films for fmt, s in f['files']]
    require(len(films) == 30 and len(links) == 38, 'Film count')
    require(set(s for s in links if not s.startswith('https:')) == want, 'Film catalogue')
    catalogue = (DOCS / 'FILMS.md').read_text(encoding='utf-8')
    for row in rows:
        require(row['tag'] == TAG, row['name'])
        if 'cinema' in row['groups']:
            require(BASE + TAG + '/' + row['name'] in catalogue, row['name'])
    for path in ('README.md', 'README.zh-CN.md', 'PROJECT_UCL/README.md',
                 'LICENSING.md', 'docs/BUILD.md', 'docs/WEB.md', 'docs/PROCESS.md',
                 'docs/DOWNLOADS.md', 'docs/DESKTOP.md', 'docs/FILMS.md'):
        local_links(path, files)
    print('Checked 81 Blender files in the inventory, 63 archived GLBs, 30 cuts, 38 encodes.')
    print('Checksums, split sizes, file groups and documentation links agree.')
    if args.github:
        release = json.loads(args.github.read_text(encoding='utf-8'))
        require(not release['draft'] and not release['prerelease'], 'Release is not public and stable')
        require(release['html_url'] == REPO + '/releases/tag/' + TAG, 'Wrong repository or tag')
        require(len(release['assets']) == len(files), 'Unexpected release asset count')
        missing_digests = []
        found = set()
        for asset in release['assets']:
            name = asset['name']
            require(name in files and name not in found, name)
            found.add(name)
            require(asset['state'] == 'uploaded' and asset['size'] == files[name][0], name)
            require(asset['browser_download_url'] == BASE + TAG + '/' + name, name)
            if asset.get('digest'):
                require(asset['digest'] == 'sha256:' + files[name][1], name)
            else:
                missing_digests.append(name)
        print('GitHub confirmed', len(found), 'uploads totalling',
              sum(x[0] for x in files.values()), 'bytes.')
        require(not missing_digests, ('Missing remote digests', missing_digests))
        print('Every GitHub asset matched its local SHA-256.')


if __name__ == '__main__':
    main()
