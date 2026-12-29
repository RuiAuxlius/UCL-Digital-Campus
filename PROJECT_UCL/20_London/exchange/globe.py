"""Static material pass from the authored nodes of east/mg_art.py.
NASA/Goddard Space Flight Center Scientific Visualization Studio, Reto Stockli
(NASA/GSFC), NASA Earth Observatory and NOAA Climate Prediction Center.
https://svs.gsfc.nasa.gov/2915 and https://svs.gsfc.nasa.gov/4439
"""
from pathlib import Path
import io
import numpy as np
from PIL import Image
SRC=Path(__file__).resolve().parents[1]/'east'/'assets'
CREDIT='NASA/Goddard Space Flight Center Scientific Visualization Studio · Reto Stockli (NASA/GSFC), NASA Earth Observatory, NOAA Climate Prediction Center · https://svs.gsfc.nasa.gov/2915 · https://svs.gsfc.nasa.gov/4439'

def unwrap(V,T):
    norm=V/np.linalg.norm(V,axis=1)[:,None]
    x,y,z=norm.T
    U=.5+np.arctan2(y,x)/(2*np.pi)
    W=.5-np.arcsin(np.clip(z,-1.,1.))/np.pi
    # The geometric poles need their own longitude on each wedge.
    uv=U[T]
    pole=(np.abs(z[T])>.999999)
    side=np.where(pole,-np.inf,uv).max(axis=1)
    uv+=side[:,None]-uv>.5
    for j in range(3):
        m=pole[:,j]
        uv[m,j]=.5*(uv[m,(j+1)%3]+uv[m,(j+2)%3])
    idx=T.ravel()
    return V[idx],np.arange(len(idx),dtype='i4').reshape(-1,3),norm[idx],np.column_stack((uv.ravel(),W[idx])).astype('<f4')

def baked_texture():
    # Reproduce the unlit satellite albedo in small horizontal scanline batches.
    src=Image.open(SRC/'bluemarble-2048.png').convert('RGB')
    cloud=Image.open(SRC/'cpc-clouds.jpg').convert('RGB').resize(src.size,Image.Resampling.BILINEAR)
    out=Image.new('RGB',src.size)
    def linear(im,rect):
        c=np.asarray(im.crop(rect),dtype='f4')/255
        return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    def weight(c,ref,scale):
        l=c@np.array([.2126,.7152,.0722],dtype='f4')
        return np.clip((ref-l)*scale,0.,1.)[:,:,None]
    for i in range(0,src.height,32):
        rect=(0,i,src.width,min(src.height,i+32))
        land=linear(src,rect);cover=linear(cloud,rect)
        a=weight(land,.0385,26.);b=weight(cover,.949,3.446)
        raw=(land*(1.-a)+a*[.037,.176,.473])*(1.-b)+b*[.927,.948,.979]
        srgb=np.where(raw<=.0031308,raw*12.92,1.055*raw**(1/2.4)-.055)
        out.paste(Image.fromarray(np.uint8(np.rint(255*np.clip(srgb,0.,1.)))),(0,i))
    buf=io.BytesIO();out.save(buf,format='JPEG',quality=93,subsampling=0,optimize=True)
    return buf.getvalue()

