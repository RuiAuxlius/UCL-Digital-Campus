"""Two mansion-block corners and the Marlborough Arms. See Camden conservation area, 5.78."""
from torrington_parts import *
import shapely
from shapely.geometry import Polygon,shape
def kits():
    for i,m in enumerate(('windowGrey','windowAmber','glowCurtain','tpFilter','windowGrey','windowGrey')):
        with kit('Sash '+str(i)):
            f=Face(0,0)
            f.b(0,0,1.112,1.122,.048,2.213,'tpGrille','Recess')
            f.b(0,.041,1.104,1.048,.024,2.081,m,'Glazing')
            if i in (0,3,5):
                for j in (-1,1):
                    f.b(j*.409,.056,1.121,.191,.017,2.043,'tpIce' if i!=3 else 'tpSky','Curtain')
                    f.b(j*.326,.067,1.109,.021,.012,2.037,'sash','Curtain edge')
            sash='sash' if i!=5 else 'tpBark'
            relief(f,0,.091,1.106,1.175,2.22,sash,.067,.103)
            f.b(0,.111,1.196,1.119,.058,.078,sash,'Meeting rail')
            for x in (-.172,.172):
                f.b(x,.086,1.678,.025,.035,.936,sash,'Glazing bar')
            if i%3==0:f.b(0,.096,1.652,1.049,.035,.026,sash,'Bar')
            if i==5:
                f.b(0,.104,.622,.038,.047,1.101,sash,'Bar')
                f.b(0,.092,1.886,1.019,.036,.029,sash,'Bar')
            f.b(0,.127,-.045,1.345,.287,.114,'stoneDoll','Sill')
        if i>2:continue
        with kit('Head '+str(i)):
            f=Face(0,0)
            m=('stoneDoll','brickBaked','trim')[i]
            relief(f,0,.072,1.13,1.393,2.532,m,.117,.212)
            for side in (-1,1):
                f.b(side*.625,.201,2.223,.194,.168,.174,m,'Terminus')
                f.b(side*.638,.173,.163,.211,.125,.248,m,'Spring')
                if i!=1:f.b(side*.632,.198,1.119,.054,.043,1.721,'trim','Fillet')
            arch(f,0,.237,2.253,.696,.244,.123,.142,m,11,False)
            f.poly([(-.072,2.363),(.072,2.363),(.111,2.687),(-.111,2.687)],.193,.284,m,'Key')
    with kit('Iron guard'):
        f=Face(0,0)
        for z in (.089,.68,.856,.958):f.b(0,0,z,1.211,.039,.031,'ironInk','Railing')
        for j in range(9):
            x=(j-4)*.144
            f.rod((x,0,.054),(x,0,.981),.012,'ironInk',5)
            if j<8:
                f.rod((x,0,.111),(x+.144,0,.53),.009,'ironInk',4)
                f.rod((x+.144,0,.111),(x,0,.53),.009,'ironInk',4)
                ring(f,x+.072,.005,.763,.066,.009,'ironInk',7)
    with kit('Point rail'):
        f=Face(0,0)
        for z in (.086,.862,1.103):f.b(0,0,z,1.215,.044,.034,'ironInk','Railing')
        for j in range(9):
            x=(j-4)*.139
            f.rod((x,0,.017),(x,0,1.16),.018,'ironInk',6)
            cyl('Spear',(x,0,1.198),.044,.117,'ironInk',5,.004)
    with kit('Red chimney'):
        f=Face(0,0);f.b(0,0,1.582,.922,1.983,3.124,'brickBaked','Chimney')
        for z in (2.654,2.771,3.108,3.165):f.b(0,0,z,1.039,2.127,.076,'brickHall','String')
        for i in (-1,1):
            for j in range(4):
                y=(j-1.5)*.449
                cyl('Pot',(i*.216,y,3.564),.165,.724,'brickDoll',9,.117)
                cyl('Collar',(i*.216,y,3.889),.149,.105,'brickBaked',10)
                cyl('Flue',(i*.216,y,3.943),.099,.005,'black',9)
    with kit('Terracotta gable'):
        f=Face(0,0)
        f.poly([(-2.996,0),(2.996,0),(2.996,1.383),(.247,4.094),(-.247,4.094),(-2.996,1.383)],-.791,.319,'brickHall','Dutch gable')
        for i in (-1,1):
            f.poly([(i*.02,4.11),(i*3.077,1.183),(i*3.077,1.533),(i*.02,4.46)],.173,.412,'brickBaked','Verge')
            for h in (1.351,1.492,1.737):f.b(i*2.873,.216,h,.629,.619,.088,'brickBaked','Turn')
            cyl('Finial',f.p(i*2.851,.166,2.054),.132,.667,'brickDoll',9,.057)
            sphere('Ball',f.p(i*2.851,.166,2.379),.106,'brickHall',9,5)
        for j in range(3):
            x=(j-1)*1.208
            f.b(x,.347,.833,.874,.061,1.548,'windowGrey','Attic')
            roundtop(f,x,.382,1.599,.439,.403,.061,'windowGrey')
            arch(f,x,.481,1.597,.44,.404,.117,.169,'brickBaked')
            for a in (-1,1):f.b(x+a*.472,.408,.809,.142,.154,1.623,'brickBaked','Pier')
            for z in (.441,1.03,1.583):f.b(x,.396,z,.871,.041,.043,'tpBark','Bar')
            f.b(x,.394,1.017,.043,.038,1.868,'tpBark','Bar')
        ring(f,0,.399,2.823,.339,.074,'brickBaked',12)
        boss(f,0,.433,2.821,.238,.078,'brickDoll',11)
        cyl('Point',f.p(0,.241,4.644),.136,.763,'brickDoll',11,.045)
        sphere('Ball',f.p(0,.231,5.002),.137,'brickHall',10,5)
    with kit('Cafe table'):
        f=Face(0,0)
        cyl('Pub table',(0,0,.769),.313,.047,'tpBark',16)
        cyl('Lipped edge',(0,0,.744),.319,.024,'tpBrass',16)
        cyl('Stem',(0,0,.401),.038,.711,'tpGrille',9)
        cyl('Foot',(0,0,.055),.211,.067,'tpGrille',10,.114)
        for s in (-1,1):
            g=f.offset(s*.53,0,-s*pi/2)
            g.b(0,0,.476,.429,.395,.036,'tpBrass','Seat')
            g.b(0,-.166,.726,.398,.043,.314,'tpForest','Seat pad')
            for a in (-1,1):
                g.rod((a*.19,-.224,.029),(a*.19,-.203,.904),.013,'brushedMetal',7)
                g.rod((a*.19,.22,.022),(a*.19,.16,.672),.013,'brushedMetal',7)
                g.rod((a*.19,-.196,.682),(a*.19,.161,.671),.012,'brushedMetal',7)
            g.rod((-.188,-.204,.911),(.188,-.204,.911),.018,'brushedMetal',6)
    with kit('Pub planter'):
        cyl('Planter',(0,0,.274),.204,.521,'ironInk',9,.289)
        cyl('Band',(0,0,.49),.317,.104,'tpBark',9)
        for j in range(11):
            a=j*2.4;h=j*.074
            sphere('Shrub',(.136*sin(a),.146*cos(a),.558+h),(.185,.152,.222),('tpForest','tpMartini','gApple')[j%3],7,4)
def body(uid,h,m,z=-.245):
    if uid<0:
        d=ROOT/'20_London/survey/relations.json'
        p=shape(next(a['geometry'] for a in json.loads(d.read_text()) if a['id']==-uid))
        # Keep the central open court. Render the datum and the roof as triangulated surfaces.
        for y,Z_,mat in ((z,h,m),(h,h+.146,'lead')):
            for tri in shapely.constrained_delaunay_triangles(p).geoms:prism('Courtyard shell',list(tri.exterior.coords)[:-1],y,Z_,mat)
    else:
        pts=WAYS[uid]['xy']
        prism('Measured outline',pts,z,h,m)
        prism('Warm flat roof',pts,h,h+.132,'lead')
def railing(f,w,t,z=0):
    n=max(1,round(w/1.225))
    for i in range(n):snap(f,'Point rail',(i+.5)*w/n-w/2,t,z,(w/n/1.215,1,1))
    for s in (-1,1):
        post(f,s*(w/2-.064),t,z,1.269,.031,'ironInk')
        sphere('Finial',f.p(s*(w/2-.064),t,z+1.315),.073,'ironInk',7,4)
def window(f,x,t,z,r,style=1,s=1,h=1):
    a=r.choices((0,1,2,3,4,5),(24,12,8,13,16,27) if style==1 else (34,14,11,9,28,4))[0]
    snap(f,'Sash '+str(a),x,t,z,(s,1,h))
    if style>=0:snap(f,'Head '+str(style),x,t-.037,z,(s,1,h))
def round_bay(cx,cy,a,z,h,r,levels,style=1,cap=True):
    m='brickHall' if style==1 else 'brickBaked'
    cyl('Bow',(cx,cy,(h+z)/2),r,h-z,m,20)
    rng=Random(round(100*cx))
    for i,t in enumerate(levels):
        count=4 if r>2 else 3
        for j in range(count):
            ang=a+(j-(count-1)*.5)*.627
            f=Face(cx,cy,ang)
            window(f,0,r+.01,t,rng,style if (i or style==1) else 2,.721 if r<2 else .889,.914)
        for w in (t-.327,t-.176):cyl('Torus',(cx,cy,w),r+.111,.109,'brickBaked' if i or style==1 else 'trim',22)
    for z,h1,d in [(h-.12,.181,.087),(h+.093,.176,.162),(h+.216,.103,.263)]:
        cyl('Bow string',(cx,cy,z),r+d,h1,'brickBaked' if style==1 else 'trim',22)
    if cap:
        cyl('Turret',(cx,cy,h+1.718),r+.197,2.831,'slate',20,.382)
        for j in range(10):
            a1=j*tau/10
            beam('Rib',(cx+(r+.184)*cos(a1),cy+(r+.184)*sin(a1),h+.314),(cx+.373*cos(a1),cy+.373*sin(a1),h+3.152),.043,'lead',6)
        cyl('Fleche',(cx,cy,h+3.438),.163,.892,'lead',9,.021)
        sphere('Ball',(cx,cy,h+3.887),.131,'metalOld',7,4)
def portico(f,name='GORDON MANSIONS',tone_='trim'):
    for s in (-1,1):
        f.l(s*1.137,.599,.074,3.984,.391,.561,tone_,'Side post')
        for z,d,w in [(.64,.617,.476),(3.397,.778,.643),(3.531,.863,.694)]:
            f.b(s*1.139,.612,z,w,d,.134,tone_,'Cornice')
        cyl('Column',f.p(s*.925,.944,1.918),.137,2.81,tone_,10,.124)
        for z in (.51,.642,3.243,3.317):cyl('Collar',f.p(s*.925,.944,z),.177,.087,'stoneDoll',12)
    f.b(0,.351,1.77,1.915,.539,3.493,'tpGrille','Recess')
    f.b(0,.688,1.744,1.588,.117,2.96,'tpForest','Door')
    for x in (-.396,.396):
        for z in (1.113,2.418):relief(f,x,.751,z,.628,1.095,'tpBrass',.026,.039)
        barrel(f,x*.447,.749,1.677,.068,.393)
    for j in range(3):
        x=(j-1)*.627;roundtop(f,x,.782,3.246,.262,.329,.115,'windowGrey');arch(f,x,.829,3.241,.259,.327,.063,.227,tone_)
    for z,w,m in ((3.717,2.877,'stoneDoll'),(3.873,2.99,tone_),(4.188,3.123,'stoneDoll')):f.b(0,.674,z,w,.806,.209,m,'Lintel')
    f.b(0,.729,4.001,2.832,.671,.327,tone_,'Panel')
    tone(f,name,0,1.099,4.001,.174,'tpGrille')
    roundtop(f,0,.921,4.226,1.381,.944,.586,tone_);arch(f,0,1.111,4.198,1.379,.943,.169,.531,'stoneDoll')
    for j in range(3):f.b(0,.82,.068+j*.119,2.208,1.663-j*.393,.123,'step','Step')
def gordon():
    group(Z+'14 / Gordon Mansions • Huntley Street')
    body(748992326,21.962,'brickHall');body(-11859924,22.07,'brickHall')
    # Secondary roof masses sit behind the mansard profile.
    block('Roof core',197.617,231.713,-191.691,-172.276,21.79,25.088,'slate')
    block('Roof core',193.629,231.683,-154.202,-143.956,21.925,24.953,'slate')
    block('Roof core',194.317,231.721,-140.602,-133.096,21.966,24.892,'slate')
    block('Roof core',225.646,231.601,-146.437,-138.518,21.994,24.884,'slate')
    rng=Random(414)
    def facade(a,b,n,portal=0):
        f,w=line(a,b);stride=w/n
        for z,h,t,d,m in [(.57,1.114,.166,.432,'stockCoal'),(1.051,.157,.232,.544,'stoneStreak'),(4.183,.201,.17,.477,'brickBaked'),(4.369,.091,.213,.416,'brickBaked'),(17.865,.137,.217,.477,'brickBaked'),(21.364,.231,.22,.593,'brickBaked'),(21.617,.311,.317,.631,'brickHall'),(21.912,.177,.388,.722,'brickBaked')]:
            f.b(0,t,z,w,d,h,m,'String course')
        g=f.offset(-w/2,0,pi/2)
        g.poly([(0,21.874),(2.119,25.154),(2.169,21.874)],0,w,'slate','Mansard')
        for j in range(n):
            x=-w/2+(j+.5)*stride
            # Dark fluted terracotta banding interleaved with canted bays.
            project=j%3==0 and j!=portal
            e=.53 if project else .143
            if project:
                f.b(x,.298,11.784,stride-.087,.597,21.687,'brickBaked','Bay')
                for i in (-1,1):f.b(x+i*(stride/2-.145),.608,11.462,.219,.151,21.418,'brickHall','Pier')
            elif j!=portal:
                f.b(x-stride/2,.058,11.791,.222,.303,20.714,'brickBaked','Pier')
            for i in range(6):
                z=1.507+3.429*i
                if j==portal and i<=1:continue
                if j in (1,n-2) and i==4:continue
                if stride>2.784:
                    for a in (-1,1):window(f,x+a*.625,e+.153,z,rng,1,.824,.994 if i!=5 else .872)
                else:window(f,x,e+.151,z,rng,1,1.142,.956)
                if project:
                    f.b(x,.619,z-.242,stride+.057,.282,.123,'brickHall','Band')
                    f.b(x,.613,z-.398,stride-.046,.342,.142,'brickDoll','Band')
            if j==portal:
                portico(f.offset(x,.088))
                window(f,x,.251,5.643,rng,1,.822,.783)
            elif j in (1,n-2):
                f.b(x,.277,16.577,2.073,.741,2.984,'brickBaked','Blind bay')
                arch(f,x,.745,16.237,.884,.756,.155,.256,'brickHall',11)
                ring(f,x,.756,16.435,.477,.072,'brickDoll',11)
                boss(f,x,.774,16.423,.286,.106,'brickHall')
            if j%5==2:
                snap(f,'Red chimney',x,-2.283,24.476)
            if j%5==1 and 1<j<n-1:snap(f,'Terracotta gable',x,.111,21.357,(.941,1,1))
            elif j%2==0:
                f.b(x,-.727,23.074,1.511,1.483,1.868,'lead','Dormer')
                f.b(x,.006,23.965,1.683,.523,.108,'stoneStreak','Hood')
                snap(f,'Sash 5',x,.067,22.298,(.975,1,.688))
        if portal>=0:
            x=-w/2+(portal+.5)*stride
            for a,b in ((-w/2,x-1.603),(x+1.603,w/2)):
                if b-a>.249:railing(f.offset((a+b)/2),b-a,.891)
        else:railing(f,w,.965)
    facade((233.208,-170.867),(197.586,-170.485),12,9)
    facade((192.431,-155.594),(229.818,-155.782),12,9)
    facade((233.352,-193.932),(233.865,-171.773),7,3)
    facade((233.428,-152.619),(233.717,-133.817),6,3)
    facade((231.341,-131.653),(193.499,-131.82),13,-1)
    round_bay(231.443,-154.399,pi*.282,.086,25.774,2.118,[1.442+3.409*i for i in range(7)])
    round_bay(231.51,-133.486,pi*.732,.086,25.73,2.168,[1.422+3.409*i for i in range(7)])
    round_bay(231.881,-172.938,.73*pi,.072,23.146,2.068,[1.51+3.46*i for i in range(6)])
    streetname(Face(231.768,-170.599,pi),'HUNTLEY STREET','WC1',3.36,4.939,.639)
    streetname(Face(233.773,-153.356,pi/2),'TORRINGTON PLACE','WC1',3.837,4.631,.652)
    # Above the two-storey former Mullard House, the flank wall is pale painted brick.
    side,u=line((218.559,-193.316),(232.531,-193.959))
    side.b(0,.053,15.586,u,.163,12.738,'trim','Painted flank')
    for i in range(6):side.b(0,.142,10.149+i*2.174,u,.028,.033,'stoneDoll','Bed joint')
    camera(478,'Gordon Mansions • terracotta bays',(246.592,-166.937,1.749),(227.301,-152.995,9.581),22)
def pub():
    group(Z+'15 / Woburn Mansions • The Marlborough Arms')
    body(40770461,20.144,'brickBaked',4.166)
    body(41854690,20.097,'brickHall',4.149)
    block('Corner roof',250.692,266.164,-182.944,-172.374,20.031,22.701,'slate')
    block('Return roof',249.912,255.237,-198.943,-181.197,20.026,22.484,'slate')
    block('Corner range',251.274,267.838,-184.155,-173.166,-.326,4.246,'tpBark')
    block('Rear',251.313,257.63,-200.031,-184.089,-.19,4.204,'tpBark')
    block('Rear',257.566,263.027,-200.684,-194.132,-.19,4.182,'tpBark')
    rng=Random(290)
    def wblock(a,b,n):
        g,w=line(a,b);d=w/n
        for z,t,h,m in [(4.217,.122,.429,'trim'),(4.628,.189,.214,'trim'),(11.888,.036,.141,'stoneDoll'),(19.522,.112,.448,'trim'),(19.916,.228,.179,'stoneDoll'),(20.106,.254,.261,'trim')]:
            g.b(0,t,z,w,.503,h,m,'String')
        for j in range(n):
            x=(j+.5)*d-w/2
            e=.591 if j%3==0 else .046
            if e>.4:
                g.b(x,.242,11.936,d-.29,.586,15.181,'trim','White oriel')
                g.b(x,.312,11.967,d-.441,.492,14.979,'wallIvory','Stucco')
            for i in range(4):
                z=5.235+i*3.824
                if j%3==0:
                    for t in (-1,1):window(g,x+t*.651,e+.077,z,rng,2 if i!=3 else 0,.854,1.163)
                else:window(g,x,e+.039,z,rng,2,1.066,1.102)
            if j%3==1:
                g.b(x,.529,8.635,d+.129,.983,.271,'trim','Balcony')
                for a in (-1,1):snap(g,'Iron guard',x+a*d*.253,1.002,8.767,(d/2/1.211,1,1.112))
                for s in (-1,1):g.b(x+d*.442*s,.481,9.284,.037,1.039,.927,'ironInk','Side panel')
            if j%4==2:snap(g,'Red chimney',x,-1.431,21.74)
            g.b(x,-.841,21.071,1.41,1.293,1.665,'lead','Dormer')
            snap(g,'Sash 0',x,-.187,20.446,(.909,1,.613))
        roof=g.offset(-w/2,0,pi/2)
        roof.poly([(0,20.161),(2.044,22.881),(2.099,20.161)],0,w,'slate','Mansard')
        return g,w
    a,wa=wblock((267.962,-170.458),(250.471,-170.107),6)
    b,wb=wblock((248.731,-171.971),(248.305,-193.349),7)
    c,wc=wblock((248.305,-193.349),(248.192,-200.426),2)
    v,w=line((250.47,-170.111),(248.737,-171.979))
    round_bay(250.87,-172.136,v.a,4.334,19.807,1.807,[5.158+3.853*i for i in range(4)],2,False)
    for i in range(4):
        g=Face(250.87,-172.136,v.a+(i-1.5)*.596)
        for z,d,r,R in ((4.754,.376,.178,.156),(6.223,2.628,.134,.117),(7.643,.214,.141,.188)):
            cyl('Ionic post',g.p(0,1.929,z),r,d,'trim',10,R)
    for z,r in ((4.534,2.063),(7.861,2.07),(8.064,2.109)):cyl('Round band',(250.87,-172.136,z),r,.156,'trim',28)
    v.b(0,-.403,1.798,w+.214,.767,3.686,'tpBark','Entry')
    v.b(0,.037,1.588,1.823,.183,2.904,'tpUmber','Door')
    for s in (-1,1):
        for z,h in ((.67,.873),(1.984,1.622)):
            v.b(s*.402,.146,z,.696,.061,h,'windowGrey' if z>1 else 'tpBark','Panel')
            relief(v,.406*s,.177,z,.723,h+.025,'tpBrass',.034,.057)
        barrel(v,.195*s,.113,1.441,.153,.574,'tpBrass')
        post(v,s*1.039,.217,.002,3.369,.104,'ironInk')
        snap(v,'Pub planter',s*1.228,.51,.019)
    roundtop(v,0,.18,2.841,.838,.628,.13,'windowGrey')
    arch(v,0,.289,2.849,.839,.632,.1,.184,'tpBrass',11)
    v.b(0,.119,3.845,w+.141,.699,.677,'ironInk','Fascia')
    tone(v,'Nº  36',0,.485,3.871,.302,'tpGold')
    lamp(v,0,.48,3.173)
    def front(g,w,n):
        step=w/n
        for j in range(n):
            x=(j+.5)*step-w/2
            h=g.offset(x)
            h.b(0,-1.131,1.838,step,2.204,3.729,'tpUmber','Interior')
            h.b(0,.042,1.932,step-.272,.171,2.469,'windowAmber' if j%2 else 'windowGrey','Front')
            for k in range(4):
                h.b((k-1.5)*step*.22,.186,1.899,.044,.099,2.112,'tpBrass','Lead')
                if k%2:
                    sphere('Lamp',h.p((k-1.5)*step*.198,.151,2.289),(.123,.031,.148),'opalFlax',9,5)
            for z in (.841,2.448,3.166):h.b(0,.139,z,step-.085,.178,.107,'tpUmber','Astragal')
            h.b(0,.021,.444,step,.36,.811,'ironInk','Dado')
            for k in range(4):relief(h,(k-1.5)*step*.231,.226,.448,step*.208,.536,'tpBrass',.031,.044)
            h.b(-step/2,.133,1.762,.347,.358,3.483,'ironInk','Panelled pier')
            for z in (.155,3.224,3.353):
                h.b(-step/2,.191,z,.489,.476,.104,'tpBrass','Capital')
            snap(h,'Cafe table',0,1.263,.017)
            if j%2==0:
                h.b(0,1.884,.528,1.668,.041,.754,'tpWine','Cafe barrier')
                for s in (-1,1):post(h,.857*s,1.89,.026,.957,.016)
                tone(h,'MARLBOROUGH ARMS',0,1.921,.572,.089,'tpGold')
        for z,d,h,m in [(3.579,.556,.111,'tpBrass'),(3.874,.454,.549,'ironInk'),(4.217,.598,.129,'tpBark')]:g.b(0,.129,z,w,d,h,m,'Fascia')
        tone(g,'M A R L B O R O U G H    A R M S',0,.376,3.889,.343,'tpGold')
        for x in (-w*.437,w*.437):
            ring(g,x,.393,3.888,.201,.023,'tpGold',11);tone(g,'36',x,.446,3.867,.128,'tpGold')
        # Three-dimensional red canvas awning, segmented valance and stays.
        c=g.offset(-w*.425,0,pi/2)
        c.poly([(-1.739,2.903),(-.167,3.41),(-.161,3.476),(-1.739,2.972)],0,w*.85,'tpWine','Awning')
        g.b(0,1.72,2.846,w*.85,.068,.171,'tpWine','Valance')
        for i in range(5):
            x=(i-2)*w*.208
            g.rod((x,.18,2.576),(x,1.71,2.933),.024,'tpGrille')
        h=g.offset(-w*.316,.403,pi/2)
        h.rod((0,.062,4.457),(-1.537,.062,4.457),.043,'tpBrass')
        for x in (-.463,-1.313):h.rod((x,.063,4.426),(x,.063,4.216),.014,'ironInk')
        h.b(-.888,.062,3.736,1.012,.19,1.201,'tpForest','Pub sign')
        for s in (-1,1):
            j=h.offset(-.889,.169*s+.061,0 if s>0 else pi)
            ring(j,0,.011,3.797,.324,.023,'tpGold',14)
            tone(j,'36',0,.036,3.812,.259,'tpGold')
            tone(j,'MARLBOROUGH',0,.036,3.249,.091,'tpGold')
    front(a,wa,4)
    front(b.offset(-2.981),wb-5.962,4)
    streetname(a,'HUNTLEY STREET','WC1',6.841,4.869,.64)
    streetname(b,'TORRINGTON PLACE','WC1',-8.482,4.862,.413)
    camera(477,'Marlborough Arms • Huntley Street',(238.434,-159.531,1.713),(250.247,-172.42,6.687),21)
    return b.offset(wb/2-2.981),c
def retail(b,c):
    group(Z+'16 / Torrington Place • windows of the local shops')
    body(41854689,20.897,'stockHearth',4.018)
    block('Rear',251.351,262.36,-217.761,-200.361,-.17,4.138,'tpBark')
    from torrington_west import display
    f,w=line((248.196,-200.393),(247.911,-217.632))
    for i in range(5):
        u=(i-2)*w/5
        for j in range(4):panes(f,u,.031,6.147+j*3.816,2.943,2.782,3,'windowGrey' if j%3 else 'tpFilter','steel')
        f.b(u-w/10,.159,12.491,.396,.488,16.872,'stoneDoll','Pilaster')
        f.b(u,.233,20.871,w/5,.874,.294,'stoneStreak','Cornice')
    for a,l,s,m in ((b,5.953,'CAFFÈ', 'tpWine'),(c,7.013,'C A F F È    P R E S T O','tpForest'),(f.offset(-w/3),w/3,'XI’AN    DAGE','tpRed'),(f,w/3,'S.S.    NEWSMART','tpIndigo'),(f.offset(w/3),w/3,'YO   HOME','tpForest')):
        display(a,l,'bar' if 'NEWS' not in s else 'optical','tpGrille',2.766,-.176,3.353)
        a.b(0,.027,3.584,l,.447,.897,m,'Fascia')
        tone(a,s,0,.268,3.636,.298,'inkwhite')
        a.b(0,.311,3.041,l+.016,.614,.206,m,'Canopy')
        a.b(l*.289,.587,1.141,.823,.117,1.188,'tpGrille','Menu')
        for j in range(6):a.b(l*.289,.658,1.537-j*.134,.661-(j%3)*.108,.021,.018,'tpIvory','Menu text')
        for s in (-1,1):post(a,l*.289+s*.333,.589,.016,1.813,.014,'tpBrass')
def build():
    kits();gordon();b,c=pub();retail(b,c)
