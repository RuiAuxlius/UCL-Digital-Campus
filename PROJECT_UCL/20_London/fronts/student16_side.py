"""South side court. A continuous three-floor glazed wall over the
double-height arcade takes the place of the previous opaque return.
Nicholas Hare Architects, p. 18. Datum adaptations are noted in student16.md.
"""
from student16_parts import *
from student16_gordon import slips

WALL=47.493
SPLIT=64.313
END=71.961
PORTAL=57.434
A=56.754
B=58.114
WINDOWS=(55.592,56.754,58.114,59.746,61.369,62.605)
HIGH=19.577

def curtain(y0,y1,lo,hi,n,x=WALL,shade='Neutral',fin=.198):
    w=(y1-y0)/n
    for j in range(n):
        u=y0+(j+.5)*w
        box(x-.147,u,(lo+hi)/2,.03,w-.055,hi-lo-.068,shade,'Insulated side light')
        for s in (-1,1):
            y=u+s*(w/2-.048)
            box(x-.119,y,(lo+hi)/2,.021,.017,hi-lo-.095,'Seal','Glazing seal')
    for j in range(n+1):
        y=y0+j*w
        box(x-.159,y,(lo+hi)/2,.219,.077,hi-lo,'Manganese','Side mullion')
        box(x-.068+fin/2,y,(lo+hi)/2,fin,.051,hi-lo-.017,'Frame','Outer fin')
        box(x-.067+fin,y,(lo+hi)/2,.016,.044,hi-lo-.022,'Anodised','Cap')
        for z0 in (lo+.218,hi-.217):
            box(x-.278,y,z0,.043,.123,.065,'Brushed','Glass clip')
    for z0 in (lo+.041,hi-.041):
        box(x-.137,(y0+y1)/2,z0,.233,y1-y0,.083,'Matte','Glazing bar')

def leveljoint(z,y0,y1):
    box(WALL-.107,(y0+y1)/2,z-.124,.169,y1-y0,.53,'Shoe','Slab edge')
    box(WALL+.026,(y0+y1)/2,z-.114,.035,y1-y0,.497,'Spandrel','Fritted glass')
    for d in (.143,-.368):
        box(WALL+.033,(y0+y1)/2,z+d,.062,y1-y0,.05,'Graphite','Transom')
    for i in range(6):
        y=y0+(y1-y0)*i/5
        box(WALL+.08,y,z-.113,.121,.071,.522,'Manganese','Blade return')

def shell():
    grp('06 Side court / Three-level glazed wall')
    # A solid-stone spandrel above M separates two curtain-wall systems.
    for j in range(3):
        lo=L[j];hi=L[j+1]
        curtain(SPLIT,END,lo+.166,hi-.375,5,shade='LowIron' if j<2 else 'Neutral')
        leveljoint(hi,SPLIT,END)
    leveljoint(L[0],SPLIT,END)
    box(WALL-.119,(SPLIT+END)/2,19.219,.309,END-SPLIT,.601,'Manganese','Bronze parapet')
    for i in range(6):
        box(WALL+.048,SPLIT+(END-SPLIT)*i/5,19.207,.057,.069,.56,'Anodised','Cassette joint')
    # The slim opening beside the main light reads as one vertical slot
    # per floor. Keep the top and bottom lintels at the same datum.
    u,v=57.613,58.972
    for j,(l,r) in enumerate(((55.421,u),(v,SPLIT))):
        wall(47.23,47.413,l,r,7.142,HIGH-.109,'Fossil','Stone backing')
        slips(l,r,7.144,HIGH-.113,WALL,'Cream face',16+j,1)
    for n in range(3):
        a,b=L[n]+.223,L[n+1]-.549
        wall(47.227,47.417,u,v,a-.68,a,'Clay','Reveal')
        slips(u,v,a-.672,a,WALL,'Brick head',201+n,1)
        curtain(u,v,a,b,1,shade='Neutral',fin=.08)
        box(47.403,(u+v)/2,a-.023,.331,v-u+.072,.077,'Anodised','Projecting cill')
        box(47.391,(u+v)/2,b+.046,.238,v-u+.019,.103,'Frame','Bronze head')
    wall(47.221,47.442,u,v,L[3]-.467,HIGH-.119,'Fossil','Parapet')
    slips(u,v,L[3]-.456,HIGH-.113,WALL,'Parapet face',217,1)
    for a,b in ((55.332,SPLIT),(SPLIT,72.071)):
        box(47.342,(a+b)/2,HIGH-.062,.403,b-a,.118,'Cast'if a<SPLIT else 'Frame','Coping')
        box(47.323,(a+b)/2,HIGH+.011,.418,b-a,.028,'Graphite','Flashing')
    # The flank of the fourth floor is set back from the glazed plane.
    x=46.488
    for y,v in ((60.84,64.029),(72.047,84.084)):
        wall(x-.127,x+.127,y,v,L[3],L[4],'Fossil','Pavilion flank')
        box(x+.138,(y+v)/2,20.603,.074,v-y,3.489,'Graphite','Standing seam cladding')
        n=ceil((v-y)/.513)
        for k in range(n):
            box(x+.183,y+(k+.5)*(v-y)/n,20.603,.023,.023,3.491,'Rain','Seam')
    curtain(64.029,72.047,L[3]+.165,L[4]-.23,6,x,'LowIron',.104)
    for z in (L[3]+.124,L[4]-.18):
        box(x+.093,68.026,z,.248,8.167,.197,'Frame','Lintel')
    box(x+.186,68.074,22.264,.833,12.369,.251,'Rain','Projecting eave')
    for i in range(6):
        box(x+.473,62.827+2.03*i,22.142,.067,1.876,.019,'Glow','Underside strip')

def passage():
    grp('06 Side court / Lower entrance and mezzanine')
    # Plate edge and original bay centrelines remain fixed, including the
    # surface of the mezzanine behind the glazing.
    for a,b in ((55.334,55.592),(62.605,SPLIT)):
        wall(47.249,47.493,a,b,G-.04,L[0]-.104,'Cast','Concrete blade')
        for z in (1.093,2.071,3.663,5.439,6.486):
            for y in (a+.065,b-.065):
                rod((47.486,y,z),(47.498,y,z),.012,'Joint','Tie recess',8)
    box(47.387,59.857,2.942,.317,9.004,.357,'Fossil','Concrete edge')
    box(47.392,59.87,6.934,.361,9.006,.533,'Cast','Edge beam')
    for j,(a,b)in enumerate(zip(WINDOWS,WINDOWS[1:])):
        curtain(a,b,3.121,6.687,1,shade='LowIron',fin=.103)
        if j!=1:
            curtain(a,b,G+.052,2.781,1,shade='LowIron',fin=.081)
        else:
            # Single automatic entrance, shown retracted into the right leaf.
            # The public-space animation does not emulate access control.
            curtain(a,b,2.393,2.787,1,shade='LowIron',fin=.081)
            for v in (a,b):box(47.324,v,1.19,.243,.077,2.345,'Graphite','Door jamb')
            box(47.293,PORTAL,2.374,.413,1.481,.169,'Matte','Automatic head')
            box(47.248,b+.627,1.185,.027,1.255,2.173,'LowIron','Open sliding door')
            for n in (b+.037,b+1.212):
                box(47.25,n,1.191,.079,.045,2.265,'Frame','Sliding stile')
            for z in (.102,1.086,1.445,2.278):
                box(47.235,b+.627,z,.047,1.257,.04,'Letter'if z in (1.086,1.445) else 'Frame','Door rail')
    # Five larger modules to the right, as on p.18. The horizontal bronze
    # return covers the edge of the retained floor slab.
    curtain(SPLIT,END,G+.086,M-.324,5,shade='LowIron')
    curtain(SPLIT,END,M+.126,6.67,5)
    leveljoint(M,SPLIT,END)
    box(47.458,(SPLIT+END)/2,6.765,.221,END-SPLIT,.206,'Manganese','Head return')
    box(47.357,(SPLIT+END)/2,G+.059,.312,END-SPLIT,.121,'Cast','Plinth')
    for a,b in zip(WINDOWS,WINDOWS[1:]):
        if (a,b)!=(A,B):
            box(47.417,(a+b)/2,G+.035,.266,b-a,.115,'Fossil','Plinth')
    box(47.399,PORTAL,G+.008,.212,1.297,.018,'Inox','Entrance threshold')
    # The exterior datum retained from UCL_015 is four centimetres lower.
    # Taper, without changing the old surface or the garden pedestrian line.
    slope=atan2(.041,1.166)
    box(48.078,PORTAL,.014,1.174,1.578,.036,'Grey','Ramp',(0,slope,0))
    for j in range(2):
        v=PORTAL+(.754 if j else -.754)
        box(48.068,v,.034,1.168,.031,.016,'Pewter','Edge strip',(0,slope,0))

def build():
    shell();passage()

