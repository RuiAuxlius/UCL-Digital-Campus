"""Export the static visitor site from a checkout. No build tools or network access needed."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit, unquote, quote

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / 'PROJECT_UCL'
GIT = 'https://github.com/RuiAuxlius/UCL-Digital-Campus'
RESOURCES = (
    'index.html', 'CREDITS.md', 'guide/campus.css', 'guide/campus.js', 'guide/portico.svg',
    'guide/films.js', 'guide/stills/*.webp', 'guide/campus/index.html',
    'guide/campus/*.js', 'guide/campus/walk.css', 'guide/campus/data/*.js', 'stills/*.jpg', '20_London/data/type/DM_Sans.ttf',
    '20_London/data/type/OFL.txt', '20_London/score/*.m4a', '20_London/score/Borrowed Light.mid', '20_London/score/Before the Call.mid',
    '20_London/sections/rooms/index.html', '20_London/sections/rooms/*.js',
    '20_London/sections/rooms/*.css', '20_London/sections/rooms/banks/*.js',
    '20_London/fronts/Details.html', '20_London/fronts/details*.js', '20_London/fronts/details.css',
    '20_London/tests/Prints17/*.png', '20_London/tests/Forum16/*.png',
    '20_London/windroom/index.html', '20_London/acoustics/*.m4a',
    '20_London/acoustics/mix/Screen.m4a', '20_London/observatory/mark.svg',
    '20_London/observatory/film.html', '20_London/observatory/opening.jpg',
    '20_London/observatory/audit.json', '20_London/observatory/timecode.json',
    '20_London/video/Weather in the Quad 4K.csv', '22_Estates/model/*.glb',
    '20_London/observatory/snapshots/*.js', '20_London/observatory/*.csv',
    '20_London/atlas/index.html', '20_London/atlas/print.html', '20_London/atlas/*.png',
    '20_London/atlas/*.svg', '20_London/atlas/*.json', '20_London/atlas/*.csv',
    '20_London/wake/*.csv', '20_London/wake/*.json',
    '21_Reading_Rooms/index.html', '21_Reading_Rooms/book.svg',
    '21_Reading_Rooms/research/verification.json', '22_Estates/index.html',
    '22_Estates/web/*.js', '22_Estates/web/*.css', '22_Estates/plates/*.js', '22_Estates/Region.svg',
)
STUDIES = ('Mezzanine', 'Windows', 'Circle', 'Panel')
MODULES = ('stage', 'observatory', 'half', 'acoustics', 'wake')


def inputs():
    pats = list(RESOURCES) + ['20_London/logs/Halls16/' + s + '.json' for s in STUDIES]
    for module in MODULES:
        pats.extend('20_London/' + module + '/' + suffix for suffix in ('*.js', '*.css', 'index.html'))
    result = {}
    for pat in pats:
        matches = list(P.glob(pat))
        if not matches:
            raise FileNotFoundError(pat)
        for src in matches:
            if not src.is_file() or src.is_symlink() or not src.resolve().is_relative_to(P):
                raise ValueError(src)
            result[src.relative_to(P).as_posix()] = src
    result['LICENSE'] = ROOT / 'LICENSE'
    result['LICENSING.md'] = ROOT / 'LICENSING.md'
    return result


def export_html(src, videos):
    def docs(m):
        url = urlsplit(m[1])
        if url.scheme or url.netloc or not url.path.endswith(('.md', '.blend', '.py')):
            return m[0]
        rel = (src.parent / unquote(url.path)).resolve().relative_to(P).as_posix()
        target = GIT + '/blob/main/PROJECT_UCL/' + quote(rel)
        if url.fragment:
            target += '#' + url.fragment
        return 'href="' + target + '"'

    txt = re.sub(r'href="([^"]{1,360})"', docs, src.read_text(encoding='utf-8'))
    if videos and src == P / 'index.html':
        txt = txt.replace('<!-- Campus film -->', '''<div class="screening">
        <video controls playsinline preload="none" poster="guide/stills/aerial.webp" src="guide/Open-House.mp4" aria-label="Between Lectures · 课间 · 门里">
          <track src="guide/zh.vtt" label="中文" srclang="zh" kind="subtitles" default>
          <track src="guide/en.vtt" label="English" srclang="en" kind="subtitles">
        </video>
        <div><span data-en="Between Lectures · Open House">课间 · 门里</span><a href="https://github.com/RuiAuxlius/UCL-Digital-Campus/blob/main/docs/FILMS.md#uhd" data-en="4K master">4K 母版</a></div>
      </div>''')
    if not videos and src.parent.name == 'observatory' and src.name == 'film.html':
        txt = txt.replace('../video/Weather%20in%20the%20Quad%204K.mp4',
                          GIT + '/releases/download/v1.1.0/Weather-in-the-Quad-4K.mp4')
    return txt


class Validate(HTMLParser):
    def __init__(self, root, page):
        super().__init__()
        self.root, self.page = root, page

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in ('src', 'href', 'poster') or not value or value.startswith(('#', 'data:')):
                continue
            url = urlsplit(value)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (self.page.parent / unquote(url.path)).resolve()
            if not target.is_relative_to(self.root) or not target.exists():
                raise FileNotFoundError(f'{self.page.name} links to {value}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path, help='Empty output folder')
    parser.add_argument('--videos', type=Path, help='Optional web_video.py outputs')
    args = parser.parse_args()
    out = args.out.resolve()
    if out.exists() and any(p.name != '.git' for p in out.iterdir()):
        parser.error('Use an empty output folder.')
    if out == P or out.is_relative_to(P):
        parser.error('Choose a destination outside PROJECT_UCL.')
    files = inputs()
    if args.videos:
        for name in ('guide/Open-House.mp4', 'guide/en.vtt', 'guide/zh.vtt',
                     '20_London/video/Weather in the Quad 4K.mp4', '20_London/video/Before the Call.mp4'):
            src = args.videos / name
            if not src.is_file() or src.is_symlink() or src.stat().st_size >= 100 * 2**20:
                raise ValueError(src)
            files[name] = src
    for name, src in sorted(files.items()):
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix == '.html':
            target.write_text(export_html(src, args.videos), encoding='utf-8')
        elif name == '22_Estates/web/atlas.js':
            text = src.read_text(encoding='utf-8')
            def docs_link(m):
                path = (P / '22_Estates' / m[1]).resolve().relative_to(P)
                return "'" + GIT + '/blob/main/PROJECT_UCL/' + quote(str(path)) + "'"
            text = re.sub(r"'([.\w/ -]+\.md)'", docs_link, text)
            target.write_text(text, encoding='utf-8')
        else:
            shutil.copyfile(src, target)
    (out / '.nojekyll').touch()
    for page in out.rglob('*.html'):
        check = Validate(out, page)
        check.feed(page.read_text(encoding='utf-8'))
        check.close()
    total = sum((out / n).stat().st_size for n in files)
    if total >= 10**9:
        raise ValueError('Site exceeds 1 GB')
    print(len(files), 'files plus .nojekyll,', total, 'bytes')
    print('Campus homepage', out / 'index.html')


if __name__ == '__main__':
    main()
