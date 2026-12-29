"""Diagnostic colour and perspective checks for 06, 10 and 17. No bpy.

Uses the project's existing CPU triangle rasteriser in 20_London/tests.
Compile that C++17 source as tests/L06_projection if not built locally.
No file under 20_London is changed. This optional contact sheet is not an
image asset. Flat colours, skipped clear panes, no lighting or modifiers.
"""
from pathlib import Path
import os,sys,math,struct,subprocess,argparse
T=Path(__file__).resolve().parent
D=T.parent
sys.path[:0]=[str(D),str(D.parent/'04_Scripts'),str(D.parent/'19_Campus')]
for n in ('VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[n]='1'
from math import sin,cos
from PIL import Image,ImageDraw
import numpy as np
import geo,rrcheck,build

def sheet(code,w,picks=None,route=0,out='proof'):
    assert code in ('L06','L10','L17') and 240<=w<=996
    mod,rails,summary=build.draw(code)
    if not route:
        views={k:v for k,v in summary['cameras'].items() if not picks or int(k) in picks}
    else:
        line=rails[route-1]['keys']
        views={}
        for i in np.linspace(0,len(line)-1,8,dtype=int):
            frame,x,y,z,p,_,q=line[i]
            views[frame]=dict(eye=(x,y,z),target=(x-sin(q)*sin(p),y+cos(q)*sin(p),z-cos(p)),lens=23.)
    assert 0<len(views)<=20
    h=round(w*9/16)
    path=T/'L06_projection'
    if not path.exists():path=D.parent/'20_London/tests/maps_zproxy'
    assert path.exists(),'g++ -O2 -std=c++17 ../20_London/tests/maps_zproxy.cpp -o tests/L06_projection'
    img=Image.new('RGB',(2*w,(h+17)*((len(views)+1)//2)),(31,33,35))
    ink=ImageDraw.Draw(img)
    with subprocess.Popen([str(path)],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as run:
        sink=run.stdin.write
        sink(struct.pack('i',len(views)))
        for i,cam in views.items():
            sink(struct.pack('iii8f',i,w,h,*cam['eye'],*cam['target'],cam['lens'],0.))
        count=0
        for desc,lo,hi,xyz,idx,st,m in rrcheck.stream(geo):
            # Keep the two-floor study under the small proof process budget.
            if code=='L10' and not route:
                if max(views)<1005 and lo[2]>3.16:continue
                if min(views)>1004 and hi[2]<2.841 and '02 Connection' not in desc:continue
            key=desc.split(' • ')[-1]
            style=mod.STYLE[key]
            if (style if isinstance(style,str)else style[0])=='glass':continue
            rgb=bytes.fromhex(mod.PALETTE[key])
            count+=len(st)
            assert count<1500000
            sink(struct.pack('3i3f',len(xyz),len(idx),len(st),*rgb))
            sink((xyz@m[:3,:3].T+m[:3,3]).astype('f4').tobytes())
            sink(idx.tobytes());sink(st.tobytes())
        sink(struct.pack('i',0));run.stdin.close()
        for i,k in enumerate(views):
            f=Image.frombytes('RGB',(w,h),run.stdout.read(w*h*3))
            x,y=w*(i%2),(h+17)*(i//2)
            img.paste(f,(x,y))
            ink.text((x+8,y+h+3),str(k)+'    /    '+views[k].get('name',code+' • Walk '+str(route)),fill=(246,230,205))
        assert run.wait()==0
    fn=T/(code+'_'+out+('_route'+str(route) if route else '')+'.jpg')
    img.save(fn,quality=91)
    print('Temporary framing inspection',fn.name,count,'faces')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('code',choices=['L06','L10','L17'])
    p.add_argument('--width',type=int,default=474)
    p.add_argument('--views',type=int,nargs='+')
    p.add_argument('--route',type=int,default=0)
    args=p.parse_args()
    sheet(args.code,args.width,args.views,args.route)
