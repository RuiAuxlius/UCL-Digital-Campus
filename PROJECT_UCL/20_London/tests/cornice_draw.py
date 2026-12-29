"""Projection harness for cornice_check.py. Hides porch and scenery by design.
No image textures, ray tracing or composite passes. Uses survey camera rays
including roll and shift. Source colours are editor swatches.
"""
import subprocess,struct,json,math
from PIL import Image
from cornice_measure import Cal,cams

def aero(D):
    q=json.loads((D/'survey/axis_ties.json').read_text())['UCL_roof']['params']
    x,y,z,a,pitch,f,r=q
    return dict(eye=[x,y,z],target=[x-math.sin(a),y+math.cos(a),z+math.tan(pitch)],
                lens=f*36/1620.,roll=r)
def draw(T,D,args,registered,batches,pal):
    labels=[]
    exe=T/'cornice_draw'
    src=T/'cornice_draw.cpp'
    if not exe.exists() or exe.stat().st_mtime<src.stat().st_mtime:
        subprocess.run(['clang++','-O2','-std=c++17',src,'-o',exe],check=True)
    C={**registered}
    order=[int(w) for w in args.views.split(',')]
    cams['aero']=aero(D)
    C[2960]=dict(eye=(29.6,-8.9,26.51),target=(54.7,13.97,15.82),lens=41.)
    C[2961]=dict(eye=(-42.1,29.89,23.),target=(-60.043,15.36,16.7),lens=33.)
    C[2962]=dict(eye=(55.7,1.,18.561),target=(60.18,14.03,19.34),lens=57.)
    defs={
        2982:('aero',1620,1080,760,0,434,221,(54.321,12.43,15.971),56),
        2980:('aero',1620,1080,0,299,548,502,(-23.76,11.,7.446),59),
        2981:('aero',1620,1080,578,46,468,315,(28.41,13.5,13.1),65),
        2930:('April',4032,3024,0,1180,1060,1119,(-20.864,6.61,8.643),25),
        2931:('April',4032,3024,3300,1160,732,880,(18.413,6.61,9.114),22),
        2900:('002',2048,1365,0,510,331,730,(-15.561,7.522,8.343),17),
        2901:('002',2048,1365,1730,496,318,717,(17.23,7.64,8.343),17)}
    frames=[]
    for ident in order:
        if ident in defs:
            key,W,H,cx,cy,w,h,anchor,side=defs[ident]
            camera=cams[key]
        else:
            camera=C[ident];W=w=args.size;H=h=round(W/1.625)
            cx=cy=0;anchor=camera['target'];side=max(6.2,math.dist(camera['eye'],anchor)*36/camera['lens']*1.73)
        z=Cal(camera,(W,H));k=args.sample
        if w*h*k*k>6500000:raise ValueError('Select a smaller crop for the diagnostic')
        power=1. if args.solar else .656
        frames.append((ident,w*k,h*k,*z.eye,*z.u,*z.w,*z.v,(z.x-cx)*k,(z.y-cy)*k,z.k*k,*anchor,side,power))
    p=subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    p.stdin.write(struct.pack('i',len(order)))
    for row in frames:p.stdin.write(struct.pack('3i20f',*row))
    glass={'wcGlass':1,'wcGlass2':2,'wcSheet':3,'georgianPane':3}
    for title,proto,label,mat,V,fc,st in batches():
        labels.append((title,proto,label,mat))
        c=pal[mat]
        rgb=bytes.fromhex(c.lstrip('#')) if isinstance(c,str)else tuple(255*x for x in c[:3])
        p.stdin.write(struct.pack('4i3f',len(V),len(fc),len(st),glass.get(mat,0),*rgb))
        p.stdin.write(V.tobytes());p.stdin.write(fc);p.stdin.write(st)
    p.stdin.write(struct.pack('i',0));p.stdin.close()
    for row in frames:
        ident,w,h=row[:3];r=p.stdout.read(w*h*3)
        assert len(r)==w*h*3
        im=Image.frombytes('RGB',(w,h),r)
        if args.sample>1:im=im.resize((w//args.sample,h//args.sample),Image.Resampling.LANCZOS)
        im.save(T/(args.tag+'_'+str(ident)+'.png'))
        print('Projected',ident,flush=True)
        del r,im
    rays=[]
    for line in p.stderr.read().decode().splitlines():
        i,index,d=line.split();item=int(index)
        out=[int(i),float(d)if math.isfinite(float(d))else None,labels[item] if item>=0 else None]
        rays.append(out);print('Central ray',out)
    assert p.wait()==0
    (T/(args.tag+'_rays.json')).write_text(json.dumps(rays,ensure_ascii=False,indent=2))
