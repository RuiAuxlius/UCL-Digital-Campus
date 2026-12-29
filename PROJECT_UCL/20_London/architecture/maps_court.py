"""Gower Place undercroft, blue door return and the two lower teaching floors."""
from maps_physics import *
from shapely.geometry import Polygon,box
def prepare():
    import maps_lobby
    maps_lobby.prepare()
    old=ph.hall
    class Ground(Frame):
        def at(self,x=0,y=0,a=0):return Ground(*self.xy(x,y),self.a+a)
        def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
            u,v=P.un(self.x,self.y)
            if n=='Side lobby' or n=='Wall' and x<0 and y<.392:return
            if abs(u+2.419)<.001 and abs(v-4.041)<.001:return
            if abs(u-3.223)<.001 and abs(v-3.961)<.001:return
            super().b(n,x,y,z,w,d,h,m,b,r)
        def path(self,n,pts,r,m,k=6):
            if n=='Spectrum':return
            super().path(n,pts,r,m,k)
        def txt(self,t,x,y,z,size,m='inkwhite',depth=.001):
            u,v=P.un(self.x,self.y)
            if abs(u+2.419)<.001 and abs(v-4.041)<.001:return
            if abs(u-3.223)<.001 and abs(v-3.961)<.001:return
            if t=='Study room':t='E3 / E7'
            if t=='Teaching lab':t='Teaching Lab 1';size=.057
            if t=='E  /  16':t='Physics'
            if t=='UCL  /  Instruments of physics':t='UCL  /  Physics & Astronomy'
            super().txt(t,x,y,z,size,m,depth)
    def hall():
        v=ph.P
        ph.P=Ground(v.x,v.y,v.a)
        try:old()
        finally:ph.P=v
    ph.hall=hall
def drains():
    with g.prototype('Physics | kerb grating'):
        O.b('Frame',0,0,.0,.543,.271,.018,'nIron')
        for i in range(17):
            O.b('Grate',(i-8)*.03,.0,.013,.017,.247,.016,'nGrout')
        for j in(-1,1):O.b('Web',.0,.096*j,.014,.529,.017,.017,'nIron')
    for x,y,a,z in ((-.971,-18.471,T,.053),(-.324,-14.624,T,.023),(.971,-8.355,T,.056),(2.599,-8.191,T,.079),(1.397,-23.672,T,.027)):
        P.ins('Physics | kerb grating',x,y,z,a)
    # Yellow box viewed obliquely across the curved E28 entrance.
    p=box(-2.197,-16.739,1.151,-10.652)
    for i in range(4):
        x,X,y,Y=((-2.197,-2.11,-16.739,-10.652),(1.05,1.151,-16.739,-10.652),(-2.143,1.117,-16.739,-16.66),(-2.143,1.117,-10.731,-10.652))[i]
        # Follow the elevated theatre threshold without covering its pavers.
        if X < -1.11:continue
        P.slab('Court lines',max(x,-1.10),X,y,Y,.009,.024,GOLD)
    for s in(-1,1):
        for i in range(9):
            y=-18.162+1.581*i
            a=Polygon([(-1.099,y),(-1.099,y+.121),(1.161,y+.121+s*2.26),(1.161,y+s*2.26)]).intersection(p)
            if a.area>.01:P.poly('Court hatching',list(a.exterior.coords)[:-1],.011,.023,GOLD)
    for j in range(5):
        u=-.102+.133*j
        P.b('Kerb slot',u,-16.534,.037,.019,.281,.027,'nRock')
def undercroft():
    g.group(D+'03a Gower Court / bridge and footway')
    f=P
    for i in range(3):
        y=-27.316+i*4.463
        for v in (-3.763,1.961):
            f.col('Blue sleeve',v,y,2.817,.273,4.771,'nBlue',19)
            f.col('Yellow footing',v,y,.336,.343,.509,'mpCorn',19)
            for j in range(2):f.col('Collar',v,y,.821+.147*j,.276,.073,'mpCorn',19)
        q=f.at(-2.737,y)
        for s in(-1,1):q.b('Hanger',s*.602,.166,5.115,.042,.251,.323,METAL)
        q.b('Light beam',0,.214,4.93,1.527,.334,.139,'mpRail')
        q.b('Diffuser',0,.221,4.859,1.481,.303,.026,'mpGlow')
        f.light('Physics | undercroft',-2.734,y,4.631,88.,1.374,2.164)
    # Cast kerb, handrail, service trench and granite infill along the bay.
    ramp=f.at(-1.731,-22.684,-.066)
    for i in range(18):
        y=-5.481+i*.637
        ramp.b('Footway',-.103,y,.072,1.627,.632,.017,'nThreshold'if i%3 else 'paving5')
        if i%2:continue
        ramp.b('Channel',.808,y,.113,.127,1.272,.023,'mpCorn')
    for x in(-1.108,.77):
        for z in(.634,1.135):
            ramp.rod('Handrail',(x,-5.229,z),(x,5.221,z),.031,METAL,8)
        for j in range(10):
            y=-5.175+j*1.157
            ramp.col('Post',x,y,.602,.026,1.089,METAL,8)
            ramp.col('Base',x,y,.104,.064,.141,'nIron',9)
    for s in(-1,1):
        for j in range(3):
            x=-.278+s*.456+j*.084
            f.rod('Service pipe',(x,-28.241,5.094),(x,-17.818,5.094),.031,'mpRail',8)
    for i in range(19):
        y=-27.121+i*.507
        f.b('Conduit bracket',-.217,y,5.039,1.553,.072,.029,INK)
    drains()
def threshold():
    f=P
    g.group(D+'03b Gower Court / stair return')
    # Black-and-yellow concrete cheek visible beside the platform lift.
    q=f.at(3.791,-1.529)
    q.b('Guard',0,0,.437,1.613,.256,.814,GOLD,.01)
    for i in range(8):
        u=-1.483+.398*i
        chip=Polygon([(u,.091),(u+.17,.091),(u+.813,.782),(u+.643,.782)]).intersection(box(-.776,.083,.777,.793))
        if chip.area>.002:q.shape('Painted hazard stripe',list(chip.exterior.coords)[:-1],-.139,-.129,INK)
    for i in(-1,1):
        q.col('Painted tube',i*.711,-.286,.495,.029,.871,GOLD,9)
    q.rod('Guard bar',(-.71,-.29,.94),(.711,-.29,.94),.032,GOLD,9)
    # Bins tucked out of the pedestrian route.
    for i in range(2):
        q=f.at(-2.306,-5.224+i*.583,T)
        q.b('Bin',0,0,.536,.496,.453,.954,'mpCharcoal',.027)
        q.b('Lid',0,0,1.041,.519,.492,.11,'mpFelt',.019)
        q.b('Opening',0,-.245,.899,.394,.023,.127,'nEbon',.008)
        q.b('Label',0,-.234,.654,.389,.016,.283,'mpBottle'if i else'mpSlate')
        q.txt('Mixed recycling' if i else 'General waste',0,-.246,.719,.041)
        q.txt('UCL',0,-.246,.597,.067)
        q.b('Pedal',0,-.251,.136,.186,.08,.04,'mpRail')
    q=f.at(3.437,-.081)
    q.b('Descriptor',0,-.082,3.543,1.564,.076,.792,'mpCharcoal',.004)
    q.txt('Physics',0,-.128,3.663,.247)
    q.txt('Building',0,-.127,3.409,.236)
    q.b('Colour stripe',0,-.129,3.206,1.567,.017,.071,'nOrange')
    q=f.at(2.877,-.019)
    q.b('Metal housing',0,-.151,3.658,.227,.217,.523,METAL)
    for j in range(9):q.b('Louvre',0,-.265,3.733-j*.021,.19,.023,.012,INK)
    q=f.at(1.546,.019,z=ph.G)
    q.b('Casing',.0,-.053,1.331,.187,.13,.302,METAL)
    q.b('Face',0,-.125,1.354,.134,.038,.185,INK)
    q.b('Strip',0,-.146,1.306,.098,.017,.013,'mpWave')
    for i in range(6):
        x=1.377+.077*i
        f.b('Call plate',x,-1.512,1.168,.064,.013,.094,INK)
    for j in range(12):
        f.b('Landing joint',-.056,-1.132+.123*j,ph.G+.002,2.611,.006,.005,'nRock')
    f.light('Physics | under the sign',.021,-1.728,4.153,38.6,1.442,.791,(.037,-.411,2.647))
def foyer():
    g.group(AREA[0]+' / 01 Lower gallery')
    f=floor(0)
    q=f.at(.331,.154)
    q.b('Recessed mat',0,.813,.022,1.365,1.576,.024,'mpFelt')
    for j in range(33):q.b('Mat rib',0,.099+.044*j,.036,1.359,.006,.006,'nSlate')
    for u in(-1,1):
        q.b('Angle',.688*u,.814,.033,.023,1.577,.012,METAL)
    q=f.at(-.331,2.141,T)
    q.b('Department list',0,0,1.569,1.423,.078,1.703,NAVY,.009)
    q.txt('Physics',-.076,-.047,2.157,.186)
    for i,(letter,name)in enumerate((('A','A1 / 3    •    A13'),('B','Teaching Lab 3'),('C','Teaching Lab 2'),('D','Teaching Lab 1'),('E','Offices and seminars'))):
        z=1.922-.207*i
        q.txt(letter,-.559,-.047,z,.122,GOLD)
        q.txt(name,.074,-.047,z,.091,WHITE)
        q.b('Keyline',0,-.041,z-.092,1.204,.009,.004,'mpIvory')
    q.txt('UCL',.467,-.047,.877,.126,'mpIce')
    import maps_lobby
    maps_lobby.hall(f)
    clock(f.at(1.274,10.403),2.332)
    notice(f.at(-1.309,10.431),'PHYSICS  /  STUDENT NEWS',2.248,132,'mpHague')
    for i,x in enumerate((4.678,11.715,18.819)):
        p=f.at(x,10.252)
        p.b('Header',0,-.031,2.106,1.884,.067,.174,'mpHague')
        p.txt(('TEACHING','SEMINARS','RESEARCH')[i],0,-.073,2.107,.109)
        for j in range(5):
            u=(j-2)*.329
            r=p.at(u)
            r.b('Pin',0,-.043,1.924,.026,.029,.023,'mpBell',.003)
            r.txt(('PHYSICS','AMOPP','UCL','HEP','ASTRO')[(i+j)%5],0,-.031,1.831,.047,INK)
            for k in range(8):r.b('Line',-.019,-.022,1.426-k*.011,.18-.014*(k%4),.007,.004,'mpSlate')
    f.walk('Physics E | lift lobby to the departmental office',[(.32,.843,0),(.491,1.415,0),(.992,1.793,0),(1.646,1.909,0),(2.261,1.932,0)])
def seminar():
    g.group(AREA[0]+' / 02 E3 and E7')
    f=floor(0)
    q=f.at(17.064,3.952,T)
    q.b('Moveable wall head',0,0,3.147,7.141,.176,.129,'mpRail')
    q.b('Track',0,0,3.071,7.106,.069,.022,INK)
    for j in range(5):
        q.b('Parked panel',-3.191,.148*j-.227,1.499,.491,.128,2.956,'mpGrey'if j%2 else 'mpFelt')
        q.b('Edge',-2.927,.148*j-.225,1.529,.037,.122,2.883,METAL)
    for i,x in enumerate((11.861,15.323,18.863,22.393)):
        a=f.at(x,3.822,z=.798)
        for j in(-1,1):
            y=(-.643 if j<0 else .57)+.1*(i%2)
            a.ins('Tutorial • stack of books',.371*j,y,0,.261*(i-1.1),.818)
            u=-.473*j
            a.b('Calculator',u,y,.012,.08,.155,.021,'mpGrey',.005)
            a.b('Display',u,y+.041,.024,.072,.038,.006,'mpHague')
            for k in range(4):a.b('Keys',u,y-.058+.016*k,.024,.067,.012,.007,'mpWhite')
    f.b('Projector',22.316,4.16,2.923,.543,.353,.169,INK,.01)
    f.col('Drop',22.316,4.163,3.219,.041,.577,METAL,9)
    f.rod('Lens',(22.569,4.186,2.921),(22.61,4.187,2.927),.064,'glass',13)
    p=f.at(26.721,4.133,-T)
    p.b('Screen roller',0,-.217,2.892,4.915,.157,.162,'mpFelt')
    clock(p.at(2.946),2.171)
    for j in(-1,1):
        p.b('Speaker',j*2.537,-.171,2.357,.216,.231,.562,INK,.006)
        p.b('Foam',j*2.537,-.303,2.357,.181,.061,.494,'mpFelt')
    for i in(12.831,19.917):
        p=f.at(i,7.091)
        signs(p,'PHYSICS  /  REFERENCE' if i<16 else 'JOURNALS',0,1.986,2.149,'mpHague',.105)
        p.b('Bookshelf head',0,.091,1.982,3.366,.464,.079,'mpHoney')
    f.walk('Physics E3 and E7 | from the board to the gallery',[(24.846,4.846,0),(24.761,5.703,0),(24.088,6.304,0),(24.049,6.901,0),(24.098,7.888,0),(24.114,8.693,0),(24.126,9.033,0),(25.765,9.117,0)])
def lab():
    g.group(AREA[1]+' / 01 D practical teaching')
    f=floor(1)
    for j,x in enumerate((4.882,11.686,18.491)):
        a=f.at(x,10.406)
        notice(a,('UCL PHYSICS','YEAR ONE','PRACTICAL PHYSICS')[j],2.246,319+j,'mpSlate')
    for x in(12.687,19.781):
        q=f.at(x,7.506)
        q.b('Cabinet',0,-.222,.468,3.826,.464,.934,'mpSlate')
        for j in range(6):
            u=(j-2.5)*.627
            q.b('Doors',u,-.468,.486,.619,.041,.803,'mpIvory')
            q.b('Handles',u,-.509,.756,.213,.062,.019,METAL)
        q.b('Worktop',0,-.229,.959,3.912,.55,.067,'mpFelt',.006)
        for j in range(18):q.b('Wall rail',(j-8.5)*.196,-.149,1.566,.018,.038,1.086,'mpRail')
        q.b('Board',0,-.077,1.568,3.791,.081,1.124,'mpCeramic')
        q.b('Shelf',0,-.226,2.104,3.878,.41,.039,'mpWhite')
        for j in range(7):
            u=(j-3)*.523
            if j in (0,6):q.ins('Physics | resistance box',u,-.31,.998,0,.794)
            elif j in(2,4):q.ins('Physics | CM4 lock-in',u,-.312,.998,0,.889)
            else:
                q.b('Instrument carton',u,-.266,1.138,.478,.322,.287,'mpHazel')
                q.b('Inventory',u,-.431,1.179,.242,.015,.072,'mpIvory')
                q.txt('LAB ONE',u,-.445,1.182,.043,INK)
        signs(q.at(0,-.041),'TEACHING LAB 1   /   OPTICS'if x<16 else 'EXPERIMENTAL PHYSICS',0,3.227,2.409,'mpHague',.144)
    q=f.at(26.724,3.946,-T)
    clock(q.at(-2.992),2.419)
    for i,x in enumerate((11.946,15.387,18.842,22.392)):
        q=f.at(x,3.821,T)
        p=q.at(.341,.0,z=.902)
        for j in range(6):
            for side in(-1,1):
                u=(j-2.5)*.606
                a=q.at(u,.136*side,pi if side>0 else .0)
                for v in(-1,1):a.b('Slot',.024*v,-.002,2.44,.007,.017,.021,'mpIvory')
            q.b('Station',u+.116,-.112,2.423,.07,.027,.036,'mpCorn')
        cove(q,0,0,2.364,4.025,.076)
def views():
    cam(P,1410,'Physics | Gower Court undercroft',(-1.729,-30.037,1.689),(-1.463,-16.853,2.633),19.662,.047,.132)
    cam(P,1411,'Physics | Gower Place footway',(-1.764,-21.281,1.675),(-1.415,-9.117,2.113),20.817,.055,.156)
    cam(P,1412,'Physics | seven chamfered nosings',(1.129,-7.178,1.877),(.044,-.795,2.645),19.064,.052,.173)
    a=floor(0)
    cam(a,1413,'Physics E | reception and lift',(.193,.919,1.679),(3.326,4.409,1.544),15.611,.039,-.354)
    cam(a,1414,'Physics E | parquet and arches',(1.506,9.046,1.587),(12.727,9.027,1.728),16.194,.119,-.294)
    cam(a,1415,'Physics E3 and E7 | seminar',(24.697,5.855,1.547),(13.728,3.493,1.466),19.863,.023,-.166)
    cam(a,1416,'Physics E3 and E7 | superposition',(24.147,4.214,1.777),(26.673,4.151,1.823),18.842,.028,-.43)
    b=floor(1)
    cam(b,1417,'Physics D | year one lab',(24.874,5.584,1.668),(17.047,3.769,1.448),18.093,.018,-.241)
    cam(a,1435,'Physics E | from the departmental office',(1.007,3.395,1.624),(3.181,1.881,1.541),19.114,.081,-.169)
    cam(a,1436,'Physics E | return to Gower Court',(.297,4.789,1.526),(.197,.036,1.481),16.446,-.043,-.211)
    cam(a,1437,'Physics E | student notices',(9.382,8.586,1.637),(11.616,10.37,1.605),24.881,.013,-.196)
    cam(b,1438,'Physics D | the practical floor',(10.389,9.339,1.643),(18.991,9.169,1.63),18.661,.072,-.124)
    cam(floor(4),1439,'Physics A | A1 and A3 doors',(21.669,9.931,1.646),(23.839,7.717,1.401),20.353,.028,-.268)
def build():
    undercroft();threshold();foyer();seminar();lab();views()
