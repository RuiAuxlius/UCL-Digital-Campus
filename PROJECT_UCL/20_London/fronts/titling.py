"""Raised foundry lettering with genuine contours, counters and returns.
Only needed during the Python staging pass. The .blend stores the result.
"""
from functools import lru_cache
from form import *
@lru_cache(2)
def prepare(roman):
 from fontTools.ttLib import TTFont
 font=TTFont(D/('research/peacegarden_ShipporiMincho-Regular.ttf' if roman else 'data/type/DM_Sans.ttf'))
 return font,font.getGlyphSet(),font.getBestCmap(),font['head'].unitsPerEm
@lru_cache(256)
def glyph(roman,c):
 from fontTools.pens.basePen import BasePen
 from shapely import Polygon,constrained_delaunay_triangles
 font,gs,cmap,e=prepare(roman)
 name=cmap[ord(c)];width=font['hmtx'].metrics[name][0]/e
 class Pen(BasePen):
  def _moveTo(self,p):self.ps=[p]
  def _lineTo(self,p):self.ps.append(p)
  def _curveToOne(self,p,q,r):
   a=self.ps[-1]
   for t in (.25,.5,.75,1):
    self.ps.append(tuple(u*(1-t)**3+3*v*t*(1-t)**2+3*w*t*t*(1-t)+y*t**3 for u,v,w,y in zip(a,p,q,r)))
  def _qCurveToOne(self,p,q):
   a=self.ps[-1]
   for t in (.25,.5,.75,1):
    self.ps.append(tuple(u*(1-t)**2+2*v*t*(1-t)+w*t**2 for u,v,w in zip(a,p,q)))
  def _closePath(self):rings.append(self.ps)
  def _endPath(self):self._closePath()
 rings=[];gs[name].draw(Pen(gs));shape=Polygon()
 for a in rings:
  if len(a)>2:shape=shape.symmetric_difference(Polygon([(x/e,y/e)for x,y in a]).buffer(0))
 triangles=constrained_delaunay_triangles(shape.simplify(.0019,preserve_topology=True))
 pos=[];idx={};tri=[];edges=set()
 for obj in triangles.geoms:
  t=[]
  for p in list(obj.exterior.coords)[:-1]:
   if p not in idx:idx[p]=len(pos);pos.append(p)
   t.append(idx[p])
  if not obj.exterior.is_ccw:t=t[::-1]
  tri.append(tuple(t))
  for i,j in zip(t,t[1:]+t[:1]):
   if (j,i)in edges:edges.remove((j,i))
   else:edges.add((i,j))
 n=len(pos)
 return width,pos,[tuple(reversed(t))for t in tri]+[tuple(k+n for k in t)for t in tri]+[(i,j,n+j,n+i)for i,j in sorted(edges)]
def cast(x,d,a,txt,size,tracking=.112,depth=.009,m='bronze',roman=True):
    keys=[glyph(roman,c)for c in txt]
    cursor=x-size*(sum(w for w,v,f in keys)+tracking*(len(keys)-1))/2
    for w,vs,fs in keys:
     if fs:g.mesh(txt,[(cursor+i*size,-s,a+j*size)for s in (d,d+depth)for i,j in vs],fs,m)
     cursor+=(w+tracking)*size
def preflight():
 for k in [1,0]:
  print([round(glyph(k,c)[0],3)for c in '74 NURSES’ HOME'])
if __name__=='__main__':preflight()
