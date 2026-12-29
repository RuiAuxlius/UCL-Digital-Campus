"""Botanical planting for the retained garden beds above the south loggia.
Blades are folded along the midrib. No camera-facing planes or texture cards.
"""
from student16_parts import *

def plant(number):
    # This is an interpretation of an aromatic evergreen in the original
    # rooftop planters. Actual species and planting densities are unverified.
    rnd=Random(5160+number*337)
    U=rnd.uniform
    with library('Garden %d'%number):
        # There are six individual root balls per planter. Each has its
        # own lean and dominant tone and a taller core.
        for clump in range(6):
            x=X+(clump-2.5)*.392+U(-.028,.028)
            y=Y+U(-.038,.038)
            a=U(0,tau);h=U(.219,.363)
            tone=rnd.choice((('Sprout','Sage','Herb','Rosemary'),
                             ('SilverLeaf','Rosemary','Bay','Needle'),
                             ('Sage','Rosemary','Herb','Bay')))
            for k in range(12):
                phi=a+k*2.399963
                r=.202*sqrt((k+.079)/12)*U(.77,1.07)
                x1=x+cos(phi)*r; y1=y+sin(phi)*r
                z1=h*U(.86,1.212)-r*.371
                x0=x+cos(phi)*.047;y0=y+sin(phi)*.047
                def stem(t):
                    # The lower stem splays out and the tip turns upright.
                    f=1.43*t-.43*t*t
                    return x0+f*(x1-x0),y0+f*(y1-y0),.009+(z1-.009)*t
                # A tapering three-sided shaft. No need to close its tip
                # inside the terminal rosette.
                points=[];faces=[]
                for i,t in enumerate((0.,.539,.998)):
                    u,v,z=stem(t)
                    for j in range(3):
                        b=phi+j*tau/3
                        radius=(.0074,.0045,.0017)[i]
                        points.append((u+radius*cos(b),v+radius*sin(b),z))
                        if i:
                            u0=i*3+j;v0=i*3+(j+1)%3
                            faces.append((u0-3,v0-3,v0,u0))
                mesh('Splaying branch',points,faces,'Bark')
                for j in range(7):
                    t=.112+.143*j+U(-.017,.017)
                    ox,oy,z=stem(t)
                    theta=phi+.5*pi*j+U(-.17,.17)
                    # Opposite leaves, alternating azimuth between nodes.
                    for side in (-1,1):
                        c=cos(theta)*side;s=sin(theta)*side
                        d=U(.043,.108)*(1.18-.52*t);w=d*U(.107,.188)
                        b=U(.31,.61)*t+U(-.24,.27)
                        dx=c*d*cos(b);dy=s*d*cos(b);dz=d*sin(b)
                        tip=U(-.009,.021)
                        h1=z+.52*dz+.012
                        px,py=ox+.52*dx,oy+.52*dy
                        p=[(ox,oy,z),(px+w*s,py-w*c,h1-.009),
                           (ox+dx,oy+dy,z+dz+tip),(px-w*s,py+w*c,h1-.003),
                           (px,py,h1+.002)]
                        m=rnd.choice(tone[:2]if j>4 else tone[2:] if j<2 else tone)
                        mesh('Lanceolate leaf',p,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m)
            # The lower, darker foliage fills the centre of the plant.
            for j in range(15):
                p=a+j*2.4
                c,s=cos(p),sin(p)
                h1=U(.087,.152)
                length=U(.13,.197)
                u,v=x+length*c,y+length*s
                edges=[(x,y,.021),(u+s*.038,v-c*.038,h1-.017),
                       (u+c*.043,v+s*.043,h1+.033),(u-s*.038,v+c*.038,h1-.014),
                       (u-c*.027,v-s*.027,h1)]
                mesh('Low foliage',edges,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],
                     rnd.choice(('Peat','Needle','Herb','Bay')))

def build():
    grp('07 Balconies / Aromatic garden')
    for j in range(3):plant(j)
    for i,y in enumerate((56.017,60.238)):
        for j in range(8):
            x=16.57+4.024*j
            if 34<x<39:continue
            h=19.2955
            box(x,y,h+.009,2.376,.562,.022,'Bark','Compost')
            for s in (-1,1):
                box(x,y+s*.291,h+.027,2.412,.036,.058,'Cream','Rim')
                box(x+s*1.189,y,h+.027,.036,.55,.058,'Cast','End coping')
                box(x,y+s*.303,h-.436,2.383,.025,.044,'Pore','Shadow line')
                for q in (-1,1):
                    rod((x+s*.784,y+q*.306,h-.38),(x+s*.784,y+q*.311,h-.38),
                        .016,'Scribe','Drainage slot',8)
                    rod((x+s*.784,y+q*.309,h-.38),(x+s*.784,y+q*.313,h-.38),
                        .011,'Deep','Drainage slot',8)
            place('Garden %d'%((i*2+j*5)%3),x,y,h+.012,pi if (i+j)%2 else 0,
                (1.,.97+.011*(j%3),.94+.035*((j*3+i)%5)))
