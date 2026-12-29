"""Small measured facade parts. (u, d, h) is right, toward street, up.
Use a common set of physical profiles for the survey infills. Lengths in m.
"""
from pathlib import Path
import sys,math,random
from math import tau,pi,sin,cos,sqrt,atan2
F=Path(__file__).resolve().parent; D=F.parent
sys.path[:0]=[str(D.parent/'04_Scripts')]
import geo as g
colors=dict(
 limestone='cfbf9e',shell='d6c6a9',limestone2='c2b398',shadow='998972',ash='ac9f8a',
 joint='625a51',chalk='dccfb6',drip='857764',brick='885043',brk2='81463b',brk3='925446',
 brk4='9b5847',blue='65433d',pink='885546',clay='984636',mortar='987d69',glazed='754438',
 ashlar='9c9786',slate='554f4c',lead='6c6b6e',iron='242b2c',hemp='807262',
 graphite='414648',paint='716960',black='151716',bronze='86704c',gilt='bf9452',
 mahogany='4b2d25',cedar='684332',mahogany2='57392e',cut='30221f',dark='161a1e',
 gl0='3e4a52',gl1='4f636c',gl2='334146',gl3='667680',gl4='606e77',gl5='646a70',
 glow='99704b',flax='aaa08a',lamp='ffdda5',ceramic='262735',fog='a9a8a3')
def loc(x,d,z):return (x,-d,z)
def box(x,d,z,w,t,h,m,n='Masonry',b=0):
 if min(w,t,h)>1e-6:g.box(n,loc(x,d,z),(w,t,h),m,bevel=b)
def wall(l,r,f,d,a,b,m,n='Bed',bevel=0):
 box((l+r)/2,(f+d)/2,(a+b)/2,r-l,d-f,b-a,m,n,bevel)
def line(a,b,r,m='iron',n='Drawn',N=8,r2=None):
 g.beam(n,loc(*a),loc(*b),r,m,N,r2)
def dot(x,d,z,r,m,n='Boss',segments=10,rings=6):
 g.sphere(n,loc(x,d,z),r,m,segments,rings)
def extrude(poly,inner,face,m,n='Carved stone',b=0):
 """Profile in the x,z plane. Source polygon convex, winding corrected."""
 if sum(a[0]*q[1]-a[1]*q[0] for a,q in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
 g.mesh(n,[(x,-d,z)for d in (inner,face)for x,z in poly],g.ends(len(poly)),m,False,b)
def arch(x,d,z,ri,ro,t,m='shell',a=0,b=pi,count=36,n='Arched sweep',gap=0):
 A=tuple(a+(b-a)*i/count for i in range(count+1))
 for u,v in zip(A[:-1],A[1:]):
  poly=[(x+cos(j)*r,z+sin(j)*r)for j,r in ((u+gap,ri),(u+gap,ro),(v-gap,ro),(v-gap,ri))]
  extrude(poly if ri>0 else poly[:-1],d-t,d,m,n)
def pier(x,d,a,b,r,m='limestone',r2=None,n='Shaft',N=24):
 g.cyl(n,loc(x,d,(a+b)/2),r,b-a,m,N,r2)
def run(x0,x1,z,items,n='Profile',back=.006):
 for h,d,m in items:
  wall(x0,x1,back,d,z,z+h,m,n);z+=h
 return z
def steps(l,r,a,b,count,d,t,run,m='limestone',n='Stair'):
 h=(b-a)/count
 for i in range(count):wall(l,r,d,d+t+run*(count-i),a+i*h,a+(i+1)*h,m,n,.009)
def bend(c,r,a,b,z,h,t,m,n='Bow',cnt=36):
 # Front face at radius r. Recess by thickness. +angle toward right.
 for i in range(cnt):
  u=a+(b-a)*i/cnt;v=a+(b-a)*(i+1)/cnt
  poly=[(c[0]+s*sin(j),-c[1]-s*cos(j))for s,j in ((r,u),(r,v),(r-t,v),(r-t,u))]
  g.prism(n,poly,z,z+h,m)
def central(c,a,r,z,w,h,t,m,n='Reeded muntin',bev=0):
 g.box(n,loc(c[0]+r*sin(a),c[1]+r*cos(a),z),(w,t,h),m,rot=a,bevel=bev)
def curved(c,r,a0,a1,z,h,t,m,n='Dark glazing',cnt=5):
 for k in range(cnt):
  a=a0+(a1-a0)*(k+.5)/cnt
  central(c,a,r,z,2*r*math.tan((a1-a0)/(2*cnt)),h,t,m,n)
def bands(x,d,z,items,n='Moulding',N=28):
 for h,r,r2,m in items:
  pier(x,d,z,z+h,r,m,r2,n,N);z+=h
 return z
def volute(x,d,z,r=.108,hand=1,m='shell',n='Volute',N=48):
 # The spring point lies at twelve o'clock. Raised fillet follows the spiral.
 def f(i):
  a=i*1.94*tau/N;q=r*(.95-.83*i/N)
  return (x+hand*q*sin(a),d+r*.034*i/N,z+q*cos(a))
 for i in range(N):line(f(i),f(i+1),r*(.106-.036*i/N),m,n,6)
 line((x,d-r*.43,z),(x,d-r*.08,z),r*.893,'limestone2',n,20)
 line((x,d-r*.08,z),(x,d+r*.106,z),r*.139,'chalk',n,12)
def ionic(x,d,a,b,r,flutes=20):
 """Small Ionic columns used at the Huntley entrance and curved bays."""
 c=r/.16
 def prof(i):
  return [(h*c,u*c,v*c,m)for h,u,v,m in i]
 box(x,d,a+.043*c,.43*c,.43*c,.086*c,'limestone2','Pedestal',.003)
 bot=bands(x,d,a+.086*c,prof([(.019,.211,.211,'shell'),(.059,.206,.18,'limestone'),(.018,.172,.174,'ash'),(.032,.165,.17,'limestone'),(.026,.19,.181,'chalk'),(.031,.178,.16,'shell')]),'Torus and scotia')
 top=b-.332*c
 pier(x,d,bot,top,r,'limestone',.858*r,'Entasis',30)
 for i in range(flutes):
  v=tau*i/flutes;dx=sin(v)*r;dy=cos(v)*r
  line((x+dx*.995,d+dy*.995,bot+.018*c),(x+dx*.849,d+dy*.849,top),r*.036,'limestone2','Reed',5)
 bands(x,d,top,prof([(.025,.157,.169,'chalk'),(.028,.161,.159,'ash'),(.055,.147,.154,'limestone'),(.017,.158,.181,'shell'),(.072,.169,.195,'limestone'),(.022,.194,.181,'shell'),(.036,.17,.182,'limestone')]),'Carved echinus')
 for i in range(15):
  t=i*tau/15;dot(x+sin(t)*.177*c,d+cos(t)*.177*c,b-.176*c,(.025*c,.025*c,.036*c),'shell','Egg and dart',8,5)
 for s in (-1,1):
  volute(x+s*.179*c,d+.198*c,b-.171*c,r*.631,s)
  line((x+s*.179*c,d-.176*c,b-.17*c),(x+s*.179*c,d+.161*c,b-.17*c),.082*c,'limestone','Pulvinus',16)
 box(x,d,b-.06*c,.45*c,.422*c,.064*c,'shell','Abacus')
 box(x,d,b-.015*c,.476*c,.445*c,.03*c,'chalk','Abacus')
def merge(spans,l,r):
 cursor=l
 for a,b in sorted(spans):
  if a>cursor:yield cursor,min(r,a)
  cursor=max(cursor,b)
  if cursor>=r:return
 if cursor<r:yield cursor,r
def aperture(x,a,b,w,d,t,m='paint',n='Box frame',th=.07):
 for u in (-1,1):box(x+u*(w-t)*.5,d,(a+b)*.5,t,th,b-a,m,n)
 for z in (a+t*.5,b-t*.5):box(x,d,z,w-2*t,th,t,m,n)
def sash(x,a,b,w,d,glass='gl1',paint='paint',span=False,cross=False,n='Sash'):
 h=b-a;z=(a+b)*.5;bar=.052 if w>.7 else .045
 box(x,d-.043,z,w,.027,h,glass,n+' • cylinder glass')
 aperture(x,a,b,w,d,bar,paint,n+' • case')
 gap=(h*.47 if not span else h*.68)
 for i,(u,v)in enumerate(((a+bar,a+gap),(a+gap,b-bar))):
  aperture(x,u,v,w-2*bar,d+.02-i*.018,.031,paint,n+' • sliding light',.046)
  if w>.82:box(x,d+.03-i*.018,(u+v)/2,.023,.032,v-u-.05,paint,'Astragal')
  if cross:box(x,d+.016-i*.018,(u+v)/2,w-2*bar-.06,.028,.02,paint,'Crossbar')
 box(x,d+.037,a+gap,w-2*bar,.112,.042,paint,'Meeting rail')
 # Finger lift and stone step.
 box(x,d+.075,a+.109,.113,.044,.011,'bronze','Finger pull')
def plinth(x,a,b,w,d,m='limestone',n='Stone frame'):
 for s in (-1,1):wall(x+s*w/2-.055,x+s*w/2+.055,.026,d,a,b,m,n)
 wall(x-w/2-.09,x+w/2+.09,.024,d+.091,a-.087,a,m,'Weathered sill',.005)
 wall(x-w/2-.06,x+w/2+.06,.013,d,b,b+.088,m,'Head')

