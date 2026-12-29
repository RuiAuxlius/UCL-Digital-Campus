"""Derive small sectional diagrams from the same mesh batches as the Blender scenes.
No image or floor plan from any source is traced, imported, altered or used at runtime.
"""
from pathlib import Path
import math, sys
import build, geo, rrcheck, rrpaths
import numpy as np
from PIL import Image, ImageDraw

OUT=build.HERE/'plans'
INK=('19282e','e6e3d6','aaa99e','a5967d','788c91','c0cdc3','917256','597570','638887','d5b577','5f7663',
     'a9af8a','8b8380','617b8f','b1b4b0','bec8c0','9c705f','2a4249','849896','d3c399','acb4b4','bb8595')
SWATCH={k:i for i,k in enumerate(('air','floor','low','medium','metal','fabric','wood','plastic','paint','paper',
                                  'green','misc','rubber','glass','frost','plaster','stone','cut','light','ceramic','tile','screen'))}


def sections(code,model,rails,stats):
    extent=stats['audit']['bounds_m'] if 'audit'in stats else bounds()
    lo,hi=extent
    xy=(lo[0]-.44,lo[1]-.44,hi[0]+.44,hi[1]+.44)
    if code=='L07':xy=(-5.912,-7.55,13.514,23.35)
    if code=='L14':xy=(-12.75,-14.116,6.1,8.114)
    levels=[0.0]
    if code=='L10':levels.append(model.Z)
    bx,by,X,Y=xy
    scale=min(58.,1472/max(X-bx,Y-by))
    w,h=[math.ceil(t*scale)for t in (X-bx,Y-by)]
    out=[]
    for lev in levels:
        out.append(dict(z=lev,imgs=[Image.new('L',(w,h),0)for _ in range(5)]))
        out[-1]['draw']=[ImageDraw.Draw(im)for im in out[-1]['imgs']]

    def color(k):
        klass=model.STYLE.get(k,'paint')
        if not isinstance(klass,str):klass=klass[0]
        if klass=='carpet':return SWATCH['low']
        if 'seat' in k.lower():return SWATCH['green' if code=='L07'else 'wood']
        return SWATCH.get(klass,SWATCH['misc'])

    stair=[]
    for name,a,b,co,ids,start,matrix in rrcheck.stream(geo):
        if b[0]<bx or a[0]>X or b[1]<by or a[1]>Y:continue
        levels0=[g for g in out if a[2]<g['z']+1.33 and b[2]>g['z']-.065]
        if not levels0 and not name.endswith(' • l10Tread'):continue
        mat=name.rsplit(' • ',1)[-1]
        col=color(mat)
        xyz=co@matrix[:3,:3].T+matrix[:3,3]
        xyz[:,0]=(xyz[:,0]-bx)*scale
        xyz[:,1]=(Y-xyz[:,1])*scale
        uv=xyz[ids]
        first=np.r_[start,len(ids)]
        low=np.minimum.reduceat(uv[:,2],start)
        high=np.maximum.reduceat(uv[:,2],start)
        # Signed area in plan. Nearly vertical opaque walls come from a second cut.
        nexts=np.arange(1,len(ids)+1)
        nexts[first[1:]-1]=start
        signed=np.add.reduceat(uv[:,0]*uv[nexts,1]-uv[nexts,0]*uv[:,1],start)*.5
        ar=np.abs(signed)
        if code=='L10' and mat=='l10Tread':
            # The open stairwell is visible looking down from the landing.
            # Keep the actual upper face of each tread, including the half landing.
            for k in np.flatnonzero((signed< -5.)&((high-low)<.001)):
                pts=uv[first[k]:first[k+1],:2].round().astype('i4').ravel().tolist()
                stair.append((float(high[k]),pts))
        for item in levels0:
            draws=item['draw'];z=item['z']
            candidates=np.flatnonzero((ar>=2.2)&(high<z+1.33)&(high>z-.065)&((high-low)<.19))
            for k in candidates:
                t=high[k]-z
                if t<=.034:idx=0
                elif t<.548:idx=1
                elif t<.768:idx=2
                else:idx=3
                pts=uv[first[k]:first[k+1],:2]
                if len(pts)<3:continue
                draws[idx].polygon(pts.round().astype('i4').ravel().tolist(),1 if idx==0 else col)
            section=z+1.311
            for k in np.flatnonzero((low<section)&(high>=section)):
                pts=uv[first[k]:first[k+1]].tolist()
                xy=[]
                x0,y0,z0=pts[-1]
                for x1,y1,z1 in pts:
                    if (z0<section)!=(z1<section):
                        t=(section-z0)/(z1-z0)
                        xy.append((x0+t*(x1-x0),y0+t*(y1-y0)))
                    x0,y0,z0=x1,y1,z1
                for A,B in zip(xy[::2],xy[1::2]):
                    if math.dist(A,B)>1.21:
                        draws[4].line((A,B),13 if col==13 else 17,width=2)
    if code=='L10':
        if len(stair)!=19:raise ValueError(('Expected eighteen steps and one landing',len(stair)))
        for z,pts in sorted(stair):
            for item in out:
                if item['z']==0 and z>model.Z*.5+.001:continue
                item['draw'][4].polygon(pts,2 if z>model.Z*.5+.001 else 4,outline=17)
    plans=[]
    for i,p in enumerate(out):
        layers=p['imgs'];im=layers[0]
        for overlay in layers[1:]:im.paste(overlay,(0,0),overlay.point([0]+[255]*255))
        im.putpalette([v for col in INK for v in bytes.fromhex(col)])
        path=OUT/(code+'_'+str(i)+'.png')
        im.save(path)
        plans.append(dict(path='plans/'+path.name,width=w,height=h,z=p['z'],ppm=round(scale,7),left=bx,top=Y))
    tracks=[]
    for track in rails:
        keys=[[round(v,4)for v in (q[1],q[2],q[3],q[6])]for q in track['keys']]
        tracks.append(dict(name=track['name'],first=track['first'],last=track['last'],length=track['length_m'],keys=keys))
    data=dict(meta={k:stats[k] for k in ('code','title','zh','address','datum','approximate_lonlat','fps','module_sha256','cameras')},
              plans=plans,tracks=tracks)
    build.write(OUT/(code+'.json'),data)
    print(code,[(p['width'],p['height']) for p in plans],flush=True)


def bounds():
    lo=np.full(3,np.inf);hi=np.full(3,-np.inf)
    for label,a,b,*etc in rrcheck.stream(geo):lo=np.minimum(lo,a);hi=np.maximum(hi,b)
    return lo.tolist(),hi.tolist()


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    for k in sys.argv[1:] or build.BOOK:
        sections(k,*build.draw(k))
        build.reset()

