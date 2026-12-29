"""Check the public edition offline. Optional argument: folder of release downloads."""
import argparse
import csv
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
PROJECT = ROOT / 'PROJECT_UCL'
LONDON = PROJECT / '20_London'
FILM = LONDON / 'video/Campus/Release'
ROOMS = LONDON / 'sections/rooms'


def require(passed, label):
    if not passed:
        raise ValueError(str(label))


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def link(source, value):
    url = urlsplit(value)
    if url.scheme or url.netloc or not url.path:
        return
    path = (source.parent / unquote(url.path)).resolve()
    require(path.is_relative_to(ROOT) and path.exists(), f'{source.name} -> {value}')


class Links(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.source = source

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('src', 'href') and value:
                link(self.source, value)


def check_links():
    for path in (ROOT/'README.md', ROOT/'README.zh-CN.md', DOCS/'BUILD.md',
                 PROJECT/'README.md', LONDON/'README.md', PROJECT/'CREDITS.md',
                 LONDON/'score/Concertino.md'):
        for ref in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding='utf-8')):
            link(path, ref.strip('<>'))
    for path in (PROJECT/'index.html', LONDON/'fronts/Details.html', ROOMS/'index.html'):
        parser = Links(path)
        parser.feed(path.read_text(encoding='utf-8'))
        parser.close()
    require((LONDON/'windroom/index.html').stat().st_size > 1000000, 'weather model')
    index = LONDON/'fronts/details-index.js'
    text = index.read_text(encoding='utf-8')
    data = json.JSONDecoder().raw_decode(text[text.index('{'):])[0]
    require(len(data['sets']) == 4, 'room arrangements')
    pictures = set()
    for group in data['sets']:
        link(index, group['report'])
        for suffix in ('', 'Direct', 'Silver', 'Field'):
            bank = ROOMS/'banks'/(group['code'] + suffix + '.js')
            require(bank.stat().st_size > 10000, bank.name)
        for plate in group['plates']:
            image = index.parent/plate['image']
            require(digest(image) == plate['sha'], image.name)
            if plate.get('prior'):
                link(index, plate['prior']['image'])
            pictures.add(plate['id'])
    require(len(pictures) == 27, 'gallery')
    print('Browser study: four arrangements, 27 images, 16 scene data files and Weather Room')


def frame(timecode):
    h, m, s, f = map(int, timecode.split(':'))
    return ((h * 60 + m) * 60 + s) * 24 + f


def check_film():
    with (FILM/'镜头表.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    cursor = 0
    for row in rows:
        require(frame(row['In 24p']) == cursor, row['In 24p'])
        cursor += int(row['Frames'])
        require(frame(row['Out exclusive']) == cursor, row['Out exclusive'])
    require(len(rows) == 87 and cursor == 6912, 'film length')
    require(len({r['Chapter'] for r in rows}) == 12, 'chapters')
    score = LONDON/'score'
    info = json.loads((score/'Concertino.print.json').read_text(encoding='utf-8'))
    require(info['midi_sha256'] == digest(score/'Concertino.mid'), 'score MIDI')
    require(info['preview_sha256'] == digest(FILM/'Concertino.m4a'), 'audio file')
    for name in ('English.srt', '中文.srt', '双语.srt'):
        require((FILM/name).read_text(encoding='utf-8-sig').count('-->') == 55, name)
    print('Film: 87 shots, 12 chapters, 6912 frames, 55 subtitle cues and score files')


def check_files(downloads):
    index = json.loads((DOCS/'blender-checks.json').read_text(encoding='utf-8'))
    records = {e['file']:e for e in index}
    require(len(records) == 16, 'Blender inventory')
    for rec in index:
        require(not rec['missing'] and not rec['library_links'], rec['file'])
    for path in [PROJECT/'17_Exports/London/Workshop/Wilkins.blend',
                 *(LONDON/'data/cast').glob('*.blend')]:
        require(digest(path) == records[path.name]['sha256'], path.name)
    print('Blender: inventory and checked-in scenes OK')
    if downloads:
        for line in (DOCS/'SHA256SUMS.txt').read_text().splitlines():
            wanted, name = line.split('  ', 1)
            require(Path(name).name == name, name)
            require(digest(downloads/name) == wanted, name)
            print('SHA-256 OK', name)
        for name in ('Open-House.zip', 'UCL-Studios.zip'):
            with zipfile.ZipFile(downloads/name) as archive:
                require(archive.testzip() is None, name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('downloads', nargs='?', type=Path)
    args = parser.parse_args()
    check_links()
    check_film()
    check_files(args.downloads)
