"""Verify the signed macOS viewer, camera tracks, Metal output and source parity.

This audit never rewrites the binary or the data directory. It refreshes the
three labelled viewer images and the per-master JSON record in 02_GIS/QA.
"""
from pathlib import Path
import os, hashlib, json, plistlib, re, subprocess
import numpy as np
from PIL import Image

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
APP = ROOT/'17_Exports/Walkable'
BUNDLE = APP/'UCL Walk.app'
EXE = BUNDLE/'Contents/MacOS/UCLWalk'
DATA = APP/'data'
MODULE = BUNDLE/'Contents/Resources/motion.metal'
QA = ROOT/'02_GIS/QA'

def invoke(*command):
    p = subprocess.run(command, text=True, capture_output=True,
                       env=dict(os.environ, UCL_VIEWER_WEATHER_QA='1'))
    if p.returncode:
        raise RuntimeError(p.stderr or p.stdout)
    return (p.stdout + p.stderr).strip()

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def verify():
    scene = json.loads((DATA/'scene.json').read_text())
    version = re.fullmatch(r'UCL_(\d+)\.blend', scene['source']).group(1)
    info = plistlib.loads((BUNDLE/'Contents/Info.plist').read_bytes())
    signed = invoke('codesign','--verify','--verbose=2',BUNDLE)
    systems = [line.strip().split(' (compatibility')[0] for line in
               invoke('otool','-L',EXE).splitlines()[1:]]
    assert all(line.startswith(('/System/Library/', '/usr/lib/')) for line in systems)
    shader = (SCRIPTS/'motion.metal').read_text()
    key = '    c=haze(base*illumination+spec,dist,u);'
    assert shader.count(key)==1
    shader = shader.replace(key,(SCRIPTS/'viewer_surface.metal').read_text()+key)
    shader += '\n'+(SCRIPTS/'viewer_weather.metal').read_text()
    assert shader==MODULE.read_text()
    assert (APP/'使用说明.md').read_bytes()==(SCRIPTS/'viewer_guide.md').read_bytes()
    report = {'scene':scene['source'],'batches':scene['meshes'],
              'triangles':scene['triangles'],'unique_triangles':scene['unique'],
              'macOS_minimum':info['LSMinimumSystemVersion'],
              'architecture':invoke('lipo','-archs',EXE),'no_visible_window':True,
              'signed':'codesign --verify --verbose=2 returned 0, local ad-hoc only',
              'signature_log':signed.replace(str(APP)+'/', ''),
              'dependencies':systems,'shader_exact_match':True,'guide_exact_match':True}
    for filename,count in [('track.ucl',2688),('south.ucl',3840)]:
        poses = np.fromfile(DATA/filename,'<f4').reshape(-1,36).astype('f8')
        assert poses.shape==(count,36) and np.isfinite(poses).all()
        assert np.array_equal(poses[:,35],np.arange(1,count+1))
        vp = poses[:,:16].reshape(-1,4,4).transpose(0,2,1)
        inv = poses[:,16:32].reshape(-1,4,4).transpose(0,2,1)
        err = float(np.max(np.abs(vp@inv-np.eye(4))))
        assert err < .01
        report[filename] = {'samples':count,
                            'first_eye_xyz':poses[0,32:35].round(4).tolist(),
                            'last_eye_xyz':poses[-1,32:35].round(4).tolist(),
                            'duration_at_24_fps':round(count/24,2),
                            'max_f32_VP_inverse_residual':err}
    paths = [EXE,MODULE,DATA/'scene.json',*sorted(DATA.glob('*.ucl'))]
    report['sha256'] = {str(f.relative_to(APP)):digest(f) for f in paths}
    log = invoke(EXE,'--probe',DATA,APP/'Viewer_Check.png')
    print(log,flush=True)
    assert f"{scene['triangles']} triangles in {scene['meshes']} batches" in log
    assert 'boundary check: 0 / 3840' in log and 'Validated 9 lighting states' in log
    assert len(set(re.findall(r'checksum (\w+)',log)))==9
    report['test_log']=log.splitlines()
    report['preview'] = {}
    for suffix in ('','_6','_8'):
        file = APP/('Viewer_Check'+suffix+'.png')
        with Image.open(file) as im:
            assert im.size==(1024,576) and im.mode in ('RGBA','RGB')
            pixels = np.asarray(im.convert('RGB'),dtype=np.float32)
            assert pixels.std()>15
            report['preview'][file.name]={'sha256':digest(file),
                'resolution':list(im.size),'rgb_stddev':round(float(pixels.std()),2)}
    assert len(set(row['sha256'] for row in report['preview'].values()))==3
    assert all(digest(f)==report['sha256'][str(f.relative_to(APP))] for f in paths)
    QA.mkdir(parents=True, exist_ok=True)
    path = QA/f'Viewer_{version}.json'
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(path)

if __name__=='__main__':
    verify()
