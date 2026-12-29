"""Build fresh Apple Silicon apps using only the release resources and this checkout.

Example after extracting UCL-Desktop.zip into the repository:
    python3 tools/build_macos.py --app london --out ~/Desktop/UCL-rebuild

Write new copies only. The build never modifies the input app or its signature.
"""
import argparse
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile

PROJECT = Path(__file__).resolve().parents[1] / 'PROJECT_UCL'
APPS = {
    'london': ('20_London/Explore/UCL London.app', '20_London/viewer/London.mm',
               'London', 'Cocoa MetalKit Metal AVFoundation QuartzCore Foundation CoreGraphics CoreText ImageIO UniformTypeIdentifiers'),
    'field': ('20_London/Explore/UCL Field Lab.app', '20_London/climate/Field.mm',
              'Field', 'Foundation Metal CoreGraphics ImageIO Cocoa MetalKit QuartzCore UniformTypeIdentifiers'),
    'inside': ('19_Campus/Explore/UCL Inside.app', '19_Campus/player/inside.mm',
               'UCLInside', 'Cocoa Metal MetalKit QuartzCore'),
    'walk': ('17_Exports/Walkable/UCL Walk.app', '04_Scripts/viewer.mm',
             'UCLWalk', 'Cocoa Metal MetalKit QuartzCore'),
}


def files(src, dst):
    """Copy data without Finder metadata, existing signatures or symlinks."""
    if not src.is_dir() or src.is_symlink():
        raise FileNotFoundError(src)
    for path in src.rglob('*'):
        if path.is_symlink():
            raise ValueError(f'Unexpected link {path}')
        if path.is_file() and not path.name.startswith('.'):
            out = dst / path.relative_to(src)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, out)


def compile_one(key, resources, destination):
    package, source, binary, frameworks = APPS[key]
    original = resources / package
    src = PROJECT / source
    bundle = destination / package
    contents = bundle / 'Contents'
    if bundle.exists():
        raise FileExistsError(f'Choose an empty destination. Refusing to replace {bundle}')
    if not (original / 'Contents/Info.plist').is_file():
        raise FileNotFoundError('Extract UCL-Desktop.zip at the repository root first.')
    print(f'Building {bundle.name}', flush=True)
    (contents / 'MacOS').mkdir(parents=True)
    shutil.copyfile(original / 'Contents/Info.plist', contents / 'Info.plist')
    files(original / 'Contents/Resources', contents / 'Resources')
    if key in ('inside', 'walk'):
        files(original.parent / 'data', bundle.parent / 'data')
    exe = contents / 'MacOS' / binary
    flags = ['xcrun', 'clang++', '-std=c++17', '-O3', '-mmacosx-version-min=13.0',
             '-arch', 'arm64', '-fobjc-arc', '-ffile-prefix-map=' + str(PROJECT) + '=PROJECT_UCL']
    if key in ('london', 'inside'):
        flags.append('-ffast-math')
    for fw in frameworks.split():
        flags.extend(['-framework', fw])
    subprocess.run([*flags, src.name, '-o', str(exe)], check=True, cwd=src.parent)
    subprocess.run(['codesign', '--force', '--sign', '-', '--timestamp=none', str(bundle)], check=True)
    subprocess.run(['codesign', '--verify', '--strict', '--deep', str(bundle)], check=True)
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', choices=['all', *APPS], default='all')
    parser.add_argument('--out', type=Path, required=True, help='A new directory outside the checkout')
    opts = parser.parse_args()
    if platform.system() != 'Darwin' or platform.machine() != 'arm64':
        parser.error('This build requires native Apple Silicon macOS and Xcode command line tools.')
    output = opts.out.expanduser().resolve()
    if output.exists():
        parser.error('Choose a destination that does not already exist.')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='UCL-build-') as folder:
        tmp = Path(folder) / 'PROJECT_UCL'
        for key in (list(APPS) if opts.app == 'all' else [opts.app]):
            compile_one(key, PROJECT, tmp)
        shutil.copytree(tmp, output, copy_function=shutil.copy)
    print('Built in', output)


if __name__ == '__main__':
    main()
