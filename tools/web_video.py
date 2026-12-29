"""Transcode the three optional web videos from original release files. No network."""
from pathlib import Path
import argparse
import subprocess
import shutil
import re
import os
import tempfile

from campus import load_catalog, verify

INPUTS = (
    ('Between-Lectures-1080p.mp4', 'guide/Open-House.mp4', 2070, 160),
    ('Before-the-Call-Master.mp4', '20_London/video/Before the Call.mp4', 3450, 144),
    ('Weather-in-the-Quad-4K.mp4', '20_London/video/Weather in the Quad 4K.mp4', 3250, 144),
)
SUBTITLES = Path(__file__).resolve().parents[1]/'PROJECT_UCL/20_London/video/Campus/Release'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--dir', type=Path, default=Path('downloads'))
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    rows, _ = load_catalog()
    files = {r['name']:r for r in rows}
    for source, relpath, rate, audio in INPUTS:
        src, dest = args.dir / source, args.out / relpath
        verify(src, files[source])
        if dest.exists():
            raise FileExistsError(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as d:
            tmp = Path(d) / 'web.mp4'
            print('Encoding', relpath, flush=True)
            subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-nostdin',
                '-threads', '2', '-i', str(src), '-map', '0:v:0', '-map', '0:a:0?',
                '-map_metadata', '-1', '-map_chapters', '-1',
                '-vf', 'scale=1280:-2:flags=lanczos,setsar=1', '-c:v', 'libx264',
                '-threads', '3', '-preset', 'fast', '-crf', '19', '-maxrate', f'{rate}k',
                '-bufsize', f'{rate*2}k', '-pix_fmt', 'yuv420p', '-g', '48',
                '-c:a', 'aac', '-b:a', f'{audio}k', '-ac', '2', '-movflags', '+faststart',
                str(tmp)], check=True)
            if not 0 < tmp.stat().st_size < 100 * 2**20:
                raise ValueError('Check the output file size')
            print(tmp.stat().st_size, 'bytes', flush=True)
            os.link(tmp, dest)
    for lang, file in [('en','English.srt'),('zh','中文.srt')]:
        text = (SUBTITLES / file).read_text(encoding='utf-8-sig')
        text = re.sub(r'(\d\d:\d\d:\d\d),(\d{3})', r'\1.\2', text)
        (args.out / 'guide' / (lang+'.vtt')).write_text('WEBVTT\n\n'+text,encoding='utf-8')


if __name__ == '__main__':
    main()
