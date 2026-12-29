"""Gordon Street far side, Wellcome and Gordon Square. Medium-distance geometry,
placed on the recorded perimeters, façade treatments interpreted at block scale.
The survey snapshot has no terrain elevations. Fields beyond the boundary stay empty.
"""
from pathlib import Path
import json,random
from math import *
import geo
from geo import box,beam,group,prism,cyl,mesh,sphere,instance,prototype
from wings import Face
R=random.Random(1969)
D=json.loads((Path(__file__).resolve().parents[1]/'02_GIS/campus_context.json').read_text())
MAP={o['id']:o for o in D['polygons']}
# OSM id, number of above-grade storeys, total height, finish, frontage system
PIECES=[
 (5090292,7,27.4,'pale','banded'),
 (483804431,7,25.5,'greybrick','deep'),
 (40205764,5,22.5,'stone','strip'),
 (40205772,7,25.1,'brick','grid'),
 (40253189,4,16.1,'stock','georgian'),
 (40253191,4,15.8,'stock','georgian'),
 (40253190,6,23.4,'greybrick','grid'),
 (40253192,5,18.5,'redbrick','grid'),
 (15703989,4,17.4,'brick','banded'),
 (27703173,4,16.7,'stock','georgian'),
 (40205769,5,18.4,'brick','strip'),
 (224890376,4,15.6,'redbrick','banded'),
 (224890389,6,21.7,'stock','georgian'),
 (557814831,4,15.1,'stock','georgian'),
 (557814834,4,15.1,'stock','georgian'),
 (557814835,4,15.1,'stock','georgian'),
 (557814832,4,15.1,'stock','georgian'),
 (557814833,4,15.1,'stock','georgian'),
 (557814837,5,17.3,'stock','georgian'),
 (557814844,5,17.3,'stock','georgian'),
 (557814845,5,17.3,'stock','georgian'),
 (557814846,5,17.3,'stock','georgian'),
 (557814847,5,17.3,'stock','georgian'),
 (131667333,3,13.85,'stock','georgian'),
 (48161698,3,13.85,'redbrick','georgian')]
def ring(points):
    p=list(points)
    if sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))<0:p.reverse()
    return p
def front(a,b):
    x,y=a;u,v=b
    return Face((x+u)/2,(y+v)/2,atan2(v-y,u-x)),hypot(u-x,v-y)
def skin(poly,n,h,m,style):
    prism('Survey outline',poly,-.25,h,m)
    prism('Parapet bed',poly,h+.001,h+.105,'lead')
    for a,b in zip(poly,poly[1:]+poly[:1]):
        f,w=front(a,b)
        if w<.3:continue
        f.b(0,-.056,h+.227,w,.238,.272,'trim' if style!='strip' else 'granite','Coping')
        if w<2.17:continue
        count=round(w/(3.9 if style=='deep' else 3.02 if style=='georgian' else 3.46))
        d=w/count;ht=h/n
        for l in range(n):
            z=(l+.514)*ht
            if style=='strip':
                f.b(0,.066,z,w-.26,.15,ht*.514,'glass','Ribbon windows')
                f.b(0,.186,z-ht*.27,w,.346,.123,'lead','Band')
            if style=='banded' or (style=='georgian' and l==0):
                f.b(0,.126,z+ht*.37,w,.312,.184,'trim','String')
            for j in range(count):
                u=d*(j+.5)-w*.5
                if style=='strip':
                    f.b(u,.19,z,.227,.242,ht*.565,'granite','Mullion')
                    continue
                width=d*({'deep':.735,'grid':.712,'banded':.532,'georgian':.446}[style])
                tall=ht*(.743 if style=='deep' else .565 if style=='grid' else (.657 if l<2 else .548))
                f.b(u,.032,z,width,.079,tall,R.choice(['darkglass','glass','glass','darkglass','glass']),'Fenestration')
                f.b(u,.086,z-tall/2,width+.14,.226,.114,'trim' if style in ['georgian','banded'] else 'lead','Sill')
                if style=='deep':
                    f.b(u-width*.5,.199,z,.183,.438,tall+.164,'greybrick','Deep brick fin')
                    f.b(u,.23,z+tall/2,width+.139,.49,.2,'greybrick','Soffit')
                if style=='georgian':
                    f.b(u,.083,z,width,.065,.055,'sash','Meeting rail')
                    if l==n-1 and j%3==0:
                        f.b(u,-2.16,h+.71,1.51,.742,1.83,'stock','Chimney')
                        f.b(u,-2.16,h+1.66,1.73,.953,.176,'trim','Chimney slab')
                        for q in (-.44,0,.44):cyl('Clay pot',f.p(u+q,-2.16,h+2.05),.153,.68,'brick',9)
        if style in ['banded','georgian']:f.b(0,.16,h-.465,w,.496,.294,'stone','Cornice')
        if w>12 and style!='georgian':
            for j in range(int(w/15)):
                u=w*((j+.5)/int(w/15)-.5)
                f.b(u,-2.61,h+.734,3.44,2.37,1.38,'granite','Air plant')
                f.b(u,-2.61,h+1.44,3.59,2.55,.132,'lead','Plant roof')
                for s in (-1,1):cyl('Fan',f.p(u+s*.807,-2.61,h+1.61),.705,.266,'iron',14)
def wellcome():
    group('09 Bloomsbury / Gibbs • Euston Road')
    # An atrium spans between a low southern range and a taller northern bar.
    for x,w,h,n in [(-109.9,9.1,23.8,6),(-135.4,17.33,36.4,9)]:
        f=Face(x,-11.76,-.095)
        f.b(0,0,h*.5,w,94,h,'darkglass','Steel and glass range')
        for s in (-1,1):
            for i in range(n+1):f.b(s*w*.5,0,h*i/n,.422,94.1,.256,'steel','Steel floor')
            for k in range(43):f.b(s*(w*.5+.108),(k-21)*2.208,h*.5,.201,.14,h,'steel','Mullion')
            for i in range(n):
                f.b(0,s*47,h*(i+.5)/n,w,.27,2.38,'glass','End bay')
                f.b(0,s*47,h*i/n,w+.18,.45,.41,'steel','Spandrel')
    g=Face(-120.05,-11.76,-.095)
    g.b(0,0,11.7,13,93.6,23.53,'glass','Atrium')
    for j in range(33):g.b(0,(j-16)*2.906,23.63,13.45,.182,.41,'sash','Truss')
def square():
    group('09 Bloomsbury / Gordon Square • garden precinct')
    p=ring(MAP[4253288]['xy']);prism('Garden',p,-.21,.07,'grass')
    for a,b in zip(p,p[1:]+p[:1]):
        f,w=front(a,b);f.b(0,.52,.022,w+.08,1.13,.122,'sidewalk','Perimeter path')
        f.b(0,-.15,.52,w,.129,.96,'iron','Boundary rail')
    for i in range(3):
        with prototype('Gordon • plane %d'%i):
            cyl('Trunk',(0,0,3.4),.391,6.8,'bark',9,.211)
            for j in range(12):
                a=j*2.399;r=R.uniform(1.1,3.51);z=R.uniform(6.8,11.2)
                x=cos(a)*r;y=sin(a)*r
                beam('Plane limb',(0,0,3.55),(x,y,z),.146,'bark',6,.06)
                # Irregular low-LOD canopy hulls for medium-distance garden trees.
                vs=[];fs=[];N=9
                for k in range(7):
                    phi=-1.56+k*.52
                    for l in range(N):
                        t=l*tau/N;rad=R.uniform(1.66,3.121)*cos(phi)
                        vs.append((x+rad*cos(t),y+rad*sin(t),z+3.12*sin(phi)))
                        if k:
                            v=k*N+l;u=k*N+(l+1)%N;fs.append((v-N,u-N,u,v))
                mesh('Distant foliage',vs,fs,R.choice(['leaf1','leaf2','leaf2','leaf3']),True)
    for i in range(62):
        x=R.uniform(84,207);y=R.uniform(108,166)
        if 105<x<187 and 122<y<153:continue
        instance('Gordon • plane %d'%(i%3),(x,y,.01),R.random()*tau,R.uniform(.76,1.33))
    for a,b in [((70,96),(70,199)),((75,180),(233,181)),((-111,176),(75,176)),((-155,-67),(-131,177)),((-93,100),(-90,195))]:
        f,w=front(a,b);f.b(0,0,-.116,w,10.6,.144,'asphalt','Street')
        for s in (-1,1):f.b(0,s*6.52,-.087,w,2.34,.18,'sidewalk','Flagged walk')
def build(draft=False):
    for i,n,h,m,style in PIECES:
        if i not in MAP:continue
        o=MAP[i];group('09 Bloomsbury / '+(o['name'] or 'Gordon terrace %s'%i));skin(ring(o['xy']),n,h,m,style)
    square();wellcome()
