"""Atrium, main gallery, access stairs and escalators. Local plan via mg.F."""
from mg import *
ZONE='42 Marshgate / '
def stair(q,width,run,h,n,wall=True,dark=False,landing=.0):
    # Flight with an optional flat two-thirds landing. Camera follows the
    # riser centres, keeping its eye level within half a step of floor datum.
    d=(run-landing)/n;r=h/n;cut=n//2
    def y(i):return i*d+(landing if i>=cut else 0.)
    rail=B if dark else 'uBronze';tread='uSteel' if dark else C
    for i in range(n):
        z=r*(i+1);t=y(i)
        q.b('Tread',0,t+d/2,z-.116,width,d+.003,.232,tread)
        q.b('Nosing',0,t+.034,z-.003,width+.008,.069,.012,P if dark else 'uPowder')
        q.b('Reveal',0,t-.008,z-.032,width-.042,.017,.021,B)
        if wall:q.b('Stringer',0,t+d/2,.5*(z-.131),width-.199,d+.003,max(.081,z-.131),tread)
    if landing:
        q.b('Landing',0,cut*d+landing/2,r*cut-.167,width,landing+.068,.334,tread)
        q.b('Landing trim',0,cut*d+.033,r*cut,width,.041,.016,P)
    q1=q.at(a=T)
    for sign in(-1,1):
        x=sign*(width*.5-.049)
        parts=[(0,.0,d*cut,r*cut),(d*cut+landing,r*cut,run,h)]if landing else [(0,.0,run,h)]
        if landing:parts.append((cut*d,r*cut,cut*d+landing,r*cut))
        for a,z,b,Z in parts:
            q1.shape('Closed string',[(a,z-.188),(b,Z-.188),(b,Z+.951),(a,z+.951)],-x-.049,-x+.049,rail,.003)
            q.rod('Cap',(x,a,z+.952),(x,b,Z+.952),.042,rail,8)
            q.rod('Rail',(x-.104*sign,a,z+.926),(x-.104*sign,b,Z+.926),.026,J,9)
            count=max(1,round((b-a)/1.137))
            for j in range(count):
                t=(j+.5)/count;Y=a+(b-a)*t;H=z+(Z-z)*t+.915
                q.rod('Bracket',(x,Y,H-.077),(x-.104*sign,Y,H),.013,J)
                if not dark:q.b('Hanger',x,Y,H-.344,.064,.052,.684,rail)
        q.col('Heel',x,.039,.417,.059,.987,rail,12)
def stairpts(q,run,h,n,landing=.0):
    l=(run-landing)/2
    v=[(-.331,0),(0,0)]
    if landing:v.extend([(l,h*.5),(l+landing,h*.5)])
    v.extend([(run,h),(run+.331,h)])
    return [q.p(0,y,z)for y,z in v]
def escalator(r):
    g.group(ZONE+('01 Ground to Level 2'if r.i==0 else '02 Level 2 to Project Space'))
    q=r.q;L=r.len;H=r.rise
    n=ceil(H/.189);dy=L/n;dz=H/n
    # Twin flights with the chamfered steps modelled as instanced parts.
    title='Marshgate | escalator tread '+str(r.i)
    with g.prototype(title):
        O.b('Extruded aluminium',0,dy*.5,-dz*.603,1.288,dy+.004,dz*1.207,'uSteel')
        for i in range(38):
            x=(i-18.5)*.033
            O.b('Groove',x,dy*.5,-.003,.013,dy-.019,.008,'uPowder')
            O.b('Riser',x,-.004,-dz*.493,.013,.01,dz-.002,'uSmoke')
        O.b('Step edge',0,.023,.004,1.292,.032,.009,'uSaffron')
    for side in(-1,1):
        x=side*.727
        for i in range(n):q.ins(title,x,dy*i,dz*(i+1))
        for sign,y,z in ((-1,0,0),(1,L,H)):
            q.b('Comb plate',x,y+.374*sign,z-.008,1.303,.768,.046,'uSteelBlue')
            for j in range(12):q.b('Comb tread',x,y+sign*(.069*j+.014),z+.015,1.288,.021,.009,'uChrome')
            q.b('Comb teeth',x,y+sign*.025,z+.013,1.277,.039,.012,'uSaffron')
        for t in (-1,1):
            u=x+.664*t
            p=q.at(u,0,T)
            p.tilt('Deck',(0,-.101),(L,H-.101),0,.047,.481,J)
            p.tilt('Skirt light',(0,.191),(L,H+.191),0,.048,.028,'uLED')
            p.tilt('Side glass',(0,.563),(L,H+.563),0,.021,.939,GL)
            p.tilt('Chrome rim',(0,.983),(L,H+.983),0,.049,.074,J)
            p.tilt('Belt',(0,1.036),(L,H+1.036),0,.094,.066,B)
            for sign,y,z in ((-1,0,0),(1,L,H)):
                p.b('Newel',y+.412*sign,0,z+.437,.831,.041,.956,GL)
                p.b('Low housing',y+.503*sign,0,z+.16,1.027,.097,.33,'uSteel')
                p.b('Newel shoe',y+.992*sign,0,z+.179,.206,.123,.367,B,.013)
                pts=[(y,0,z+1.041)]+[(y+sign*(.696+.317*sin(pi*i/13)),0,z+.72+.319*cos(pi*i/13))for i in range(14)]
                p.path('Rubber return',pts,.041,B,8)
                p.b('Beacon',y+sign*.921,0,z+.361,.167,.081,.039,'uLED')
    # The inclined white parapet traces the real travel path. The east face
    # descends to the floor at ground level, behind the public sculpture.
    for s in(-1,1):
        p=q.at(s*1.642,0,T)
        p.tilt('Trim',(0,1.046),(L,H+1.046),0,.348,.071,C,.006)
        p.shape('Parapet',[(0,-.171),(L,H-.171),(L,H+1.04),(0,1.04)],-.19,.19,C)
        p.tilt('Wall edge',(0,.799),(L,H+.799),s*.19,.019,.021,'uJoint')
        if not r.i:
            p.shape('Enclosure',[(.0,-.033),(L-1.993,-.033),(L-1.993,H-1.035),(0,.232)],-.19,.19,C)
            for i in range(7):
                u=(L-2.053)*i/7
                height=.747+u*H/L
                p.b('Shutter line',u,s*.197,height/2,.011,.017,height,'uJoint')
                for k in range(max(1,round(height/1.409))):
                    x=u+.599;z=.499+k*1.407
                    if z>height:continue
                    p.rod('Tie',(x,.184*s,z),(x,.207*s,z),.022,'uSawn')
            p.b('Threshold post',L-2.011,.0,(H-.983)/2,.236,.404,H-.95,C)
            p.b('Abutment',.087,0,.521,.218,.379,1.101,C)
    p=q.at(a=T)
    p.tilt('Carriage',(0,-.544),(L,H-.544),0,3.383,.65,'uSteel')
    if not r.i:
        p.b('Riser wall',L-2.068,.0,3.767,.261,3.343,7.556,C)
    for k in range(3):q.light('Marshgate | escalator light',0,L*(k+.5)/3,3.869+H*(k+.5)/3,117.,2.901,L/3,c=(.863,.921,1.))
def low_gallery():
    g.group(ZONE+'03 First floor gallery and stairs')
    q=floor(0)
    stair(q.at(STAIR_X,STAIR_Y,T),2.163,STAIR_L,K[1]-K[0],28,True,True,.982)
    # Rail between the stairs and the landing overlooking the public route.
    q=floor(1)
    guard(q.at(49.553,30.786),24.163,1.201,C)
    guard(q.at(61.993,42.444,-T),23.362,1.173,C)
    guard(q.at(53.951,54.076,pi),16.043,1.191,C)
    p,w=edge(q,(38.191,33.394),(46.028,54.087))
    guard(p,w,1.181,C)
    q.b('Gallery post',37.932,33.276,.604,.661,.39,1.215,C)
    for x in(37.39,61.731):
        q.b('Abacus',x,29.561,-.381,.777,2.513,.759,C)
    # East cafe well and south practical room voids.
    for a,b in (((62.597,23.863),(62.597,36.798)),((62.597,36.798),(82.471,36.798)),
        ((31.109,2.222),(31.109,12.882)),((31.109,12.882),(54.188,12.882)),((54.188,12.882),(54.188,2.222))):
        p,w=edge(q,a,b);guard(p,w,glass=True)
    q.b('Spandrel',49.815,30.756,-.259,24.48,.249,.691,C)
    # Gallery wall and aperture facing the atrium.
    p=q.at(50.469,30.769,pi)
    p.b('Header',0,0,3.819,22.971,.28,1.993,C)
    p.b('Plinth',0,0,1.282,22.971,.253,.234,C)
    shopfront(p.at(z=1.347),22.634,1.487,(),B,1.729,.046,.069,False)
    for s in(-1,1):p.b('Reveal',s*11.117,0,2.392,1.239,.355,4.877,C)
    p=floor(0)
    for j in range(3):
        x=42.099+j*7.41
        boarding(p.at(x,27.456),7.431,6.382,4.218)
        for y in (25.475,29.436):
            r=p.at(x,y)
            r.b('Track',0,0,4.136,7.342,.096,.134,B)
            for i in range(8):
                u=(i-3.5)*.916
                r.col('Lens',u,0,4.067,.043,.019,'uLED',10)
        p.light('Marshgate | soffit',x,27.472,3.965,161.,6.913,5.841)
    for i in range(3):
        p=floor(1).at(41.856+i*7.948,27.113)
        boarding(p,7.921,6.773,4.241)
        pendant(p,7.01,4.101,.186)
        p.light('Marshgate | first gallery',0,0,3.776,174.,6.212,4.101)
def atwo():
    g.group(ZONE+'04 Level 2 • balcony')
    q=floor(2)
    guard(q.at(54.687,30.192),14.603,1.125,C)
    guard(q.at(61.923,37.859,-T),15.674,1.125,C)
    guard(q.at(52.319,45.602,pi),19.284,1.173,C)
    guard(q.at(45.437,46.332,-DEG),1.811,1.076,C)
    # Line the upper flight with tall exposed concrete, windows to the
    # library and a change from concrete to bronze below the landing.
    p,w=edge(q,(34.318,31.611),(40.332,47.427))
    p=p.at(a=pi)
    screenwall(p,w,4.053,.0,C,2.357,True)
    p.b('Shadow gap',0,-.048,2.87,w,.061,.091,B)
    q=floor(3)
    for a,b in (((40.634,46.136),(75.431,46.136)),((34.639,30.487),(75.492,30.487))):
        p,w=edge(q,a,b);guard(p,w,1.182,C)
    p,w=edge(q,(34.597,30.67),(40.602,46.088))
    screenwall(p,w,3.935,.0,C,2.38)
    # Central stair rising into the Project Space.
    h=K[4]-K[3]
    stair(q.at(43.461,50.741,-T),2.256,8.932,h,25,False,False,.889)
    for x in (41.63,54.827,60.252):
        q.light('Marshgate | central stair',x,49.085,3.561,181.,4.702,3.479)
    q=floor(4)
    for s in(-1,1):guard(q.at(48.843,50.723+1.235*s),7.104,1.143,C,True)
    guard(q.at(45.349,50.721,T),2.467,1.181,C,True)
    for a,b in (((37.695,30.258),(58.928,30.258)),((58.931,30.211),(58.931,45.798)),((43.899,45.841),(59.037,45.841))):
        p,w=edge(q,a,b);guard(p,w,1.176,C)
    p=floor(2)
    p.light('Marshgate | atrium reflection',55.4,36.111,5.653,527.,10.317,10.291,(53.22,36.344,-6.),(.892,.956,1.))
    p.light('Marshgate | gallery',56.17,28.11,3.431,218.,6.011,4.521)
def wallband(p,w,h,glass=True,back=True,index=0):
    lower=.491 if glass else 1.219
    if not glass:
        guard(p,w,lower)
    else:
        htop=.676
        p.b('Parapet',0,0,lower/2,w,.399,lower,C)
        p.b('Head',0,0,h-htop/2,w,.448,htop,C)
        p.b('Rail',0,-.158,lower,w-.036,.189,.089,B)
        shopfront(p.at(0,-.147,z=lower),w-.031,h-htop-lower,(),B,2.017,.141,.177,False)
        p.b('Opaque ribbon',0,-.171,h-.686,w,.117,.493,'uSmoke')
    if not back:return
    q=p.at(0,1.893)
    q.b('Soffit',0,0,h-.273,w,3.882,.429,C)
    q.b('Office back',0,2.128,h*.5,w,.234,h,'uBirch'if index%2 else 'uJoint')
    n=max(1,round(w/3.824))
    for j in range(n):
        a=q.at((j-(n-1)/2)*w/n)
        k=index+j
        a.b('Baffle',0,0,h-.528,.168,4.066,.191,B)
        for s in (-1,1):a.b('Strip',s*.663,0,h-.545,.043,3.719,.073,'uOpal')
        if k%3:
            a.b('Writing table',0,-.482,.761,2.783,1.017,.061,P)
            for s in(-1,1):
                a.b('Pedestal',s*1.076,-.466,.38,.161,.867,.76,M)
                a.ins('East | chair '+('uOlive' if k%4 else 'uBaltic'),s*.712,.226,0)
            a.b('Display',.402,-.782,1.093,.639,.068,.442,'uSteel')
        else:a.b('Pier',0,-.97,h*.5,.578,1.577,h,C)
    p.light('Marshgate | office glass',0,1.419,h-.981,13.82*w,w-.747,2.66)
def high_gallery():
    # The three glazed floors read against the five bands of the rooflight.
    for i in(5,6,7):
        q=floor(i);h=K[i+1]-K[i]
        g.group(ZONE+'05 Overhead galleries / Level '+str(i))
        w=[(36.93,24.512),(62.149,24.512),(62.149,46.482),(45.387,46.482)]if i<7 else [(33.73,24.608),(61.83,24.608),(61.83,46.397),(42.129,46.397)]
        for j,(a,b)in enumerate(zip(w,w[1:]+w[:1])):
            p,d=edge(q,b,a)
            wallband(p,d,h,i!=7 or j==1,True,i+j)
            p.b('Floor beam',.0,.0,-.247,d+.039,.523,.513,C)
            if j==0:
                for k in range(18):p.col('Recess',d*((k+.5)/18-.5),-.146,-.512,.049,.024,'uOpal',8)
        q.light('Marshgate | high bounce',51.719,35.43,h-.769,544.,9.108,8.244,(52.914,35.372,-6.192),(.91,.94,1.))
    # Columns, undersides, and a low perimeter light at the outer edge of
    # the occupied floors tie the pale concrete galleries into the entrance.
    for k,x,y,w,d in ((3,54.811,28.156,13.615,4.713),(3,56.728,49.477,19.257,6.539),
                      (4,48.634,28.167,18.974,4.613),(4,52.364,48.931,18.376,4.224),
                      (5,60.986,38.371,4.006,16.401),(5,40.511,27.29,8.423,4.726)):
        q=floor(k)
        if k==4 and y>40:continue
        boarding(q.at(x,y),w,d,-.487,'uBirch')
        for s in(-1,1):q.b('Strip',x,y+d*.281*s,-.532,w-.552,.076,.034,'uOpal')
def build():
    escalator(LOWER);escalator(UPPER)
    low_gallery();atwo();high_gallery()
