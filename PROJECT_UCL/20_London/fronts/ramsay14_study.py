"""Small CPU-only geometric proof views using a direct triangle z-buffer.
No Blender, textures or linked environment. Transparent glazing is omitted.
"""
from ramsay14_check import *
import sys
from PIL import Image
DIR=Path(__file__).resolve().parent.parent/'research/ramsay14'

def view(batch,cam,w=576,h=324):
    tri,labels,names,_=batch
    n,name,eye,target,lens=cam
    origin=np.asarray(eye,dtype='f4'); forward=np.asarray(target,dtype='f4')-origin
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,np.array([0,0,1],dtype='f4'));right/=np.linalg.norm(right)
    up=np.cross(right,forward)
    P=np.column_stack([right,-up,forward]).astype('f4')
    colours=np.asarray([list(bytes.fromhex(rh.colors[m])) for g,m in names],dtype='f4')
    zbuf=np.full(w*h,5.e-6,dtype='f4')
    output=np.tile(np.asarray([192,210,222],dtype='f4'),(w*h,1))
    isglass=np.array([rh.MATERIALS[m]=='glass'for g,m in names])
    for i in range(0,len(tri),17069):
        tt=tri[i:i+17069]; ll=labels[i:i+17069]
        xyz=(tt-origin)@P
        mask=(xyz[:,:,2]>.046).all(axis=1)&(~isglass[ll])
        clip=(~mask)&(xyz[:,:,2]>.046).any(axis=1)&(~isglass[ll])
        clips=[]; colors=[]
        for pts,col in zip(xyz[clip],ll[clip]):
            ring=[]
            for a,b in zip(pts[[2,0,1]],pts):
                if (a[2]>.046)!=(b[2]>.046):
                    ring.append(a+(b-a)*((.046-a[2])/(b[2]-a[2])))
                if b[2]>.046:ring.append(b)
            for j in range(1,len(ring)-1):
                clips.append([ring[0],ring[j],ring[j+1]]);colors.append(col)
        xyz=xyz[mask];ll=ll[mask];tt=tt[mask]
        if clips:
            vv=np.asarray(clips,dtype='f4')
            xyz=np.concatenate([xyz,vv]);ll=np.r_[ll,colors];tt=np.concatenate([tt,vv@P.T+origin])
        if not len(xyz):continue
        xyz[:,:,2]=1/xyz[:,:,2]
        v=xyz[:,:,:2]*xyz[:,:,2:]*lens*w/36+(w*.5,h*.5)
        u=v[:,1]-v[:,0]; r=v[:,2]-v[:,0]
        area=u[:,0]*r[:,1]-u[:,1]*r[:,0]
        lo=np.maximum(0,np.floor(v.min(axis=1)).astype('i4'));hi=np.minimum((w,h),np.ceil(v.max(axis=1)).astype('i4'))
        size=hi-lo
        ids=np.nonzero((size>0).all(axis=1)&(np.abs(area)>.09))[0]
        if not len(ids):continue
        nn=np.cross(tt[:,1]-tt[:,0],tt[:,2]-tt[:,0])
        nn/=np.maximum(np.linalg.norm(nn,axis=1)[:,None],1.e-8)
        shading=.671+.11*nn[:,2]+.28*np.maximum(0,nn@np.array([.48,-.652,.586],dtype='f4'))
        tint=colours[ll]*shading[:,None]
        culls=(size[ids,0]*size[ids,1]).astype('i4')
        ends=np.cumsum(culls)
        a=0
        while a<len(ids):
            b=max(a+1,np.searchsorted(ends,(ends[a-1]if a else 0)+87000))
            lenss=culls[a:b]
            k=np.repeat(ids[a:b],lenss)
            s=np.arange(len(k),dtype='i4')-np.repeat(np.cumsum(lenss)-lenss,lenss)
            a=b
            x=lo[k,0]+s%size[k,0]
            y=lo[k,1]+s//size[k,0]
            dx=x+.5-v[k,0,0];dy=y+.5-v[k,0,1]
            f=(dx*r[k,1]-dy*r[k,0])/area[k]
            g=(dy*u[k,0]-dx*u[k,1])/area[k]
            pix=y*w+x
            d=(1-f-g)*xyz[k,0,2]+f*xyz[k,1,2]+g*xyz[k,2,2]
            pick=(f>=0)&(g>=0)&(f+g<=1)&(d>zbuf[pix])
            d=d[pick].astype('f4');pix=pix[pick];k=k[pick]
            np.maximum.at(zbuf,pix,d)
            closest=zbuf[pix]==d
            output[pix[closest]]=tint[k[closest]]
    Image.fromarray(np.minimum(output.reshape(h,w,3),255).astype('u1')).save(DIR/(str(n)+'.png'))

if __name__=='__main__':
    q=gather()
    for c in rh.cameras():
        if not sys.argv[1:]or str(c[0])in sys.argv[1:]:view(q,c)

