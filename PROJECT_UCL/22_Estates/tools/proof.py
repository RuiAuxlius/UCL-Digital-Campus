"""Static contact sheets and compressed individual fallback plates.
Single-threaded CPU software rendering. Run after publish.py.
"""
from pathlib import Path
import sys,os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
from catalogue import G,M,ROOT,write_json
D=json.loads((G/'register.json').read_text())
T=ROOT/'tests'
P=ROOT/'plates'
VIEWS={
    'broadcast':(-24,19),'pearl':(22,21),'cave':(-38,23),'canada':(-32,18),
    'endsleigh':(-26,23),'tavistock':(-21,23),'gardens':(-28,25),
    'ifor':(-38,35),'max':(-19,29),'observatory':(-31,28),
    'lifeboat':(-43,23),'albemarle':(-24,20),'royal':(-48,32),
    'moorfields':(-38,36),'bma':(-32,31),'caledonian':(-28,33),
    'woburn':(-41,34),'zayed':(-37,24)}
def views():
    for k,v in D['entries'].items():
        frame=D['sites'][v['site']]['frame']
        az,el=VIEWS.get(k,(-31,26))
        front=D['blocks'][str(v['blocks'][0])]['front']
        yield k,[round((front+az-frame['bearing_of_y'])%360,2),el]

def render(k,w,h,az,el):
    src=ROOT/'tools'/'print.c';exe=T/'print'
    if not exe.is_file() or exe.stat().st_mtime<src.stat().st_mtime:
        subprocess.run([os.getenv('CC','cc'),'-std=c11','-O3',src,'-lm','-o',exe],check=True)
    raw=subprocess.check_output([exe,T/'cpu'/(k+'.tri'),str(w),str(h),str(az),str(el),'-57'if k=='pearl'else '58'])
    assert len(raw)==w*h*3
    return Image.frombytes('RGB',(w,h),raw)

def sheet(keys,out,cols=4,w=315,h=240):
    keys=list(keys)
    img=Image.new('RGB',(cols*w,((len(keys)+cols-1)//cols)*h),'#f2efe7')
    d=ImageDraw.Draw(img)
    font=ImageFont.load_default(size=13)
    for j,k in enumerate(keys):
        with Image.open(P/(k+'.webp')) as v:
            x=j%cols*w;y=j//cols*h
            img.paste(v.resize((w,h-24),Image.Resampling.LANCZOS),(x,y))
            d.text((x+9,y+h-21),k,font=font,fill='#293741')
    img.save(out,quality=91)

if __name__=='__main__':
    targets=sys.argv[1:]
    if not targets or targets[0]!='--sheet':
        for k,(az,el) in views():
            if targets and k not in targets:continue
            cp=render(k,1440,1080,az,el)
            cp.resize((864,648),Image.Resampling.LANCZOS).save(P/(k+'.webp'),quality=90,method=4)
            print(k,end=' ',flush=True)
        print()
    write_json(G/'views.json',dict(views()))
    if not targets or targets[0]=='--sheet':
        keys=list(D['entries'])
        for j in range(0,len(keys),16):
            sheet(keys[j:j+16],T/('plate%d.jpg'%(j//16+1)))

