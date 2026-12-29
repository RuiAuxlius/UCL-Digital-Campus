"""Two separate lights at the top of the Student Centre.

The central mono-pitch lies above the forum. The apparent triangular teeth
facing Gordon Square belong to a folded plan, with a level metal fascia.
The two groups use independent photographs and height controls.
"""
from student16_parts import *

CORNERS=tuple((24.375+3.462*j,86.242-.024*j)for j in range(7))
VERGE=23.629
VALLEY=84.907
H0,H1=26.121,24.502
X0,X1=32.1,44.18
Y0,Y1=65.1,74.1
PITCH=(H0-H1)/(Y1-Y0)

def z(y):return H0-PITCH*(y-Y0)

def fold(p,q,count,cap=False):
    x,y=p;u,v=q
    level=L[3];height=VERGE-level
    length=hypot(u-x,v-y)
    f=Plane(x,y,level,atan2(v-y,u-x))
    # Bottom and top closures of the folded study bay. Each trapezoid
    # triangulates independently. A single polygon would fill the notches.
    if u-x>.001:
        polygon=((x,84.076),(u,84.076),(u,v),(x,y))
        prism(polygon,VERGE-.157,.147,'Rain','Zinc roof plane')
        prism(polygon,level-.153,.139,'Clay','Balcony')
        prism(polygon,level-.014,.015,'Pale','Floor return')
    f.b(length/2,.007,height-.092,length+.017,.236,.188,'Rain','Fascia')
    f.b(length/2,.137,height-.171,length+.017,.028,.027,'Zinc','Drip lip')
    f.b(length/2,.127,height-.006,length+.012,.046,.021,'Pewter','Top fold')
    f.b(length/2,-.005,.102,length+.01,.114,.201,'Graphite','Shoe')
    f.b(length/2,-.031,.227,length+.013,.117,.066,'Brushed','Thermal break')
    # Angled solar-control glazing and a dark louvred return.
    if cap:
        f.b(length/2,.016,height/2,length,.143,height-.176,'Chief','Screen')
        h=height-.481
        for j in range(36):
            f.b(length/2,.102,.301+j*h/36,length-.066,.093,.024,'Graphite','Acoustic louvre')
        for d in (.103,length-.064):
            f.b(d,-.041,height/2,.067,.174,height-.164,'Frame','Casing')
        f.b(length/2,-.104,1.789,length-.122,.087,3.245,'Oak','Window seat lining')
    else:
        for j in range(count):
            a=length*j/count;b=length*(j+1)/count
            f.b((a+b)*.5,-.041,(height+.057)/2,b-a-.051,.031,height-.44,'BlueGreyG','Angled glass')
            f.b((a+b)*.5,.006,height-.321,b-a-.021,.141,.195,'Chief','Obscured infill')
            f.b((a+b)*.5,-.05,height-.452,b-a-.059,.161,.081,'Matte','Curtain head')
            f.b((a+b)*.5,-.117,1.059,b-a-.014,.068,.052,'Frame','Inside rail')
            f.b((a+b)*.5,.021,height-.747,b-a-.051,.112,.089,'Matte','Clerestory transom')
        for j in range(count+1):
            a=length*j/count
            f.b(a,-.078,height/2,.065,.194,height-.179,'Matte','Thermal upright')
            f.b(a,.042,height/2,.052,.056,height-.241,'Zinc','External clip cap')
            for l in (.314,2.731,height-.519):
                f.b(a,.067,l,.059,.017,.071,'Frame','Corner clamp')
    f.b(.004,-.014,height/2,.118,.152,height-.151,'Deep','Folded corner')

def eaves():
    grp('04 Fourth floor / Folded plan and projecting eaves')
    a=(21.727,84.975)
    fold(a,(CORNERS[0][0],VALLEY),2)
    for i,p in enumerate(CORNERS):
        x,y=p
        end=CORNERS[i+1][0] if i<6 else 46.559
        q=(end,VALLEY)
        fold((x,VALLEY),p,1,True)
        fold(p,q,3 if i<6 else 2)
    # Solid returns tie the new glazing to the retained flank walls.
    for u,lo in ((a[0],a[1]),(46.559,VALLEY)):
        wall(u-.111,u+.111,83.981,lo+.012,L[3],VERGE-.046,'Fossil','Pavilion return')
        wall(u-.126,u+.126,83.975,lo+.035,VERGE-.14,VERGE,'Zinc','Parapet close')
    wall(21.656,46.649,83.963,84.114,22.057,VERGE-.03,'Rain','Back of the eaves')
    box(34.141,84.05,VERGE-.018,25.12,.293,.081,'Zinc','Eaves closure')
    box(34.174,83.931,22.51,25.052,.104,.121,'Pewter','Gutter')
    for j in range(14):
        u=21.893+j*1.904
        box(u,84.109,(22.202+VERGE-.06)/2,.046,.027,VERGE-.06-22.202,'Zinc','Standing seam')
    # A few diffuser strips belong under the canopy, outside the rooflight.
    for i,p in enumerate(CORNERS):
        x,y=p
        u=x+(1.323 if i<6 else .444)
        box(u,84.528,(22.268+VERGE-.145)/2,.036,.03,VERGE-.145-22.268,'Matte','Drop')
        box(u,84.528,22.252,1.374,.061,.066,'Frame','Suspended linear')
        box(u,84.528,22.216,1.338,.044,.014,'Fresh','Opal diffuser')

def curb():
    grp('05 Lantern / Oak head, dark extract and reveals')
    # The high, timber-lined face above the terrace bridge.
    z0=22.056;z1=H0-.14
    mid=(X0+X1)/2;w=X1-X0
    for yy,high,sign in ((Y0,z1,1),(Y1,H1-.121,-1)):
        h=high-z0
        y=yy-.112*sign
        box(mid,y,(high+z0)/2,w+.364,.207,h,'Clay','Concrete lantern kerb')
        box(mid,y+.115*sign,(high+z0)/2,w+.07,.026,h,'Umber','Oak backing')
        n=53
        for j in range(n):
            x=X0+(j+.5)*w/n
            mat=('Sawn','Maple','Flax','Flax','Crown','Flax','Maple')[(17*j+j//4)%7]
            box(x,yy+.038*sign,z0+h/2,w/n-.006,.071,h-.066,mat,'Bookmatched veneer')
            # Alternating sapwood strips make the scale legible in high light.
            if j%3!=1:
                box(x+.018,yy+.074*sign,z0+h/2,.022,.003,h-.133,'Sawn'if j%3 else 'Maple','Sapwood')
        for a in (z0+.031,high-.03):
            box(mid,yy+.095*sign,a,w+.08,.078,.063,'Manganese','Reveal')
        box(mid,yy+.066*sign,z0-.109,w,.121,.196,'Cast','Polished head')
        box(mid,yy+.111*sign,z0-.197,w-.092,.031,.018,'Tape','Slit of light')
        # External standing seams and top flashing on each weather face.
        box(mid,yy-.233*sign,(high+z0)/2,w+.194,.055,h,'Zinc','Standing seam panel')
        for j in range(22):
            box(X0+w*j/21,yy-.277*sign,z0+h/2,.029,.042,h,'Rain','Seam')
        box(mid,yy-.054*sign,high+.025,w+.448,.591,.064,'Graphite','Outer kerb flashing')
    # Parallel roof cheeks are sloping prisms. The two internal sides have
    # different finishes as in the architects’ fourth-floor photograph.
    for i,x in enumerate((X0,X1)):
        s=1 if i==0 else -1
        u=x-s*.106
        panel(u-.121,u+.121,Y0-.056,Y1+.052,z0,z0,H0-.087,H1-.087,'Fossil','Side kerb')
        panel(u-.023-s*.14,u+.023-s*.14,Y0,Y1,z0+.231,z0+.231,H0-.083,H1-.083,'Zinc','Side sheet')
        bar((x-.077*s,Y0,H0-.081),(x-.077*s,Y1,H1-.081),.507,.074,'Zinc','Sloping capping')
        bar((x+.074*s,Y0,z0-.103),(x+.074*s,Y1,z0-.103),.126,.157,'Cast','Lining return')
        box(x+.122*s,69.6,z0-.176,.022,8.901,.018,'Glow','Cove')
        m='Deep'if not i else 'Umber'
        panel(x+.023*s-.009,x+.023*s+.009,Y0+.052,Y1-.052,z0,z0,z(Y0+.052)-.127,z(Y1-.052)-.127,m,'Plenum')
    # Fine, dark acoustic fins in the right-hand extract screen.
    for j in range(161):
        y=Y0+.088+j*(Y1-Y0-.176)/160
        h=z(y)-z0-.174
        box(X0+.063,y,z0+h/2,.066,.024,h,'Matte'if j%5 else 'Manganese','Vertical blade')
    for j in range(7):
        y=Y0+.071+j*(Y1-Y0-.142)/6
        h=z(y)-z0-.136
        box(X0+.109,y,z0+h/2,.123,.064,h,'Frame','Mullion')
        box(X0+.174,y,z0+h/2,.021,.045,h,'Pewter','Nickel trim')
    for zz in (z0+.037,z0+1.102):
        box(X0+.108,69.60,zz,.104,8.932,.068,'Frame','Louvre transom')
    for j in range(36):
        y=Y0+.125+j*.25
        panel(X1-.084,X1-.026,y-.122,y+.122,z0+.023,z0+.023,z(y-.122)-.149,z(y+.122)-.149,
              ('Flax','Maple','Oak','Crown','Flax')[j%5],'Side veneer')

def lantern():
    # Roof beam depth, outstand and steel shoes are separately articulated.
    grp('05 Lantern / Sloping reinforced beams and glazing bars')
    xs=[X0+(X1-X0)*j/5 for j in range(6)]
    ys=[Y0+(Y1-Y0)*j/5 for j in range(6)]
    for j,x in enumerate(xs):
        a,b=(Y0-.079,Y1+.079)
        bar((x,a,z(a)-.468),(x,b,z(b)-.468),.195,.652,'Cast','Light beam')
        for s in (-1,1):
            u=x+s*.095
            bar((u,a,z(a)-.763),(u,b,z(b)-.763),.018,.031,'Milk','Eased beam edge')
            bar((u,a,z(a)-.249),(u,b,z(b)-.249),.017,.161,'Joint','Steel shoe')
        bar((x,a,z(a)-.123),(x,b,z(b)-.123),.136,.164,'Graphite','Thermally broken sill')
        bar((x,a,z(a)-.037),(x,b,z(b)-.037),.147,.039,'Seal','Neoprene gasket')
        bar((x,a,z(a)+.022),(x,b,z(b)+.022),.111,.063,'Zinc','Snap cap')
        for q in range(5):
            y=(ys[q]+ys[q+1])/2
            box(x,y,z(y)+.065,.041,.041,.027,'Silver','Mullion bolt')
        for v in (Y0+.057,Y1-.057):
            h=z(v)
            box(x,v,h-.677,.26,.209,.336,'Fossil','Beam seat')
            box(x,v,h-.854,.238,.154,.028,'Manganese','Bearing pad')
            for s in (-1,1):
                rod((x+s*.085,v-.113,h-.699),(x+s*.085,v+.113,h-.699),.018,'Pewter','Dowel',9)
    for j,y in enumerate(ys):
        z0=z(y)
        box(38.14,y,z0-.144,12.11,.092,.167,'Frame','Rooflight transom')
        box(38.14,y,z0-.042,12.11,.11,.046,'Chief','Transom gasket')
        box(38.14,y,z0+.018,12.11,.084,.069,'Graphite','Rooflight cap')
        if j==5:break
        for i in range(5):
            a=xs[i]+.054;b=xs[i+1]-.054
            l=y+.044;r=ys[j+1]-.044
            panel(a,b,l,r,z(l)-.039,z(r)-.039,z(l)+.007,z(r)+.007,
                  'LowIron' if (i+j)%4 else 'Neutral','Laminated rooflight')
    # Hopper on outside of the low eaves, so the gutter falls away
    # from the interior rather than appearing to float beneath the roof.
    box(38.14,74.533,H1-.202,12.632,.34,.097,'Rain','Collection gutter')
    for v in (74.364,74.69):
        box(38.14,v,H1-.153,12.622,.03,.17,'Zinc','Gutter upstand')
    for x in (32.181,44.083):
        cyl(x,74.548,(22.363+H1-.202)/2,.063,H1-.202-22.363,'Zinc','Gutter spout')
        cyl(x,74.549,22.429,.111,.119,'Zinc','Flashed foot')

def roofscape():
    grp('05 Lantern / Photovoltaic field')
    # Continue the existing, smaller field over the terrace wing. Array
    # count and local layout are an interpretation of the roof section.
    for i in range(10):
        for j in range(3):
            x=23.88+2.226*i;y=76.631+j*2.071
            for s in (-1,1):
                box(x+s*.792,y,22.625,.061,1.82,.056,'Pewter','PV rail')
                box(x+s*.792,y+.678,22.694,.068,.081,.533,'Graphite','High stand')
                box(x+s*.792,y-.721,22.517,.068,.081,.286,'Graphite','Low stand')
            box(x,y,22.811,2.18,1.944,.063,'Rain','Photovoltaic frame',(.187,0,0))
            for q in range(3):
                box(x+(q-1)*.702,y-.011,22.847,.686,1.90,.031,'DarkBlue','PV cell',(.187,0,0))

def build():
    eaves();curb();lantern();roofscape()

