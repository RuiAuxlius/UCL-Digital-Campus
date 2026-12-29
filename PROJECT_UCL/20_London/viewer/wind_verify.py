"""Reproducible wind audit. CPU-only by default, no third party packages.
From 20_London: python3 -B viewer/wind_verify.py --help
Only --render runs Metal. It needs an existing Bloomsbury build and an idle GPU.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import sys

HERE=Path(__file__).resolve().parent
CLIMATE=HERE.parent/'climate'
BUILD=HERE/'build'
YEAR,DAY,UTC=2026,250,12.5  # same day the viewer chooses for an ordinary --job UTC override
CLOCK=120
MOMENT,LATER=1.375,2.25
SITES={
    'flag':(99101,(.82,-5.6,25.64),(-.99,.09,25.64),38.5),
    'banner':(99102,(1.75,-6.3,10.94),(0.,.14,10.89),64.5),
    'crown':(99103,(11.862,-38.618,2.65),(10.487,-41.104,5.60),58.0),
    'court':(99104,(-12.,-42.,5.7),(2.,0.,7.1),73.0)}
MOTION_SITES=('flag','banner','crown')
TO_Y=180.+math.degrees(math.atan2(.8260982944957639,.5635260489375714))
STATES=('off','off_later','still','still_later','clock0','clock1','clock2','plus','plus_later','plus_repeat','minus','return')
PASSES=('beauty','range')

def insist(ok,msg):
    if not ok:raise ValueError(msg)

def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as fh:
        for b in iter(lambda:fh.read(65536),b''):h.update(b)
    return h.hexdigest()

def mul(a,b):
    return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]

def shot(site):
    """Same right-handed camera and reversed-Z projection as Navigation::now."""
    _,eye,target,hfov=SITES[site]
    def unit(v):
        l=math.sqrt(sum(x*x for x in v))
        return [x/l for x in v]
    f=unit([a-b for a,b in zip(target,eye)])
    r=unit([f[1],-f[0],0.])
    u=[r[1]*f[2],-r[0]*f[2],r[0]*f[1]-r[1]*f[0]]
    insist(u[2]>0,'Camera would be upside down')
    # Camera axes in world space. Look along local -Z.
    axes=[r,u,[-x for x in f]]
    view=[axis+[-sum(x*y for x,y in zip(axis,eye))] for axis in axes]+[[0,0,0,1]]
    iv=[list(row)+[t] for row,t in zip(zip(*axes),eye)]+[[0,0,0,1]]
    n,far=.042,4000.
    a,b=n/(far-n),n*far/(far-n)
    x=1/math.tan(math.radians(hfov*.5))
    y=x*16/9
    vp=mul([[x,0,0,0],[0,y,0,0],[0,0,a,b],[0,0,-1,0]],view)
    inv=mul(iv,[[1/x,0,0,0],[0,1/y,0,0],[0,0,0,-1],[0,0,1/b,a/b]])
    for i,row in enumerate(mul(vp,inv)):
        insist(max(abs(v-int(i==j)) for j,v in enumerate(row))<1e-8,'bad inverse')
    centre=[row[0] for row in mul(vp,[[c] for c in (*target,1)])]
    insist(abs(centre[0])+abs(centre[1])<1e-8 and 0<centre[2]<centre[3],'camera misses subject')
    return struct.pack('<36f',*(v for m in (vp,inv) for col in zip(*m) for v in col),*eye,0.)

def make_plan(width,region,warmup,speed):
    frames=[]
    for state in STATES:
        active=state not in ('off','off_later','return')
        clock=state.startswith('clock')
        carry=state in ('still_later','plus_later','plus_repeat') or clock
        for i,site in enumerate(('court',) if clock else MOTION_SITES):
            climate='off'
            if active:
                climate=dict(mode='wind',region=region,year=YEAR,day=DAY,utc=UTC,
                    wind=speed if state.startswith(('plus','minus')) else 0.,
                    cloud=.095,warmup=warmup,steps=0,legend=False,probe=False,
                    sunSeconds=CLOCK if clock and state!='clock0' else 0,
                    **{'from':TO_Y-180. if state=='minus' else TO_Y,'continue':carry or i>0})
            row=dict(id=SITES[site][0],baked=True,weather=1,utc=UTC,ev=0,
                     seconds=LATER if state.endswith('_later') else MOMENT,
                     climate=climate,observations=active)
            frames.append(dict(name=state+'-'+site,state=state,site=site,row=row))
    return dict(version=1,width=width,height=width*9//16,region=region,warmup=warmup,
                speed=speed,cameras=SITES,frames=frames)

def prepare(folder,plan):
    folder.mkdir(parents=True,exist_ok=False)
    save(folder/'plan.json',plan)
    save(folder/'job.json',[r['row'] for r in plan['frames']])
    data=folder/'data'
    data.mkdir()
    # Geometry and light archives will be symlinks. The headless loader also
    # requires at least one named track. This one-frame track is never played.
    meta=dict(schema=3,site='bloomsbury',lights=[],
              shots=[dict(id=v[0],name=k) for k,v in SITES.items()],
              walks=[dict(id=99105,name='unused',frames=1,file='still.ucl')])
    (data/'bookmarks.ucl').write_bytes(b''.join(shot(k) for k in SITES))
    (data/'still.ucl').write_bytes(shot('flag'))
    save(data/'inside.json',meta)

def block(source,signature):
    start=source.index('{',source.index(signature))
    i,level=start+1,1
    while level:
        level+=(source[i]=='{')-(source[i]=='}')
        i+=1
    return start+1,i-1

def diagnostics(source):
    snippets=re.split(r'^// @\w+\s*$',(HERE/'wind_verify_frag.metal').read_text(),flags=re.M)
    insist(len(snippets)==4,'Missing fragment code')
    for sig,body in zip(('fragment Buff opaque(','fragment half4 contact(','fragment half4 fx('),snippets[1:]):
        insist(source.count(sig)==1,'Unexpected shader signature '+sig)
        start,end=block(source,sig)
        if 'opaque' in sig:
            # Keep the original call for alpha tests and conditional discards.
            arg=re.fullmatch(r'\s*return\s+(light\(.*?\));\s*',source[start:end],re.S)
            insist(arg,'Opaque entry point changed')
            body='\n    Buff proof='+arg.group(1)+';\n'+body
        source=source[:start]+body+'\n'+source[end:]
    return source

def mute_ink(source):
    # No coloured streamlines, legend or cursor should be counted as leaf or
    # cloth movement. Keep the full compute path including streamline tracing.
    for name in ('uclInk','uclTipInk'):
        sig='fragment half4 '+name+'('
        insist(source.count(sig)==1,'Unexpected stream fragment '+name)
        i,j=block(source,sig)
        source=source[:i]+'\n    if(c.image.x>0.f)discard_fragment();\n'+source[i:]
    return source

def render(folder,plan,data,exe,shader,climate):
    meta=json.loads((data/'inside.json').read_text())
    insist(meta['schema']==3 and meta['site']=='bloomsbury','Requires a Bloomsbury schema 3 export')
    display=climate/'climate3.metal'
    if not display.is_file():display=HERE/'climate3.metal'
    compute=climate/'compute.metal'
    grid=climate/'assets'/(plan['region']+'.grid')
    for path in (data/'scene.ucl',data/'walk3.ucl',exe,shader,display,compute,grid):
        insist(path.is_file(),'Missing '+str(path))
    base=shader.read_text()
    insist('vertex Var windGeometry3(' in base,'Rebuild London with the local wind stage')
    proof=diagnostics(base)
    for vertex in ('vertex Var geomVert(','vertex Var windGeometry3('):
        i,j=block(base,vertex)
        a,b=block(proof,vertex)
        insist(base[i:j]==proof[a:b],'Unexpected vertex change')
    mask=mute_ink(display.read_text())
    prepare(folder,plan)
    staged=folder/'data'
    # Preserve any legacy practical lights read by readMetadata, but avoid
    # loading hundreds of unrelated tracks just for three close-up cameras.
    audit=json.loads((staged/'inside.json').read_text())
    audit['lights']=meta.get('lights',[])
    save(staged/'inside.json',audit)
    for name in ('scene','walk3','skies','atlas','lamps3','players3','traffic3','traffic3_bikes'):
        entry=data/(name+'.ucl')
        if entry.is_file():(staged/entry.name).symlink_to(entry)
    croot=folder/'Climate'
    croot.mkdir()
    (croot/'compute.metal').symlink_to(compute)
    (croot/'assets').symlink_to(climate/'assets',target_is_directory=True)
    (croot/'climate3.metal').write_text(mask)
    audit_source=folder/'diagnostic.metal'
    audit_source.write_text(proof)
    records={str(p):digest(p) for p in (exe,shader,audit_source,(croot/'climate3.metal'),compute,
                                        display,(folder/'job.json'),(staged/'bookmarks.ucl'))}
    provenance=dict(sha256=records,inputs={str(p):[p.stat().st_size,p.stat().st_mtime_ns]
                             for p in (grid,data/'scene.ucl',data/'walk3.ucl')},commands=[])
    # Do not start a second viewer until the first has exited. No window,
    # screen recording, capture permissions, driver API or direct GPU calls.
    for kind,source in zip(PASSES,(shader,audit_source)):
        cmd=[str(exe),'--job',str(staged),str(source),str(plan['width']),str(folder/'job.json'),
             '--climate',str(croot)]
        provenance['commands'].append(cmd)
        save(folder/'inputs.json',provenance)
        raw=folder/(kind+'.rgba')
        log=folder/(kind+'.log')
        print('Rendering',kind,len(plan['frames']),'frames. Log:',log,flush=True)
        with raw.open('wb') as out,log.open('wb') as err:
            rc=subprocess.run(cmd,stdout=out,stderr=err).returncode
        insist(rc==0,'Native --job failed, see '+str(log))
        insist(raw.stat().st_size==len(plan['frames'])*plan['width']*plan['height']*4,
               'Unexpected binary frame count in '+str(raw))
        for f,stat in provenance['inputs'].items():
            insist([Path(f).stat().st_size,Path(f).stat().st_mtime_ns]==stat,'Input changed during capture '+f)

def keys(folder):
    flags=['xcrun','clang++','-std=c++17','-O1','-ffast-math','-mmacosx-version-min=13.0',
           '-arch','arm64','-fobjc-arc']
    for name in ['Foundation','Metal','CoreText','ImageIO','CoreGraphics']:flags.extend(['-framework',name])
    output=folder/'wind_verify_keys'
    subprocess.run(flags+[str(HERE/'wind_verify_keys.mm'),'-o',str(output)],check=True)
    with (folder/'keys.log').open('wb') as f:
        subprocess.run([str(output)],stdout=f,stderr=subprocess.STDOUT,check=True)
    print((folder/'keys.log').read_text(),end='')


# Visible classes from the fragment copy, never hand-selected rectangles.
LABELS=('masonry','cloth','hem','lettering','pole','banner','ties','leaf','root')
AT={'flag':(1,2,3,4,8),'banner':(5,6),'crown':(7,),'court':(0,)}
COLOURS=('172329','885bd0','e494d2','e8e4dc','f3cc82','b58df4','74cfea','4da694','f6c983')
SWATCH=[bytes.fromhex(x+'ff') for x in COLOURS]
CONTROLS=(('off','return'),('still','still_later'),('plus','plus_repeat'))
MOVES=(('plus','minus'),('still','plus'),('still','minus'),('off','still'),
       ('off','plus'),('off','minus'),('plus','plus_later'),('off','off_later'))

def png(path,w,h,rgba):
    import zlib
    def chunk(s,b):
        return struct.pack('>I',len(b))+s+b+struct.pack('>I',zlib.crc32(s+b))
    insist(len(rgba)==w*h*4,'Wrong PNG size')
    raw=b''.join(b'\0'+rgba[r*w*4:(r+1)*w*4] for r in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,6,0,0,0))+
                     chunk(b'IDAT',zlib.compress(raw,3))+chunk(b'IEND',b''))

def uniform(raw):
    v=struct.unpack_from('<44f',raw)
    insist(all(map(math.isfinite,v)),'Unreadable shader uniforms. Inspect diagnostic.metal and range.log')
    return dict(sun=v[:4],mood=v[4:8],eye=v[8:12],vp=v[12:28],shadow=v[28:])

def trace(log,frames):
    import csv
    rows=[]
    with log.open(errors='replace') as f:
        for line in f:
            if line.startswith('Load view '):
                insist(len(rows)<len(frames) and int(line.split()[2])==frames[len(rows)]['row']['id'],
                       'Unexpected camera order in '+str(log))
                rows.append({})
            if not line.startswith('UCL_FIELD,'):continue
            v=next(csv.reader([line]))
            insist(len(v)==28 and rows and v[1]=='1' and v[2] not in rows[-1],
                   'Unexpected observations schema in '+str(log))
            a=list(map(float,v[3:]))
            insist(all(map(math.isfinite,a)),'Non-finite solver record')
            rows[-1][v[2]]=dict(wall=int(a[0]),point=a[2:5],year=int(a[7]),day=int(a[8]),utc=a[9],
                   ticks=int(a[10]),fluid_s=a[11],thermal_s=a[12],velocity=a[13:16],density=a[16],
                   direct=a[17],diffuse=a[18],total=a[19],passage=a[20],surface=a[21])
    insist(len(rows)==len(frames),'Missing Load view records in '+str(log))
    for frame,group in zip(frames,rows):
        insist(('quad' in group)==frame['row']['observations'],'Field not captured for '+frame['name'])
    return rows

def sunlight(year,day,utc,cloud):
    # Independent double-precision evaluation of the model's geometric beam.
    # Same NOAA approximation as physics.hpp. No lookup of expected pixels.
    from math import pi,radians,sin,cos,asin,degrees
    g=2*pi/(365+int(year%4==0 and (year%100!=0 or year%400==0)))*(day-1+(utc-12)/24)
    e=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
    dec=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)
    lat=radians(51.52466016234983)
    ha=radians(utc*15-.13369609291339069+e/4-180)
    z=cos(lat)*cos(dec)*cos(ha)+sin(lat)*sin(dec)
    east=-cos(dec)*sin(ha)
    north=cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(ha)
    a=radians(TO_Y-180.)
    beam=[east*cos(a)-north*sin(a),east*sin(a)+north*cos(a),z]
    insist(z>0,'Audit requires a daytime sun')
    mass=1/(z+.50572*(6.07995+degrees(asin(z)))**(-1.6364))
    dni=1361*(1+.033*cos(2*pi*day/365))*.7**(mass**.678)*(1-.978*cloud**1.547)
    return beam,dni

def distance(a,b):
    return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))

def read_frame(folder,kind,n,size):
    with (folder/(kind+'.rgba')).open('rb') as f:
        f.seek(n*size)
        data=f.read(size)
        insist(len(data)==size,'Truncated '+kind+' frame '+str(n))
        return data

def clock_checks(plan,uniforms,records,check):
    exposure=uniforms[0]['mood'][3]
    light_error=flux_error=shadow_error=0.
    quiet=0.
    clock=[]
    directions={}
    fixed_light=None
    for frame,u,group in zip(plan['frames'],uniforms,records):
        name,state=frame['name'],frame['state']
        camera=struct.unpack('<36f',shot(frame['site']))
        check(tuple(camera[:16])==u['vp'] and tuple(camera[32:35])==u['eye'][:3],name+' camera mismatch')
        check(abs(u['mood'][3]-exposure)<1e-6 and exposure>0,name+' exposure mismatch')
        elapsed=CLOCK*int(state[-1]) if state.startswith('clock') else 0
        expected=UTC+elapsed/3600.
        beam,dni=sunlight(YEAR,DAY,expected,.095)
        l=u['sun']
        angle_error=distance(beam,l[:3])
        light_error=max(light_error,angle_error)
        check(angle_error<2e-5,name+' sun does not match the frame UTC')
        shadow_axis=[-u['shadow'][j] for j in (2,6,10)]
        magnitude=math.sqrt(sum(k*k for k in shadow_axis))
        insist(magnitude>0,'Empty shadow transform')
        err=distance([v/magnitude for v in shadow_axis],beam)
        shadow_error=max(shadow_error,err)
        check(err<2e-5,name+' shadow map points away from the sun')
        if not group:continue
        if elapsed==0:
            current=(*u['sun'],*u['mood'])
            if fixed_light is None:fixed_light=current
            check(current==fixed_light,name+' camera lighting changed across wind cases')
        check(abs(l[3]-.00178*dni)<2e-5,name+' incorrect sky direct-light strength')
        row=group['quad']
        check(row['year']==YEAR and row['day']==DAY and abs(row['utc']-expected)<1e-6,name+' UTC/day')
        check(row['ticks']==plan['warmup'],name+' advanced a frozen wind field')
        for p in group.values():
            if not p['wall']:
                err=abs(p['direct']-p['passage']*l[2]*l[3]/.00178)
                flux_error=max(flux_error,err)
                check(err<.05 and abs(p['direct']+p['diffuse']-p['total'])<.01,name+' solar flux or field time mismatch')
        if state.startswith('clock'):
            clock.append(dict(utc=row['utc'],beam=l[:3],thermal_s=row['thermal_s'],
                     fluid_s=row['fluid_s'],quad_direct=row['direct'],
                     active=max((p['direct'] for p in group.values() if not p['wall']),default=0.)))
        if state in ('plus','minus') and frame['site']=='flag':
            directions[state]={k:p['velocity'] for k,p in group.items() if p['density']>.1}
        if frame['row']['climate']['wind']==0:
            quiet=max(quiet,max(distance(p['velocity'],[0.,0.,0.]) for p in group.values()))
    check(quiet<=1e-5,'Nonzero wind in the neutral control')
    by_name={f['state']:g['quad'] for f,g in zip(plan['frames'],records) if g}
    check(by_name['plus']['fluid_s']==by_name['minus']['fluid_s'],'Different fluid times in the two wind directions')
    if plan['speed']<=3.5:
        check(len({s['fluid_s'] for s in by_name.values()})==1,'Different fluid times despite fixed lattice scale')
    check(len({s['thermal_s'] for k,s in by_name.items() if not k.startswith('clock')})==1,
          'Different thermal times in the fixed UTC comparisons')
    probes=directions['plus'].keys() & directions['minus'].keys()
    reverse={k:distance(directions['plus'][k],directions['minus'][k]) for k in sorted(probes)}
    check(max(reverse.values(),default=0.)>2e-5,'Probed wind did not change with reversed forcing')
    check(len(clock)==3 and all(abs(c['thermal_s']-clock[0]['thermal_s']-i*CLOCK)<.01 and
        c['fluid_s']==clock[0]['fluid_s'] and c['active']>0 for i,c in enumerate(clock)),
        'Clock, direct flux, or fixed fluid time failed')
    return dict(exposure=exposure,max_beam_vector_error=light_error,max_shadow_vector_error=shadow_error,
                max_flux_error_W_m2=flux_error,calm_max_m_s=quiet,reverse_delta_m_s=reverse,clock=clock)

def labels(raw):
    # Alpha alone is not a mask. Reject any pixel outside the diagnostic
    # prefix (e.g. people, road traffic, sky and blended glass).
    return bytes(a-224 if 224<=a<=232 and 176<=r<192 else 255
                 for r,a in zip(raw[0::4],raw[3::4]))

def analyse_pair(width,ids,first,second,visual=False):
    (a,x),(b,y)=first,second # range and final, non-diagnostic colour
    tags1,tags2=labels(a),labels(b)
    count={k:[0]*11 for k in ids}
    tiles={k:set() for k in ids}
    # Histogram of signed range deltas clipped to ±500 mm. Not vertex travel:
    # different frontmost parts of the same surface can cross a camera ray.
    from array import array
    hist={k:array('I',[0])*16001 for k in ids}
    heat=bytearray(SWATCH[0]*(len(a)//4)) if visual else None
    for i in range(width,len(tags1)):
        k,j=tags1[i],tags2[i]
        if k not in count and j not in count:continue
        p=i*4
        color=max(abs(x[p]-y[p]),abs(x[p+1]-y[p+1]),abs(x[p+2]-y[p+2]))>=2
        if k!=j:
            for cls,isfirst in ((k,True),(j,False)):
                if cls not in count:continue
                v=count[cls];v[0 if isfirst else 1]+=1
                v[3]+=1;v[5]+=color;v[6]+=color
                if color:tiles[cls].add((i//width//8,i%width//8))
            if visual:heat[p:p+4]=b'\xf3\xcf\x72\xff'
            continue
        v=count[k];v[0]+=1;v[1]+=1;v[2]+=1
        d=(b[p]-a[p])*65536+(b[p+1]-a[p+1])*256+b[p+2]-a[p+2]
        moving=abs(d)>=2
        v[4]+=moving;v[5]+=color;v[6]+=color and moving
        v[7]+=d>=2;v[8]+=d<=-2;v[9]=max(v[9],abs(d))
        v[10]+=x[p:p+3]!=y[p:p+3]
        hist[k][8000+max(-8000,min(8000,d))]+=1
        if color and moving:tiles[k].add((i//width//8,i%width//8))
        if visual:
            c=b'\xdf\x70\x48\xff' if d>=2 else b'\x52\xbe\xe0\xff' if d<=-2 else b'\x49\x59\x65\xff'
            heat[p:p+4]=c
    result={}
    for k,v in count.items():
        acc=0;median=None
        if v[2]:
            for index,n in enumerate(hist[k]):
                acc+=n
                if acc*2>=v[2]:
                    median=(index-8000)/16.
                    break
        result[LABELS[k]]=dict(first=v[0],second=v[1],common=v[2],changed_mask=v[3],
                depth=v[4],rgb=v[5],joint=v[6],joint_tiles=len(tiles[k]),
                away=v[7],nearer=v[8],max_abs_mm=v[9]/16.,median_mm=median,rgb_any_common=v[10])
    return result,heat


def html(folder,report):
    from html import escape
    verdict='通过' if not report['failures'] else '需复核'
    lines=['''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wilkins · 风动复核</title>
<style>
body{background:#111b22;color:#e5eeef;font:15px/1.6 system-ui;margin:auto;padding:32px 5vw 7vw;max-width:1500px}
h1,h2{font-weight:560;letter-spacing:.02em}h2{border-top:1px solid #34444e;padding-top:24px}
a{color:#84dcce}figure{margin:0}img{width:100%;display:block}figcaption{color:#b6cbd1;padding:6px 0 14px}
div{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
table{border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:14px}td,th{border-bottom:1px solid #31434b;text-align:right;padding:6px 16px 6px 0}
td:first-child,th:first-child{text-align:left}strong{color:#f4d383}
@media(max-width:760px){div{grid-template-columns:1fr}td,th{font-size:12px;padding-right:5px}}
</style>''',f'<h1>Wilkins · 风动复核　{verdict}</h1>']
    for issue in report['failures']:lines.append('<p><strong>'+escape(issue)+'</strong></p>')
    values=report['lighting']
    lines.append(f"""<p>{YEAR} 年第 {DAY} 日，UTC 12:30，动画 {MOMENT} 秒。测试范围 {report['region']}，两种来向的 10 m 风速均为 {report['speed']} m/s。
相机接收的曝光系数为 {values['exposure']:.5f}。<a href="report.json">全部测量</a> ·
<a href="job.json">镜头表</a> · <a href="range.log">气象记录</a></p>
<p>暖橙表示第二张图中最前表面更远，蓝色表示更近，黄色表示材质轮廓变化。灰色区域在量化容差内。
深度是沿当前像素视线的距离。下表的共同变化要求几何与正常着色的 RGB 在同一个像素变化。点图查看原尺寸。</p>""")
    def figure(name,title):
        return f'<figure><a href="{name}.png"><img loading="lazy" alt="{title}" src="{name}.png"></a><figcaption>{title}</figcaption></figure>'
    for site,title in [('flag','校旗与包边'),('banner','展旗与系边'),('crown','银杏附近的叶片')]:
        lines.append('<h2>'+title+'</h2><div>')
        for stem,text in [('still','模拟静风'),('plus','来流沿 +Y'),('minus','来流沿 −Y'),('off','关层，普通动画'),
                          ('classes','可见材质'),('motion','正反来流的深度差')]:
            lines.append(figure(stem+'-'+site,text))
        lines.append('</div><table><tr><th>正反来流</th><th>共同像素</th><th>深度变化</th><th>轮廓变化</th><th>共同变化</th><th>中位差 mm</th></tr>')
        for label,r in report['comparisons'][site]['plus-minus'].items():
            if not r['common']:continue
            lines.append('<tr>'+''.join('<td>'+str(v)+'</td>' for v in (label,r['common'],r['depth'],r['changed_mask'],r['joint'],r['median_mm']))+'</tr>')
        lines.append('</table>')
    lines.append('<h2>固定风场与推进日照</h2><div>')
    for i,r in enumerate(values['clock']):
        lines.append(figure(f'clock{i}-court',f"UTC {int(r['utc']):02}:{round(60*r['utc'])%60:02} · 广场直射 {r['quad_direct']:.2f} W/m²"))
    lines.append(f"""</div><p>风场时间保持不变，每帧推进 {CLOCK} 秒传热与日照。片元收到的太阳单位向量最大误差
{values['max_beam_vector_error']:.2g}，阴影方向最大误差 {values['max_shadow_vector_error']:.2g}。
水平面直射通量最大误差 {values['max_flux_error_W_m2']:.3g} W/m²。</p>
<p>这是数值场和图像的内部一致性复核。外部来流和云量为控制输入。地面直射按当前模型的遮挡透射率比较。</p></html>""")
    (folder/'index.html').write_text('\n'.join(lines))

def audit(folder):
    plan=json.loads((folder/'plan.json').read_text())
    w,h=plan['width'],plan['height']
    wanted=make_plan(w,plan['region'],plan['warmup'],plan['speed'])
    insist(plan==json.loads(json.dumps(wanted)),'Test specification changed since rendering')
    frames=plan['frames']
    insist([r['row'] for r in frames]==json.loads((folder/'job.json').read_text()),'Job changed since planning')
    n=w*h*4
    errors=[]
    def check(ok,reason):
        if not ok and reason not in errors:errors.append(reason)
    for kind in PASSES:
        insist((folder/(kind+'.rgba')).stat().st_size==len(frames)*n,'Incorrect frame count')
    logs=[trace(folder/(p+'.log'),frames) for p in PASSES]
    check(logs[0]==logs[1],'Field probes differ between beauty and range jobs')
    records=logs[1]
    indices={r['name']:i for i,r in enumerate(frames)}
    uniforms=[]
    def one(i,kind):return read_frame(folder,kind,i,n)
    for i,f in enumerate(frames):
        raw=one(i,'range')
        uniforms.append(uniform(raw))
        png(folder/(f['name']+'.png'),w,h,one(i,'beauty'))
        if f['state']=='still':
            view=bytearray(SWATCH[0]*(w*h))
            for k,label in enumerate(labels(raw)):
                if k>=w and label in AT[f['site']]:view[k*4:k*4+4]=SWATCH[label]
            png(folder/('classes-'+f['site']+'.png'),w,h,view)
    del raw
    lighting=clock_checks(plan,uniforms,records,check)
    comparisons={}
    for site,ids in AT.items():
        def get(state):
            i=indices[state+'-'+site]
            return one(i,'range'),one(i,'beauty')
        table=comparisons[site]={}
        pairs=CONTROLS+MOVES if site!='court' else (('clock0','clock1'),('clock0','clock2'))
        for a,b in pairs:
            stem=a+'-'+b
            rows,heat=analyse_pair(w,ids,get(a),get(b),stem=='plus-minus')
            if heat is not None:png(folder/('motion-'+site+'.png'),w,h,heat)
            table[stem]=rows
            for label,r in rows.items():
                if label=='root':
                    # Only the vertices of the hoist are fixed. Pixels here
                    # interpolate part of the first movable triangle row.
                    if r['common']>=16 and a!='off':
                        check(abs(r['median_mm'])<=1/16,f'{site}/{label} median visible hoist drift in {stem}')
                    continue
                check(min(r['first'],r['second'])>=16,f'{site}/{label} insufficient visible samples in {stem}')
                if (a,b) in CONTROLS or site=='court':
                    check(not r['changed_mask'] and not r['depth'],f'{site}/{label} geometry drift during {stem}')
                    if (a,b) in (CONTROLS[0],CONTROLS[2]):
                        check(not r['rgb'],f'{site}/{label} appearance did not return in {stem}')
                elif label in ('pole','ties') and a!='off':
                    check(r['common']>=16 and not r['depth'] and not r['changed_mask'],
                          f'{site}/{label} attachment moved in {stem}')
        if site=='court':
            # Compare actual image samples, in addition to the checked solar uniforms.
            check(table['clock0-clock2']['masonry']['rgb']>0,'No visible daylight change on fixed geometry')
            continue
        for k in ids:
            label=LABELS[k]
            if label in ('pole','ties','root'):continue
            base=[table[a+'-'+b][label] for a,b in CONTROLS]
            floor=max(r['depth']+r['changed_mask'] for r in base)
            joint=max(r['joint_tiles'] for r in base)
            for a,b in MOVES:
                key=a+'-'+b
                r=table[key][label]
                check(r['depth']+r['changed_mask']>floor,f'{site}/{label} no geometric response above control in {key}')
                if key in ('plus-minus','off-still','still-plus','still-minus'):
                    check(r['joint_tiles']>=max(2,joint+1),f'{site}/{label} insufficient coincident RGB + geometry change in {key}')
        for label,r in table['plus-minus'].items():
            print(f"{site:7} {label:10} ±Y    depth {r['depth']:7d}    contour {r['changed_mask']:6d}"
                  f"    RGB + geometry {r['joint']:7d}   median mm {r['median_mm']}")
    report=dict(passed=not errors,failures=errors,region=plan['region'],speed=plan['speed'],lighting=lighting,
                comparisons=comparisons,frames={r['name']:dict(uniforms=u,fields=g) for r,u,g in zip(frames,uniforms,records)})
    save(folder/'report.json',report)
    html(folder,report)
    print('PASS' if not errors else 'CHECK',folder/'index.html')
    for error in errors:print('  '+error,file=sys.stderr)
    return 1 if errors else 0


def self_test():
    # Tiny 96 × 54 fabricated buffers exercise the reader, thresholds and error
    # paths, including false positives from illumination-only changes. Never
    # open a viewer, its build or any model. Remove this ephemeral fixture.
    import contextlib, io, tempfile, resource
    m=(HERE.parent.parent/'04_Scripts'/'motion.metal').read_text()
    patched=diagnostics(m)
    insist('Buff proof=light(' in patched and 'as_type<uchar4>' in patched,'Fragment assembly')
    insist(mute_ink((HERE/'climate3.metal').read_text()).count('if(c.image.x>0.f)discard_fragment()')==2,'Compositor isolation')
    insist('climateLayer.key(k,shift)' in (HERE/'dispatch3.hpp').read_text(),'Key route not found')
    for region in ('quad','campus'):
        p=make_plan(96,region,8,3.5)
        last=None
        for f in p['frames']:
            r=f['row'];cfg=r['climate']
            if cfg=='off':last=None;continue
            if cfg['continue']:
                insist(last and all(last[k]==v for k,v in cfg.items() if k not in ('continue','sunSeconds')),'Bad continuation')
            last=cfg
    with tempfile.TemporaryDirectory(prefix='wind_verify_',dir=HERE) as tmp:
        folder=Path(tmp)/'fixture'
        prepare(folder,p)
        w,h=p['width'],p['height']
        logs=[]
        codes=dict(zip(STATES,[4,5,0,0,0,0,0,1,2,1,-1,4]))
        with (folder/'beauty.rgba').open('wb') as out,(folder/'range.rgba').open('wb') as diag:
            for f in p['frames']:
                state,site=f['state'],f['site']
                row=f['row']
                i=int(state[-1]) if state.startswith('clock') else 0
                stamp=UTC+i*CLOCK/3600.
                beam,dni=sunlight(YEAR,DAY,stamp,.095)
                logs.append(f"Load view {row['id']} • 1–1")
                if row['observations']:
                    v=0 if not row['climate']['wind'] else 1 if state.startswith('plus') else -1
                    flux=beam[2]*dni
                    values=[1,'quad',0,5,0,-29,0,-1,0,YEAR,DAY,stamp,p['warmup'],.015,60+i*CLOCK,
                            0,v,0,1,flux,65.,65.+flux,1,17.,2.,3.,4.]
                    logs.append('UCL_FIELD,'+','.join(map(str,values)))
                matrix=struct.unpack('<36f',shot(site))
                shadow=[0.]*16
                shadow[2:11:4]=[-z/440. for z in beam]
                diag.write(struct.pack('<44f',*beam,.00178*dni,.9,0.,1.,1.,*matrix[32:],*matrix[:16],*shadow))
                diag.write(bytes((w-44)*4));out.write(bytes(w*4))
                for k in range(1,h):
                    tags=AT[site]
                    tag=tags[k%len(tags)]
                    shift=0 if tag in (0,4,6,8) else codes[state]
                    d=48000+shift*36
                    diag.write(bytes([176+d//65536,(d//256)%256,d%256,224+tag])*w)
                    out.write(bytes([90+(i+shift)*8,68,41,255])*w)
        for kind in PASSES:(folder/(kind+'.log')).write_text('\n'.join(logs))
        def trial(ok):
            err=io.StringIO()
            with contextlib.redirect_stdout(err),contextlib.redirect_stderr(err):rc=audit(folder)
            insist((rc==0)==ok,err.getvalue())
            return (folder/'report.json').read_text()
        trial(True)
        indices={r['name']:i for i,r in enumerate(p['frames'])}
        def copy_range(dst,src):
            path=folder/'range.rgba'
            frame=read_frame(folder,'range',indices[src],w*h*4)
            with path.open('r+b') as q:
                q.seek(indices[dst]*w*h*4);q.write(frame)
        copy_range('minus-flag','plus-flag') # identical geometry, different RGB
        copy_range('still_later-crown','off-crown') # unwanted residual movement
        copy_range('clock2-court','clock0-court') # stale shadow/camera sun
        copy_range('minus-banner','minus-crown') # wrong matrix
        result=trial(False)
        for issue in ('no geometric response','geometry drift','sun does not match','camera mismatch'):
            insist(issue in result,'Failed to catch '+issue)
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024)
    print('CPU only • projection, plan, source patches, paired fixture, logs and four faults OK, peak %.1f MiB'%peak)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--self-test',action='store_true',help='CPU only. Tiny synthetic data, no native launch.')
    g.add_argument('--plan',action='store_true',help='CPU only. Write the requests and four temporary cameras.')
    g.add_argument('--render',metavar='DATA',type=Path,help='GPU. Run the native Bloomsbury job twice, serially, then audit.')
    g.add_argument('--check',metavar='FOLDER',type=Path,help='CPU only. Re-audit previous raw frames and logs.')
    p.add_argument('--out',type=Path,help='New output directory for --render or --plan')
    p.add_argument('--width',type=int,default=640)
    p.add_argument('--region',choices=('quad','campus'),default='quad')
    p.add_argument('--warmup',type=int,default=24)
    p.add_argument('--speed',type=float,default=3.5)
    p.add_argument('--viewer',type=Path,default=BUILD/'London')
    p.add_argument('--shader',type=Path,default=BUILD/'london.metal')
    p.add_argument('--climate',type=Path,default=CLIMATE)
    p.add_argument('--with-keys',action='store_true',help='Also compile and run the native CPU key suite after --render.')
    args=p.parse_args()
    if args.with_keys and not args.render:p.error('--with-keys requires --render')
    if args.self_test:self_test();return 0
    if args.check:return audit(args.check.resolve())
    if not args.out:p.error('--out NEW_DIRECTORY is required')
    if args.width%16 or not 320<=args.width<=1280:p.error('Use a multiple of 16 between 320 and 1280')
    if not 1<=args.warmup<=4096 or not 0<args.speed<=18:p.error('Expected 1..4096 steps and 0 < speed ≤ 18')
    folder=args.out.resolve()
    if folder.exists():p.error('Output directory must not already exist')
    plan=make_plan(args.width,args.region,args.warmup,args.speed)
    if args.plan:prepare(folder,plan);print(folder/'job.json');return 0
    render(folder,plan,*[a.resolve() for a in (args.render,args.viewer,args.shader,args.climate)])
    result=audit(folder)
    if args.with_keys:keys(folder)
    return result

if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError,subprocess.CalledProcessError) as err:
        sys.exit('Wind check stopped • '+str(err))

