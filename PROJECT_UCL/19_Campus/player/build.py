"""Create UCL Inside.app and run its offline check on an existing local export."""
from pathlib import Path
import subprocess,sys,shutil,plistlib,tempfile,json
P=Path(__file__).resolve().parent;C=P.parent;S=C.parent/'04_Scripts';dst=C/('player/stage' if '--stage' in sys.argv else 'Explore')
dst.mkdir(parents=True,exist_ok=True)
def patch(t,a,b,n=1):
    if t.count(a)!=n:raise ValueError((a,t.count(a)))
    return t.replace(a,b)
def shader():
    m=(S/'motion.metal').read_text()
    m=patch(m,'struct Var {','struct Emitter { float4 location, direction, colour; };\nstruct Fixtures { float4 counts; Emitter lights[20]; };\nstruct Var {')
    m=patch(m,'Buff light(Var o,','Buff light(Var o,constant Fixtures& fit,')
    m=patch(m,'Var o[[stage_in]],constant U& u','Var o[[stage_in]],constant Fixtures& fit[[buffer(4)]],constant U& u',2)
    m=patch(m,'light(o,u,sh,env,atlas)','light(o,fit,u,sh,env,atlas)',2)
    old='    c=haze(base*illumination+spec,dist,u);'
    surface=(S/'viewer_surface.metal').read_text().replace('if(season==8){','if(season==8 && fit.counts.y<.5){')
    m=patch(m,old,surface+'\n'+(P/'interior.metal').read_text()+'\n'+old)
    m=patch(m,'if(world.z<.19&&normal.z>.24)','if(world.z<.19&&world.z>-.18&&normal.z>.24)')
    m=patch(m,'texture2d<half> foot[[texture(4)]]','texture2d<half> foot[[texture(4)]],texture2d<half> ground[[texture(5)]],constant float4 &room[[buffer(5)]]')
    m=patch(m,'        float3 world=p+u.cam.eye.xyz;','        float3 world=p+u.cam.eye.xyz;\n'+(P/'room_apply.metal').read_text())
    m=patch(m,'float r=(float(i)+.6)/14.;','float r=(float(i)+.6)/20.;')
    m=patch(m,'for(int i=0;i<14;i++)','for(int i=0;i<20;i++)')
    m=patch(m,'(total/14.)*1.965','(total/20.)*2.53')
    return m+'\n'+(P/'floor.metal').read_text()+'\n'+(S/'viewer_weather.metal').read_text()+'\n'+(P/'glass.metal').read_text()
with tempfile.TemporaryDirectory(prefix='Inside_Bloomsbury_') as temp:
    app=Path(temp)/'UCL Inside.app';contents=app/'Contents';exe=contents/'MacOS/UCLInside';res=contents/'Resources'
    res.mkdir(parents=True);exe.parent.mkdir()
    (res/'inside.metal').write_text(shader())
    # Reuse the same local XY projection and ODbL snapshot as the 3D district.
    ways=json.loads((C/'geo/ways.json').read_text())
    geometry=[]
    for way in ways:
        points=way['xy']
        if len(points)<2 or not any(-184<x<490 and -202<y<342 for x,y in points):continue
        if 'building' in way and way['closed']:layer=3
        elif 'highway' in way:layer=1 if way['highway'] in ('footway','path','service','steps','pedestrian','cycleway') else 2
        elif way['closed'] and (way.get('leisure') in ('park','garden') or way.get('landuse') in ('forest','grass')):layer=0
        else:continue
        geometry.append((layer,[[round(x,1),round(y,1)] for x,y in points]))
    (res/'guide.json').write_text(json.dumps(geometry,separators=(',',':')))
    icon=C.parent/'17_Exports/Walkable/UCL Walk.app/Contents/Resources/UCLWalk.icns'
    cfg=dict(CFBundleDevelopmentRegion='zh_CN',CFBundleExecutable='UCLInside',CFBundleName='UCL Inside',
             CFBundleDisplayName='UCL Inside',CFBundleIdentifier='local.projectucl.inside',
             CFBundleShortVersionString='2.0',CFBundleVersion='2',CFBundlePackageType='APPL',
             NSHighResolutionCapable=True,LSMinimumSystemVersion='13.0',NSPrincipalClass='NSApplication',
             NSHumanReadableCopyright='Project UCL • © OpenStreetMap contributors ODbL 1.0 • Poly Haven CC0')
    if icon.exists():shutil.copy2(icon,res/'UCLInside.icns');cfg['CFBundleIconFile']='UCLInside.icns'
    (contents/'Info.plist').write_bytes(plistlib.dumps(cfg))
    subprocess.run(['xcrun','clang++','-std=c++17','-O3','-ffast-math','-mmacosx-version-min=13.0','-arch','arm64','-fobjc-arc',
        '-framework','Cocoa','-framework','Metal','-framework','MetalKit','-framework','QuartzCore',
        str(P/'inside.mm'),'-o',str(exe)],check=True)
    subprocess.run(['codesign','--force','--sign','-',str(app)],check=True)
    subprocess.run(['codesign','--verify','--strict',str(app)],check=True)
    target=dst/app.name
    # Replace a generated bundle as a unit, preserving the signed binary's inode.
    previous=app.with_name('previous.app')
    if target.is_dir():
        if not (target/'Contents/MacOS/UCLInside').is_file():raise RuntimeError('Unexpected path '+str(target))
        target.rename(previous)
    try:
        app.rename(target)
        # iCloud may assign FinderInfo after moving the bundle. Verify its signature on disk.
        subprocess.run(['codesign','--verify','--deep',str(target)],check=True)
    except Exception:
        if target.exists():target.rename(app)
        if previous.exists():previous.rename(target)
        raise
if '--probe' in sys.argv:
    ix=sys.argv.index('--probe')
    cache=Path(sys.argv[ix+1]).resolve() if ix+1<len(sys.argv) else dst/'data'
    subprocess.run([str(dst/'UCL Inside.app/Contents/MacOS/UCLInside'),'--probe',str(cache),str(dst/'Test')],check=True)
