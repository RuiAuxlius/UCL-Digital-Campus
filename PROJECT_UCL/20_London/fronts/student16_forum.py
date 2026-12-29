"""The open forum, G / M / four upper bridges. Keep both banks and all
18 treads of the existing stair. Every datum is in campus metres.
"""
from student16_parts import *

RAFTS=[(38.136,81.148,L[0]-.414,9.941,9.89),(28.291,80.974,M-.354,5.65,8.865)]
RAFTS += [(x,60.47,L[0]-.429,5.28,6.016)for x in (19.678,28.852,37.784,44.114)]
RAFTS += [(x,59.381,L[i]-.442,4.74,5.694)for i in (1,2,3)for x in (32.938,39.062,44.141)]
BLADE=(31.678,44.48)
CORNER=(64.698,74.528)
RAMPS=[(START,G),(START-9*T,G+9*R),(TOP+9*T,M-9*R),(TOP,M)]
# Five small lights hang from the underside of the first bridge. Their
# pitch is fitted to the two-page photograph of the entrance, NHA pp.4–5.
FRONT_ROW=[(34.447+j*1.133,74.514,4.831,.566)for j in range(5)]
DRUMS=FRONT_ROW+[(x,64.014,h-.984,.823)for h in L[1:4]
                  for x in (33.671,36.123,38.575,41.027)]
# Control surfaces are physical, open and non-interactive.
HELP=(28.837,62.623)
PASSAGES=[(42.026,63.594),(30.867,63.007)]
# Each timber veil lies on the atrium side of the older concrete face.
def rafts():
    grp('03 The forum / Oak rafts and perimeter light')
    for j,(x,y,z,w,d) in enumerate(RAFTS):
        underside=z-.157
        # Short, separate back plates and rims leave a shadow joint above.
        box(x,y,z+.013,w,d,.079,'Vent','Black acoustic backing')
        for s in (-1,1):
            u=x+s*(w/2-.009)
            box(u,y,z-.054,.023,d,.178,'Sawn','Lateral edge')
            box(u+s*.013,y,z+.023,.014,d-.03,.026,'Tape','Wall washer')
            v=y+s*(d/2-.009)
            box(x,v,z-.042,w,.024,.161,'Flax','End band')
            box(x,v+s*.014,z+.03,w-.036,.017,.028,'Glow','Cove diffuser')
        n=round(w/.107)
        led=[]
        centres=(.157,.354,.653,.846) if w>6 else (.219,.749)
        for i in centres:
            l=round(i*n)
            led.append(l)
        for i in range(n):
            u=x+((i+.5)/n-.5)*(w-.056)
            if i in led:
                # The LED is recessed in its own ombre channel.
                box(u,y,z-.084,.081,d-.052,.123,'Matte','Track')
                count=3 if d>8 else 2
                for jn in range(count):
                    a=y-d/2+(jn+.5)*d/count
                    box(u,a,z-.152,.058,d/count*.768,.018,'Fresh','Flush diffuser')
                    for s in (-1,1):
                        box(u+s*.03,a,z-.151,.011,d/count*.782,.017,'Brass','End clip')
            else:
                m=('Sawn','Flax','Oak','Flax','Maple','Sawn','Oak2')[(i*7//3+j)%7]
                box(u,y,z-.089,.060,d-.056,.135,m,'Laminated oak')
                if j<6 and i%3==0:
                    box(u+.021,y,underside,.014,d-.073,.002,'Maple','Sapwood streak')
        # Small concealed fasteners and aimable accent spots, all below the
        # dark backing. Their size is legible in the close ascending view.
        for s in (-1,1):
            v=y+s*d*.318
            u=x+.051*s
            cyl(u,v,z-.154,.069,.036,'Matte','Recess',12)
            cyl(u,v,z-.181,.043,.026,'Glow','Spot',12)
            if j<6:
                for a in (-1,1):
                    cyl(u+a*.058,v,z-.174,.004,.008,'Silver','Spot screw',6)
        for f in (-.201,.204):
            box(x,y+d*f,underside-.001,w-.075,.007,.007,'Vent','Expansion joint')

def lamps():
    grp('03 The forum / Linen pendant lights')
    with library('Drum'):
        # Slightly tapered open diffuser with a rolled lip and separate
        # recessed lens. No emissive cylinder floating in open air.
        verts=[];faces=[]
        rows=((- .161,.211),(-.154,.224),(-.132,.226),(.141,.191),
              (.151,.188),(.155,.18),(.145,.178),(-.131,.212),(-.152,.209))
        N=28
        for j,(h,r)in enumerate(rows):
            for l in range(N):
                a=l*tau/N
                verts.append((X+r*cos(a),Y+r*sin(a),h))
                n=j*N+l;m=j*N+(l+1)%N
                if j:faces.append((n-N,m-N,m,n))
        mesh('Tapered shade',verts,faces,'Muslin',True)
        torus(X,Y,-.15,.217,.006,'Bright','Rim',24)
        cyl(X,Y,-.123,.213,.019,'Glow','Diffuser',26)
        cyl(X,Y,.14,.036,.151,'Brushed','Bush',12)
        for i in range(3):
            p=tau*i/3
            rod((X,Y,.136),(X+.183*cos(p),Y+.183*sin(p),.137),.004,'Inox','Spider',6)
    for x,y,h,s in DRUMS:
        place('Drum',x,y,h,0,s)
        anchor=L[0]-.614 if y>74.1 else h+.704
        stem=h+.17*s
        cyl(x,y,(stem+anchor)/2,.0057 if y>74.1 else .0087,anchor-stem,'Matte','Cord',7)
        cyl(x,y,anchor-.018,.053 if y>74.1 else .071,.036,'Fossil','Ceiling rose',14)
        cyl(x,y,anchor-.061,.018 if y>74.1 else .027,.06,'Inox','Clamping ring',9)
    grp('03 The forum / Tracks and spots')
    for x in (31.205,44.41):
        for a,b in ((75.371,86.419),(65.28,73.931)):
            if x<32 and a<74:continue
            box(x,(a+b)/2,M-.299,.061,b-a,.057,'Frame','Spot track')
            # The centre-to-centre spacing changes in the stepped bay.
            count=round((b-a)/1.47)
            for i in range(count):
                y=a+(b-a)*(i+.5)/count
                s=1 if x<32 else -1
                q=(x+s*.076,y-.021,M-.57)
                cyl(x,y,M-.367,.038,.114,'Pewter','Gimbal mount',9)
                rod((x,y,M-.419),q,.065,'Cast','Adjustable spot',14)
                rod(q,(q[0]+s*.011,q[1],q[2]-.021),.049,'Fresh','Prismatic lens',12)
    # Apertures in the exposed concrete in front of the upper timber rafts.
    for level in L[:4]:
        z=level-.296
        for x in (32.721,35.177,37.631,40.061,42.523):
            for y in (63.342,75.251):
                cyl(x,y,z,.065,.035,'Soot','Recessed ring',12)
                cyl(x,y,z-.019,.043,.009,'Glow','Spotlight',12)
        for x in (32.734,43.651):
            cyl(x,63.846,z,.074,.054,'Milk','Alarm housing',14)
            cyl(x,63.846,z-.034,.048,.028,'Silver','Cover',12)

def galleries():
    grp('03 The forum / Edge fascias and timber veils')
    def face(p,q,z,wood,s):
        # p→q is the line of the existing guard. s points into the void.
        a,b=p;u,v=q
        length=hypot(u-a,v-b)
        if length<.22:return
        f=Plane(a,b,z,atan2(v-b,u-a))
        n=ceil(length/(.113 if wood else .114))
        if wood:
            f.b(length/2,.014*s,.068,length-.015,.097,.331,'Umber','Balcony edge')
            f.b(length/2,.029*s,-.111,length-.013,.087,.028,'Matte','Heel shadow')
            # Preserve visibility through the upper half of each strip.
            for k in range(n+1):
                mat=('Sawn','Oak','Flax','Sawn','Maple','Oak2','Crown')[(k*7//4+n)%7]
                x=k*length/n
                f.b(x,.073*s,.457,.067,.041,1.139,mat,'Full height oak fin')
                f.b(x-.013,.089*s,.447,.013,.014,1.117,'Sawn'if k%2 else 'Maple','Fin edge')
            f.b(length/2,.044*s,1.064,length+.051,.121,.041,'Flax','Upper capping')
        else:
            f.b(length/2,.011*s,.059,length-.009,.091,.314,'Matte','Bronzed heel')
            f.b(length/2,.058*s,.205,length-.009,.019,.022,'Hot','Burnished edge')
            for k in range(n+1):
                if k%2:continue
                x=k*length/n
                f.b(x,.058*s,.009,.019,.034,.225,'Frame','Short blade')
            f.b(length/2,.031*s,.687,length-.009,.027,.021,'Anodised','Rail tie')
            f.b(length/2,.02*s,1.084,length-.007,.094,.033,'Hot','Top flat')
        f.b(length/2,.028*s,-.139,length-.016,.082,.024,'Joint','Cast recess')
        f.b(length/2,.016*s,-.183,length-.015,.065,.04,'Cast','Slab lip')
    for index,z in enumerate(L[:4],1):
        face((32.1,TOP),(32.1,START),z,index%2==0,-1)
        face((44.18,TOP),(44.18,START),z,index%2==0,1)
        open_y=START if index%2 else TOP
        # Top floor uses the new blackened steel guards, in student16_details.
        if index==4:continue
        for y in (TOP,START):
            if y!=open_y:face((32.1,y),(44.18,y),z,index==1,1 if y==TOP else -1)
            else:face((34.544,y),(41.712,y),z,True,1 if y==TOP else -1)
    for p,q,s in (((31.341,74.26),(31.341,87.794),-1),((44.18,TOP),(44.18,87.79),1),
                  ((26.34,74.26),(31.341,74.26),-1),((38.402,TOP),(41.681,TOP),1)):
        face(p,q,M,False,s)

def soffit():
    # The diagonal underflight cassettes are folded painted aluminium,
    # colour set independently of the unpolished pale concrete cheeks.
    grp('03 The forum / Descending shadows')
    for k in range(4):
        x=42.923 if k%2==0 else 33.327
        a,b=(TOP,START) if k%2==0 else (START,TOP)
        h=M if k==0 else L[k-1]
        H=L[k]
        sign=1 if b>a else -1
        h2=(H+h)/2
        route=((a,h),(a+sign*3.944,h2),(b-sign*3.944,h2),(b,H))
        for j,((v,f),(V,F))in enumerate(zip(route,route[1:])):
            n=1 if j==1 else 4
            for i in range(n):
                # Slight recess at every end. The joints have a dark backing.
                v0=v+(V-v)*(i+.009)/n;v1=v+(V-v)*(i+.991)/n
                a0=f+(F-f)*(i+.009)/n-.218;a1=f+(F-f)*(i+.991)/n-.218
                bar((x,v0,a0),(x,v1,a1),2.007,.024,'Frame' if (i+k)%3 else 'Manganese','Prefinished soffit')
                y=(v0+v1)*.5;z=(a0+a1)*.5
                for s in (-1,1):
                    cyl(x+.915*s,y,z-.014,.011,.009,'Brushed','Rivet',7)
            for s in (-1,1):
                u=x+s*1.011
                bar((u,v,f-.221),(u,V,F-.221),.043,.031,'Deep','Expressed gap')
                w=x+s*1.151
                bar((w,v,f+.066),(w,V,F+.066),.017,.009,'Joint','Cast joint')
                for i in range(n):
                    v0=v+(V-v)*(i+.09)/n;z0=f+(F-f)*(i+.09)/n
                    box(w,v0,z0+.382,.014,.006,1.106,'Joint','Witness mark')
                    for z in (.131,.931):
                        rod((w,v0,z0+z),(w+s*.011,v0,z0+z),.013,'Joint','Tie recess',9)
        for v,h in (route[0],route[-1]):
            for s in (-1,1):
                u=x+s*.974
                # End cap of the oak wall rail, on its existing centre.
                rod((u,v,h+.958),(u,v-sign*.041,h+.958),.031,'Buck','Ferrule',12)
    # See student16_details for the lighting channels and inset nosing.

def blades():
    grp('03 The forum / Fair-faced frame')
    for x in BLADE:
        for y in (64.698,74.528,81.946):
            # The depth of the columns is expressed into the slab. Keep
            # their narrow dimension and their original floor contacts.
            for s in (-1,1):
                d=y+s*.24
                box(x,d,9.408,.428,.026,18.757,'Fossil','Blade column face')
                for j in range(11):
                    z=.578+1.629*j
                    for a in (-1,1):
                        rod((x+a*.11,d+s*.008,z),(x+a*.11,d+s*.015,z),.011,'Joint','Tie mark',9)
                        rod((x+a*.11,d+s*.015,z),(x+a*.11,d+s*.016,z),.007,'Clay','Plug',8)
                for z in (*L[:3],M):
                    box(x,d+s*.012,z-.31,.421,.01,.009,'Joint','Construction line')
                    box(x,d+s*.011,z+.031,.41,.008,.018,'Soot','Skirting shadow')
    for i,z in enumerate(L[:4]):
        for d in (-1,1):
            y=69.6+4.5*d
            for j in range(5):
                u=32.1+2.416*(j+.5)
                box(u,y+.071*d,z-.633,2.41,.172,.042,'Fossil','Beam edge')
                for jn in (-1,1):
                    cyl(u+jn*.97,y+.116*d,z-.659,.013,.023,'Joint','Bolt hole',8)
            box(38.14,y+.037*d,z-.611,11.92,.034,.041,'Frame','Shadow flat')

def garden_exit():
    grp('03 The forum / Garden overlight')
    # Brushed emergency-light housing and recessed luminous symbol.
    f=Plane(35.229,55.832,M+2.967,pi)
    f.b(0,0,0,.421,.094,.191,'Graphite','Exit casing')
    f.b(0,-.051,0,.396,.014,.176,'Chlorophyll','Safety green')
    for s in (-1,1):f.rod((s*.152,0,.091),(s*.152,0,.892),.006,'Frame','Wire',6)
    f.b(.057,-.061,0,.051,.007,.118,'Fresh','Doorway')
    f.b(.051,-.067,-.009,.034,.007,.102,'Chlorophyll','Opening')
    f.rod((-.139,-.063,.047),(-.139,-.063,-.046),.009,'Fresh','Arrow',6)
    for s in (-1,1):
        f.rod((-.139,-.063,-.046),(-.139+.036*s,-.063,-.011),.009,'Fresh','Arrow',6)
    f.dot(-.026,-.063,.041,.013,'Fresh','Head',8,4)
    for a,b,c,d in ((-.043,.022,-.016,-.009),(-.024,-.004,-.046,-.047),
                    (-.024,-.004,.012,-.046),(-.041,.018,.009,.01)):
        f.rod((a,-.063,b),(c,-.063,d),.007,'Fresh','Figure',7)

def gates():
    grp('03 The forum / Mezzanine guards')
    # One nominal 90 cm and two 55 cm access lanes on each side of the
    # forum. Only the envelope is reproduced. Leaves are shown parked.
    for j,(x,y) in enumerate(PASSAGES):
        centres=[y-.536,y+.536,y-.536-.722,y+.536+.722]
        for i,v in enumerate(centres):
            box(x,v,M+.078,.837,.144,.141,'Matte','Recessed foot')
            box(x,v,M+.54,.894,.172,.826,'Inox','Gate housing',b=.008)
            box(x,v,M+.984,.912,.172,.082,'Graphite','Guard cap',b=.007)
            for s in (-1,1):
                u=x+s*.348
                box(u,v,M+1.026,.153,.119,.021,'Spandrel','Top panel')
                box(u+s*.057,v,M+1.039,.021,.084,.008,'Indicator','Pilot')
                box(x+s*.449,v,M+.648,.008,.113,.446,'Matte','Dark reveal')
                box(x,v+s*.085,M+.616,.174,.003,.492,'Brushed','End plate')
                if i<2:
                    box(x,v+s*.076,M+.873,.427,.011,.415,'LowIron','Parked glass leaf')
            rod((x-.398,v,M+.195),(x+.398,v,M+.195),.014,'Brass','Service seam',8)
        # Glass barriers preserve the broad view of the rear windows.
        for v,w in ((y-1.377,y-1.732),(y+1.377,min(65.03,y+1.705))):
            if abs(v-w)<.059:continue
            box(x,(v+w)/2,M+.565,.025,abs(v-w),1.081,'LowIron','Glass return')
            box(x,(v+w)/2,M+1.109,.054,abs(v-w),.03,'Frame','Guard rail')
            box(x,(v+w)/2,M+.081,.081,abs(v-w),.093,'Inox','Floor shoe')
        # Marker on the outside end of the accessible lane.
        box(x,y-1.261,M+1.249,.043,.179,.461,'Graphite','Gate marker')
        front(x+.027,y-1.261,M+1.212,'M',.108,'Letter','Mezzanine',.002,.03,pi/2)
    # A recessed help point faces the open gallery, clear of the main axis.
    x,y=HELP
    box(x,y,M+.468,2.391,.711,.874,'Sawn','Help point carcass')
    box(x,y,M+.932,2.502,.824,.066,'Milk','Help counter')
    box(x,y+.36,M+.499,2.262,.052,.396,'Teal','Desk plate')
    front(x,y+.39,M+.448,'Student Help Point',.148,'Letter','Desk lettering',.003)
    for side in (-1,1):
        box(x+.71*side,y,M+.989,.302,.205,.051,'Matte','Display foot')
        box(x+.71*side,y,M+1.166,.051,.047,.31,'Inox','Swivel')
        box(x+.71*side,y,M+1.319,.513,.071,.297,'Graphite','Monitor back')
        box(x+.71*side,y-.041,M+1.319,.476,.013,.262,'Screen','Monitor')

def build():
    garden_exit()
    rafts();lamps();galleries();soffit();blades();gates()

