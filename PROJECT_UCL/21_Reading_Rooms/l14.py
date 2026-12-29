"""South Junction, lower ground. Public route to four archival study desks.
Local metre model, 2016 opening photograph and later public guided tour.
Each view of the stepped route is reconstructed, never a cutout reference.
"""
import random
from rrcraft import *
from campus_api import camera,route,area

TITLE='Special Collections • South Junction'
ZH='特藏阅览室 · 威尔金斯楼南连接楼'
ADDRESS='South Junction, Wilkins Building, Gower Street, London WC1E 6BT'
LONLAT=(-.1330394,51.5243051)
DATUM='Lower-ground corridor at the reading-room arch. Local +Y points through the arch.'
PALETTE={}
STYLE={}
def finish_pack(kind,**table):
    for k,c in table.items():
        PALETTE['r'+k]=c;STYLE['r'+k]=kind
finish_pack('plaster',Lime='e3dfd1',Cream='f6efde',White='f1f2ee',Soffit='e3e6ed',Ivory='ece8da')
finish_pack('stone',Stock='a47e58',Stock2='bc9368',Stock3='987450',Stock4='d5b58b',Stock5='816956',
            Mortar='baad96',Portland='dacbb3',Sill='ccc0ac',Court='766456',Grain='c1bdaa',Weather='b6ad99')
finish_pack('wood',Oak='c79b69',OakCut='d5ad7a',Pale='e1be86',Sapele='654535',Walnut='523023',
            Quirk='996643',Lining='f2eddc',Dark='3e2821',Teak='754934',Desk='cba779')
finish_pack('paint',Crow='222529',Door='1b1c20',Slate='45464a',Carbon='181f25',Rail='7b3932',
            Frame='ebe9e5',Teal='367e93',Peach='deb194',Bluestone='445c74',Pipe='dad9d3',
            Rose='b25d54',Snow='f4f3eb',Tan='c4a077',Apron='c4bda1')
finish_pack('metal',Alu='bec0bf',Silver='ced2da',Steel='898988',Brown='9f8656',Gold='caa86e',
            Satin='b8945c',Antique='916b38',Roof='575b5c',Nickel='b3aca2')
finish_pack('paper',Book='9a7e65',Onion='e8d2aa',CreamLeaf='ebdfb8',Parchment='d5b888',Paper='f8f3df',
            Indigo='142f44',Ink='3b382f',Blue='869daf',Vermilion='ac4831',Earth='87543d',
            Olive='808357',Moss='50664a',Cedar='2d5545',Egg='c6845a',Halftone='848a86',
            Box='aba99d',BoxLid='cbc6b5',Ochre='e1bb5b',Buff='b89263',Card='c5ab84')
finish_pack('fabric',Hide='222733',Pad='303641',Thread='775f4d',Roll='a5a69a',Blind='dcdcd4',
            Cord='bebcae',Felt='6d7d80',Tie='eee8c7',Bookcloth='556c66')
finish_pack('plastic',Button='434652',Black='111419',Spine='3c525d',Sea='4b8072')
finish_pack('rubber',Mat='483e34',Rubber='222329')
finish_pack('glass',Glaze='e0eef2',GlazeBlue='bed5df')
finish_pack('frost',Slip='d2d9e1')
finish_pack('tile',Tile0='ac8156',Tile1='b0875c',Tile2='b0885f',Tile3='ae885f',Tile4='b88961',Edge='774d30')
finish_pack('carpet',Rug='757471')
finish_pack(('light',3.2),Opal='ffe6c0',Fitting='edf2ff')
finish_pack(('light',1.45),DeskLED='fff4dc')
finish_pack(('screen',.7),Cyan='83ccdd',Ecru='e0d4a6',BlueLED='92b6dd')
STYLE['rSilver']=('metal',.254)
STYLE['rAlu']=('metal',.329)
STYLE['rPad']=('fabric',.586)
STYLE['rHide']=('fabric',.412)
STYLE['rCrow']=('paint',.33)
STYLE['rDoor']=('paint',.318)
STYLE['rSapele']=('wood',.262)
STYLE['rGlass'] = ('glass',.077)

G='L14 / '
OPEN_X=-9.185
H=3.145
W=3.65
END=7.53
C1=-9.99
C2=-7.96
C3=-5.42
DEPTH=1.24
EXPOSURE=-.06
SPEED=.986
ROUTE1='L14 • Malet Place to the arch'
ROUTE2='L14 • Book support and lightwell'
LOOK_END={ROUTE1:(.03,.35,1.525),ROUTE2:(1.69,7.44,1.84)}
CUT={ROUTE1:.36, ROUTE2:.154}


def room_box(name,x0,x1,y0,y1,z0,z1,mat,b=0):
    box(name,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),mat,bevel=b)


def uplight(n,x,y,z,w,d,watts,tint,target=None):
    area(n,(x,y,z),watts,w,d,target,tint)


def perimeters():
    group(G+'01 South Junction / Street stock and stone')
    # Opening cut through the entire external wall. The guiding photograph
    # shows gold stock stretcher courses, a light reveal and a vertical pipe.
    rng=random.Random(15235)
    p=OPEN_X
    room_box('Brick field',p-3.1,p+3.15,C1-.17,C1+.12,2.96,4.7,'rMortar')
    for sign in (-1,1):
        room_box('Wall return',p+sign*.82,p+sign*3.13,C1-.17,C1+.12,0,3.002,'rMortar')
        box('Stone jamb',(p+sign*.891,C1-.074,1.489),(.16,.425,2.978),'rPortland',bevel=.006)
        box('Limestone plinth',(p+sign*1.963,C1-.242,.12),(2.144,.118,.215),'rPortland',bevel=.008)
    for row in range(60):
        z=.234+.074*row
        for i in range(-15,16):
            x=p+(.5*(row%2)+i)*.222
            a,b=max(p-3.114,x-.107),min(p+3.114,x+.107)
            if row<40:
                if x>p:a=max(a,p+.972)
                else:b=min(b,p-.972)
            if b-a>.008:
                room_box('London stock',a,b,C1-.193-rng.uniform(.001,.006),C1-.166,z-.031,z+.031,
                         rng.choice(['rStock','rStock2','rStock3','rStock4','rStock','rStock3','rStock5']),.0025)
    box('Lintel',(p,C1-.094,3.006),(2.017,.397,.167),'rPortland',bevel=.006)
    box('Soffit',(p,C1-1.68,3.58),(6.22,3.293,.213),'rPortland')
    for i in range(4):
        z=.179+i*1.09
        cyl('Black rainwater pipe',(p-2.471,C1-.318,z+.486),.062,1.111,'rCrow')
        cyl('Cast collar',(p-2.471,C1-.318,z+.984),.086,.118,'rSlate')
        box('Wall foot',(p-2.471,C1-.24,z+.978),(.226,.078,.091),'rSlate',bevel=.012)
        for j in (-1,1):beam('Stud',(p-2.471+j*.095,C1-.295,z+.986),(p-2.471+j*.095,C1-.33,z+.986),.009,'rSilver')
    for i in range(11):
        for j in range(5):
            box('Paving',(p+(i-5)*.596,C1-.558-.744*j,-.049),(.592,.74,.094),'rGrain' if i%3 else 'rWeather',bevel=.002)
    box('Night threshold',(p,C1-.165,-.013),(1.68,.39,.03),'rAlu',bevel=.004)
    box('Building marker',(p+1.392,C1-.227,1.505),(.571,.052,.81),'rCarbon',bevel=.006)
    file_card('Wilkins Building',p+1.357,C1-.256,1.751,.044,'rSnow')
    file_card('South Junction',p+1.376,C1-.256,1.684,.067,'rSnow')
    file_card('UCL',p+1.531,C1-.256,1.151,.112,'rSnow')
    uplight('Open arcade',p,C1-2.94,2.698,3.627,2.403,105,(.69,.824,1),(p,C1,1.21))
    group(G+'01 South Junction / Public approach')
    for side in (-1,1):
        box('Vestibule wall',(p+side*1.644,(C1+C3)*.5,1.611),(.215,C3-C1,3.222),'rCream')
        box('Kickboard',(p+side*1.524,(C1+C3)*.5,.062),(.037,C3-C1,.124),'rOak')
    room_box('Coffered lid',p-1.588,p+1.588,C1,C3,3.151,3.35,'rLime')
    room_box('Stone lobby',p-1.614,p+1.614,C1,C3,-.086,0,'rTile2')
    box('Walk off mat',(p,C1+.562,.007),(1.643,1.034,.014),'rMat',bevel=.003)
    for q in range(23):
        box('Recessed mat rib',(p,C1+.061+q*.044,.014),(1.626,.006,.003),'rDark')
    for y in (C1+1.022,C2+1.417):
        plate('Bulkhead',(p,y,3.098),(.489,.26,.071),.025,'rWhite',.006)
        plate('Glass',(p,y,3.061),(.443,.229,.028),.025,'rOpal',.002)
        uplight('Amber at the entrance',p,y,3.016,.72,.5,17,(1,.83,.65))


def hinge_leaf(typ,width,glazed=True,oaks=True):
    # Hinge located at the local x origin. Single body opened in either direction.
    with prototype('L14 '+typ):
        wood='rTeak' if oaks else 'rDoor'
        w=width;lo=.952 if glazed else 1.285;hi=1.978 if glazed else 1.626
        def block(lbl,a,b,z,Z,m=wood,d=.047):
            room_box(lbl,a,b,-d/2,d/2,z,Z,m,.003)
        block('Head rail',0,w,hi,2.118)
        block('Mullion',0,.077,lo,hi);block('Stile',w-.097,w,lo,hi)
        if glazed:
            block('Midrail',0,w,.806,lo)
            block('Bottom rail',0,w,.011,.155)
            for x in (0,(w-.061)/2,w-.079):
                block('Lower muntin',x,x+.076,.155,.806)
            for a,b in ((.072,w/2-.025),(w/2+.038,w-.067)):
                block('Inset panel',a,b,.151,.817,'rSapele',.029)
                block('Oak raised panel',a+.021,b-.021,.179,.78,'rTeak',.034)
            block('Glass',.077,w-.097,lo,hi,'rGlaze',.009)
            for z in (1.275,1.609):block('Glazing bar',.077,w-.097,z,z+.022,d=.036)
            block('Vertical bar',w*.5-.012,w*.5+.009,lo,hi,d=.034)
        else:
            block('Kick field',0,w,.012,lo)
            block('Return',.077,w*.5-.054,lo,hi)
            block('Edge',w*.5+.054,w-.097,lo,hi)
            block('Cast glass',w*.5-.054,w*.5+.054,lo,hi,'rSlip',.016)
            box('Slim beading',(w*.5,0,lo-.002),(.146,.071,.019),'rBlack',bevel=.003)
            for side in (-1,1):
                box('Brass door plate',(w*.5,side*.026,.091),(w-.049,.009,.117),'rBrown')
                box('Closer',(w*.218,side*.027,2.052),(.218,.02,.038),'rBrown')
                beam('Blue enamel button',(w-.153,side*.021,1.754),(w-.153,side*.037,1.754),.045,'rBlue',24)
        for sy in (-1,1):
            for z in (.984,1.213):
                beam('Grip collars',(w-.076,sy*.025,z),(w-.076,sy*.081,z),.014,'rSatin',12)
            beam('Brass pull',(w-.076,sy*.081,.971),(w-.076,sy*.081,1.226),.014,'rGold',16)
        for z in (.225,1.064,1.924):cyl('Butt hinge',(0,.022,z),.009,.099,'rSilver',12)


def oak_doors():
    group(G+'01 South Junction / Arch-headed entrance doors')
    p=OPEN_X
    hinge_leaf('Inner leaves',.742)
    hinge_leaf('Street leaves',.745,True)
    for i,y in enumerate((C1,C2,C3)):
        w=.76 if not i else 1.322
        if i:
            for s in (-1,1):
                room_box('Plaster jamb',p+s*w,p+s*1.562,y-.118,y+.118,0,H,'rCream')
                box('Wall dado',(p+s*1.446,y-.128,.061),(.234,.032,.122),'rOak',bevel=.006)
                for x in (.787,w-.021):
                    box('Sidelight post',(p+s*x,y,1.11),(.069,.091,2.194),'rSapele',bevel=.004)
                box('Sidelight plinth',(p+s*1.051,y,.468),(.465,.079,.936),'rTeak',bevel=.006)
                box('Sidelight relief',(p+s*1.051,y-.043,.459),(.367,.025,.696),'rSapele',bevel=.013)
                box('Glazing',(p+s*1.051,y,1.526),(.465,.014,1.182),'rGlaze')
                for z in (1.265,1.626,2.058):box('Rail',(p+s*1.051,y,z),(.475,.062,.031),'rSapele')
                box('Glazing post',(p+s*1.051,y,1.52),(.024,.048,1.173),'rTeak')
            spandrel('Plaster arch',p,y,2.358,w,.431,H,.231,'rCream')
            arch('Door head',p,y,2.358,w-.071,.365,.068,.14,'rSapele')
            pts=[(p-w,2.161),(p+w,2.161)]+[(p+w*cos(pi*j/29),2.358+.37*sin(pi*j/29))for j in range(30)]
            shape_xz('Fanlight',pts,y,.019,'rGlaze')
            for x in (-.809,-.42,-.291,.291,.42,.809):
                z=2.353+.367*sqrt(1-(x/w)**2)
                box('Fine fanlight divisions',(p+x,y,(2.17+z)*.5),(.041 if abs(x)>.6 else .021,.081,z-2.17),'rTeak')
        else:
            for s in (-1,1):
                box('Frame',(p+s*.776,y,1.422),(.071,.134,2.844),'rSapele')
            box('Outer transom',(p,y,2.511),(1.514,.017,.68),'rGlaze')
            box('Outer casing',(p,y,2.875),(1.567,.14,.09),'rDark')
            for x in (-.349,.349):
                box('Transom stile',(p+x,y,2.498),(.042,.115,.663),'rTeak')
        box('Door stop',(p,y,2.14),(2*w,.119,.086),'rDark',bevel=.009)
        proto='L14 Street leaves' if not i else 'L14 Inner leaves'
        # The routes follow photographed entrances. Panels opened for this reconstruction.
        instance(proto,(p-.748,y,0),radians(94))
        instance(proto,(p+.748,y,0),radians(86))
    for s in (-1,1):
        box('Sign tray',(p+s*1.455,C2-.142,1.526),(.194,.027,.297),'rCrow',bevel=.003)
        box('Paper',(p+s*1.455,C2-.164,1.518),(.17,.009,.201),'rPaper')


def concourse():
    group(G+'02 Lower corridor / Cream piers and tile joints')
    xmin,xmax=-11.042,5.823
    # Main corridor floor, lamp pairs and cross beams, behind the camera in the door portrait.
    room_box('Brown joint bed',xmin-.07,xmax+.08,C3,.06,-.107,-.014,'rEdge')
    rng=random.Random(41)
    for i in range(28):
        for j in range(9):
            box('Oxide floor',(xmin+.302+i*.604,C3+.302+j*.604,-.01),(.602,.602,.0198),'rTile'+str(rng.randrange(5)),bevel=.0015)
    room_box('Main ceiling',xmin,xmax,C3,.06,H,H+.19,'rLime')
    for x in (xmin,xmax):
        room_box('Wall at end',x-.085,x+.085,C3,0,0,H,'rCream')
        box('Skirting',(x+(.094 if x<0 else -.094),-2.71,.067),(.033,5.42,.134),'rOak',bevel=.009)
        for y in (-3.83,-2.18):
            box('Projecting masonry',(x,y,1.542),(.377,.199,3.16),'rIvory')
    for a,b in ((xmin,-.942),(.942,xmax)):
        room_box('North wall',a,b,.012,.23,0,H,'rCream')
        box('High skirting',((a+b)/2,-.009,.061),(b-a,.035,.122),'rOak',bevel=.004)
    for a,b in ((xmin,OPEN_X-1.514),(OPEN_X+1.514,xmax)):
        room_box('South wall',a,b,C3-.17,C3+.004,.0,H,'rLime')
        box('Oak skirting',((a+b)/2,C3+.017,.075),(b-a,.049,.149),'rOak')
    for j,x in enumerate((-10.78,-7.528,-4.347,-2.025,2.043,5.234)):
        box('Deep concrete ties',(x,-2.702,H-.16),(.272,5.424,.33),'rCream',bevel=.013)
        box('Beam band',(x,-2.702,H-.34),(.31,5.424,.036),'rIvory',bevel=.003)
        for y in (-.882,-4.226):
            xx=x+.292 if x<4.65 else x-.531
            cyl('Rose',(xx,y,3.116),.075,.041,'rGold')
            cyl('Pendant',(xx,y,2.993),.007,.255,'rAlu',12)
            sphere('Etched globe',(xx,y,2.813),(.127,.127,.126),'rOpal',24,16)
            # A small area light immediately under the opal globe.
            uplight('Gallery globe',xx,y,2.656,.462,.46,6.8,(1,.805,.567))
    for x in (-7.3,-1.102,2.05,5.147):
        box('Shallow jamb',(x,C3+.142,1.488),(.317,.308,2.98),'rCream')
    for x in (-6.626,2.616,4.844):
        box('Relief pier',(x,-.082,1.494),(.29,.191,2.981),'rIvory')
    # Side ramp rising towards the far end, physical X-struts and a thin double handrail.
    group(G+'02 Lower corridor / Painted diagonal rails')
    x0,x1=-6.95,-.74
    y0=-3.872
    def z(x):return .15*(x-x0)/(x1-x0)
    shape_xz('Ramp',[(x0,-.02),(x1,-.02),(x1,.15),(x0,.002)],-4.663,1.524,'rTile1')
    room_box('Upper path',x1,5.742,-5.4,y0-.025,-.006,.15,'rTile1')
    for i in range(6):
        a=x0+(x1-x0)*i/6;b=x0+(x1-x0)*(i+1)/6
        beam('Top oak cap',(a,y0,z(a)+.903),(b,y0,z(b)+.903),.026,'rDark',12)
        beam('Forged top cord',(a,y0,z(a)+.833),(b,y0,z(b)+.833),.012,'rRail')
        beam('Bottom cord',(a,y0,z(a)+.167),(b,y0,z(b)+.167),.011,'rRail')
        for x in (a+.023,b-.023):
            box('Cast post',(x,y0,z(x)+.448),(.031,.041,.894),'rRail',bevel=.005)
            box('Foot',(x,y0,z(x)+.026),(.055,.083,.057),'rSlate')
        for side in (-1,1):
            beam('Pressed cross',(a+.028,y0,z(a)+(.14 if side<0 else .837)),
                 (b-.024,y0,z(b)+(.839 if side<0 else .14)),.023,'rRail',6)
        beam('Button',((a+b)*.5,y0-.042,z((a+b)*.5)+.481),((a+b)*.5,y0+.04,z((a+b)*.5)+.481),.034,'rRail',12)
        box('Stone upstand',((a+b)/2,y0-.026,z((a+b)/2)+.061),
            (b-a,.102,.12),'rSill',(0,-atan2(.15,x1-x0),0),.004)
    for x in (-.114,3.933):
        box('Shut leaf',(x,C3+.026,1.249),(1.08,.062,2.198),'rDark')
        box('Applied glazing',(x,C3+.069,1.592),(.298,.013,.816),'rBluestone')
        for j in range(3):
            box('Crosspiece',(x,C3+.085,1.322+j*.257),(.322,.02,.028),'rDark')
        box('Push rail',(x-.32,C3+.094,1.201),(.026,.055,.356),'rSilver')
    group(G+'02 Lower corridor / Hot drinks and reading notices')
    for i,w in enumerate((.971,1.104,.934)):
        x=(-5.737,-4.586,-3.44)[i]
        box('Machine enclosure',(x,-.461,.974),(w,.894,1.886),'rSlate' if i==1 else 'rCrow',bevel=.021)
        box('Machine kick',(x,-.493,.066),(w-.049,.754,.117),'rCarbon')
        box('Back panel',(x,-.911,1.1),(w-.063,.032,1.215),'rBlack',bevel=.006)
        for s in (-1,1):box('Band',(x+s*(w/2-.03),-.94,1.129),(.028,.037,1.579),'rAlu')
        if i<2:
            for tier in range(5):
                z0=.565+tier*.218
                for j in range(6):
                    xx=x-.35+j*.138
                    cyl('Cans',(xx,-.975,z0+.074),.052,.146,rng.choice(('rEgg','rBlue','rOlive','rEarth','rCreamLeaf')),12)
                    cyl('Ring pull',(xx,-.975,z0+.146),.05,.006,'rSilver',12)
                    box('Small label',(xx,-1.031,z0-.014),(.102,.003,.02),'rPaper')
                box('Tray',(x,-.987,z0-.014),(w-.094,.172,.028),'rSilver',bevel=.005)
            box('Cooler glass',(x,-1.079,1.091),(w-.086,.009,1.251),'rGlazeBlue')
            box('Low energy strip',(x,-1.069,1.694),(w-.077,.032,.024),'rOpal')
        else:
            box('Screen',(x,-.943,1.389),(.33,.021,.226),'rCyan',bevel=.009)
            for j in range(3):
                for k in range(3):
                    box('Drink choice',(x-.099+j*.096,-.958,1.323+.064*k),(.076,.012,.041),'rBlueLED' if k==1 else 'rSnow')
            box('Hot drinks hatch',(x,-.959,.896),(.36,.046,.35),'rSlate',bevel=.017)
            box('Drip tray',(x,-1.029,.719),(.431,.266,.032),'rSilver',bevel=.006)
            file_card('coffee',x,-.949,1.793,.126,'rSnow')
        box('Button',(x+w*.36,-.963,.407),(.092,.077,.062),'rSatin',bevel=.01)
    # Three historical prints on the end wall, geometry only.
    for j in range(3):
        y=-1.13-1.553*j
        box('Picture rail',(5.703,y,1.448),(.078,1.013,.799),'rDark',bevel=.011)
        box('Off-white mount',(5.654,y,1.448),(.022,.934,.725),'rPaper')
        box('Screen print',(5.639,y,1.445),(.019,.83,.587),('rBlue','rBuff','rWhite')[j])
        for k in range(14):
            box('Library elevation',(5.625,y-.383+k*.056,1.45),(.005,.031,.317-.052*cos(.67*k)),'rInk' if j==2 else 'rIndigo',bevel=.001)
        for k in (-1,1):
            box('Engraved border',(5.621,y,1.45+.211*k),(.006,.794,.023),'rIndigo')
    uplight('Down the corridor',5.477,-1.12,2.17,.82,1.61,29,(.82,.913,1),(1,-1.42,1.14))
    box('Noticeboard',(-9.16,-.028,1.494),(1.186,.079,.925),'rDark',bevel=.017)
    box('Felt',(-9.16,-.074,1.494),(1.114,.017,.852),'rFelt')
    for i in range(3):
        for j in range(2):
            x=-9.52+i*.346;z=1.302+j*.362
            box('Flier',(x,-.089,z),(.232,.008,.309),'rPaper',rot=(0,rng.uniform(-.088,.088),0))
            box('Graphic',(x,-.094,z+.047),(.187,.004,.127),rng.choice(['rTeal','rOchre','rRose','rIndigo','rMoss']))
            for q in range(3):box('Times',(x,-.095,z-.037-.022*q),(.177-q*.011,.005,.009),'rInk')


def medallion(cx,y,cz,r):
    def point(theta,rr):
        return cx+rr*r*cos(theta),cz+rr*r*sin(theta)
    def med(name,shape,col,index):
        shape_xz(name,[point(t,d)for t,d in shape],y-index*.00057,.00044,col)
    for k in range(24):
        theta=tau*k/24
        med('Compass annulus',[(theta,.57),(theta+.261,.57),(theta+.261,.96),(theta,.96)],
            'rOnion' if k%2 else 'rParchment',0)
        for rr in (.522,.578,.83,.915,.978):
            med('Printed concentric line',[(theta,rr),(theta+.264,rr),(theta+.264,rr+.011),(theta,rr+.011)],'rEarth',2)
        for j in range(4):
            alpha=theta+.06545*j
            med('Radial division',[(alpha,.921),(alpha+.014,.921),(alpha+.014,.971),(alpha,.971)],'rInk',4)
    for k in range(16):
        t=tau*k/16
        length=.526 if k%2 else .809
        for side in (-1,1):
            med('Wind rose',[(t,.106),(t+side*.27,.22),(t,length)],
                ('rEarth' if k%4 else 'rVermilion')if side>0 else 'rCreamLeaf',4)
        med('Rose of winds',[(t,.016),(t+.39,.02),(t+.195,.194)],
            'rMoss' if k%2 else 'rCedar',6)
    beam('Printed centre',(cx,y-.007,cz),(cx,y-.009,cz),r*.041,'rVermilion',24)


def bird(cx,y,z,size):
    # Original diagram of a small long-tailed bird, assembled from coloured paper reliefs.
    def paint(pts,material,depth):
        shape_xz('Natural history vignette',[(cx+size*x,z+size*h)for x,h in pts],y-.00063*depth,.00047,material)
    def oval(x,h,w,d,a,co,b):
        paint([(x+w*cos(t)*cos(a)-d*sin(t)*sin(a),h+d*sin(t)*cos(a)+w*cos(t)*sin(a))for t in [j*tau/26 for j in range(26)]],co,b)
    for i in range(7):
        u=-.58+.138*i
        paint([(.4,-.42),(.13+u,-1.06),(.04+u,-.69),(.075+u,-.49)],'rOlive' if i%2 else 'rMoss',0)
    paint([(-.85,-.534),(-.71,-.436),(.91,-.212),(.834,-.325)],'rEarth',1)
    for n in range(3):
        alpha=-.383+.15*n
        paint([(-.242,-.46),(.39,-1.17),(.71+alpha,-2.24),(.556+alpha,-1.98),(.19,-1.031)],
              ('rTeal','rCedar','rVermilion')[n],n+2)
    oval(-.126,-.14,.48,.291,.847,'rMoss',5)
    oval(.045,-.206,.32,.192,.849,'rVermilion',6)
    oval(.04,.277,.254,.233,0,'rCedar',6)
    paint([(.219,.257),(.675,.308),(.212,.331)],'rInk',7)
    for i in range(8):
        f=i*.064
        oval(-.283+f*.246,-.35+.76*f,.448-.27*f,.077,.49+.784*f,
             ('rIndigo','rCedar','rTeal','rMoss')[i%4],10+i)
    oval(.121,.326,.053,.049,0,'rOchre',10)
    oval(.123,.327,.034,.037,0,'rInk',11)
    oval(.131,.336,.01,.012,0,'rPaper',12)


def threshold():
    group(G+'03 Special Collections / Reading-room entrance')
    hinge_leaf('Reading leaf',.716,False,False)
    # Recessed arch and the rectangular dark door sit at different depths.
    spandrel('Outer arch',0,.122,2.121,.946,.841,H,.243,'rCream')
    arch('Plaster return',0,.19,2.138,.827,.721,.112,.253,'rLining')
    shape_xz('Recessed tympanum',[(-.842,2.101),(.842,2.101)]+[(.842*cos(pi*j/36),2.141+.725*sin(pi*j/36)) for j in range(37)],.279,.058,'rCream')
    for s in (-1,1):
        room_box('Arch leg',s*.838,s*.951,.032,.334,0,2.144,'rCream')
        room_box('Casing',s*.709,s*.841,.19,.319,0,2.127,'rDoor')
        box('Recessed lining',(s*.893,.119,1.066),(.118,.123,2.128),'rIvory')
    box('Frame',(0,.258,2.159),(1.613,.164,.085),'rCrow',bevel=.003)
    box('Threshold plate',(0,.244,.005),(1.544,.176,.012),'rGold')
    instance('L14 Reading leaf',(-.716,.244,.0),radians(92))
    instance('L14 Reading leaf',(.716,.244,.0),pi)
    box('Call point',(-.791,.123,1.32),(.108,.106,.237),'rDoor',bevel=.012)
    beam('Press here',(-.793,.072,1.339),(-.793,.05,1.339),.025,'rSilver',16)
    box('Surface conduit',(-.792,.13,.704),(.024,.036,1.094),'rFrame')
    for s in (-1,1):
        room_box('Entrance graphic',s*.949,s*1.756,-.033,.006,.125,3.116,'rPeach')
    spandrel('Graphic arch',0,-.012,2.128,.953,.844,3.104,.036,'rPeach')
    box('Turquoise identifier',(0,-.054,3.005),(3.511,.036,.278),'rTeal')
    file_card('UCL LIBRARY SERVICES',-.891,-.074,3.073,.057,'rSnow')
    file_card('Special Collections',-.445,-.075,2.948,.149,'rSnow')
    file_card('UCL',1.313,-.076,2.974,.231,'rSnow')
    medallion(-1.354,-.041,1.684,.399)
    for j,t in enumerate(('MARIS','NOTVS','ORIENS','OCCASVS')):
        file_card(t,-1.365,-.049,.716-j*.121,.053,'rInk')
    bird(1.402,-.041,1.878,.363)
    bird(1.33,-.041,2.495,.248)
    file_card('HISTORIA  NATVRALIS',1.353,-.055,.726,.047,'rEarth')
    file_card('2   •   17',1.353,-.055,.63,.036,'rEarth')
    uplight('Wall wash',-.06,-1.645,2.732,1.627,.45,24.8,(1,.927,.883),(0,0,1.54))


def reading_room():
    group(G+'04 Reading room / High windows, wells and roller blinds')
    # The visible window bay is repeated for the inferred second table. Spaces
    # outside this public area (including the stores) have no reconstructed plan.
    room_box('Carpet bed',-W,W,0.,END,-.096,-.002,'rRug')
    box('Ceiling',(0,END*.5,3.225),(2*W+.24,END,.146),'rWhite')
    room_box('Wall under sill',-W,W,END,END+.446,0,1.542,'rWhite')
    room_box('Head',-W,W,END,END+.442,2.797,H+.048,'rWhite')
    room_box('Inner pier',-.674,.674,END,END+.431,1.541,2.799,'rWhite')
    box('Skirting',(0,END-.017,.056),(2*W,.027,.116),'rFrame')
    for s in (-1,1):
        x=1.706*s
        room_box('Outer jamb',2.741*s,W*s,END,END+.43,1.54,2.797,'rWhite')
        box('Side wall',((W+.078)*s,END*.5,1.587),(.163,END,3.181),'rWhite')
        box('Applied base',(s*(W-.015),END*.5,.059),(.039,END,.118),'rFrame')
        box('Shallow column',(s*(W-.101),END-1.053,1.572),(.201,.24,3.144),'rWhite',bevel=.014)
        box('Sill',(x,END+.162,1.542),(2.166,.467,.039),'rSill',bevel=.006)
        for z in (1.584,2.737):
            box('Glazed frame',(x,END+.311,z),(2.096,.114,.074),'rFrame')
        for dx in (-.996,-.333,.333,.996):
            box('Slim upright',(x+dx,END+.323,2.155),(.042,.078,1.15),'rFrame')
        for j in range(3):
            box('Wired light',(x+(j-1)*.666,END+.333,2.155),(.636,.013,1.131),'rGlazeBlue')
        # Cool daylight is admitted through the real holes in the rear wall.
        uplight('Diffuse sky',x,END+.631,2.264,1.73,1.062,84,(.62,.792,1),(x*.94,END-2.4,1.258))
        beam('Roller',(x-1.027,END-.002,2.831),(x+1.027,END-.002,2.831),.037,'rAlu',20)
        ht=.27 if s==1 else .42
        box('Blind',(x,END+.014,2.824-ht/2),(2.039,.012,ht),'rBlind')
        box('Weighted bar',(x,END-.003,2.824-ht),(2.035,.022,.021),'rAlu',bevel=.003)
        for j,dx in enumerate((-.907,.891)):
            for side in (-1,1):
                xx=x+dx+.027*side
                bot=1.051+.117*j+.064*side
                beam('Blind cord',(xx,END-.052,2.779),(xx,END-.052,bot),.003,'rCord',6)
                turn('Oak weight',xx,END-.052,[(bot-.043,.009),(bot-.032,.019),(bot,.013),(bot+.008,.006)],'rOak',14)
        # Electric dado, individual plates and vertical metal conduit.
        box('Service rail',(s*(W-.05),END-1.069,1.041),(.096,2.143,.271),'rPipe',bevel=.005)
        for j in range(4):
            yy=END-.25-.539*j
            box('Panel joint',(s*(W-.099),yy,1.039),(.004,.004,.267),'rAlu')
        box('Conduit',(x+.239,END-.041,.467),(.064,.041,.934),'rPipe')
    # Light well with four pitched roof lights in the view from the desks.
    group(G+'04 Reading room / Surrounding masonry')
    for j in range(27):
        for i in range(29):
            x=-3.821+(i+(j%2)*.5)*.258
            box('Cool London stock',(x,END+2.14,1.324+.087*j),(.255,.111,.081),'rStock5' if (i+j*3)%7==0 else 'rCourt',bevel=.002)
    for j in (-1,1):
        for i in range(3):
            x=j*1.687+.576*(i-1)
            box('Basement roof light',(x,END+1.147,1.821),(.551,1.374,.035),'rGlazeBlue',(.487,0,0))
            box('Sheet zinc',(x,END+1.089,1.555),(.563,1.475,.05),'rRoof',(.487,0,0))
            box('Rib',(x-.278,END+1.147,1.827),(.044,1.396,.054),'rSteel',(.487,0,0))
        beam('Rail',(j*1.687-1.187,END+1.894,2.431),(j*1.687+1.187,END+1.894,2.431),.032,'rSlate',12)
        for k in range(10):
            x=j*1.687-1.16+.258*k
            cyl('Guard railing',(x,END+1.894,1.998),.013,.88,'rSlate',10)
        uplight('Sky well',j*1.687,END+1.209,3.147,2.046,1.08,97,(.47,.653,1))
    group(G+'04 Reading room / Under-desk power and louvres')
    box('White service spine',(0,END-.052,1.042),(W*2,.106,.272),'rPipe',bevel=.004)
    for j in range(11):
        x=-3.37+j*.674
        box('Panel edge',(x,END-.107,1.039),(.003,.009,.265),'rAlu')
        for d in (-1,1):
            beam('Flush stud',(x+.021,END-.109,1.042+d*.111),(x+.021,END-.115,1.042+d*.111),.003,'rSilver',8)
    for k in (-1,0,1):
        x=2.633*k
        box('Twin sockets',(x,END-.126,1.041),(.176,.031,.099),'rFrame',bevel=.004)
        for dx in (-.042,.042):
            for j in (-1,0,1):
                box('Socket',(x+dx+j*.013,END-.144,1.034 if j else 1.048),
                    (.007 if j else .004,.004,.004 if j else .008),'rCarbon')
    for x in (-1.716,1.716):
        for y in (1.61,4.025,6.673):
            box('Quiet ceiling troffer',(x,y,3.129),(.6,1.177,.051),'rFrame')
            box('Frosted lens',(x,y,3.098),(.533,1.085,.016),'rFitting')
            for j in range(14):
                box('Louvre blade',(x,y-.512+j*.079,3.083),(.534,.006,.028),'rAlu')
            uplight('Study troffer',x,y,3.041,.61,1.05,20,(.843,.913,1))


def furniture():
    with prototype('L14 • Mushroom lamp'):
        # Brushed disk shade, milled reveal and turned stem. Lamps land on the
        # centre band of the long table. No lighting planes or camera constraints.
        turn('Brushed foot',0,0,[(.001,.078),(.003,.082),(.006,.081),(.009,.034),(.012,.029),
            (.054,.021),(.068,.017),(.071,.014),(.076,.011)],'rSilver',40)
        cyl('Upright',(0,0,.247),.009,.361,'rAlu',24)
        turn('Hub',0,0,[(.413,.011),(.418,.018),(.423,.044),(.436,.047),(.442,.043)],'rSteel',40)
        turn('Shallow spun shade',0,0,[(.433,.217),(.437,.217),(.442,.211),(.451,.186),(.462,.144),
            (.472,.087),(.477,.023),(.477,.001),(.474,.001),(.474,.021),(.468,.087),(.459,.144),
            (.448,.186),(.437,.21),(.433,.213)],'rSilver',64,True)
        turn('Opal diffuser',0,0,[(.421,.073),(.427,.146),(.437,.191),(.439,.159),(.437,.027),(.431,.024)],
             'rDeskLED',44,True)
        torus('Rolled seam',(0,0,.434),.2154,.0025,'rAlu',56,8)
        for j in range(3):
            a=j*tau/3
            beam('Diffuser clips',(.041*cos(a),.041*sin(a),.43),(.198*cos(a),.198*sin(a),.434),.002,'rSilver')
    with prototype('L14 • Library chair'):
        for side in (-1,1):
            x=side*.234
            box('Foreleg',(x,-.183,.218),(.039,.038,.43),'rOak',bevel=.004)
            box('Stretcher',(x,.022,.386),(.032,.461,.072),'rOakCut',bevel=.004)
            box('Back upright',(x,.196,.429),(.038,.042,.858),'rOak',(-.098,0,0),.004)
            for y in (-.183,.154):cyl('Glide',(x,y,.006),.017,.012,'rRubber',12)
        box('Rail',(0,.233,.839),(.497,.043,.048),'rPale',bevel=.006)
        box('Rail',(0,.208,.566),(.451,.038,.04),'rOak',bevel=.003)
        box('Lower rail',(0,-.176,.39),(.46,.039,.074),'rOakCut',bevel=.004)
        plate('Seat',(0,.001,.441),(.448,.44,.055),.034,'rHide',.017)
        plate('Piping',(0,.001,.441),(.451,.443,.008),.033,'rPad',.002)
        # Upholstery panel gently curved across the back, closed edges.
        for side in (-1,1):
            face=[]
            for i in range(8):
                t=i/7.
                row=[]
                for j in range(18):
                    u=(j/17-.5)*.434
                    y=.206+.026*t-.025*(u/.217)**2+side*(.019+.012*sin(t*pi)*sin(j*pi/17))
                    row.append((u,y,.582+.234*t))
                face.append(row)
            if side>0:face.reverse()
            quad_patch('Leather',face,'rHide')
        for z,y in ((.587,.205),(.811,.231)):
            swoop('Piping',[(u,y-.019-.025*(u/.217)**2,z)for u in [(j/17-.5)*.434 for j in range(18)]],.003,'rPad')
        box('Back block',(0,.214,.698),(.428,.029,.234),'rHide',(-.09,0,0),.006)
    with prototype('L14 • Quiet table'):
        plate('Solid oak',(0,0,.728),(1.642,3.456,.068),.023,'rDesk',.004)
        for side in (-1,1):
            plate('Writing surface',(side*.414,0,.763),(.683,3.337,.004),.006,'rPad',.0009)
            for y in (-1.55,1.55):
                box('Table leg',(side*.704,y,.352),(.078,.085,.695),'rOak',bevel=.004)
                box('Brass shoe',(side*.704,y,.026),(.079,.087,.052),'rGold',bevel=.004)
            box('Side apron',(side*.717,0,.653),(.044,3.209,.086),'rOakCut',bevel=.005)
            box('End apron',(0,1.55*side,.651),(1.455,.054,.087),'rOak',bevel=.005)
            instance('L14 • Mushroom lamp',(0,.824*side,.7625))
        box('Under table conduit',(0,0,.655),(.137,3.234,.066),'rPipe',bevel=.006)
        for dy in (-.889,.889):
            box('Flush cover',(0,dy+.256,.767),(.077,.161,.006),'rAlu',bevel=.002)
            for s in (-1,1):
                box('Grommet',(0,dy+.256+s*.061,.771),(.04,.006,.003),'rSteel')
    group(G+'05 Reader furniture / Paired desk lamps')
    rng=random.Random(874)
    for x in (-1.795,1.795):
        instance('L14 • Quiet table',(x,5.087,0))
        for j,dy in enumerate((-.824,.824)):
            area('Desk pool',(x,5.087+dy,1.157),2.63,.279,.278,(x,5.087+dy,.736),(1,.907,.731))
            for side in (-1,1):
                h=rng.uniform(.999,1.087)
                instance('L14 • Library chair',(x+h*side,5.087+dy+rng.uniform(-.096,.094),0),
                         -side*pi/2+rng.uniform(-.099,.099))


def specimen(cx,y,z,size,style):
    # Original, simplified cabinets-of-curiosity plates. No pages, texts or
    # artworks are copied from the reference photographs.
    box('Mount',(cx,y,z),(size*.856,.007,size),'rPaper' if style!=1 else 'rOnion')
    def dot(X,Z,w,d,t,col):
        g=[(cx+size*(X+w*cos(f)*cos(t)-d*sin(f)*sin(t)),z+size*(Z+w*cos(f)*sin(t)+d*sin(f)*cos(t)))for f in [j*tau/14 for j in range(14)]]
        shape_xz('Natural history study',g,y-.0055,.001,col)
    y0=y-.006
    if style==0:
        for j,(X,Z,h) in enumerate(((-.119,.123,.229),(.184,-.187,.139),(-.22,-.145,.107),(.229,.186,.1))):
            pts=[]
            for i in range(60):
                a=tau*i/60
                r=(.68+.279*cos(a*5.))*h
                pts.append((cx+size*(X+r*cos(a+.74*r)),z+size*(Z+r*sin(a+.74*r))))
            shape_xz('Brittle stars',pts,y0,.001,'rHalftone' if j%2 else 'rInk')
            for i in range(5):
                a=tau*i/5
                beam('Spine',(cx+X*size,y0-.001,z+Z*size),(cx+size*(X+h*.89*cos(a)),y0-.001,z+size*(Z+h*.89*sin(a))),.001,'rOnion',5)
    elif style==1:
        for j in range(4):
            a=-.31+.205*j
            beam('Branch',(cx+size*a*.69,y0,z-.341*size),(cx+a*size,y0,z+.31*size),.0012,'rInk',5)
            for k in range(9):
                t=k/8
                for s in (-1,1):
                    dot(a*(.7+.3*t)+s*.037,.6*t-.27,.071-.02*t,.022,s*.987,'rMoss' if (j+k)%3 else 'rEgg')
    else:
        bird(cx,y-.006,z+.128*size,.254*size)
    for i in range(2):
        box('Engraved title',(cx,y-.007,z-size*(.425+.03*i)),(size*(.336-i*.151),.001,.003),'rInk')


def open_folio():
    # Hinged, face-up, non-flat reading surface on an archival cushion. Local
    # +Y is towards the top of the pages. Fold extends away from the reader.
    with prototype('L14 • Atlas on foam wedges'):
        box('Cradle centre',(0,0,.021),(.061,.342,.032),'rFelt',bevel=.006)
        for s in (-1,1):
            poly=[(.023*s,.002),(.276*s,.002),(.271*s,.114),(.024*s,.026)]
            shape_xz('Foam reading wedge',poly,0,.36,'rFelt',.002)
            box('Book board',(.144*s,0,.077),(.277,.39,.014),'rBookcloth',(0,-s*.342,0),.003)
            for k in range(8):
                box('Text block',(.136*s,0,.087+.004*k),(.261,.379,.0043),'rCreamLeaf' if k%3 else 'rOnion',(0,-s*.342,0),.0006)
            def paper(a,b,h=.0):
                return ((.006+.246*a)*s,.375*(b-.5),.076+.0855*a+.018*sin(pi*a)**.66+.003*sin(3*a+b*4.75)+h)
            grid=[[paper(i/18.,j/12.)for i in range(19)]for j in range(13)]
            if s<0:grid.reverse()
            quad_patch('Paper surface',grid,'rPaper')
            for k in range(17):
                lo=.141 if k not in (0,8,9)else .237
                hi=.846 if k%5 else .572
                b=.188+k*.038
                if s>0 and 3<k<14:continue
                for j in range(6):
                    t=lo+(hi-lo)*j/6.
                    beam('Engraving',paper(t,b,.0011),paper(t+(hi-lo)/6.-.011,b,.0011),
                         .00051,'rBook',5)
            if s>0:
                for j in range(14):
                    t=.345+j*.023
                    for sign in (-1,1):
                        a=[paper(.497+.16*sign*cos(v),t+.019*sin(v)+.053*cos(v),.0013)for v in [k*pi/9-pi/2 for k in range(19)]]
                        facet('Folio • fern',a,'rMoss' if j%2 else 'rOlive')
            # Two soft bead snakes hold the edges without pressing the spine.
            pts=[paper(.91+.012*cos(j*.6),.113+j*.028,.009)for j in range(27)]
            swoop('Soft page weight',pts,.0056,'rTie',10)
            for j,p in enumerate(pts):
                if j%3==0:sphere('Cotton segment',p,(.0065,.007,.0064),'rCord',10,6)
        cyl('Binding cap',(0,0,.07),.012,.008,'rEarth',10)
    with prototype('L14 • Archival case'):
        plate('Buffered grey box',(0,0,.057),(.286,.357,.114),.009,'rBox',.002)
        plate('Lid',(0,0,.123),(.292,.366,.046),.008,'rBoxLid',.002)
        box('Label',(0,-.18,.049),(.183,.006,.059),'rPaper')
        file_card('Archive  /  23',0,-.185,.052,.021,'rInk')
        for a in (-.085,.085):
            box('Cotton tie',(a,0,.148),(.016,.364,.004),'rTie',bevel=.001)
    group(G+'06 Reference objects / Manuscript and tools')
    instance('L14 • Atlas on foam wedges',(1.362,4.295,.766),-pi/2+.064)
    instance('L14 • Archival case',(-1.424,5.961,.766),pi/2)
    plate('Notes',(1.208,4.757,.769),(.239,.277,.006),.004,'rPaper')
    for q in range(9):
        box('Ruling',(1.129+.021*q,4.748,.773),(.0009,.187,.001),'rBlue')
    beam('Cedar pencil',(1.106,4.76,.779),(1.24,4.697,.779),.0049,'rOchre',6)
    beam('Point',(1.24,4.697,.779),(1.251,4.69,.779),.0049,'rPale',6,.001)
    turn('Linen magnifier',1.308,4.992,[(.766,.038),(.777,.036),(.804,.029),(.813,.042),(.818,.043),
        (.817,.033),(.81,.03),(.78,.029),(.768,.032)],'rCarbon',32,True)
    sphere('Glass loupe',(1.308,4.992,.818),(.034,.034,.009),'rGlaze',24,10)
    for c in range(2):
        for j in range(5):
            xx=(1 if c else -1)*(1.706+(j-2)*.421)
            specimen(xx,END-.031,1.343,.278+.046*(j%2),(j+c)%3)


def reception():
    group(G+'07 Transition / Small welcome counter')
    x=-2.488;y=1.678
    plate('Pedestal',(x,y,.411),(1.639,.724,.811),.041,'rLining',.009)
    plate('Top',(x,y,.841),(1.756,.815,.049),.056,'rOakCut',.007)
    box('Shadow line',(x,y-.37,.737),(1.522,.019,.047),'rDark')
    box('Front plate',(x,y-.367,.557),(1.211,.036,.225),'rTeal',bevel=.009)
    file_card('Reader services',x,y-.39,.563,.11,'rSnow')
    for i in range(4):
        box('Closed file',(x-.375+.076*i,y-.031,1.012),(.071,.227,.299),'rBoxLid' if i%2 else 'rBox',bevel=.004)
        box('Stamped card',(x-.375+.076*i,y-.147,1.014),(.051,.007,.103),'rPaper')
    for x0 in (x+.3,x+.43,x+.56):
        cyl('Pencil pot',(x0,y-.231,.914),.046,.095,'rOlive' if x0>x+.53 else 'rFelt',22)
        for t in (0,1,2):
            beam('Pencil',(x0,y-.232,.936),(x0+.026*(t-1),y-.231+.017*t,1.045+t*.014),.004,'rOak',6)
    group(G+'07 Transition / Low archival trolley')
    a,b=2.987,1.931
    for s in (-1,1):
        for t in (-1,1):
            px=a+s*.208;py=b+t*.393
            cyl('Tubular steel',(px,py,.532),.016,.886,'rSteel',12)
            beam('Wheel',(px-.015,py,.056),(px+.015,py,.056),.056,'rCrow',16)
            beam('Hub',(px-.021,py,.056),(px+.021,py,.056),.025,'rAlu',16)
        beam('Handle',(a-.211,b+s*.393,.974),(a+.211,b+s*.393,.974),.017,'rAlu',12)
    for j in range(3):
        plate('Trolley shelf',(a,b,.135+.318*j),(.444,.821,.034),.041,'rPipe',.006)
        instance('L14 • Archival case',(a,b+.137,.155+.318*j),.079*j)
    for j in range(3):
        y0=.941+j*1.174
        box('Exhibition frame',(-W+.031,y0,1.721),(.054,.692,.908),'rDark',bevel=.006)
        box('Window mat',(-W+.069,y0,1.721),(.026,.614,.821),'rPaper')
        for i in range(6):
            box('Band study',(-W+.087,y0-.204+i*.071,1.658),(.009,.044,.502-.128*sin(i*.671+j)),('rOlive','rMoss','rBlue')[(i+j)%3])
    box('Entrance caption',(2.226,.244,1.572),(1.516,.064,.279),'rTeal')
    file_card('Reading Room',2.224,.288,1.574,.125,'rWhite',pi)


def camera_plan():
    camera(1401,'Two lamps at the well',(1.003,3.048,1.177),(2.457,6.242,1.202),31.8)
    camera(1402,'From the corridor • the map and the bird',(.038,-3.348,1.568),(0,.2,1.576),19.05)
    camera(1403,'Dado and cross rails',(-7.183,-2.355,1.562),(2.73,-2.519,1.501),25)
    camera(1404,'The paired fanlights',(OPEN_X,C1+.421,1.558),(OPEN_X,C3+.33,1.453),20)
    camera(1405,'Malet Place • lower entrance',(OPEN_X+1.415,C1-2.778,1.544),(OPEN_X+.164,C1,1.497),24)
    camera(1406,'Archival study • two desks',(.014,.982,1.662),(0,5.871,1.303),22)
    camera(1407,'On a foam cradle',(.922,3.871,1.164),(1.363,4.292,.835),39)
    camera(1408,'Desk lamp against a shaded high window',(-1.869,4.953,1.223),(-1.739,5.978,1.185),53)
    camera(1409,'From the inner aisle',(-.017,6.763,1.632),(-.382,.232,1.213),21)
    route(ROUTE1,[(OPEN_X+.481,C1-2.18,1.6),(OPEN_X,C1-.67,1.599),(OPEN_X,C1+.911,1.592),
                  (OPEN_X,C2+.665,1.587),(OPEN_X,C3+.63,1.596),(OPEN_X,-2.272,1.604),
                  (-7.325,-2.372,1.591),(-3.131,-2.51,1.595),(-.436,-2.724,1.596)])
    route(ROUTE2,[(-.436,-2.724,1.596),(-.351,-.769,1.594),(-.35,.713,1.59),(-.291,1.724,1.601),
                  (-.011,2.712,1.585),(.061,3.291,1.586),(.076,3.83,1.593),(.023,4.613,1.573),
                  (.005,5.071,1.557),(.005,6.247,1.552)])


def build():
    perimeters()
    oak_doors()
    concourse()
    threshold()
    reading_room()
    furniture()
    open_folio()
    reception()
    camera_plan()

