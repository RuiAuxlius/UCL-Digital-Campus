"""The concert grand. Static desk and page furniture, separate from the action.

A second reduction of the two-handed part already present in the UCL model.
The staff positions follow the project's 198 piano events. Rhythm and key
signature are compressed for a camera prop. No external score or logo used.
"""
from theatre16_parts import *
from form import D
import json

def escutcheon(f,z):
    # Shallow engraved brass, on the fixed fallboard behind the keys. The
    # console carries an abstract lyre, not a particular maker's trademark.
    for h in (.794,.963):
        f.b(0,.1655,z+h,1.38,.0018,.0016,'Tin','Polished line')
    for side in(-1,1):
        f.b(side*.696,.1652,z+.884,.0015,.002,.174,'Tin','Bezel')
        for u in (.548,.648):
            f.b(u*side,.1655,z+.814,.021,.002,.016,'Bronze','Seat')
            for d in (-.006,.006):f.disc(u*side+d,.1667,z+.814,.002,.001,'Brass','Pin',7)
        f.b(.021*side,.172,z+.948,.003,.002,.012,'Gilt','End')
        f.disc(.018*side,.173,z+.948,.0011,.001,'Bronze','Stud',7)
        for u in (.077,.428,.688):
            f.r((side*(u-.035),.159,z+.981),(side*(u+.035),.159,z+.981),.0022,'Tin','Hinge',7)
            for s in(-.029,.029):
                f.b(side*(u+s),.16,z+.978,.002,.009,.004,'Bronze','Knuckle')
        def piece(path,r):
            f.line([(side*u*.001,.1663,z+.88+h*.001)for u,h in path],r*.001,'Gilt','Foil inlay',6)
        piece([(0,-12),(6,-11),(10,-7),(10,-2),(8,3),(7,10),(10,15),(13,14),
               (13,12),(11,12)],1.15)
        piece([(9,-16),(6,-15),(2,-12)],1)
        piece([(11,6),(8,6),(0,6)],.94)
        piece([(3,-15),(3,5)],.47)
        piece([(6,-11),(6,5)],.41)
        piece([(23,0),(28,1),(74,1),(83,0)],.41)
        f.disc(side*.019,.1661,z+.88,.0014,.001,'Brass','Foil',8)
    f.r((0,.1662,z+.865),(0,.1662,z+.892),.00051,'Gilt','Foil inlay',5)
    f.b(0,.1668,z+.863,.019,.0012,.0011,'Gilt','Foot')
    # Felt welt and the front rail return sit outside the sweep of each key.
    f.b(0,.1708,z+.777,1.263,.0028,.004,'Crimson','Felt')
    f.b(0,.3911,z+.697,1.094,.0017,.0016,'Tin','Slip line')
    # Edge guards at both ends of the desk.
    for x in (-.301,.301):
        f.b(x,.094,z+1.021,.021,.047,.007,'Bronze','Desk stop')
        C(*f.p(x,.1,z+1.026),.003,.002,'Rivet','Screw',8)

def music(f,z):
    # The existing music rack is inclined by 17°. The two pages fold very
    # gently towards the pianist, with the crease resting against the rack.
    angle=pi*17/180
    c=cos(angle); s=sin(angle)
    def p(u,v,d=0):
        d+=abs(u)*.048
        return f.p(u,.03-v*s+c*d,z+1.022+v*c+s*d)
    class Transfer(F):
        def p(self,u,t,z):return p(u,z,t)
    ink=[];cells=[]
    def stroke(a,b,w=.00034):
        x,y=a;u,v=b
        scale=.5*w/max(1e-8,hypot(u-x,v-y));j=(y-v)*scale;k=(u-x)*scale
        i=len(ink)
        ink.extend(p(a,b,.00124) for a,b in
                   ((x-j,y-k),(u-j,v-k),(u+j,v+k),(x+j,y+k)))
        cells.append((i,i+1,i+2,i+3))
    def dot(u,v,w=.00141,h=.00109,n=8):
        j=len(ink)
        for i in range(n):
            a=i*tau/n
            ink.append(p(u+w*cos(a)-h*.277*sin(a),v+h*sin(a)+w*.277*cos(a),.00141))
        cells.append(tuple(range(j,len(ink))))
    def curve(q,w=.00041):
        for a,b in zip(q,q[1:]):stroke(a,b,w)
    def plate(a,b,v,V,d,e,m,title):
        xy=[(a,v),(b,v),(b,V),(a,V)]
        g.mesh(title,[p(x,y,t)for t in (d,e)for x,y in xy],g.ends(4),K(m))
    def staff_sign(x,v,lower):
        if lower:
            curve([(x-.0022,v+.0091),(x-.0014,v+.0103),(x+.001,v+.0101),
                   (x+.0019,v+.0087),(x+.0018,v+.006),(x+.0006,v+.0031),(x-.0024,v+.0008)],.00058)
            dot(x-.0021,v+.0084,.0011,.0011)
            for a in (.006,.0084):dot(x+.0038,v+a,.00048,.00049)
        else:
            path=[(x+.0028*cos(i*.336)*(.13+.032*i),v+.004+.0033*sin(i*.336)*(.13+.032*i))for i in range(29)]
            path.extend([(x-.0025,v+.0097),(x+.0013,v+.0153),(x+.0021,v+.0161),
                         (x+.0027,v+.014),(x-.0008,v-.0021),(x-.002,v-.0036),(x-.003,v-.0027)])
            curve(path,.00052)
            dot(*path[-1],.00067,.0007)
        for u,h in ((x+.008,v+.009-(.0024 if lower else 0)),(x+.012,v+.0056-(.0024 if lower else 0))):
            for d in(-.00056,.00056):
                stroke((u+d,h-.0027),(u+d,h+.0026),.00026)
                stroke((u-.0015,h+d-.00018),(u+.0015,h+d+.00028),.00046)
    q=Transfer(0,0)
    events=[e for e in json.loads((D/'score/orchestration.json').read_text())['events']if e['part']<2]
    count=0
    for page,side in enumerate((-1,1)):
        u0=side*.107
        # A splayed linen binder and folio edges. Each transfer last is under
        # 1 mm in front of the page so the staff stays clear in motion.
        plate(u0-.107,u0+.107,0,.284,-.0065,-.0046,'Burgundy','Cover')
        for i in range(4):
            a=u0-.103+i*.0005; b=u0+.103-i*.0005
            d=-.0046+.0012*i
            plate(a,b,.004,.28-.0005*i,d,d+.0012,('Paper','Chalk','Print','Paper')[i],'Manuscript')
        q.text(u0,.00121,.266,'BORROWED LIGHT' if not page else 'II    THE READING ROOM',.0091,'Ink',.108,maxw=.163,serif=False,front=True)
        q.text(u0+.086,.00121,.267,str(page+1),.007,'Ink',front=True)
        left=u0-.092; right=u0+.092
        for row in range(5):
            first=page*40+row*8
            top=.239-row*.0471
            for part in(0,1):
                y=top-.021*part
                for i in range(5):stroke((left,y+.00235*i),(right,y+.00235*i),.000252)
                staff_sign(left+.0059,y,part)
                stroke((left+.104,y),(left+.104,y+.0094),.00032)
                for event in events:
                    if event['part']!=part or not first<=event['beat']<first+8:continue
                    count+=1
                    name=event['name']
                    step='CDEFGAB'.index(name[0])+7*int(name[-1])-(18 if part else 30)
                    v=y+.001175*step; u=left+.026+.0191*(event['beat']-first)
                    dot(u,v)
                    for r in range(-2,step-1,-2) if step<0 else range(10,step+1,2):
                        stroke((u-.0024,y+.001175*r),(u+.0024,y+.001175*r),.00031)
                    direction=-1 if step>=4 else 1
                    x=u+direction*.00128; h=v+direction*.0095
                    stroke((x,v),(x,h))
                    if event['dur']<.94:stroke((x,h),(x+.0018,h-direction*.0024),.00068)
                    if 'b'in name:
                        stroke((u-.0026,v-.0012),(u-.0026,v+.0037))
                        dot(u-.0021,v,.00059,.00073)
            for x in(left,right):stroke((x,top-.021),(x,top+.0094),.00048)
            if first in(8,48,64):plate(left+.026,left+.051,top+.011,top+.0142,.0013,.00152,'Scarlet','Cue')
            if first in(0,40,56):
                for s0 in(-1,1):stroke((left+.048,top-.006),(left+.114,top-.006+s0*.0027))
        for dv in (.016,.023):
            p0=p(u0+.084*side,dv,.0017)
            R(p0,p(u0+.093*side,dv,.0017),.0006,'Gold','Page finger',6)
        for s0 in(-1,1):
            u=u0+.089*side+.004*s0
            R(p(u,.008,.0019),p(u,.039,.0019),.00081,'Brass','Page clip',7)
    assert count==len(events)==198,count
    g.mesh('Piano reduction',ink,cells,K('Ink'))
    for i in range(14):
        v=.015+.0197*i
        R(p(-.0052,v,.001),p(.0052,v,.001),.00065,'Zinc','Wire',6)
    for a,b,m in [(-.185,-.16,'Coral'),(.086,.11,'Yellow'),(.172,.189,'Dusty')]:
        plate(a,b,.275,.287,.0008,.0016,m,'Cue tab')

def build():
    group('20 Recital / Borrowed Light')
    # Existing architecture/recital.py ANCHOR and stage datum.
    f=F(-2.476,76.424,-1.302)
    escutcheon(f,H+.002)
    music(f,H+.002)
