"""Grant Museum • Rockefeller's former medical library, ground floor.
See Grant.md. Metres relative to the gallery floor, X along University Street."""
from math import sin,cos,pi,tau,atan2
import geo,json,random
from campus_api import camera,route,area,D
from geo import group,prototype
EXCLUDE={40916732}
OLD='06 West street / Rockefeller • University Street'
G='28 Grant Museum / '
PALETTE=dict(gmBone='D9CAA3',gmIvory='F1DAAB',gmCedar='72371E',gmWalnut='542419',
 gmOak='924D28',gmBrass='BC955B',gmMoss='50593D',gmSpirit='94612C',gmAmber='DBA34E',
 gmOil='252B2B',gmInk='1A2A33',gmSlate='34424B',gmCream='F5EDDC',gmWine='802341',
 gmPale='DDD2B7',gmParquet='9E653D',gmParquet2='9B5B36',gmParquet3='A7744D',
 gmTeal='245054',gmRust='A45B44',gmRed='923D24')
R=random.Random(2402)
A=atan2(-12.941,-.451);C=cos(A);S=sin(A)
F=.628
def p(x,y,z=0):
    if geo.PROTO:return x,y,z
    return 50.921+C*x-S*y,-84.792+S*x+C*y,F+z
def b(n,x,y,z,w,d,h,m='gmWalnut',a=0,bev=0):
    geo.box(n,p(x,y,z),(w,d,h),m,a if geo.PROTO else A+a,bev)
def c(n,x,y,z,r,h,m,k=10,r2=None):geo.cyl(n,p(x,y,z),r,h,m,k,r2)
def rod(n,q,t,r,m='gmBone',k=7,r2=None):geo.beam(n,p(*q),p(*t),r,m,k,r2)
def ell(n,x,y,z,r,m='gmBone',k=9):geo.sphere(n,p(x,y,z),r,m,k,6)
def ins(n,x,y,z=0,a=0):geo.instance('Grant | '+n,p(x,y,z),a+A)
def sign(s,x,y,z,h=.145,m='gmCream',a=0):
    geo.label('Museum • '+s,s,p(x,y,z),h,m,(pi/2,0,A+a),extrude=.0016)
def omit(group,name,mat,center,size):
    if group!=OLD:return False
    x,y,z=center
    X=(x-50.921)*C+(y+84.792)*S
    if name=='Medical school plinth':return True
    if z>5.46:return False
    return X<20.21 or (mat!='INSTANCE' and 20.21<X<21.5 and size[1]>5.)
def prepare():pass
def fabric():
    # Preserve the real perimeter beyond the cut, including service yards.
    import campus_api
    from shapely.geometry import Polygon
    outline=next(t['xy']for t in json.loads((D/'geo/ways.json').read_text())if t['id']==40916732)
    cut=Polygon([p(x,y)[:2] for x,y in [(-1,-1),(19.9,-1),(19.9,9.97),(12.96,9.97),(12.96,25.51),(-1,25.51)]])
    group(G+'University Street / Portland stone')
    campus_api._prism('Remaining medical school',Polygon(outline).difference(cut),-.32,5.64,'stone',0)
    b('Foundation',6.456,12.766,-.496,13.016,25.532,.939,'concreteFine')
    b('Lobby floor',16.424,5.559,-.462,6.964,8.838,.925,'terrazzo')
    b('Plaster vault',6.464,12.746,4.968,12.948,25.49,.091,'plasterWhite')
    b('Lobby soffit',16.413,5.618,3.316,6.989,8.759,.182,'wallIvory')
    b('Panelling',6.486,25.441,2.459,12.972,.147,4.991,'wallIvory')
    for lo,hi in ((.136,4.749),(5.973,25.502)):
        b('Room wall',12.873,(lo+hi)/2,2.469,.174,hi-lo,4.98,'wallIvory')
    b('Door head',12.873,5.361,3.561,.19,1.243,2.784,'wallIvory')
    b('Lobby return',16.401,9.919,1.612,6.866,.116,3.259,'wallIvory')
    b('Lobby return',19.843,5.554,1.612,.122,8.782,3.259,'wallIvory')
    for side in (0,1):
        # Real window openings on Gower Street and the return on University Street.
        n=7 if side else 3;w=(25.766 if side else 12.952)/n
        def part(name,x,y,z,l,d,h,m):
            if side:b(name,y,x,z,d,l,h,m)
            else:b(name,x,y,z,l,d,h,m)
        for i in range(n):
            x=(i+.5)*w
            for s in (-1,1):
                part('Rusticated pier',x+s*(w+2.035)*.25,.176,2.478,(w-2.035)/2,.419,5.004,'pale')
                for j in range(10):
                    part('Joint',x+s*(w+2.035)*.25,-.038,.146+j*.461,(w-2.035)/2,.018,.023,'stone')
            part('Apron',x,.176,.472,2.036,.421,1.001,'pale')
            part('Head',x,.176,4.511,2.036,.421,.959,'pale')
            part('Daylight',x,.162,2.501,2.024,.031,3.078,'clearPane')
            for dx in (-.975,-.518,0,.518,.975):part('Mullion',x+dx,.133,2.511,.069,.132,3.055,'sash')
            for z in (.972,2.111,3.383,4.031):part('Transom',x,.118,z,2.083,.154,.074,'sash')
            part('Sill',x,.071,.947,2.242,.624,.095,'trim')
            part('Key',x,-.084,4.367,.473,.122,.608,'trim')
        for z in (-.039,4.764):part('Course',w*n/2,.084,z,w*n,.637,.119,'pale')
    for i in range(2):
        x=14.691+i*3.469
        for s in (-1,1):
            b('Reveal',x+s*1.224,1.347,2.465,1.019,.433,4.984,'pale')
            for j in range(10):b('Rustication',x+s*1.224,1.125,.145+.465*j,1.023,.025,.025,'stone')
        b('Lintel',x,1.341,4.01,1.442,.431,1.978,'pale')
        if i:
            b('Sash',x,1.375,1.523,1.456,.117,3.09,'clearPane')
            for s in (-.684,0,.684):b('Glazing bar',x+s,1.28,1.526,.064,.088,3.11,'sash')
            b('Apron',x,1.327,.428,1.482,.362,.913,'pale')
            continue
        for s in (-1,1):
            b('Door reveal',x+s*.662,1.331,1.524,.123,.269,3.081)
            b('Oak door',x+s*.636,1.721,1.112,.072,.626,2.224,'gmCedar')
            b('Pull',x+s*.582,1.981,1.107,.039,.038,.382,'gmBrass')
        b('Fanlight',x,1.299,2.62,1.235,.051,.779,'clearPane')
        for z in (2.225,2.972):b('Door head',x,1.303,z,1.32,.173,.108)
        for i in range(3):b('Bar',x+(i-1)*.341,1.299,2.592,.03,.071,.739)
    group(G+'University Street / Entrance')
    b('Banner',13.561,.438,3.784,.041,1.414,5.331,'gmInk')
    for z in (1.085,6.477):rod('Bracket',(13.56,1.27,z),(13.56,-.373,z),.034,'iron')
    for i,t in enumerate(('Grant','Museum','of','Zoology')):
        for s in (-1,1):sign(t,13.561+s*.028,.403,5.204-.488*i,.307,'gmCream',s*pi/2)
    b('Nameplate',15.794,1.097,1.516,.692,.069,.807,'gmInk')
    sign('UCL',15.794,1.053,1.769,.159)
    sign('Grant Museum',15.794,1.053,1.469,.091)
    sign('of Zoology',15.794,1.053,1.319,.091)
    b('Landing',14.715,.423,-.347,2.922,1.709,.691,'step')
    for j in range(4):
        h=(j+1)*F/4
        b('Tread',14.715,-1.575+.336*j,h/2-F,2.371,.353,h,'step')
        b('Nosing',14.715,-1.725+.336*j,h-F+.002,2.371,.036,.008,'lead')
    for s in (-1,1):
        x=14.715+s*1.183
        rod('Handrail',(x,-1.764,.329),(x,-.419,.957),.034,'iron')
        for j in range(12):
            t=j/11;c('Baluster',x,-1.762+1.342*t,-.157+.628*t,.017,.964,'iron',6)
    # Lightweight access walkway, metal deck, freestanding handrails.
    for j in range(52):
        t=(j+.5)/52
        b('Deck',16.176+10.924*t,.356,-.049-F*t,.214,1.263,.097,'gmOil')
        for s in (-1,1):
            y=.356+s*.624
            c('Upright',16.176+10.924*t,y,.536-F*t,.016,1.082,'iron',6)
    for y in (-.268,.98):
        for z in (.156,.854,1.081):rod('Railing',(16.176,y,z),(27.1,y,z-F),.034,'iron')
    for x,y in ((14.685,3.168),(12.89,5.361)):
        if x>14:
            b('Screen',13.52,y,1.647,1.18,.097,3.282,'gmCream')
            b('Screen',17.658,y,1.647,4.418,.097,3.282,'gmCream')
            b('Overdoor',x,y,2.719,1.528,.093,1.08,'gmCedar')
            for s in (-1,1):
                b('Frame',x+s*.722,y-.374,1.106,.062,.756,2.202,'gmOak')
                b('Glazing',x+s*.687,y-.374,1.288,.018,.612,1.638,'clearPane')
        else:
            for s in (-1,1):
                b('Museum door',x+.33,y+s*.624,1.089,.614,.057,2.175,'gmOak')
                b('Push plate',x+.499,y+s*.582,1.117,.091,.033,.434,'gmBrass')
            sign('Grant Museum of Zoology',12.978,5.366,2.511,.155,'gmWine',pi/2)
    b('Noticeboard',16.751,9.837,1.654,3.068,.093,1.368,'gmTeal')
    sign('ROCKEFELLER BUILDING',16.761,9.78,1.796,.206)
    sign('UCL',16.761,9.78,1.364,.244)
    area('Foyer',p(15.473,5.571,3.123),461,4,4)

def fossil(x,y,z,k):
    # Simplified paired auditory arches, cranium, projecting snout and articulated jaw.
    u='gmBone' if k%2 else 'gmIvory'
    ell('Cranium',x,y+.04,z+.119,(.116,.108,.101),u)
    ell('Muzzle',x,y-.075,z+.102,(.069,.112,.053),u)
    for t in (-1,1):
        ell('Orbit',x+t*.07,y-.033,z+.145,(.036,.032,.035),'gmOil',7)
        rod('Mandible',(x+t*.082,y+.062,z+.09),(x+t*.044,y-.157,z+.018),.014,u)
        for i in range(5):
            c('Tooth',x+t*.043,y-.139+i*.024,z+.049,.008,.034,u,5,.012)
        if k%3==0:
            rod('Horn',(x+t*.077,y+.071,z+.166),(x+t*.151,y+.089,z+.264),.031,u,7,.018)
            rod('Horn',(x+t*.151,y+.089,z+.264),(x+t*.129,y+.103,z+.315),.018,u,7,.004)

def cases():
    for k in range(4):
        with prototype('Grant | case%d'%k):
            modern=k==3; wood='gmInk' if modern else 'gmCedar';edge='gmSlate'if modern else 'gmOak'
            b('Case backing',0,.231,1.439,2.052,.047,1.813,'gmTeal' if modern else 'gmOil')
            b('Cupboard',0,0,.35,2.044,.553,.689,wood)
            for i in range(4):
                x=(i-1.5)*.501
                b('Framed door',x,-.284,.364,.481,.041,.574,edge)
                b('Recessed panel',x,-.307,.36,.397,.019,.503,wood)
                c('Catch',x+.148,-.335,.448,.022,.041,'gmBrass',8)
            for z,w,d,h,m in ((.067,2.057,.611,.128,wood),(.731,2.061,.661,.088,edge),
                (.792,2.054,.586,.047,'gmBrass'),(2.301,2.061,.592,.123,wood),(2.382,2.065,.632,.061,edge)):
                b('Moulding',0,0,z,w,d,h,m)
            for s in (-1,1):
                b('Case side',s*1.001,0,1.504,.053,.521,1.561,edge)
                b('Cabinet glazing',s*.5,-.232,1.52,.952,.017,1.455,'clearPane')
                b('Stile',s*.973,-.249,1.535,.042,.047,1.462,wood)
                b('Hinge',s*.946,-.274,1.542,.025,.029,.083,'gmBrass')
            b('Meeting stile',0,-.251,1.532,.053,.067,1.48,wood)
            for j in range(4):
                z=.813+j*.354
                b('Shelf',0,0,z,1.966,.443,.016,'clearPane')
                b('Shelf edge',0,-.203,z,1.98,.017,.018,'gmBrass')
                b('Strip light',0,-.097,z+.335,1.939,.047,.019,'opalWarm')
                for i in range(6):
                    x=(i-2.5)*.324
                    b('Index',x,-.176,z+.036,.134,.022,.055,'gmPale')
                    b('Legend',x,-.189,z+.036,.095,.005,.009,'gmSlate')
                    if (i+j+k)%6==0:fossil(x,.013,z+.014,i+k);continue
                    if (i+j+k)%5==1:
                        # Coiled shells, tapering to a final narrow chamber.
                        a=(x,.014,z+.17)
                        for g in range(14):
                            t=g*.581; r=.125-.0086*g
                            q=(x+r*cos(t),-.023,z+.15+r*sin(t))
                            if g:rod('Shell',a,q,.043-.0024*g,'gmIvory',6)
                            a=q
                        continue
                    h=R.uniform(.169,.293);r=R.uniform(.059,.105)
                    c('Borosilicate jar',x,0,z+.009+h/2,r,h,'clearPane',10)
                    c('Preserved specimen',x,0,z+.013+h*.39,r*.808,h*.74,R.choice(('gmAmber','gmSpirit','gmMoss','gmRust')),8,r*.652)
                    ell('Specimen',x,-.052,z+.012+h*.41,(.044,.027,h*.235),R.choice(('gmBone','gmAmber','gmOil')),7)
                    c('Lid',x,0,z+.018+h,r+.002,.024,'gmSlate',10)
                    b('Label',x,-r,z+h*.727,.116,.014,.054,'gmCream')
    with prototype('Grant | rail'):
        for z,w,t,m in ((.117,.045,.047,'gmBrass'),(.764,.051,.051,'gmOil'),(.818,.086,.057,'gmOak')):
            b('Gallery handrail',0,0,z,2.061,w,t,m)
        for x in (-.985,0,.985):
            c('Newel',x,0,.398,.027,.804,'gmOil',7)
            ell('Finial',x,0,.879,.056,'gmBrass',7)
        for i in range(10):
            x=(i-4.5)*.197
            c('Rail',x,0,.428,.011,.646,'gmOil',6)
            for s in (-1,1):
                for u in (-1,1):
                    rod('Diamond',(x,0,.428+s*.199),(x+u*.097,0,.428),.011,'gmBrass',5)
    with prototype('Grant | chair'):
        for u in (-1,1):
            for v in (-1,1):
                rod('Leg',(u*.215,v*.224,.022),(u*.18,v*.174,.436),.014,'brushedMetal',6)
            rod('Seat back',(u*.182,-.168,.414),(u*.192,-.246,.814),.014,'brushedMetal',6)
        b('Seat',0,0,.452,.423,.425,.061,'gmSlate',bev=.021)
        b('Back',0,-.226,.692,.438,.047,.227,'gmSlate',bev=.012)

def galleries():
    group(G+'Library gallery / Parquet and balcony')
    for j in range(84):
        x=.408+j*.1474
        pos=.396
        while pos<25.376:
            d=min(25.398-pos,R.uniform(1.266,3.52))
            b('Floorboard',x,pos+d/2,-.017,.1457,d-.001,.032,R.choice(('gmParquet','gmParquet2','gmParquet3')))
            pos+=d
    for x,m in ((1.272,1),(11.952,-1)):
        b('Gallery',x,12.858,2.53,1.753,24.945,.189,'gmCedar')
        b('Fascia',x+m*.874,12.868,2.54,.099,24.921,.237,'gmRed')
        b('Gilding',x+m*.924,12.868,2.556,.025,24.915,.031,'gmBrass')
        for i in range(12):
            y=1.466+i*2.061
            ins('rail',x+m*.803,y,2.619,pi/2)
            # Daylight enters through the Gower elevation. Keep the lower window
            # lights clear above the bench and leave clerestory views in alternate bays.
            if not (m==1 and i in (2,4,6,8,9)):
                ins('case%d'%(i%3),x-m*.502,y,2.62,pi/2*m)
            if m==1 and i in (0,2,4,5,6,8,9,11):
                b('Low press',x-.51,y,.354,.631,2.056,.707,'gmCedar')
                b('Window bench',x-.48,y,.743,.747,2.061,.077,'gmOak')
                for j in range(4):
                    yy=y+(j-1.5)*.508
                    b('Raised panel',x-.19,yy,.36,.058,.478,.553,'gmWalnut')
                    b('Insert',x-.157,yy,.36,.048,.397,.427,'gmCedar')
                    b('Pull',x-.121,yy+.123,.467,.061,.023,.072,'gmBrass')
                b('Display',x-.456,y,.804,.505,1.521,.048,'gmInk')
                for j in range(3):fossil(x-.456,y+(j-1)*.458,.832,j)
            elif m==1 or i!=2:ins('case%d'%((i+1)%3),x-m*.502,y,0,pi/2*m)
    for side in (-1,1):
        y=12.847+side*11.67
        b('Gallery',6.621,y,2.526,8.97,1.55,.187,'gmCedar')
        for j in range(4):
            x=3.506+j*2.061
            ins('rail',x,y-side*.747,2.619)
            ins('case%d'%(j%3),x,y+side*.398,2.619,0 if side>0 else pi)
            if side<0 or j in (0,3):ins('case%d'%((j+1)%3),x,y+side*.398,0,0 if side>0 else pi)
    for j in range(6):
        y=2.142+4.292*j
        b('King beam',6.564,y,4.762,12.586,.294,.358,'gmRed')
        b('Bead',6.567,y,4.555,12.59,.351,.066,'gmOak')
        for x in (2.071,11.123):
            c('Gallery column',x,y,2.372,.089,4.746,'gmCedar',10)
            for z,r,h,m in ((.131,.145,.261,'gmCedar'),(.302,.146,.051,'gmBrass'),(2.234,.154,.093,'gmBrass'),
                             (2.359,.179,.154,'gmOak'),(4.352,.159,.071,'gmBrass'),(4.487,.212,.217,'gmOak')):
                c('Ring',x,y,z,r,h,m,10)
        for x in (3.643,6.478,9.517):
            c('Spotlight',x,y,4.387,.115,.291,'gmInk',9)
            c('Diffuser',x,y,4.232,.097,.024,'opalWarm',9)
    for x in (1.887,3.777,6.41,9.093,11.017):
        b('Longitudinal beam',x,12.812,4.817,.156,24.989,.192,'gmCedar')
    # Overhead track, articulated heads and suspended rails above the exhibition islands.
    for x,s in ((4.322,-1),(8.866,1)):
        b('Lighting track',x,12.818,2.968,.067,21.771,.066,'gmSlate')
        for j in range(6):
            y=2.142+4.292*j
            rod('Wire',(x,y,2.993),(x,y,4.566),.008,'gmOil',5)
            if j<5:
                if s<0:b('Track bridge',6.582,y,2.968,4.536,.066,.066,'gmSlate')
                for i in range(3):
                    u=y+.687+i*1.389
                    rod('Spotlight',(x,u,2.953),(x+.15*s,u,2.789),.084,'gmSlate',10)
                    rod('Lens',(x+.15*s,u,2.789),(x+.158*s,u,2.781),.071,'opalGlow',10)
    group(G+'Library gallery / Island cases and study tables')
    for x in (3.753,9.367):
        for y in (8.047,10.108,14.535,16.596,20.793):
            for s in (-1,1):
                ins('case3' if s>0 else 'case%d'%R.randrange(3),x+s*.262,y,0,s*pi/2)
            b('Case cap',x,y,2.451,1.243,2.074,.117,'gmCream')
    for y in (3.193,16.03):
        b('Teaching table',6.554,y,.747,1.241,3.517,.066,'gmCream',bev=.018)
        for s in (-1,1):
            for t in (-1,1):c('Leg',6.554+s*.489,y+t*1.565,.361,.036,.727,'brushedMetal')
            for i in range(4):ins('chair',6.554+s*.862,y+(i-1.5)*.837,0,s*pi/2)
    b('Welcome desk',10.154,3.273,.477,2.807,1.043,.961,'wallIvory',bev=.028)
    b('Welcome cap',10.15,3.268,.983,2.874,1.085,.071,'gmCream',bev=.019)
    b('Screen',10.771,3.326,1.371,.585,.073,.398,'gmInk')
    c('Stand',10.771,3.326,1.166,.032,.306,'gmSlate')
    sign('Grant Museum',10.145,3.807,.574,.239,'gmInk',pi)
    for j in range(8):
        b('Guide',9.31+j*.012,3.301,1.035+j*.013,.252,.316,.012,'gmPale' if j%2 else 'gmTeal',.127*j)
    for y in (3.857,9.728,15.593,21.495):
        area('Grant | ceiling track',p(6.546,y,4.227),681,7,4,color=(1,.87,.697))
        area('Grant | Gower window',p(.827,y,3.588),287,2.4,1.761,p(5.663,y,1.579),(.769,.879,1))
        area('Grant | vitrine',p(11.163,y,2.287),145,1.413,3.541,p(10.378,y,.441),(1,.851,.712))

def skeletons():
    group(G+'Specimens / Quagga study')
    x=6.541;y=10.729
    b('Plinth',x,y,.166,1.259,3.294,.332,'gmInk',bev=.017)
    b('Base',x,y,.356,1.285,3.317,.067,'gmSlate')
    for i in range(2):
        c('Mount',x,y-.591+i*1.22,1.026,.014,1.283,'gmOil',6)
    sign('QUAGGA',x,y-1.655,.191,.127)
    def pt(t):
        return x,y+t,1.772+.109*cos(t*3.861+2.487)
    for i in range(29):
        t=-.776+i*.057
        u,v,w=pt(t)
        ell('Vertebra',u,v,w,(.058,.042,.057))
        rod('Spinous process',(u,v,w),(u,v+.017,w+.158-.0036*i),.018,'gmIvory',6,.009)
        if i<3 or i>20:continue
        # Paired curved ribs articulate along the spine.
        for s in (-1,1):
            last=(u,v,w)
            for j in range(1,8):
                a=2.817*j/7
                q=(u+s*(.187+.063*sin(i*.136))*sin(a),v+j*(.008+i*.00128),
                   w-(.303-.104*max(0,i-14)/6)*(1-cos(a)))
                rod('Rib',last,q,.0123,'gmIvory',6,.011)
                last=q
    for s in (-1,1):
        for fore in (True,False):
            d=x+s*.149
            leg=[(-.541,1.716),(-.811,1.393),(-.592,1.192),(-.739,.835),(-.737,.522),(-.804,.426)]if fore else [
                (.472,1.696),(.684,1.579),(.409,1.208),(.747,.923),(.688,.538),(.62,.423)]
            shift=(s*.06 if fore else -s*.05)
            for j,((a,u),(e,v))in enumerate(zip(leg,leg[1:])):
                radius=(.059,.036,.031,.024,.023)[j]
                rod('Long bone',(d,y+a+shift,u),(d,y+e+shift,v),radius,'gmBone',8,radius*.773)
                ell('Joint',d,y+e+shift,v,radius*1.392)
                if j in (1,2):rod('Accessory bone',(d+.026*s,y+a+shift+.045,u),(d+.026*s,y+e+shift,v),.012,'gmIvory')
            ell('Hoof',d,y+leg[-1][0]+shift-.034,.425,(.058,.086,.046),'gmSlate')
        ell('Pelvis',x+.126*s,y+.567,1.705,(.076,.159,.098))
    for j in range(9):
        t=j/8
        ell('Neck',x,y-.705-.342*t,1.86+.519*t,(.06,.077,.068))
        rod('Process',(x,y-.66-.361*t,1.881+.52*t),(x,y-.57-.361*t,1.946+.52*t),.017)
    ell('Cranium',x,y-1.167,2.376,(.134,.167,.129),'gmIvory',12)
    rod('Rostrum',(x,y-1.237,2.363),(x,y-1.547,2.097),.105,'gmIvory',10,.077)
    for s in (-1,1):
        ell('Orbit',x+s*.103,y-1.243,2.4,(.042,.067,.052),'gmInk')
        ell('Nasal recess',x+s*.055,y-1.495,2.165,(.029,.066,.037),'gmOil')
        rod('Jaw',(x+s*.092,y-1.169,2.34),(x+s*.054,y-1.521,2.024),.028,'gmBone')
        for i in range(7):
            c('Tooth',x+s*.059,y-1.48+i*.037,2.098+.031*i,.016,.056,'gmBone',6)
    group(G+'Specimens / Suspended marine mammal')
    x=6.474;y=8.691;z=3.588
    for k in range(31):
        t=k/30;u=x-1.379+2.965*t;w=z+.112*sin(7*t)
        ell('Vertebra',u,y,w,(.068,.069,.071),'gmIvory')
        rod('Dorsal process',(u,y,w),(u+.052,y,w+.175-.121*t),.028,'gmBone',6,.008)
        if k in (1,23):rod('Hanger',(u,y,w),(u,y,4.91),.005,'gmOil',5)
        if k>16:continue
        for s in (-1,1):
            last=(u,y,w)
            for j in range(9):
                a=(j+1)*.317
                q=(u+j*.014,y+s*.307*sin(a),w-(.29-.147*max(0,k-10)/6)*(1-cos(a)))
                rod('Rib',last,q,.021,'gmBone');last=q
    ell('Dugong skull',x-1.612,y,z-.014,(.232,.243,.192))
    ell('Muzzle',x-1.877,y,z-.211,(.139,.158,.157),'gmIvory')
    for s in (-1,1):
        ell('Orbit',x-1.73,y+s*.189,z+.023,(.086,.047,.061),'gmInk')
        rod('Flipper',(x-1.116,y+.261*s,z-.221),(x-.779,y+.652*s,z-.374),.048)
        for j in range(5):
            rod('Digits',(x-.779,y+.652*s,z-.374),(x-.584+j*.059,y+(.871-.045*j)*s,z-.424),.012)

def micrarium():
    group(G+'Specimens / Micrarium')
    with prototype('Grant | slides'):
        b('Illuminated panel',0,0,1.311,1.14,.185,2.562,'opalWarm')
        for j in range(28):
            for k in range(13):
                x=(k-6)*.083;y=-.098;h=.182+j*.082
                m=R.choice(('gmPale','gmCream','gmCream','gmIvory','gmPale','gmAmber'))
                b('Slide',x,y,h,.077,.012,.071,m)
                b('Handwritten label',x-.023,y-.01,h,.018,.006,.056,'gmCream')
                if R.random()<.62:
                    ell('Microscopic section',x+.009,y-.012,h,(R.uniform(.003,.019),.004,R.uniform(.004,.022)),R.choice(('gmWine','gmTeal','gmSpirit','gmMoss')),5)
        for x in (-.558,.558):b('Extrusion',x,-.013,1.308,.024,.234,2.635,'gmCream')
    for i in range(2):
        ins('slides',5.982+i*1.14,24.903)
        for s in (-1,1):
            ins('slides',6.552+s*1.223,23.208+i*1.14,0,-s*pi/2)
    b('Pelmet',6.552,23.786,2.681,2.67,2.489,.167,'gmCream')
    sign('MICRARIUM',6.552,22.529,2.681,.126,'gmInk')
    area('Grant | slide room',p(6.561,23.758,2.514),112,1.9,1.888,color=(.919,.946,1))

def build():
    R.seed(2402)
    fabric();cases();galleries();skeletons();micrarium()
    for i,title,eye,tgt,lens in (
        (37,'Rockefeller | University Street',(17.776,-6.291,1.263),(13.374,1.316,2.387),23),
        (38,'Grant Museum | collection hall',(6.091,5.947,1.566),(6.721,11.342,2.079),19),
        (39,'Grant Museum | gallery press',(2.497,12.585,1.546),(2.678,17.797,1.655),21)):
        camera(i,title,p(*eye),p(*tgt),lens)
    def walk(name,pts):
        route('Grant Museum | '+name,[p(q[0],q[1],1.602+(q[2] if len(q)>2 else 0))for q in pts])
    walk('University Street to the gallery',[(14.712,-3.07,-F),(14.712,-1.771,-F),(14.712,-.391),
        (14.712,1.301),(14.712,3.341),(14.712,5.361),(11.821,5.361),(8.611,5.642),
        (6.761,6.184),(5.334,7.441),(5.184,10.053),(5.203,12.661)])
    walk('From Quagga to Micrarium',[(5.203,12.661),(5.031,13.885),(5.031,17.921),(6.519,19.037),
        (6.519,21.476),(6.519,22.856),(6.519,23.803)])
