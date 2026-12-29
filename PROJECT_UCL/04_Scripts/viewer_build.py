"""Build the native Apple silicon visitor application. Uses only local sources."""
import os,plistlib,shutil,sys,tempfile,subprocess,math
from pathlib import Path
from PIL import Image,ImageDraw
source=Path(__file__).resolve().parent
destination=source.parent/'17_Exports'/'Walkable'
destination.mkdir(parents=True,exist_ok=True)
staging=tempfile.TemporaryDirectory(prefix='project_ucl_viewer_')
bundle=Path(staging.name)/'UCL Walk.app'/'Contents' 
binpath=bundle/'MacOS'/'UCLWalk'
resources=bundle/'Resources'
binpath.parent.mkdir(parents=True,exist_ok=True);resources.mkdir(exist_ok=True)
def symbol(path):
    # Vector-like app mark, drawn at 2×. Separate from the model and render outputs.
    image=Image.new('RGBA',(2048,2048));d=ImageDraw.Draw(image)
    d.rounded_rectangle((154,154,1894,1894),390,fill='#241e41')
    for i in range(41):
        f=i/40
        d.rounded_rectangle((174+i*3,174+i*3,1874-i*3,1874-i*3),366-i*2,fill=(int(52-15*f),int(39-13*f),int(94-32*f),255))
    for k in range(6):
        x=468+k*216
        d.rounded_rectangle((x,963,x+96,1453),12,fill='#ede9d9')
        d.rectangle((x-14,942,x+110,999),fill='#ede9d9')
        d.rectangle((x-13,1419,x+109,1460),fill='#ede9d9')
    d.polygon([(366,893),(1024,579),(1682,893)],fill='#ede9d9')
    d.polygon([(624,844),(1024,659),(1424,844)],fill='#433256')
    d.arc((757,390,1291,886),186,354,fill='#bea2fe',width=46)
    d.rectangle((998,313,1050,414),fill='#bea2fe')
    for i in range(3):
        d.rectangle((446-i*42,1494+i*60,1628+i*42,1524+i*60),fill='#bda4fa')
    image.resize((1024,1024),Image.Resampling.LANCZOS).save(path,format='ICNS')
symbol(resources/'UCLWalk.icns')
shared=(source/'motion.metal').read_text()
marker='    c=haze(base*illumination+spec,dist,u);'
if shared.count(marker)!=1:raise RuntimeError('Reconcile the viewer material extension with the current shader')
extended=shared.replace(marker,(source/'viewer_surface.metal').read_text()+marker)
(resources/'motion.metal').write_text(extended+'\n'+(source/'viewer_weather.metal').read_text())
shutil.copyfile(source/'viewer_guide.md',destination/'使用说明.md')
info=dict(CFBundleDevelopmentRegion='zh_CN',CFBundleExecutable='UCLWalk',CFBundleName='UCL Walk',
          CFBundleDisplayName='UCL Walk',CFBundleIdentifier='local.projectucl.campuswalk',
          CFBundleShortVersionString='1.0',CFBundleVersion='1',CFBundlePackageType='APPL',
          CFBundleIconFile='UCLWalk.icns',NSHighResolutionCapable=True,
          LSMinimumSystemVersion='13.0',NSPrincipalClass='NSApplication',NSSupportsAutomaticGraphicsSwitching=True,
          NSHumanReadableCopyright='Project UCL • OpenStreetMap contributors, ODbL 1.0 • Poly Haven, CC0')
with open(bundle/'Info.plist','wb') as fp:plistlib.dump(info,fp)
subprocess.run(['xcrun','clang++','-std=c++17','-O3','-mmacosx-version-min=13.0','-arch','arm64','-fobjc-arc',
                '-framework','Cocoa','-framework','Metal','-framework','MetalKit','-framework','QuartzCore',
                str(source/'viewer.mm'),'-o',str(binpath)],check=True)
if shutil.which('codesign'):
    subprocess.run(['codesign','--force','--sign','-',str(bundle.parent)],check=True)
    subprocess.run(['codesign','--verify','--strict',str(bundle.parent)],check=True)
shutil.copytree(bundle.parent,destination/bundle.parent.name,copy_function=shutil.copy,dirs_exist_ok=True)
bundle=destination/'UCL Walk.app'/'Contents'
binpath=bundle/'MacOS'/'UCLWalk'
subprocess.run(['codesign','--verify',str(bundle.parent)],check=True)
print('Application compiled:',bundle.parent)
if '--probe' in sys.argv:
    n=sys.argv.index('--probe')
    cache=Path(sys.argv[n+1]).resolve() if n+1<len(sys.argv) else destination/'data'
    subprocess.run([str(binpath),'--probe',str(cache),str(destination/'Viewer_Check.png')],check=True)
