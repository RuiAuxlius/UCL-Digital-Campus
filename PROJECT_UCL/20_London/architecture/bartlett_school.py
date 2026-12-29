"""22 Gordon Street | Wates House / Hawkins\\Brown, 2016.

Levels are transcribed in metres from HB 1410_00_250 rev. May 2014.
Old frame and new bay rhythms are fitted to OSM 483804431. Consult
research/bartlett_sources.md for the evidence and uncertainties.
"""
from bartlett_parts import *
from bartlett_studio import desks,booklet
P='41 22 Gordon Street / '
A=Frame(-82.193,111.895,.114,-.061)
L=(0.,4.125,7.275,10.425,13.575,16.725,20.25,24.075,26.075)
# Door on Gordon Street from the OSM node. x0 = Endsleigh Gardens.
E=23.169
def edge(y):return 26.982-.0403*y
def pitch(y):return 26.075-max(y-27.65,0)*.171

def glazing(f,w,h,opaque=False,simple=False):
    # Flush glass is set back behind a 420 mm reveal and the 90 mm oak subframe.
    f.b(0,.361,h/2,w,.019,h,'btMilk' if opaque else 'clearPane','DGU')
    for s in (-1,1):
        x=s*(w*.5-.029)
        f.b(x,.349,h/2,.061,.14,h,'btSmoke','Capped jamb')
        if not simple:
            f.b(x-s*.026,.477,h/2,.085,.136,h,'oakLight','Timber return')
            f.b(x-s*.071,.543,h/2,.014,.024,h,'oakMid','Shadow line')
    for z in (.036,h-.036):
        f.b(0,.314,z,w,.187,.068,'btDull','Head / sill')
        if not simple:f.b(0,.477,z,w,.138,.078,'oakLight','Window stool')
    f.b(0,.139,.005,w+.044,.375,.042,'btZinc','Sill flashing')
    f.b(0,-.04,.004,w+.021,.034,.064,'btDull','Drip')
    if h>2.3 and not opaque and not simple:
        f.b(-w*.5+.096,.548,1.143,.018,.035,.19,'brushedMetal','Window stay')

def bands(f,width,n,start=2,stop=7,rear=False,corner=False):
    # Photograph counted twelve punched lights to each row on Gordon St.
    step=(width-.576)/n; opening=step*.691
    for j in range(n+1):
        u=.288+j*step
        ws=step-opening
        if j==0:u=(u+.5*ws)/2;ws=2*u
        if j==n:u=width-(.288+.5*ws)/2;ws=2*(width-u)
        z=L[start]-.36;Z=L[stop]-.063
        f.b(u,.259,(z+Z)*.5,ws,.515,Z-z,'btLime','Stretcher-bond blade')
        f.b(u,.531,(z+Z)*.5,ws-.013,.055,Z-z,'wallIvory','Internal lining')
    for i in range(start,stop):
        z=L[i];Z=L[i+1]
        h=.58 if i==5 else .486 if i==start else .148
        if i==start or i==5:
            f.b(width*.5,.238,z-.064,width,.481,h,'btLime' if i==5 else 'btGBand','Projecting beam casing')
            if i==start:
                f.b(width*.5,.263,z-h*.5-.102,width,.589,.078,'btMill','Base shadow gap')
                for k in range(1,n):f.b(.288+step*k,-.005,z-.068,.008,.021,h,'btMill','Panel gap')
        else:
            f.b(width*.5,.361,z-.112,width,.117,.454,'btGlaze','Ventilated spandrel')
        for j in range(n):
            x=.288+(j+.5)*step;z0=z+(.226 if i in (start,5) else .075);Z0=Z-(.36 if i in (4,6) else .31)
            q=f.sub(x,0,z0)
            glazing(q,opening,Z0-z0,simple=rear)
            if not rear and i>=2:
                for offset in (-.158,.158):
                    f.b(x+offset,.568,Z0-.125,.041,.024,.124,'btMill','Blind retainer')
            if j%3==1 and not rear:
                f.c(x,.989,Z0-.104,.014,.437,'btMill','Drop wire',6)
                f.place('GS • downlight',x,.989,Z0-.299)
    if stop==7:
        f.b(width*.5,.261,25.753,width,.534,.654,'btLime','Parapet fascia')
        f.b(width*.5,.251,26.097,width+.044,.577,.054,'btZinc','Zinc coping')
        for j in range(n):
            x=.288+(j+.5)*step
            f.b(x,.328,24.589,opening,.122,1.692,'btMilk','Opaque head box')
            for s in (-1,1):f.b(x+s*(opening*.5-.016),.293,24.6,.039,.123,1.684,'btSmoke','Head flange')
        # Return the parapet piers to the coping between blind panels.
        for j in range(n+1):
            x=.288+j*step
            ws=step-opening
            if j==0:x=(x+.5*ws)/2;ws=2*x
            if j==n:x=width-(.288+.5*ws)/2;ws=2*(width-x)
            f.b(x,.26,24.702,ws,.517,1.463,'btLime','Attic blade')

def lower(f,w,n,door=None):
    # Bronze mullions to the gallery. The upper band is insulated, not see-through.
    d=w/n
    for i in range(n+1):
        x=d*i
        f.b(x,0,3.443,.07,.173,6.896,'btOxide','Bronze box section')
        f.b(x,-.106,3.443,.023,.058,6.896,'btMill','Pressure plate')
    for i in range(n):
        x=(i+.5)*d
        if i!=door:
            f.b(x,.019,1.848,d-.056,.018,3.684,'clearPane','Low iron shopfront')
        else:
            f.sub(x,0,0).glazeddoor(d-.144,2.716,opened=True)
            f.b(x,.023,3.267,d-.064,.016,.861,'clearPane','Transom light')
        f.b(x,.018,5.28,d-.058,.126,3.086,'btMilk','Ceramic frit')
        f.b(x,0,3.707,d,.157,.079,'btMill','Transom')
        f.b(x,0,.05,d,.177,.1,'btOxide','Kick plate')
        f.b(x,0,6.871,d,.176,.101,'btMill','Head closure')
        if i%4==2:f.b(x,.123,5.23,d-.059,.094,3.11,'btPly','Inner lining')
        else:f.b(x,.121,5.23,d-.059,.093,3.11,'wallIvory','Inner lining')

def facade():
    g.group(P+'01 Gordon Street / Deep reveals and timber')
    bands(A,20.5,12)
    lower(A.sub(1.019,1.163),18.86,12)
    # Continuous black metal lining under the 1.16 m front overhang.
    A.b(10.246,.69,6.846,20.47,1.362,.08,'btDull','Gallery soffit')
    for i in range(14):A.b(.318+i*1.524,.686,6.799,.013,1.345,.023,'btMill','Panel crease')
    # Reveal at the stair extension. Four architectural fins and a glazed lantern.
    g.group(P+'01 Gordon Street / Four lights and the entrance')
    a,b=20.47,26.595
    step=(b-a)/4.
    for j in range(5):
        x=a+j*step
        A.b(x,.978,16.244,.083,.899,18.606,'btMill','Black anodised blade')
        A.b(x,.512,16.249,.115,.06,18.566,'btDull','Blade nose')
        A.b(x,1.422,16.166,.116,.13,18.493,'btOxide','Back flange')
    for i in range(2,7):
        z=L[i];Z=L[i+1]
        A.curtain((a+b)*.5,1.2,b-a,z+.141,Z-.173,4,'btDull',mid=z+1.082,name='Entrance bay')
        A.b((a+b)/2,1.179,z-.047,b-a,.193,.418,'btSmoke','Floor fascia')
        A.b((a+b)/2,.984,z-.28,b-a,.947,.112,'btMill','Brise soleil')
    A.curtain((a+b)/2,1.185,b-a,24.006,25.37,4,'btMill','btMilk',name='Attic')
    A.b((a+b)/2,1.033,25.358,b-a,.995,.541,'btLime','Return parapet')
    A.b((a+b)/2,.996,25.651,b-a,.99,.056,'btZinc','Coping')
    A.b(26.714,1.015,12.852,.441,1.018,25.64,'btLime','Outer cheek')
    A.b(20.111,1.668,3.467,.461,1.581,6.943,'btOxide','Opaque end return')
    A.b(21.006,1.697,3.465,1.36,1.142,6.923,'oakMid','Entrance lining')
    for k in range(18):
        A.b(20.354+.072*k,1.115,3.463,.038,.074,6.916,'oakLight','Oak batten')
    A.b(24.08,1.122,6.786,5.73,1.26,.133,'oakMid','Entrance head')
    for k in range(4):A.c(21.594+k*1.247,1.06,6.713,.063,.022,'opalWarm','Recessed light')
    A.sub(E,1.537,.01).glazeddoor(2.21,3.055,'btMill',True)
    A.curtain(21.856,1.537,.326,0,3.203,1,'btMill',name='Door sidelight')
    A.curtain(25.435,1.537,2.176,0,3.203,2,'btMill',name='Door sidelight')
    A.curtain(24.073,1.537,4.869,3.218,6.723,3,'btMill',mid=5.948,name='Lantern')
    A.b(24.086,1.456,3.225,4.885,.18,.242,'btMill','Sign fascia')
    A.text('22   G O R D O N   S T R E E T',24.09,1.361,3.218,.127,'btCream')
    A.b(20.988,1.064,1.722,.792,.058,.935,'btSmoke','Estate plaque',r=.005)
    A.text('UCL',21.096,1.027,2.013,.191)
    A.text('The Bartlett',20.973,1.026,1.704,.115)
    A.text('School of Architecture',20.986,1.026,1.563,.059)
    A.b(20.917,1.015,1.131,.104,.081,.181,'brushedMetal','Intercom')
    A.b(20.918,.972,1.153,.067,.012,.064,'black','Black lens')
    A.b(23.23,2.145,.004,2.868,3.707,.009,'btDull','Threshold mat')
    for i in range(37):A.b(23.23,.434+.094*i,.01,2.849,.009,.007,'brushedMetal','Threshold rib')
    A.b(23.624,.851,-.057,6.531,1.411,.113,'btFlagstone','Porch landing')
    # Open corner under the front overhang.
    A.b(20.283,.723,-.046,1.168,1.224,.091,'btScreed','Corner landing')
    g.group(P+'02 Endsleigh Gardens / Ground and first')
    west=A.sub(0,55.33,0,-pi/2)
    lower(west.sub(47.426,1.017),6.289,4)
    A.b(1.055,1.392,3.434,.163,.563,6.873,'btOxide','Corner post')
    A.b(.612,4.564,6.85,1.189,7.699,.094,'btDull','Corner soffit')
    # The two-level retained concrete undercroft behind the projecting masonry.
    w=47.426;W=west.sub(0,.936)
    for i in range(16):
        step=w/16;x=(i+.5)*step
        for z,Z in ((-.029,L[1]),(L[1],L[2]-.361)):
            W.b(x-step*.5,0,(z+Z)/2,.43,.388,Z-z,'btGBand','Clad column')
            if i==13 and z<0:
                W.sub(x,0).glazeddoor(1.84,2.675,'btOxide',True)
                for s in (-1,1):W.curtain(x+1.145*s,0,.355,z,2.807,1,'btOxide')
                W.curtain(x,0,step-.427,2.818,Z,2,'btOxide')
            else:W.curtain(x,0,step-.417,z+.135,Z-.325,2,'btOxide',mid=Z-.948)
            W.b(x,0,Z-.154,step,.284,.348,'btMilk','Frieze')
            W.b(x,0,z+.063,step,.236,.16,'btOxide','Base run')
    W.b(w,0,3.44,.44,.42,6.88,'btGBand','Jamb')
    A.b(.5,31.679,6.844,1.003,47.51,.092,'btGBand','Return soffit')
    g.group(P+'02 Endsleigh Gardens / Sloped upper storey')
    bands(west,55.33,34,2,5,True)
    bands(A.sub(0,27.65,0,-pi/2),27.65,17,5,7,True)
    # Double-height corner window beyond level 5 and tilted glazing.
    for face in [A.sub(0,0,0,-pi/2),A.sub(19.734,0,0,pi/2)]:
        d=25.083/16
        for i in range(16):
            y=27.65+d*(i+.5);h=pitch(y)-.47;f=face.sub(-y if face.x==A.x else y)
            t=L[5]-.227
            if i<5 and face.x==A.x:
                f.b(0,.236,t+.167,d,.373,.34,'btLime','Terrace base')
                f.curtain(0,.211,d,t+.338,h,1,'btDull',mid=L[6]+.119,name='Terrace screen')
            else:
                f.b(-d*.5,.221,(t+h)/2,.382,.417,h-t,'btLime','Attic pier')
                f.curtain(0,.327,d-.348,t,h+.135,1,'btDull',mid=L[6] if i<12 else None,name='Strip light')
            f.b(0,.211,t,d,.412,.437,'btLime','Open joint')
    # Deliberately tangent returns rather than an axis-aligned fill at the party wall.
    g.group(P+'03 Rear and south return')
    east=A.sub(19.747,28.06,0,pi/2)
    bands(east,27.27,11,1,5,True)
    rear=A.sub(19.747,55.33,0,pi)
    bands(rear,19.747,7,1,5,True)
    rear.curtain(9.874,.363,19.745,0,3.903,8,'btMill',mid=3.113)
    rear.b(9.876,.374,3.992,19.739,.32,.486,'btMilk','Rear spandrel')
    east.b(13.552,.238,1.584,27.158,.427,3.939,'btGBand','Service elevation')
    east.sub(21.3,0,0).glazeddoor(2.001,2.44,'btMill',False)
    back=A.sub(19.747,52.733,0,pi)
    back.curtain(9.874,.2,19.75,L[5],pitch(52.733)-.426,10,'btDull',mid=17.53,name='Rear studio')
    rear.b(9.885,.125,L[5],19.766,.278,.518,'btLime','Terrace nosing')
    rear.balustrade(.147,.226,19.671,.226,L[5],L[5])
    for x in (.094,19.644):A.balustrade(x,52.759,x,55.112,L[5],L[5])
    ext=A.sub(edge(.589),.589,0,pi/2+.040278)
    for i in range(7):
        z,Z=L[i:i+2]; ext.b(13.794,.179,z-.039,27.621,.366,.398,'btDull','Edge beam')
        ext.curtain(13.79,.23,27.614,z+.157,Z-.219,16,'btMill',mid=z+.959,name='Southern curtain wall')
    ext.b(13.83,.172,24.639,27.65,.35,1.87,'btLime','Parapet')
    end=A.sub(edge(28.124),28.124,0,pi)
    for i in range(7):
        z,Z=L[i:i+2];end.b(3.031,.152,z-.042,6.069,.325,.405,'btDull','Edge beam')
        end.b(2.937,.12,z+(Z-z)/2,5.863,.249,Z-z,'wallIvory','White stair wall')
        end.b(2.937,-.027,z+(Z-z)/2,5.862,.059,Z-z,'btLime','Brick return')
    end.b(3.055,.172,24.688,6.212,.377,2.053,'btLime','Parapet')
    east.b(.074,.212,21.337,.519,.329,8.624,'btLime','Roof hinge')

def deck():
    g.group(P+'04 Wates House / Retained frame')
    # Five plates, then the sixth floor terminates before the rear gable.
    for i,z in enumerate(L[:7]):
        front=1.15 if i==0 else 7.873 if i==1 else .435
        back=44.5 if i==6 else 52.72 if i==5 else 55.17
        right=19.558
        shape=[(.963 if i<2 else .417,front),(20.24,front),(20.24,1.59 if i!=1 else front),
               (edge(1.59 if i!=1 else front)-.196,1.59 if i!=1 else front),
               (edge(21.98)-.196,21.98)]
        if i>0:shape.extend([(19.021,21.98),(19.021,27.993),(19.558,27.993)])
        else:shape.extend([(edge(27.997)-.196,27.997),(19.558,27.997)])
        shape.extend([(right,back),(.963 if i<2 else .417,back)])
        if i==1:shape.pop(2)
        A.slab(shape,z-.252,z-.025,'concreteFine','Retained slab %s'%i)
        A.slab(shape,z-.025,z,'btScreed','Polished surface %s'%i)
        if i==0:A.b(19.911,1.487,-.086,.772,.833,.166,'btScreed','Porch pier')
        if i==5:A.b(9.92,54.019,z-.09,19.304,2.78,.178,'btGBand','Rear gallery')
        if i==6:
            A.b(9.852,44.494,z-.152,19.345,.24,.323,'btDull','Deck edge')
            A.balustrade(.626,44.352,19.089,44.352,z,z)
        for x in (2.129,7.394,12.216,17.992):
            for y in (8.042,14.141,20.24,26.339,32.438,38.537,44.636,50.735):
                if i==6 and y>44.499:continue
                H=L[i+1]-z-.25
                A.b(x,y,z+H*.5,.376,.436,H,'concreteFine','Retained column',r=.007)
                if i<5:A.b(x,y,L[i+1]-.391,.519,.549,.321,'concreteFine','Haunch')
        for y in (8.042,14.141,20.24,26.339,32.438,38.537,44.636,50.735):
            if y>back-.25 or i==0 and y<8.:continue
            A.b(9.807,y,L[i+1]-.362,17.521,.315,.293,'concreteFine','Drop beam')
    # A transfer line concealed behind the opaque band above the gallery.
    for x in (2.15,7.385,12.21,18.0):
        A.b(x,1.725,3.422,.155,.2,6.852,'btMill','Steel column')
        for j in (-1,1):A.b(x,1.725+j*.095,3.422,.235,.028,6.852,'btDull','Flange')
    # Continuously sloping roof after the original footprint.
    g.group(P+'05 Roof / Building services')
    A.b(13.129,14.159,23.945,25.742,27.795,.258,'concreteFine','Roof')
    A.b(13.143,14.113,24.139,25.755,27.832,.131,'btZinc','Warm roof')
    for x in (.183,19.488):A.bar((x,27.64,25.764),(x,52.798,21.461),.431,.619,'btLime','Raking parapet')
    A.bar((9.826,27.658,25.659),(9.826,52.756,21.368),19.378,.364,'btZinc','Pitched zinc')
    A.b(9.849,27.715,24.747,19.573,.195,1.87,'btDull','Roof transition')
    A.b(9.867,52.754,21.466,19.759,.333,.532,'btLime','Rear parapet')
    for i in range(31):
        x=.506+.623*i
        A.bar((x,27.717,25.86),(x,52.756,21.566),.037,.059,'btGBand','Standing seam')
    for y in (3.813,10.5,21.56):
        ac_pods(A,4.378,y,24.222,4)
    for x in (2.718,12.348):A.b(x,13.152,24.599,.584,20.75,.682,'btZinc','Insulated duct')
    for y in (10.408,15.939):
        A.b(17.387,y,25.787,8.143,4.764,3.24,'btZinc','Plant enclosure')
        A.b(17.387,y,27.449,8.295,4.847,.169,'btDull','Cover')
        for j in range(25):A.b(17.386,y-2.415,24.491+j*.108,7.845,.138,.055,'btDull','Acoustic louvre')
    for j in range(7):
        A.b(13.736+1.219*j,13.211,25.723,.053,10.478,3.26,'btGBand','Plant seam')
    # Raised screen terrace in the footprint of the high-level open bay.
    for y in (28.54,30.27,32.0,33.73,35.46):A.b(3.669,y,20.291,5.827,.092,.077,'btGBand','Terrace joint')

# The social stair is a continuous return around a real, six-flight light well.
R=24.519;Q=20.127;W=1.524;Y0=21.98;Y1=25.924;YM=26.841
def stairpoints(i):
    z0,z1=L[i:i+2];u=(z0+z1)/2
    return [(R,Y0,z0),(R,Y1,u),(R,YM,u),((R+Q)*.5,YM,u),(Q,YM,u),(Q,Y1,u),(Q,Y0,z1)]
def stair():
    for i in range(6):
        g.group(P+'06 Social stair / %d to %d'%(i,i+1))
        z,Z=L[i:i+2];M=(z+Z)*.5
        steps=12 if i==0 else 10
        h=(Z-z)/(2*steps);l=(Y1-Y0)/steps
        f=A
        for x,sign,a,b in [(R,1,z,M),(Q,-1,M,Z)]:
            y=Y0 if sign>0 else Y1
            for j in range(steps):
                v=y+sign*(j+.5)*l;t=a+(j+1)*h
                f.b(x,v,t-.027,W,l+.013,.054,'oakLight','Oak tread',r=.003)
                f.b(x,v-sign*(l*.5-.015),t-h*.5-.031,W,.033,h+.008,'oakMid','Solid riser')
                for s in range(2):
                    f.b(x,v-sign*(l*.5-.027-.01*s),t+.001,W-.036,.005,.0025,'btOxide','Anti-slip insert')
                f.b(x,v-sign*(l*.5-.002),t-.021,W-.014,.026,.037,'btTan','Lipped edge')
            # A separate timber skin on the underside with jointed boards.
            f.bar((x,y,a-.081),(x,y+sign*(Y1-Y0),b-.081),W,.251,'oakMid','Folded stringer')
            for j in range(steps*2):
                u=j/(2*steps);v=(j+1)/(2*steps)
                f.bar((x,y+(Y1-Y0)*sign*u,a+(b-a)*u-.222),(x,y+(Y1-Y0)*sign*v,a+(b-a)*v-.222),W-.066,.018,['oakMid','oakLight','btTan','oakLight','oakMid'][j%5],'Soffit boards')
            for d in (-1,1):
                px=x+d*W*.5
                u=a if sign>0 else b;v=b if sign>0 else a
                # Vertical end cuts keep adjacent level runs tight.
                s=f.sub(px,0,0,pi/2)
                s.section([(Y0,u-.273),(Y1,v-.273),(Y1,v+1.079),(Y0,u+1.079)],-.029,.029,'btMill','Blackened steel folded plate')
                f.bar((px,y,a+1.079),(px,y+sign*(Y1-Y0),b+1.079),.06,.011,'btOxide','Capped edge')
                for j in range(1,4):
                    q=j/4
                    f.rod((px,y+sign*q*(Y1-Y0),a+q*(b-a)+.87),(px-d*.066,y+sign*q*(Y1-Y0),a+q*(b-a)+.87),.013,'btZinc','Handrail stand')
                f.rod((px-d*.074,y,a+.898),(px-d*.074,y+sign*(Y1-Y0),b+.898),.034,'oakLight','Tactile rail',12)
                f.bar((px-d*.033,y,a-.253),(px-d*.033,y+sign*(Y1-Y0),b-.253),.029,.026,'opalWarm','Continuous tread light')
        a=Q-W*.5;b=R+W*.5;d=27.762
        f.b((a+b)*.5,(Y1+d)/2,M-.124,b-a,d-Y1,.224,'oakMid','Half-landing')
        for j in range(12):f.b((a+b)*.5,Y1+(j+.5)*(d-Y1)/12,M-.008,b-a-.051,(d-Y1)/12-.002,.016,'oakLight','Landing plank')
        def closure(x,y,X,Y,z):
            f.wall(x,y,X,Y,z-.267,z+1.079,.059,'btMill','Landing plate')
            dx=X-x;dy=Y-y;r=hypot(dx,dy)
            u=-dy/r*.073;v=dx/r*.073
            f.rod((x+u,y+v,z+.899),(X+u,Y+v,z+.899),.032,'oakLight','Continuous handrail',12)
            f.bar((x,y,z-.264),(X,Y,z-.264),.037,.028,'opalWarm','Soffit edge light')
        closure(a,d,a,Y1,M);closure(b,Y1,b,d,M);closure(b,d,a,d,M)
        closure(Q+W/2,Y1,R-W/2,Y1,M)
        closure(R-W/2,Y0,Q+W/2,Y0,z)
        # Infill strips between return flights and the enclosing walls.
        f.wall(19.177,Y0,19.177,27.897,z,Z,.313,'wallIvory','Stairwell lining')
        f.b(19.165,22.677,z+1.304,.364,1.117,2.608,'btDull','Level marker')
        f.text('G' if i==0 else '%02d'%i,19.354,22.568,z+1.669,.521,'btSnow',pi/2)
        for k in (-1,1):
            if i<5:
                f.light('Bartlett / flight %d'%i,(22.316+k*1.055,23.825,Z+.52),111,1.03,2.19,colour=(1,.66,.35))
        if i==5:
            closure(R-W/2,Y0,R+W/2,Y0,Z);closure(R-W/2,Y0,Q+W/2,Y0,Z)
            f.light('Bartlett / stair crown',(22.136,24.372,23.671),429,4.2,4.68)
        # Small pool of borrowed light at each return.
        f.b(22.233,28.005,M+1.132,5.202,.112,.048,'opalWarm','Landing ribbon')

def track(f,x,y,z,w):
    f.b(x,y,z,w,.029,.061,'btMill','Track')
    for j in range(round(w/2)):
        u=x-w*.5+.63+j*2.0
        f.c(u,y,z-.086,.035,.112,'btDull','Swivel',9)
        end=(u+.109,y-.025,z-.344)
        f.rod((u,y,z-.121),end,.068,'btMill','Spotlight',10,.086)
        f.rod(end,(u+.115,y-.028,z-.357),.077,'opalGlow','Luminaire',10)

def gallery():
    g.group(P+'07 Ground / Gallery')
    f=A
    f.b(10.414,4.619,6.912,19.231,6.663,.168,'plasterWhite','Double-height gallery ceiling')
    # Closed second-level separator with a gallery overlook.
    f.b(10.837,7.913,4.321,19.944,.209,.634,'wallIvory','Mezzanine edge')
    f.b(10.837,7.913,6.65,19.944,.209,.56,'wallIvory','Mezzanine head')
    for x,w in ((1.71,1.622),(7.964,1.312),(14.054,1.312),(20.136,1.306)):
        f.b(x,7.913,5.502,w,.209,1.752,'wallIvory','Mezzanine jamb')
    f.b(10.836,7.788,4.134,19.938,.056,.184,'btMilk','Edge flash')
    for i in range(3):
        x=4.921+i*6.09
        f.curtain(x,7.766,4.791,4.629,6.372,3,'btMill','clearPane',name='Gallery clerestory')
    f.b(1.115,4.57,5.267,.074,6.854,3.011,'oakLight','Inner reveal')
    f.b(19.885,4.62,5.382,.119,6.557,2.785,'btPly','Recess')
    for x in (2.181,7.379,12.212,18.006):
        f.b(x,4.564,6.638,.038,6.621,.219,'btDull','Web')
        for z in (6.549,6.744):f.b(x,4.594,z,.149,6.688,.03,'btDull','Lower flange')
    for y in (2.434,4.589,6.546):
        track(f,10.554,y,6.385,18.71)
        f.rod((1.225,y+.12,6.674),(20.37,y+.12,6.674),.022,'btDull','Conduit')
        for j in range(7):f.c(1.879+j*2.783,y,6.632,.009,.453,'btDull','Suspension',6)
    for i,x in enumerate((3.518,7.464,11.73,16.263)):
        for j,y in enumerate((3.413,6.706)):
            q=f.sub(x,y,0,(i%2)*.089-.059)
            q.place('GS • trestle',0,0)
            q.place('GS • maquette %d'%((i+j)%4),-.162,0,1.019,0,(1.42,1.392,1.46))
            booklet(q,'btSnow',.414,-.072,1.019,.27,.349,.007)
            q.b(.437,-.041,1.031,.16,.116,.002,'btSalmon','Exhibition card')
    for j in range(2):
        y=5.836+j*1.36
        f.b(18.39,y,1.148,.124,1.297,2.296,'plasterWhite','Exhibition board')
        f.place('GS • drawing %d'%j,18.323,y,1.49,-pi/2,(1.89,1,1.89))
        f.place('GS • drawing %d'%((j+1)%3),18.323,y,.749,-pi/2,(1.47,1,1.47))
    # Wrap-around security desk, as positioned in the published ground plan.
    g.group(P+'07 Ground / Welcome')
    f.b(14.476,8.99,.502,5.747,.755,.974,'btMill','Reception')
    f.b(14.472,8.99,1.017,5.811,.842,.063,'oakLight','Desk ledge',r=.004)
    f.b(17.074,10.914,.48,.617,3.249,.94,'btMill','Desk return')
    f.b(17.075,10.914,.975,.724,3.31,.072,'oakLight','Desk return',r=.004)
    for k in range(24):f.b(11.735+k*.238,8.601,.52,.008,.027,.905,'btDull','Facet joint')
    f.text('The Bartlett',13.681,8.582,.629,.221,'btCream')
    f.text('School of Architecture',13.771,8.582,.371,.123,'btCream')
    f.b(15.384,12.693,1.963,4.009,.22,3.919,'oakLight','Welcome wall')
    f.b(15.631,12.556,1.844,1.957,.08,1.179,'btMill','Noticeboard')
    f.b(15.625,12.509,1.849,1.914,.019,1.123,'btIndigo','Digital signage')
    f.text('UCL',16.194,12.496,2.139,.19)
    f.text('THE BARTLETT',15.54,12.496,1.897,.143)
    f.text('22 Gordon Street',15.51,12.496,1.632,.088,'btCream')
    for x in (12.593,15.893):
        f.b(x,9.141,1.339,.543,.078,.339,'btMill','Reception monitor')
        f.c(x,9.142,1.126,.025,.212,'brushedMetal','Monitor stand',8)
        f.b(x,9.11,1.059,.204,.159,.026,'btDull','Monitor foot')
        f.place('GS • chair 1',x,10.016)
    # Oak portal folds into the cafe. Keep the main door-to-stair route clear.
    g.group(P+'07 Ground / Cafe')
    f.b(26.123,8.152,1.837,.159,12.706,3.673,'oakMid','Cafe lining',a=.04)
    f.b(26.118,8.478,5.147,.141,13.19,2.948,'btPly','Upper lining',a=.04)
    for j in range(52):
        y=2.154+j*.201
        f.b(26.301-.04*y,y,1.889,.067,.031,3.758,'oakLight','Timber rib')
    f.b(20.393,3.109,5.284,.221,3.938,3.144,'btOxide','Door reveal')
    for q in (7.994,11.814):
        f.b(20.668,q,1.99,.149,.261,3.958,'btMill','Portal')
        f.b(20.685,q,3.694,10.48,.142,.214,'btDull','Bearer')
    f.b(25.352,8.986,.482,.827,5.69,.955,'btMill','Espresso counter')
    f.b(25.345,8.99,.991,.889,5.742,.066,'oakLight','Counter')
    for i in range(31):f.b(24.932,6.277+i*.18,.494,.023,.139,.892,'oakMid','Reeded front')
    f.b(25.362,9.556,1.211,.557,.891,.369,'brushedMetal','Espresso machine',r=.015)
    f.b(25.074,9.532,1.264,.069,.754,.153,'btSmoke','Group head')
    for i in range(7):f.c(25.13,8.217+.102*i,1.095,.038,.141,'btCream','Paper cup',10,.047)
    for j in range(3):
        y=7.202+j*1.701
        f.b(25.754,y,2.016,.102,1.246,.842,'boardGreen','Menu')
        f.text(('ESPRESSO','SANDWICHES','PASTRIES')[j],25.696,y,2.182,.101,'btSnow',-pi/2)
        for k in range(3):f.b(25.692,y,1.844+k*.072,.013,.772,.009,'btCream','Menu line')
    for i in range(4):
        x=20.473;y=9.386+2.645*i
        f.c(x,y,.74,.513,.046,'oakLight','Cafe top',24);f.c(x,y,.378,.047,.713,'btDull','Leg',10)
        f.c(x,y,.022,.281,.043,'btMill','Cast base',16)
        for s in (0,2*pi/3,4*pi/3):f.place('GS • chair %d'%((i+round(s))%4),x+.771*cos(s),y+.771*sin(s),0,s-pi/2)
        f.c(x-.185,y+.125,.819,.043,.114,'btSnow','Mug',12)
    # A quiet, graphic exhibition title on the oak portal.
    f.b(23.122,7.929,3.453,5.464,.064,.532,'btPly','Portal sign')
    f.text('T H E   B A R T L E T T',23.183,7.892,3.477,.216,'btMill')
    f.b(23.294,19.394,3.791,5.566,4.676,.062,'btPly','Lobby acoustic lining')
    f.light('Gallery / works',(10.138,4.679,6.164),1218,15.88,4.25,colour=(1,.854,.705))
    f.light('Gallery / lantern',(23.047,4.077,6.063),521,4.898,4.36,colour=(1,.719,.423))
    f.light('Gallery / reception',(14.044,9.014,3.476),393,5.755,4.78)
    f.light('Cafe / counter',(23.371,10.691,3.238),455,4.52,6.51)
    f.light('Cafe / hall',(21.737,18.68,3.398),515,6.319,5.77)

def trunk(f,x,y,w,z,service=False):
    # Unlined exposed electrical containment down the circulation spine.
    f.b(x,y,z,.824,w,.174,'btGBand','Service spine')
    for j in (-1,1):
        f.b(x+.307*j,y,z-.102,.116,w-.182,.051,'opalGlow','Linear light')
        if service:
            f.rod((x+j*.553,y-w/2,z+.016),(x+j*.553,y+w/2,z+.016),.047,'brushedMetal','Pipe')
            f.rod((x+j*.687,y-w/2,z-.016),(x+j*.687,y+w/2,z-.016),.024,'btSmoke','Conduit')
    if service:
        for j in range(round(w/1.117)):
            v=y-w*.5+.371+1.117*j
            f.b(x,v,z-.133,1.613,.043,.041,'btZinc','Service bracket')
            for d in (-1,1):f.c(x+d*.772,v,z+.113,.011,.471,'btDull','Dropper',6)
def meeting(f,n=3,extra=False):
    for j in range(n):
        u=(j-(n-1)*.5)*1.49
        f.place('GS • meeting desk',u,0)
        for s in (-1,1):f.place('GS • chair %d'%((j+1+s)%4),u,.609*s,0,0 if s>0 else pi)
        if extra:
            if j%2:booklet(f,'btRed',u-.39,.067,.766,.204,.287,.019,.219)
            else:f.place('GS • maquette %d'%(j%4),u,0,.766)
def cores(f,i):
    z,Z=L[i:i+2];h=Z-z-.245
    f=f.sub(0,0,z)
    for v in (9.356,36.747):
        f.b(9.918,v+3.504,h*.5,3.526,7.024,h,'concreteFine','Retained stair core')
        f.sub(9.935,v-.053).glazeddoor(1.616,2.241,'btMill',False,'STAIR')
        f.b(11.725,v+1.347,1.42,.094,.43,.582,'btSmoke','Level plaque')
        f.text(str(i) if i else 'G',11.778,v+1.347,1.472,.302,'btSnow',pi/2)
    # Pair of shallow lift recesses and cladding.
    f.b(9.913,18.782,h*.5,3.574,4.788,h,'concreteFine','Lift bank')
    for y in (17.738,19.782):
        a=f.sub(11.764,y,0,pi/2)
        a.b(0,0,1.177,1.679,.161,2.354,'btDull','Reveal')
        for k in (-1,1):a.b(k*.344,-.091,1.083,.68,.026,2.164,'brushedMetal','Landing door')
        a.b(.912,-.104,1.301,.107,.093,.38,'btMill','Call plate')
        a.c(.915,-.16,1.306,.013,.037,'opalWarm','Lit key',8)
        a.b(0,-.105,2.492,.409,.086,.189,'btSmoke','Indicator')
        if i<2:a.text(str(i) if i else 'G',0,-.153,2.494,.121,'btSun')
    f.b(9.892,30.782,h*.5,3.656,5.895,h,'wallIvory','Services block')
    for x,s in ((11.719,1),(8.066,-1)):
        a=f.sub(x,30.148,0,s*pi/2)
        a.b(0,0,1.08,.96,.157,2.16,'oakLight','Service door')
        a.b(.318,-.104,.99,.174,.051,.029,'btDull','Door furniture')
        a.text('WC',0,-.084,1.628,.147,'btMill')
    if i<6:
        trunk(f,6.981,26.6,36.99,h-.253,i in (0,1))
        trunk(f,13.117,26.637,37.021,h-.258,i in (0,1))
    else:trunk(f,9.92,31.767,4.782,3.06)
def studio(i):
    z,Z=L[i:i+2];h=Z-z-.249
    g.group(P+'08 Design studios / Level %d'%i)
    f=A.sub(0,0,z)
    # Paired drafting tables to either side of a window-facing central aisle.
    ys=[11.134,17.241,23.351,29.431,35.529,41.598]
    for j,mid in enumerate(ys):
        high=i==1 and j in (0,1,2) or (i==5 and j==2)
        for s in (-1,1):
            desks(f.sub(3.55,mid+s*1.527,0,-pi/2),3,i*42+j*3+s,high,high or i==2)
        if i<=2 or i==5:
            trunk(f.sub(0,mid,0,-pi/2),0,3.496,4.977,h-.235)
        f.b(3.188,mid+3.024,h*.5,5.377,.124,h,'plasterWhite','Studio party wall')
        if high:
            for v in (-1,1):
                f.b(3.248,mid+2.937*v,1.352,4.188,.04,1.398,'btPly','Pin-up')
                for k in range(4):
                    f.place('GS • drawing %d'%((j+k)%3),1.929+k*.887,mid+2.915*v,1.442,0 if v>0 else pi,(1.39,1,1.411))
            f.b(5.889,mid+2.245,1.206,.079,1.521,2.413,'oakLight','Sliding ply panel')
            f.text('STUDIO   %s.%02d'%(i,j+1),5.934,mid+2.169,1.644,.101,'btSmoke',pi/2)
            f.light('Bartlett / studio %d.%d'%(i,j),(3.781,mid,h-.572),193,4.562,3.574,colour=(1,.931,.834))
    if i<6:
        for j,y in enumerate((46.273,50.712)):
            desks(f.sub(9.325,y,0,pi/2),9,9*i+j,i==2 and j==1,i<=2)
        f.b(6.662,45.081,h/2,.117,1.085,h,'btPly','Panel')
    for j,y in enumerate((30.73,37.339,42.106)):
        f.b(16.874,y-2.225,h*.5,5.477,.123,h,'wallIvory','Office partition')
        f.b(14.198,y-1.479,h*.5,.098,1.482,h,'oakLight','Sliding door')
        f.b(14.198,y+1.547,h*.5,.098,1.396,h,'oakLight','Sliding door')
        meeting(f.sub(16.621,y),2,i<2)
    # Flexible open review-space connecting the stair to both circulation aisles.
    f.b(16.012,17.453,h/2,3.856,.124,h,'wallIvory','Studio wall')
    f.b(17.927,13.926,h/2,.111,7.083,h,'btPly','Movable wall')
    f.b(14.283,11.72,h*.5,.121,3.92,h,'btPly','Movable wall')
    meeting(f.sub(16.004,13.801,0,pi/2),3,i==1)
    f.b(17.077,20.177,h*.5,1.871,.168,h,'btPly','Sliding partition')
    for j in range(3):f.place('GS • drawing %d'%j,16.511+.585*j,20.264,1.45,pi)
    # Front teaching bays set back above the lower glazed shopfront.
    if i>1:
        for j in range(3):
            x=4.058+6.142*j
            for s in (-1,1):desks(f.sub(x+s*1.516,4.134),3,j+i,s==1 and i==2,True)
            f.b(x+3.005,3.479,h/2,.133,5.891,h,'wallIvory','Studio wall')
            trunk(f,x,4.229,4.928,h-.291)
        f.curtain(10.105,7.976,2.277,0,h,2,'btMill',name='Studio dividers')
        f.light('Bartlett / Gordon bay %d'%i,(9.485,4.272,h-.648),512,11.851,3.183,colour=(1,.791,.603))
        f.b(20.541,5.114,h/2,.108,7.648,h,'btPly','Tutorial wall')
        meeting(f.sub(23.599,4.913,0,pi/2),3,i==5)
    # Upper social ledges on the landing, with the working model stands staggered.
    for j in range(3):
        a=f.sub(22.287,10.514+j*3.217)
        a.place('GS • trestle',0,0)
        a.place('GS • maquette %d'%((i+j)%4),0,0,1.019,.153,(1.5,1.5,1.43))
        if i<=2:
            for s in (-1,1):a.place('GS • chair %d'%((s+j)%4),s*1.037,0,0,-s*pi/2)
    for x in (20.401,24.594):
        if i<=3:trunk(f,x,14.826,12.439,h-.246,i==1)
    if i<=2:
        f.light('Bartlett / lift bank %d'%i,(11.59,23.036,h-.554),482,8.631,4.676,colour=(1,.93,.834))
        f.light('Bartlett / breakout %d'%i,(20.63,18.028,h-.586),511,7.562,7.725)
    if i==1:
        f.b(17.437,24.742,h*.5,.093,4.254,h,'btPly','Pinboard wall')
        for k in range(4):
            f.place('GS • drawing %d'%(k%3),17.488,23.232+k*.917,1.374,pi/2,(1.513,1,1.513))
        f.b(16.389,25.833,1.139,1.899,.296,2.278,'wallIvory','Display')
        f.text('01     /     STUDIOS',16.366,25.676,1.623,.152,'btMill')
    # Glazing between the taller front range and the rear roof volume.
    if i==6:
        f.b(9.863,44.879,2.346,19.007,.118,.236,'btDull','Lintel')
        f.b(3.579,28.537,-.22,6.409,.102,.187,'btDull','Terrace rim')

def ground():
    g.group(P+'07 Ground / Teaching and tutorial rooms')
    z=L[1]-.263;f=A
    # Double-height exhibition return along Endsleigh with glazed street door.
    for v in (8.329,19.116,28.51,39.644,45.821):
        f.b(3.911,v,z*.5,5.62,.102,z,'wallIvory','Seminar wall')
    for y in (12.69,23.727,33.511,42.166):
        if y<20:
            for j in range(3):
                q=f.sub(3.641,10.057+j*2.579)
                q.place('GS • trestle',0,0);q.place('GS • maquette %d'%j,0,0,1.019)
        else:meeting(f.sub(3.663,y,0,pi/2),3,True)
        trunk(f,3.735,y,5.793,3.47)
    f.b(7.551,46.718,z*.5,12.817,.128,z,'wallIvory','Lecture theatre wall')
    for i in range(5):
        x=3.62+i*2.791
        for n in range(6):f.place('GS • chair %d'%(i%3),x,48.461+n*.975,0,pi/2)
    f.b(18.381,50.182,1.967,.183,6.683,3.933,'plasterWhite','Projection wall')
    f.b(18.278,50.178,2.17,.028,4.81,2.569,'btSmoke','Screen frame')
    f.b(18.26,50.178,2.17,.015,4.651,2.421,'btMilk','Retractable screen')
    for s in (-1,1):trunk(f,7.507+s*3.494,50.47,6.081,3.482)
    f.light('Bartlett / lecture',(9.231,51.217,3.061),603,11.028,4.96)
    f.light('Bartlett / drawings',(3.337,13.344,3.162),355,3.92,5.234)
    # Neutral cupboard rails on the original circulation spine.
    for row in range(3):
        for j in range(8):
            x=14.866+j*.455
            f.b(x,32.02,.393+row*.692,.448,.473,.685,'btPly','Locker')
            f.b(x+.144,31.775,.423+row*.692,.025,.022,.093,'btMill','Locker pull')

def cameras():
    A.shot(151,'Bartlett | Twelve openings on Gordon Street',(13.271,-15.832,12.959),(13.32,.221,12.959),10.82)
    A.shot(152,'Bartlett | Gallery and reception',(2.031,2.088,1.774),(16.519,7.164,2.461),18)
    A.shot(153,'Bartlett | Folded plate and oak',(22.433,18.191,1.291),(23.151,25.121,2.334),21)
    A.shot(154,'Bartlett | The central well',(22.282,24.01,21.536),(22.333,23.925,7.163),18)
    A.shot(155,'Bartlett | First-year pin-up',(6.101,17.228,5.615),(.678,17.333,5.486),22)
    A.shot(156,'Bartlett | Endsleigh return',(-11.534,-9.155,6.452),(6.412,10.658,13.777),12.1)
    A.shot(157,'Bartlett | Working model',(4.777,17.369,5.272),(3.791,18.451,5.118),44)
    start=[(14.721,-2.367,-.05),(19.857,-2.351,-.051),(22.212,-2.225,-.034),(E,-1.439,-.027),(E,.466,0),(E,2.894,0)]
    A.walk('Bartlett | Gordon Street to a design studio',start+[(23.067,5.902,0),(23.154,11.855,0),(23.759,17.696,0),(R,20.896,0)]+stairpoints(0)+[(Q,21.451,L[1]),(19.423,21.164,L[1]),(18.151,21.447,L[1]),(16.997,22.172,L[1]),(14.309,23.225,L[1]),(8.423,23.435,L[1]),(7.204,22.804,L[1]),(6.729,21.04,L[1]),(6.72,18.418,L[1]),(6.243,17.406,L[1]),(5.671,17.243,L[1]),(2.774,17.227,L[1])])
    A.walk('Bartlett | The exhibition gallery',start+[(22.819,3.751,0),(21.921,4.742,0),(19.885,4.94,0),(12.594,4.981,0),(6.278,5.157,0),(3.112,5.067,0),(2.094,5.513,0),(1.846,6.607,0),(1.764,7.394,0)])
    upper=[(Q,21.092,L[1]),(22.641,20.197,L[1]),(23.762,20.424,L[1]),(R,21.021,L[1])]
    for i in range(1,6):
        if i>1:upper.extend([(Q,21.232,L[i]),(Q+.497,20.706,L[i]),(22.648,20.266,L[i]),(23.977,20.613,L[i]),(R,21.227,L[i])])
        upper.extend(stairpoints(i))
    A.walk('Bartlett | Social stair to the sixth floor',upper+[(20.178,20.669,L[6]),(20.124,12.149,L[6]),(19.314,9.742,L[6]),(17.374,8.403,L[6]),(16.403,7.258,L[6]),(16.4,2.843,L[6])])
def build():
    facade();deck();stair();gallery();ground()
    for i in range(7):
        g.group(P+'09 Service cores / Level %d'%i)
        cores(A,i)
        if i:studio(i)
    cameras()
