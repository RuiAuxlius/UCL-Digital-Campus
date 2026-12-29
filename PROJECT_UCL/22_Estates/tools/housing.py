"""Period terraces. The street numbers establish rhythms at group scale.
Every return is allowed to keep its own orientation. Street doors and ironwork
illustrate typology, not the surveyed positions of working entrances.
"""
from fabric import *
def sash(f,u,z,w,h,k,front=True):
    # Offset shadow reveal, painted case, sash and the central meeting rail.
    f.rect('dark',u,z-.05,w+.16,h+.12,.047)
    f.rect('milk',u,z,w,h,.071)
    f.rect(k,u,z+.064,w-.144,h-.128,.083)
    f.rect('chalk',u,z+.49*h,w-.088,.054,.092)
    if front:
        for q in (-.15,.15):f.rect('cream',u+q*w,z+.06,.018,h-.12,.094)
        for q in (.27,.737):f.rect('cream',u,z+h*q,w-.104,.02,.097)
        f.block('cream',u,z-.1,w+.28,.119,.21,.235)
        f.rect('mortar',u,z+h+.06,w+.29,.159,.063)
    else:f.rect('wash',u,z-.1,w+.25,.115,.081)

def door(f,u,z,w,h,j):
    r=w*.50;qh=h-r
    f.rect('dark',u,z,w+.18,qh,.092)
    f.fan('pane0',u,z+qh,r+.014,.092)
    f.arch('wash',u,z+qh,r+.019,.198,.141)
    for q in (-1,1):
        f.block('wash',u+q*(r+.115),z,.196,qh,.156,.19)
        f.block('cream',u+q*(r+.115),z+qh-.06,.248,.095,.173,.197)
    f.rect(('prussian','green','ox','iron')[j%4],u,z,w-.19,qh-.054,.11)
    for t in range(5):
        a=pi*(t+1)/6
        p=lambda i,e:f.xyz(u+i*cos(a)-e*sin(a),-.122,z+qh+i*sin(a)+e*cos(a))
        f.m.quad('cream',p(0,-.015),p(r,-.015),p(r,.015),p(0,.015))
    for q in (-1,1):
        x=u+q*w*.191
        for t in range(3):
            f.rect('dark',x,z+.153+qh*.3*t,w*.31,qh*.262,.115)
    for j in range(3):f.block('cap',u,z-.105*(j+1),w+.48,.107,.37+j*.242,.39+j*.242)
    f.rect('gold',u,z+.96,.266,.055,.125)

def tent(f,x,z,w):
    # Historic England describes the trellis & tented canopy to No.14.
    for i in (-1,1):
        f.block('iron',x+i*w*.48,z,.043,2.73,.907,.05)
        f.block('iron',x+i*w*.48,z,.041,2.73,.51,.043)
        for q in range(3):f.block('iron',x+i*w*.48,z+.35+q*.83,.056,.039,.903,.48)
    p=f.xyz
    f.m.quad('lead',p(x-w*.52,-.12,z+2.81),p(x-w*.56,-1,z+2.73),p(x,-1,z+3.11),p(x,-.12,z+3.13))
    f.m.quad('lead',p(x,-.12,z+3.13),p(x,-1,z+3.11),p(x+w*.56,-1,z+2.73),p(x+w*.52,-.12,z+2.81))
    f.m.tri('zinc',p(x-w*.56,-1,z+2.73),p(x+w*.56,-1,z+2.73),p(x,-1,z+3.11))

def slate(m,p,e,h,chimneys=1):
    # A real inclined mansard or hipped edge and an inner cap, with continuous
    # intersections along short returns. Avoid offset self-crossings at back yards.
    m.group('03 Slate and coping')
    for g in polygons(p):
        x,y=g.representative_point().coords[0]
        r=g.buffer(-.68,join_style='mitre')
        if r.is_empty:r=g.buffer(-.21)
        if r.is_empty:continue
        m.shell(r,h,'slate','lead',e-.02)
        for f in edges(m,g):
            if f.L<1.1:continue
            if not r.covers(Point(*f.xyz(.5*f.L,.86,0)[:2])):continue
            a,b=min(.53,f.L*.23),f.L-min(.53,f.L*.23)
            m.quad('slate',f.xyz(0,.075,e),f.xyz(f.L,.075,e),f.xyz(b,.72,h),f.xyz(a,.72,h))
        f=max((f for f in edges(m,g,.16)if abs(f.s)<.47),key=lambda f:f.L,default=None)
        if f:
            for j in range(chimneys):
                u=f.L*(j+.15)/chimneys
                if not g.covers(Point(*f.xyz(u,2.15,0)[:2])):continue
                f.block('stock',u,e+.17,.598,h-e+.32,-1.56,1.432)
                f.block('cap',u,h+.464,.69,.138,-1.53,1.50)
                for q in range(3):
                    x,y,z=f.xyz(u,1.812+q*.466,h+.595)
                    m.cylinder(x,y,z,.144,.49,'flue',7,.102)
                    m.cylinder(x,y,z+.452,.146,.069,'clay',7)
        fascia(m,g,e-.30,'cream',.295,.211,.43)

COUNT={51517604:11,1050325492:3,51517614:2,51517611:5,40253193:6}
def terrace(m,p,b,contact):
    key=b['osm'];style=b['style']
    h=b['height'];gutter=h-2.21;ground=.351
    # The mass follows the full irregular party wall and every stepped return.
    m.group('01 Masonry')
    m.shell(p,gutter,'stock' if style!='montague' else 'straw','lead')
    n=COUNT.get(key,1)
    slate(m,p,gutter,h,max(1,n))
    m.group('02 Terraces')
    floor=(gutter-.625)/4.
    for f in edges(m,p,.085):
        if f.L<.91:continue
        if contact(f,.5):continue
        front=f.c>.93
        side=abs(f.c)<.55
        f.rect('wash',f.L/2,0,f.L,floor+ground,.024)
        f.band('cap',floor+ground-.09,.196,.171,.22)
        f.band('mortar',3*floor+ground-.14,.118,.093,.145)
        if front:
            for j in range(1,11):
                f.rect('mortar',f.L/2,ground+j*(floor-.28)/11,f.L,.022,.041)
        if f.L<1.8 or (side and n<2):continue
        if front:
            ns=n if f.L>n*5.25 else max(1,round(f.L/7.4))
            bays=ns*3 if f.L/float(ns)>5.16 else max(1,round(f.L/2.56))
            if key in (1050325492,51517611,40253193) and f.L<5.25:bays=max(1,round(f.L/2.59))
        else:bays=max(1,round(f.L/3.43))
        unit=f.L/bays
        w=min(unit*.567,1.375)
        if w<.48:continue
        if front and key==51517604:
            for id in (13,15,21,23):
                f.rect('straw',unit*3*(id-12.50),floor+ground,3*unit,gutter-ground-floor,.018)
        for j in range(bays):
            u=(j+.5)*unit
            if contact(f,(j+.5)/bays):continue
            for row in range(4):
                z=ground+row*floor
                entrance=(j%3==0 and bays>=3)or (key==1050325492 and bays==2 and j==0 and f.L>4.15)
                if front and row==0 and entrance:
                    door(f,u,z,min(w+.155,1.5),floor*.803,j//3)
                    continue
                ht=floor*(.622,.687,.537,.423)[row]
                y=z+floor*(.158,.072,.175,.21)[row]
                sash(f,u,y,w,ht,pane(row,j),front)
            if front and j%3==1 and bays>=3:
                a=3*unit-.19
                f.block('iron',u,floor+ground+.02,a,.08,.68,.72)
                f.rail('iron',u,floor+ground+.09,a-.064,.868,.599,.193)
                if key==51517604 and j==4:tent(f,u,floor+ground+.08,a*.47)
                f.rail('iron',u+.52*unit,.084,unit*1.83,1.02,.94,.169)
                f.block('rough',u+.52*unit,.008,unit*1.92,.131,1.054,.24)
                if f.L>=5:
                    f.block('lead',u,gutter-.043,1.34,1.59,-.137,.62)
                    f.rect('milk',u,gutter+.218,1.025,1.085,-.126)
                    f.rect('pane3',u,gutter+.297,.899,.94,-.112)
                    f.block('lead',u,gutter+1.544,1.474,.093,-.091,.71)
            if front and j%3==0:
                x,y,z=f.xyz(u-unit*.425,-.118,.19)
                m.cylinder(x,y,z,.065,gutter-.325,'iron',7)

