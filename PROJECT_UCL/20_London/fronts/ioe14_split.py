"""The short descent from entrance level down to the foot of the feature stair.
These six treads and the platform lift are visible together in the AccessAble
survey. They are distinct from the stairs near the café and the spiral descent
under the main stair to the lecture theatres. All levels remain in metres.
"""
from ioe14_parts import *
from ioe14_stair import grip

def short_flight(left,right,mid=False):
    level,unit,a,d=section(True)
    w=right-left
    x=(left+right)*.5
    T,B=227.05,225.25
    h=(L3-level)/6
    for i in range(6):
        edge=B+i*.30
        z=level+(i+1)*h
        b(x,edge+.15,(z+level-.257)*.5,w,.30,z-level+.257,
          'Terrazzo','Lower reception stair',.003)
        b(x,edge+.029,z+.0011,w,.056,.004,'Black','Abrasion strip')
        b(x,edge+.004,z-.011,w,.014,.026,'Brass','Folded brass return',.002)
        b(x,edge+.055,z+.003,w,.005,.002,'Brass','Trailing edge')
    # The continuous handrails turn in the vertical plane at each end.
    for u in [left+.104,right-.104]+([x] if mid else []):
        a=level+.949
        q=L3+.949
        grip([(u,B,level+.006),(u,B,a-.041),(u,B+.022,a+.027),(u,B+.06,a+.055),
              (u,T-.057,q+.057),(u,T-.018,q+.041),(u,T,q-.006),(u,T,L3+.002)])
        for y,z in ((B,level+.001),(T,L3+.001)):
            c(u,y,z+.009,.044,.017,'Lacquer','Handrail socket',14)
        rod((u,B,a-.496),(u,T,q-.496),.014,'Graphite','Intermediate rail',9)
    if mid:
        for x in (left-.172,right+.168):
            side_prism((x,B),(x,T),level-.204,L3-.204,.254,.349,'Terrazzo','Canted string')
def platform():
    base=section(True)[0]
    x=378.024;y=226.146
    h=L3+1.07
    for sign in (-1,1):
        u=x+sign*.709
        b(u,y,(h+base)*.5,.064,1.817,h-base,'Black','Platform lift side frame',.008)
        # clear screen inset in the structural frame
        v=x+sign*.624
        b(v,y,L3+.54,.016,1.687,1.075,'Clear','Platform screen')
        for side in (-1,1):
            b(v,y+side*.81,L3+.548,.074,.086,1.111,'Graphite','Platform post',.006)
            b(x,y+side*.802,L3+.542,1.186,.016,1.054,'BlueGlass','Platform return')
            b(x,y+side*.802,L3+1.064,1.284,.041,.055,'Graphite','Top rail')
            if sign>0:
                for j in range(6):
                    b(x+(j-2.5)*.175,y+side*.834,L3+.759,.052,.01,.143,'Paper' if j%2 else 'Graphite','Glass markers')
        b(v,y,L3+1.063,.063,1.718,.089,'Graphite','Top rail')
    b(x,y,L3-.046,1.274,1.664,.092,'Alloy','Accessible platform')
    b(x,y,L3+.004,1.237,1.612,.009,'Rubber','Platform top')
    b(x,225.332,(L3+base)*.5,1.194,.044,L3-base,'Graphite','Raised lift skirt')
    b(x-.746,227.202,L3+.537,.084,.114,1.074,'Graphite','Platform call pedestal')
    b(x-.746,227.267,L3+.916,.044,.018,.083,'Steel','Call pad')
    letter(377.189,226.628,1.314,'Lift',.086,'Ink',(1,0))
def reception():
    layer('10 • Lower level 3 / six steps and platform lift')
    low=section(True)[0]
    # Foot of the raised vestibule. The opening is sealed below the street on
    # each of the three exposed sides; the fourth side is the existing U well.
    span(377.02,390.72,219.76,225.25,low-.281,low,'Terrazzo','Sunken terrazzo hall')
    span(377.02,377.21,220.876,227.051,low-.281,3.367,'Chalk','Side return')
    span(377.02,377.21,219.76,220.879,low-.279,low+.017,'Linen','West skirting')
    span(390.60,390.72,219.76,227.052,low-.281,low+.031,'Cast','East skirting')
    span(390.645,390.825,220.103,227.05,low-.272,L3,'Cast','Core toe')
    span(377.02,390.72,227.029,227.064,low-.282,L3-.021,'ColdCast','Riser closure')
    # Two stair bays separated by a full-depth pair of exposed concrete piers.
    short_flight(378.822,380.017)
    short_flight(380.814,385.811,True)
    span(380.017,380.814,225.25,227.05,low-.281,low+.164,'Terrazzo','Stair spine')
    side_prism((380.418,225.25),(380.418,227.05),low-.156,L3-.156,.30,.739,'Terrazzo','Load-bearing stringer')
    for x in (380.416,386.211):
        b(x,226.115,(low+7.415)*.5,.577,.783,7.415-low,'Cast','Vestibule column',.011)
        for z in (L3+.498,2.617,5.213):
            b(x,226.115,z,.587,.795,.012,'ColdCast','Cast joint')
        for y,sgn in ((225.721,-1),(226.509,1)):
            for z in (.283,1.589,2.378):
                for u in (-.196,.196):
                    rod((x+u,y-.006*sgn,z),(x+u,y+.006*sgn,z),.014,'Tie','Cast plug',8)
    # Raised seating edge behind the enquiry desk, clear of both street doors.
    span(385.811,390.72,225.25,227.05,low-.281,L3,'Terrazzo','Reception backing')
    span(386.562,390.609,225.267,225.382,L3,3.368,'Chalk','Waiting room return')
    b(388.539,225.257,low+.054,4.141,.018,.107,'LightSteel','Wall skirting')
    for i in range(7):
        b(378.168+i*1.758,222.468,low,.006,5.373,.002,'Chip2','Grout line')
    for j in range(3):
        b(383.981,221.049+1.58*j,low,13.353,.006,.002,'Chip2','Transverse joint')
    span(377.201,378.822,225.25,227.05,low-.281,low+.004,'Terrazzo','Lift pit base')
    platform()
    # Passage toward the lower core lobbies suggested by the surveyed sign.
    wallface(377.216,223.71,1.644,1.571,.459,.034,'Graphite','Direction blade',(1,0))
    letter(377.252,223.583,1.713,'Cores B & C',.10,'Paper',(1,0))
    letter(377.252,223.618,1.539,'Elvin Hall',.078,'Paper',(1,0))
    arrow(377.256,224.26,1.724,1,0,.104,'Paper',(1,0))
    for side in (-1,1):
        y=223.68+side*.481
        b(377.233,y,low+1.138,.031,.957,2.268,'Graphite','Lower lobby leaf')
        b(377.254,y,low+1.294,.025,.723,1.463,'Tint','Lobby glazing')
        rod((377.308,y-side*.323,low+.809),(377.308,y-side*.323,low+1.244),.017,'Nickel','Door pull')

