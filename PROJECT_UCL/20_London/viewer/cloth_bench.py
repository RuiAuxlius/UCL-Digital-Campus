"""Subpixel sampling of the nine hanging textiles in two moving views.
At fixed scene time, move the lens 0.5 pixels per frame. The bounds track
the projected centre of each strip, excluding the changing silhouette.
The separate double-width print uses eight spatial samples and no test filter.
"""
from pathlib import Path
import argparse,json,subprocess
from PIL import Image
import numpy as np
from puddle_bench import D,B,digest,dump
# Centres are measured in a 720 x 405 crop of the full camera image.
TESTS=[
 ('quad',dict(view=2),[235,266.5,297.5,328.5,360,391,422,453.5,484.5],181,224,7),
 ('gate',dict(route=116,at=414),[255,277.5,300,322.5,345.5,368.5,391,413.5,436],106,136,5)]
def sample(pic,scale,delta,centres,y0,y1,hw):
    out=[]
    for x in centres:
        left=int(round((x-hw)*scale+delta));top=scale*y0
        out.append(pic[top:scale*y1,left:left+2*hw*scale])
    return np.stack(out)
def luma(path):
    with Image.open(path)as src:
        im=src.convert('L')
        return np.array(im,dtype=np.float32)
def score(control,frames,centres,y0,y1,hw):
    h,w=control.shape;assert w==2880
    old=None;rows=[]
    for i,path in enumerate(frames):
        p=luma(path)
        # The image shifts by half a pixel. Extract the same number of
        # interior pixels on either side of the new nearest column.
        col=int(round(.5*i))
        truth=sample(control,4,2*col-i,centres,y0,y1,hw)
        crop=sample(p,2,col,centres,y0,y1,hw)
        target=truth.reshape(9,crop.shape[1],2,crop.shape[2],2).mean(axis=(2,4))
        # Delta errors compare identical screen coordinates. The moving
        # footprint above is solely for the single-frame detail measure.
        screen=sample(p,2,0,centres,y0,y1,hw)
        ref=sample(control,4,-i,centres,y0,y1,hw).reshape(9,screen.shape[1],2,screen.shape[2],2).mean(axis=(2,4))
        err=screen-ref
        def contrast(q):return sum(np.abs(np.diff(q,axis=k)).mean()for k in [1,2])
        if i>=2:
            rows.append([np.abs(crop-target).mean(),np.abs(err-old).mean(),np.percentile(np.abs(err-old),98),
                np.abs(crop[1::2]-target[1::2]).mean(),contrast(crop)/contrast(target)])
        old=err
    return dict(zip(['mae','motion','motion98','letteringMAE','contrastRatio'],np.mean(rows,axis=0).round(6).tolist()))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name');parser.add_argument('--app',action='store_true')
    parser.add_argument('--edition',default='UCL_013')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--scales',default='0,.52,.74,1')
    args=parser.parse_args()
    name=args.name;assert name.isalnum()
    if args.app:
        app=D/'Explore/UCL London.app/Contents'
        exe=app/'MacOS/London';shader=app/'Resources/london.metal';site=app/'Resources/Bloomsbury'
    else:
        exe=B/'LondonTrial';shader=B/'londonTrial.metal';site=B/args.edition/'bloomsbury'
    folder=D/'tmp/Pace'/name
    folder.mkdir(parents=True,exist_ok=True)
    scales=args.scales.split(',')
    jobs=[];n=9
    for tag,eye,*_ in TESTS:
        jobs.append(dict(label=tag+'ref',warm=2,frames=8,fixed=True,exact=True,snapshot=True,
                         width=2880,png=str((folder/(tag+'ref.png')).relative_to(D)),**eye))
        for i,scale in enumerate(scales):
            key=tag+str(i)
            settings={}if scale=='live'else dict(clothFootprint=float(scale))
            jobs.append(dict(label=key,warm=5,frames=n,panX=.5,width=1440,exact=True,fixed=True,
                sequence=str((folder/key).relative_to(D)),**eye,**settings))
    path=folder/'jobs.json';log=D/'logs'/('cloth'+name+'.log')
    if not args.check:
        dump(path,jobs)
        with log.open('wb')as f:subprocess.run([exe,'--pace',site,shader,'1440',path],cwd=D,stdout=f,stderr=f,check=True)
    assert json.loads(path.read_text())==jobs
    rows={}
    for tag,_,*box in TESTS:
        ref=luma(folder/(tag+'ref.png'));rows[tag]={}
        for i,scale in enumerate(scales):
            frames=[folder/('%s%d-%03d.png'%(tag,i,j))for j in range(n)]
            q=score(ref,frames,*box)
            rows[tag][scale]=q
            print(tag,scale,*q.values(),flush=True)
    dump(D/'logs'/('cloth'+name+'.json'),dict(tests=TESTS,width=1440,frames=n,samples=8,
       scene=json.loads((site/'inside.json').read_text())['sha256'],binary=digest(exe),shader=digest(shader),
       jobs=digest(path),rows=rows))
if __name__=='__main__':main()
