"""Extant observatories, café terraces, planting and furniture in the court."""
from geo import *
from math import *
import random
rng=random.Random(203)
def observatory(x,y,s):
    group('07 Gardens / '+('North' if s<0 else 'South')+' Observatory')
    def pt(a,r,z):return x+cos(a)*r,y+sin(a)*r,z
    for r,z,h,m in [(2.63,.135,.27,'trim'),(2.51,.346,.23,'pale'),(2.364,1.595,2.42,'pale'),(2.55,2.74,.18,'trim'),(2.635,2.91,.161,'iron'),(2.565,3.04,.136,'lead')]:
        cyl('Rotunda',(x,y,z),r,h,m,72)
    for i in range(12):
        a=tau*i/12
        if i%3==0:
            for w,t,h,b,m in [(1.69,2.324,2.25,.32,'stone'),(1.48,2.4,2.11,.34,'shadow'),(1.4,2.423,1.46,.97,'darkglass'),(1.36,2.46,.07,.96,'sash')]:
                box('Kiosk hatch',pt(a,t,b+h/2),(.075,w,h),m,a)
            for j in [-1,1]:
                box('Lining',pt(a+j*.286,2.584,1.664),(.126,.084,1.583),'sash',a)
                box('Jamb return',pt(a+j*.337,2.513,1.53),(.25,.112,2.29),'pale',a)
            for z in (1.073,1.574,2.031,2.43):box('Café frame',pt(a,2.486,z),(.093,1.464,.041),'sash',a)
            for j in (-.237,.237):
                u,v,z=pt(a,2.488,1.711)
                box('Glazing bar',(u-sin(a)*j,v+cos(a)*j,z),(.073,.038,1.42),'sash',a)
            box('Serving panel',pt(a,2.455,.532),(.092,1.53,.812),'pale',a)
            box('Countertop',pt(a,2.58,.956),(.43,1.76,.088),'trim',a,bevel=.012)
        else:box('Joint',pt(a,2.367,1.53),(.014,.022,2.27),'stone',a)
    def pt2(a,h,r=2.54):return pt(a,r*cos(h),3.056+r*.967*sin(h))
    for j in range(16):
        a=j*tau/16
        vs=[pt2(a+tau/16*i/5,1.557*t/16) for t in range(17) for i in range(6)]
        fs=[(i,i+1,i+7,i+6) for i in range(96) if i%6<5];mesh('Rotating copper shutter',vs,fs,'bronze',True)
        for k in range(12):beam('Radial seam',pt2(a,1.563*k/12,2.56),pt2(a,1.563*(k+1)/12,2.56),.037,'iron',6)
    for h in (.025,.098,1.41):torus('Flashing',(x,y,3.056+2.46*sin(h)),2.55*cos(h),.038,'iron',64,6)
    cyl('Crown',(x,y,5.545),.37,.088,'lead',40)
    for j in range(8):
        a=tau*(j+.5)/8
        box('Pier',pt(a,2.327,1.561),(.173,.311,2.276),'trim',a)
        beam('Rain chain',pt(a+.073,2.467,.23),pt(a+.073,2.467,2.85),.025,'bronze',8)
    for h in (.32,.62,.92,1.15):torus('Weld',(x,y,3.056+2.457*sin(h)),2.541*cos(h),.013,'bronze',72,5)
    # Circular café deck, slender steel tables and bent-wire chairs
    cyl('Apron',(x,y,.055),4.50,.102,'pale',72)
    for j in range(5):
        a=(-pi/2 if s==-1 else pi/2)+j*tau/5+.1
        u,v,_=pt(a,3.61,.13)
        cafe(u,v,.11,a)
    for j in range(7):
        a=j*.229+(-.46 if s>0 else 2.32)
        b=a+.218
        p=pt((a+b)/2,4.47,.35)
        box('Stone seat',p,(.49,.965,.48),'trim',(a+b)/2,bevel=.022)
def cafe(x,y,z,a):
    cyl('Table top',(x,y,z+.74),.379,.035,'iron',24)
    cyl('Table leg',(x,y,z+.38),.045,.725,'iron',8)
    cyl('Table foot',(x,y,z+.028),.235,.034,'iron',18)
    for sign in (-1,1):
        t=a+sign*pi*.49
        xx=x+cos(t)*.68;yy=y+sin(t)*.68
        def p(i,j,k):return xx+i*cos(t)-j*sin(t),yy+i*sin(t)+j*cos(t),z+k
        for k in (-1,1):
            for l in (-1,1):beam('Chair foot',p(k*.222,l*.193,.0),p(k*.172,l*.166,.439),.014,'iron',6)
        for j in range(-3,4):box('Bentwood seat',p(j*.058,0,.449),(.049,.41,.019),'iron',t)
        for j in range(-4,5):beam('Back slat',p(.178,j*.049,.445),p(.261-.006*j*j,j*.053,.813),.011,'iron',6)
        for j in range(-4,4):beam('Back rail',p(.261-.006*j*j,j*.053,.813),p(.261-.006*(j+1)**2,(j+1)*.053,.813),.017,'iron',7)
def tree(seed):
    r=random.Random(seed);P=pi
    def shoot(base,horizontal,height,az,start,end,depth):
        a,b,c=base
        u=a+horizontal*cos(az);v=b+horizontal*sin(az);w=c+height
        mid=((u+a)/2+r.uniform(-.09,.09),(v+b)/2+r.uniform(-.09,.09),(w+c)/2+r.uniform(-.072,.08))
        beam('Limb',base,mid,start,'bark',7,(start+end)*.52)
        beam('Limb',mid,(u,v,w),(start+end)*.55,'bark',7,end)
        if depth>0:
            for t in range(3 if depth>=2 else 2):
                aa=az+(t-1)*1.14+r.uniform(-.55,.55)
                shoot((u,v,w) if t!=1 else mid,r.uniform(.36,.98)*(1+.32*depth),r.uniform(-.24,1.19)+.21*depth,aa,end*1.04,end*.47,depth-1)
        else:
            # Individually oriented, folded broadleaves. No alpha cards.
            for j in range(4):
                aa=az+pi*.5*j
                beam('Petiole',(u,v,w),(u+.51*cos(aa),v+.51*sin(aa),w+.24*(j%2)-.092),.009,'bark',4,.002)
            for j in range(63):
                angle=r.random()*tau;rr=r.random()**.5
                x=u+cos(angle)*rr*.639;y=v+sin(angle)*rr*.606;z=w+r.uniform(-.345,.402)*(1.12-.39*rr)
                t=r.random()*tau;L=r.uniform(.064,.137);H=L*r.uniform(-.62,.86);B=L*r.uniform(.36,.62);f=r.uniform(-.62,.65)*B
                m=r.choices(['leaf1','leaf2','leaf3','leaf4','leaf5'],[1,3,3,2,1])[0]
                # Tilia-inspired asymmetric lamina. Each half follows the raised central vein.
                vs=rotate([(-.82*L,0,-.78*H),(-.61*L,-B*.91,f-.42*H),(.09*L,-B*.83,.14*H+f*.68),(1.06*L,0,H),(.22*L,B*.71,.22*H-f*.66),(-.52*L,B,-.4*H-f),(-.08*L,0,.14*L)],(x,y,z),t)
                mesh('Lime leaf',vs,[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],m,True)
    last=(0,0,-.02)
    for i in range(7):
        end=(r.uniform(-.14,.14),r.uniform(-.09,.09),.69*(i+1))
        beam('Tilia',last,end,.318-.025*i,'bark',12,.294-.025*i);last=end
    for j in range(13):
        a=tau*j*.382+r.uniform(-.32,.32);z=2.13+j*.206
        shoot((0,0,z),r.uniform(1.1,2.42)*(1.1-j*.026),r.uniform(.82,2.1)+j*.18,a,.132,.072,3)
    for j in range(8):beam('Buttress',(0,0,.83),(.49*cos(j*pi/4),.49*sin(j*pi/4),.025),.173,'bark',8,.082)
def planting(gis):
    for i in range(3):
        with prototype('Tilia • %d'%i):tree(110+i)
    group('07 Gardens / Canopy • OSM tree positions')
    for i,ob in enumerate(gis['trees']):
        x,y=ob['xy'];h=[1.32,1.28,.97,1.1,1.13,.91,.84,1.04,1,.97,.84,1.16,.92,.92,1.03,.89][i]
        if i==7:h=.84
        instance('Tilia • %d'%(i%3),(x,y,.035),rng.random()*tau,(h*.91,h*.92,h))
        cyl('Corten planter',(x,y,.119),1.22,.24,'rust',48);cyl('Mulch',(x,y,.246),1.194,.025,'bark',48)
        if i<5 or i==7:
            sign=1 if x<0 else -1
            u=x+.66*sign
            beam('Tree label',(u,y-.6,.15),(u,y-.6,.537),.018,'iron',7)
            box('Botanical plaque',(u,y-.6,.534),(.362,.264,.012),'navy',(.62,0,0))
            label('Planting label','UCL',(u,y-.558,.578),.072,'inkwhite',(.62,0,0))
            label('Planting label','BICENTENARY   2026',(u,y-.629,.53),.025,'inkwhite',(.62,0,0))
        for j in range(42):
            a=j*2.4;r=sqrt(j/42)*1.03
            cyl('Coppiced log',(x+cos(a)*r,y+sin(a)*r,.265),rng.uniform(.09,.147),rng.uniform(.024,.065),'wood',9)
    group('07 Gardens / Seat walls and meadow')
    for i,rec in enumerate(gis['lawns']):
        poly=rec['xy']
        for j,((x,y),(u,v)) in enumerate(zip(poly,poly[1:]+poly[:1])):
            t=atan2(v-y,u-x);d=hypot(u-x,v-y);n=ceil(d/1.43)
            bench=(j==0 or (i>=9 and j<5) or (i in (0,3,6,7) and j==2))
            w,h=(.48,.48) if bench else (.165,.152)
            for k in range(n):
                a=(k+.5)/n;xx=x+(u-x)*a;yy=y+(v-y)*a
                box('Precast bench',(xx,yy,h/2),(d/n-.01,w,h),'pale',t,bevel=.014)
                if bench:
                    box('Shadow reveal',(xx,yy,.076),(d/n-.02,w+.01,.033),'soot',t)
        # Short birch-grass spikes rooted inside the actual lawn polygons
        from mathutils.geometry import tessellate_polygon
        from mathutils import Vector
        points=[Vector((x,y,.093)) for x,y in poly]
        for tri in tessellate_polygon([points]):
            a,b,c=[points[i] if isinstance(i,int) else i for i in tri];area=(b-a).cross(c-a).length*.5
            for k in range(int(area*14)):
                r=sqrt(rng.random());t=rng.random();p=(1-r)*a+r*((1-t)*b+t*c)
                x,y,z=p;h=rng.uniform(.046,.163)
                mesh('Sward',[(x-.024,y,z),(x+.024,y,z),(x+.026,y+.024,z+h),(x,y-.02,z),(x,y+.03,z),(x-.029,y,z+h*.85)],[(0,1,2),(3,4,5)],rng.choice(['grass','meadow']))
    group('07 Gardens / Windfall')
    for i in range(1200):
        tx,ty=rng.choice(gis['trees'])['xy'];x=tx+rng.gauss(0,3.38);y=ty+rng.gauss(0,3.22)
        l=rng.uniform(.036,.092)
        mesh('Plane leaves',rotate([(-l,0,0),(-.2*l,-l*.68,.009),(l,0,.014),(0,l*.66,.007),(.03,0,.001)],(x,y,.004),rng.random()*tau),[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(['ochre','litter','wood']))
def details(gis):
    for s,x,y in [(-1,-17.09,-24.06),(1,16.68,-23.83)]:observatory(x,y,s)
    planting(gis)
    group('08 Court / Seating and wayfinding')
    for s in (-1,1):
        for j in range(4):cafe(s*(9.59+(j%2)*2.37),-23.45-(j//2)*3.15,0,.36*j)
        for x,y in [(s*8.3,-45.64),(s*28,-14.65),(s*39,-33.9),(s*35,-3.7),(s*28,-24)]:
            cyl('Column',(x,y,2.43),.063,4.86,'iron',12,.042);cyl('Base sleeve',(x,y,.4),.096,.8,'iron',12)
            for a in (-1,1):
                beam('Arm',(x,y,4.44),(x+a*.384,y,4.44),.03,'iron')
                box('LED',(x+a*.37,y,4.43),(.274,.194,.12),'iron',rot=(.24,0,0))
                box('Diffuser',(x+a*.37,y,4.365),(.228,.17,.03),'glow',rot=(.24,0,0))
        for x,y,caption in [(s*8.26,-52.22,'BLOOMSBURY'),(s*21.04,-16.21,'WILKINS'),(s*44.57,-27.41,'NORTH WING' if s<0 else 'SOUTH WING')]:
            box('Sign',(x,y,1.19),(.775,.127,2.38),'navy',bevel=.017)
            box('Stripe',(x,y-.069,2.062),(.756,.012,.053),'teal')
            label('Wayfinding','UCL',(x+.127,y-.071,2.224),.207,'inkwhite')
            label('Campus',caption,(x,y-.072,1.866),.094,'inkwhite')
            for j,t in enumerate(['Main Quadrangle','Student Centre   >','<   The Slade','Gower Street','Main Library    >']):label('Destination',t,(x,y-.073,1.57-j*.142),.067,'inkwhite')
