"""Build the standalone UCL East Mac app using the read-only parent viewer sources.
Run from 19_Campus with ../../.venv/bin/python east/viewer/build.py
"""
import ast,json,shutil,tempfile,subprocess,plistlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
E=HERE.parent
C=E.parent
P=C/'player'
S=C.parent/'04_Scripts'
def change(t,a,b,n=1):
    if t.count(a)!=n:raise ValueError(('Template has changed',a,t.count(a),n))
    return t.replace(a,b)
def east_shader():
    # Load only pure shader builders, never the portion which installs Inside.
    tree=ast.parse((P/'build.py').read_text())
    tree.body=[q for q in tree.body if isinstance(q,ast.FunctionDef) and q.name in ('shader','patch')]
    env={'P':P,'S':S}
    exec(compile(tree,'shared_shaders','exec'),env)
    m=env['shader']()
    m=change(m,'p.z=.015-p.z','p.z=-8.42-p.z')
    m=change(m,'eye.z=-eye.z+.015','eye.z=-eye.z-8.42')
    m=change(m,'if(o.loc.z<.052)','if(o.loc.z< -4.19)')
    q='    c=haze(base*illumination+spec,dist,u);'
    m=change(m,q,(HERE/'river.metal').read_text()+'\n'+q)
    m=change(m,'constant float4 &room[[buffer(5)]]','constant float4 &room[[buffer(5)]],constant float &phase[[buffer(6)]]')
    m=change(m,'float2 drift=(float2(noise(wp*8.1),noise(wp*11.2+1.3))-.5)*float2(.0025,.011);','''float2 wave=wp*float2(.81,3.84)+phase*float2(.12,.53);
            float2 drift=(float2(noise(wave),noise(wave*2.32+1.3))-.5)*float2(.005,.016);
            drift+=.52*(float2(noise(wave*3.5),noise(wave*.57))-.5)*float2(.007,.023);''')
    # Sunlight and fittings are shared. The portico lighting sequence belongs to
    # the other scene and should never appear on the water after sunset.
    m=change(m,'if(dusk>.001){','if(false){')
    return m
def guide():
    s=(P/'guide.hpp').read_text()
    p=s.index('static const Place POI[]={')
    s=s[:p]+'''static const Place POI[]={
    {3,"Thornton · 西望 Marshgate",-44,35},
    {4,"Thornton · 东望双塔",25,-32},
    {7,"Iron Bridge",47,-15},
    {43,"Marshgate · 架空廊道",-10,-46},
    {46,"Marshgate · 临河平台",-50,-26},
    {45,"Marshgate · 耐候钢",-48,30},
    {47,"Marshgate · 西立面",-31,-45},
    {50,"Thornton Street",21,31},
    {52,"One Pool Street · 北门",58,5},
    {56,"One Pool Street · 南庭院",56,-25},
    {58,"One Pool Street · 公园",31,15},
    {59,"One Pool Street · 咖啡窗",61,31}
''' + s[s.index('};',p):]
    s=s.replace('55.7° counter-clockwise from +Y','+Y').replace('x+156,y+172','x*1.2+308,y*1.2+266')
    s=s.replace('layers[4]','layers[6]').replace('for(int i=0;i<4;i++){','for(int i=0;i<6;i++){')
    s=s.replace('layer==0||layer==3','layer==0||layer>=3')
    s=s.replace('    for(int i=1;i<3;i++){','''    [ink(0x275975) setFill];[layers[4]fill];
    [ink(0x647586) setFill];[layers[5]fill];
    [ink(0xa9c4cc) setStroke];layers[5].lineWidth=.8;[layers[5] stroke];
    for(int i=1;i<3;i++){''')
    s=s.replace('UCL   /   BLOOMSBURY','UCL EAST   /   STRATFORD')
    s=s.replace('524,24','534,24').replace('474,524','474,534').replace('538,24.5','546,24.5')
    s=s.replace('587,432','574,424').replace('567,446','574,445').replace('559,451','574,454')
    return s
def site():
    geometry=[]
    for w in json.loads((E/'ways.json').read_text()):
        points=w['xy']
        if len(points)<2:continue
        if w['id'] in (59041927,59042050):i=4
        elif not any(-284<x<285 and -250<y<225 for x,y in points):continue
        elif w['id'] in (646441277,757878340):i=5
        elif 'building' in w and w['closed']:i=3
        elif 'highway' in w:i=1 if w['highway'] in ('footway','path','service','steps','pedestrian','cycleway') else 2
        elif w['closed'] and (w.get('leisure') in ('park','garden') or w.get('landuse') in ('forest','grass')):i=0
        else:continue
        geometry.append((i,[[round(x,1),round(y,1)] for x,y in points]))
    return json.dumps(geometry,separators=(',',':'))
def source():
    s=(P/'inside.mm').read_text()
    s=s.replace('../../04_Scripts/motion.mm','motion.mm').replace('landings.hpp','stops.hpp')
    s=s.replace('UCL Inside','UCL East').replace('Bloomsbury','Waterworks River')
    s=s.replace('直达楼层','沿河停靠').replace('int weather=0;','int weather=1;')
    s=s.replace('findView(2)','findView(3)').replace('marks[nav.markIndex].key!=2','marks[nav.markIndex].key!=3||nav.weather!=1')
    s=s.replace('findWalk(120)','findWalk(90)').replace('findWalk(108)','findWalk(90)')
    s=change(s,'{1,2,42,45,46,50,58,62,66,72}','{3,4,43,46,45,52,56,59,7,2}')
    s=change(s,'key==2||key==42||key==45||key==50||key==58||key==62||key==66||key==72','key==3||key==6')
    s=s.replace('still(key,0,[prefix','still(key,1,[prefix')
    s=change(s,'c.z=.015f-c.z','c.z=-8.42f-c.z')
    s=change(s,'c.z+q.radius<0','c.z+q.radius< -4.19f')
    q='[p setFragmentTexture:room atIndex:5];'
    s=change(s,q,'''float phase=present?float(fmod(CACurrentMediaTime(),3600.)):frameTime;
        [p setFragmentBytes:&phase length:sizeof(phase) atIndex:6];
        '''+q)
    s=s.replace('    nav.input(5);if(!nav.guide)','''    nav.input(9);if(!nav.playing||walks[nav.walkIndex].key!=90)fail("V shortcut failed");
    fprintf(stderr,"Summer preset, view 03 and route 90 verified.\\n");
    nav.input(5);if(!nav.guide)''')
    return s
def build():
    with tempfile.TemporaryDirectory(prefix='East_Standalone_') as tmp:
        tmp=Path(tmp);app=tmp/'UCL East.app';folder=app/'Contents';exe=folder/'MacOS/UCLEast'
        res=folder/'Resources';res.mkdir(parents=True);exe.parent.mkdir()
        (res/'inside.metal').write_text(east_shader())
        (tmp/'east.mm').write_text(source())
        (tmp/'guide.hpp').write_text(guide())
        (res/'guide.json').write_text(site())
        icon=C.parent/'17_Exports/Walkable/UCL Walk.app/Contents/Resources/UCLWalk.icns'
        cfg=dict(CFBundleDevelopmentRegion='zh_CN',CFBundleExecutable='UCLEast',CFBundleName='UCL East',
             CFBundleDisplayName='UCL East',CFBundleIdentifier='local.projectucl.east',
             CFBundleShortVersionString='1.0',CFBundleVersion='1',CFBundlePackageType='APPL',
             NSHighResolutionCapable=True,LSMinimumSystemVersion='13.0',NSPrincipalClass='NSApplication',
             NSHumanReadableCopyright='Project UCL East • © OpenStreetMap contributors ODbL 1.0 • Poly Haven CC0')
        if icon.exists():shutil.copy2(icon,res/'UCLEast.icns');cfg['CFBundleIconFile']='UCLEast.icns'
        (folder/'Info.plist').write_bytes(plistlib.dumps(cfg))
        subprocess.run(['xcrun','clang++','-std=c++17','-O3','-ffast-math','-mmacosx-version-min=13.0','-arch','arm64','-fobjc-arc',
            '-framework','Cocoa','-framework','Metal','-framework','MetalKit','-framework','QuartzCore',
            '-I',str(HERE),'-I',str(P),'-I',str(S),str(tmp/'east.mm'),'-o',str(exe)],check=True)
        subprocess.run(['codesign','--force','--sign','-',str(app)],check=True)
        subprocess.run(['codesign','--verify','--strict',str(app)],check=True)
        target=E/app.name
        previous=tmp/'previous.app'
        if target.is_dir():
            if not (target/'Contents/MacOS/UCLEast').is_file():raise RuntimeError('Unexpected path '+str(target))
            target.rename(previous)
        try:
            app.rename(target)
            subprocess.run(['codesign','--verify','--deep',str(target)],check=True)
        except Exception:
            if target.exists():target.rename(app)
            if previous.exists():previous.rename(target)
            raise
if __name__=='__main__':build()
