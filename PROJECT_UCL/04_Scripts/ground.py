from geo import *
import json,pathlib,random
BASE=pathlib.Path(__file__).resolve().parents[1]
GIS=json.loads((BASE/'02_GIS/main_quad.json').read_text())
def build(draft=False):
    group('01 Site / Datum')
    box('London ground',(0,0,-.47),(680,610,.5),'aggregate')
    box('Main precinct',(0,7,-.15),(164,151,.24),'mortar')
    box('Gower Street',(0,-74,-.19),(370,10.4,.14),'asphalt')
    box('West pavement',(0,-93,-.115),(308,27.3,.22),'paving')
    box('East pavement',(0,-66.5,-.12),(308,5,.24),'paving')
    if draft:box('Courtyard',(0,-29,-.065),(105,70,.13),'paving')
    else: paving()
    group('07 Gardens / Lawns • March 2026 outlines')
    for i,rec in enumerate(GIS['lawns']):
        poly=[tuple(v) for v in rec['xy']];prism('Lawn %02d'%i,poly,-.08,.09,'grass')
    if draft:
        group('07 Gardens / Tree survey')
        for i,t in enumerate(GIS['trees']):
            x,y=t['xy'];cyl('Trunk',(x,y,2.6),.2,5.2,'bark',12)
            sphere('Crown',(x,y,7.2),(3.3,3.2,4.8),'leaf',12,8)
        group('05 Gatehouses')
        for s in (-1,1):
            x=s*5.45-.35
            box('Lodge',(x,-62.6,1.6),(5.9,6.05,3.2),'brick')
            cyl('Roof',(x,-62.6,4.1),4.5,1.8,'slate',4,.25)
            x=s*16.9-.22
            cyl('Observatory',(x,-24,1.44),2.48,2.88,'stone',32)
            sphere('Shutter',(x,-24,2.88),(2.5,2.5,2.35),'copper',32,16)
    else:
        from landscape import details
        details(GIS)
def paving():
    rng=random.Random(202612)
    group('01 Site / Reclaimed Yorkstone • staggered courses')
    # Tread elevation varies up to 1.6 mm. The narrow shoulder catches grazing light.
    def slab(x0,x1,y0,y1,m):
        h=rng.uniform(-.0013,.0009);v=[]
        for z,b in [(-.036,.003),(-.004,.003),(h,.006)]:
            v.extend([(x0+b,y0+b,z),(x1-b,y0+b,z),(x1-b,y1-b,z),(x0+b,y1-b,z)])
        mesh('Sawn flag',v,[(8,9,10,11)]+[(k+i,k+(i+1)%4,k+(i+1)%4+4,k+i+4) for k in (0,4) for i in range(4)],m)
    for row in range(126):
        y=-64+row*.56
        for lo,hi in [(-52,-6.4),(-6.4,-6.16),(-6.16,6.16),(6.16,6.4),(6.4,52)]:
            x=lo
            while x<hi-.001:
                w=rng.choice((.68,.85,.93,1.08,1.16,1.34,1.48))
                if x==lo and row%2:w*=.62
                if x+w>hi-.34:w=hi-x
                m='band' if hi-lo<.3 else 'paving'+str(rng.choices(range(6),[2,4,5,4,3,1])[0])
                slab(x,x+w,y,y+.56,m);x+=w
    group('01 Site / Bronze datum and drainage')
    for x,y in [(0,-21.4),(-4.3,-42.5),(4.9,-51.25),(-10.5,-13.2),(13,-26)]:
        cyl('Access frame',(x,y,.002),.442,.009,'iron',64)
        cyl('Round access plate',(x,y,.007),.401,.007,'lead',64)
        for r in (.341,.312,.225,.12):torus('Machined edge',(x,y,.011),r,.0045,'iron',64,5)
        for i in range(36):
            t=i*tau/36;box('Radial knurl',(x+.265*cos(t),y+.265*sin(t),.012),(.045,.009,.005),'brass',t)
    for x in (-6.287,6.287):
        for y in (-45,-33,-21,-12):
            box('Drain',(x,y,.003),(.18,.78,.009),'iron')
            for j in range(23):box('Grate',(x,y-.355+j*.032,.01),(.155,.014,.01),'lead')
    for y in [-52.6,-16.54]:
        for s in (-1,1):
            for k in range(13):box('Inset trim',(s*(.24+.47*k),y,.001),(.463,.031,.007),'brass')
    # Gower pavement, long kerb line and service joints
    for i in range(-83,84):
        for j in range(6):
            box('Gower flag',(i*.975+.48*(j%2),-68.55+j*.803,.003),(.967,.796,.009),'sidewalk')
