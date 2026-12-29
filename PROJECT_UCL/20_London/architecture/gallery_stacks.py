"""Reading rooms and periodical presses along Wilkins' two east-west corridors.
UCL Main Library self-guided tours, internal sign manual fig 25 and
Survey of London monograph 19 figs 57–59. Shelf marks and bays are indicative.
"""
from gallery_common import *
ZONE='62 Wilkins / 05 Collections / '
INNER=12.125
PITCH=11.811
CENTRES=[INNER+PITCH*(i+.5)for i in range(3)]
END=INNER+PITCH*3
EAST=17.313
WEST=13.687
NAMES={
    (-1,F):( ('Film and Television','French and Italian','Spanish'), ('Classics','Ancient History','Literature')),
    (-1,H):( ('Computer cluster','Computer cluster','Research Grid'),('Hebrew','Jewish Studies','Yiddish')),
    (1,F):( ('Reference','Periodicals','Philosophy'), ('Short loans','Human Rights','Economics')),
    (1,H):( ('London History','American History','Latin American History'),('Public Policy','Politics','History'))}
def shelf(p,x,y,k,a=0,s=1,h=1):
    p.ins('W · books '+str(k%3),x,y,0,a,s=(s,1,h))
def deskkit():
    g.group(ZONE+'Reading furniture')
    # Narrow reading table, two round power outlets, six chairs.
    with g.prototype('Library • inset leather desk'):
        O.b('Rim',0,0,.749,1.372,3.318,.077,'glWax',.019)
        O.b('Inset',0,0,.789,1.298,3.259,.014,'glPacifica',.006)
        for s in(-1,1):
            x=.539*s
            O.b('Apron',x,0,.665,.071,3.025,.122,'glWalnut')
            O.b('End rail',0,1.455*s,.658,1.139,.091,.144,'glAsh')
            for e in(-1,1):
                O.b('Leg',x,e*1.457,.358,.094,.099,.705,'glWax',.009)
                O.b('Shoe',x,e*1.457,.058,.101,.112,.114,J,.008)
            for z,m,r,h in ((.798,'glGilt',.106,.012),(.807,'glInk',.086,.008)):
                O.col('Recessed power',0,.871*s,z,r,h,m,16)
            for e in(-1,1):
                O.b('Socket',0,.871*s+.043*e,.814,.064,.051,.013,'glLatex',.003)
                for d in(-1,1):O.b('Plug',d*.018,.871*s+.043*e,.821,.009,.014,.003,'glInk')
    with g.prototype('Library • locker bank'):
        O.b('Carcase',0,0,1.076,2.756,.517,2.161,'glStone',.014)
        for k in range(6):
            x=.439*(k-2.5)
            for j in range(8):
                z=.191+.229*j
                O.b('Locker',x,-.286,z,.43,.079,.219,'glCove',.006)
                O.b('Vent',x,-.327,z,.184,.01,.021,'glGrey')
                O.b('Catch',x+.156,-.331,z,.045,.016,.049,'glInk')
                O.b('Light',x+.156,-.341,z,.029,.007,.013,'glLED')
        board(O,0,-.294,2.037,2.624,.197,'Laptop loans',.106,'glBlue')
    with g.prototype('Library • desktop'):
        O.b('Worktop',0,0,.747,1.032,.66,.05,'glMaple',.011)
        for s in(-1,1):
            O.b('Column',s*.439,.021,.357,.067,.088,.692,J)
            O.b('Skid',s*.439,.0,.046,.07,.608,.08,'glGrey')
        O.b('Cable tray',0,.252,.514,.976,.188,.09,'glInk')
    with g.prototype('Library • quiet lamp'):
        O.col('Dished base',0,0,.018,.127,.036,'glGrey',16)
        O.col('Lamp',0,0,.293,.016,.549,J,10)
        O.col('Shade',0,0,.56,.206,.116,'glCove',20,.061)
        O.col('Light',0,0,.498,.187,.019,'glStrip',20)
        O.ball('Tip',0,0,.616,.037,'glGrey',8,4)
    with g.prototype('Library • periodical'):
        O.b('Folded cover',0,0,.012,.429,.337,.025,'glWine')
        for j in(-1,1):
            O.b('Paper',j*.104,0,.026,.197,.324,.018,'glPaper')
            O.b('Plate',j*.106,.079,.037,.162,.102,.004,'glStone'if j<0 else 'glLake')
            for i in range(9):O.b('Text',j*.103,-.012-.014*i,.037,.143+.013*sin(i),.006,.004,'glGrey')
        O.rod('Pencil',(.268,-.096,.018),(.245,.096,.018),.006,'glMaple',6)
def table(p,x,y,k=0,lit=False,a=0):
    f=p.at(x,y,a)
    f.ins('Library • inset leather desk',0,0)
    rng=Random(716+k)
    for s in(-1,1):
        for i in(-1,0,1):
            f.ins('W · chair '+str((k+i)//4%3),s*rng.uniform(1.025,1.188),i*1.001+rng.uniform(-.108,.108),0,s*T+rng.uniform(-.103,.103))
            if (k+2*i+s)%5==0:f.ins('Tutorial • stack of books',s*.314,.911*i,.795,s*T)
            if (k+2*i+s)%5==1:f.ins('Library • periodical',s*.396,1.022*i,.799,s*T+.099)
        if lit:f.ins('Library • quiet lamp',0,s*1.176,.796)
def pc(p,x,y,a=0):
    p=p.at(x,y,a)
    p.ins('Library • desktop',0,0)
    p.ins('Tutorial • desktop PC',0,.116,.774)
    p.ins('Tutorial • chair tInk',.018,-.675,0,pi+.08)
def light(f,x,y,h,power=85.,d=2.488):
    for i in (-1,1):strip(f,x+i*.094,y,h-.041,.113,d,'glStrip')
    f.light('Collections | diffuse',x,y,h-.206,power,3.674,d+.261)
def vault(q,length):
    # Shallow plaster segment, raised transoms and glazed fanlights.
    pts=[];faces=[]
    for i in range(23):
        t=(i/11-1)
        z=2.782+.559*(1.-t*t)
        pts.extend((q.p(-1.824*t,0,z),q.p(-1.824*t,length,z)))
        if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
    g.mesh('Segmental vault',pts,faces,'glLatex',True)
    d=length/9
    for j in range(10):
        t=j*d
        pts=[(1.851*(k/12-1),t,2.769+.538*(1-(k/12-1)**2))for k in range(25)]
        q.path('Vaulted rib',pts,.059,'glCove',5)
        if j in (0,3,6,9):
            q.b('Architrave',0,t,2.657,3.593,.091,.099,'glAsh')
            for s in(-1,1):q.b('Jamb',s*1.334,t,1.338,.117,.256,2.676,'glWax')
            for i in range(5):
                x=.436*(i-2)
                q.b('Transom',x,t,2.945,.029,.073,.471-.173*x*x,'glAsh')
        if j==9:continue
        if j%3==1:
            q.b('Borrowed light',0,t+d*.5,3.253,1.816,d*.821,.053,'glLit')
            for s in(-1,1):q.b('Fanlight',s*.834,t+d*.5,3.237,.071,d*.871,.092,'glBone')
            for i in range(5):q.b('Glazing bar',0,t+d*(.074+i*.211),3.204,1.711,.053,.057,'glBone')
        for s in(-1,1):strip(q,s*.993,t+d*.5,3.143,.138,d*.691,'glStrip')
        q.light('Book passage | rooflight',0,t+d*.5,2.987,61. if j%3!=1 else 74.,2.467,d*.814,c=(.913,.944,.992))
def study(q,side,z,e,i,title):
    # Reader enters every open room on the centre line of its partition.
    h=H-F-.217 if z==F else 3.354
    d=5.192 if e else 6.526
    w=PITCH*.5
    pc_room=side<0 and z==H and not e and i!=2
    q.wall(-w,w,0,0,h,'glLatex',[(0,1.883,2.571)])
    frame(q,0,0,1.317,2.02,.214,2.644,.083,'glWax',.008,bottom=False)
    board(q,0,-.131,2.623,1.947,.203,title,.109,'glBlue')
    q.b('Back wall',0,d,h*.5,PITCH,.146,h,'glCove')
    for s in(-1,1):
        if (i==0 or s==side*(1 if e else -1)) and not(pc_room and i==0 and s==1):
            q.b('Reading bays',s*w,.5*d,.5*h,.159,d,h,'glLatex')
            q.b('Skirting',s*(w-.094),.5*d,.074,.05,d,.151,'glWalnut')
        for j in(0,1):
            k=(i+j+int(z)+int(s))%3
            shelf(q,s*(2.362+j*1.943),-.301,k,s=1.017)
        p=q.at(s*1.199,-.524,0)
        p.b('Oak return',0,0,1.354,.316,.188,2.71,'glWax')
        p.b('Code',0,-.133,1.617,.23,.107,.296,'glBlue')
        p.txt(str(i*2+(s+1)//2+1).zfill(2),0,-.189,1.617,.094)
        placard(q,s*5.581,-.116,1.694,.368,.545,'glPaper','glInk','UCL',.051,seed=i+int(s))
        p=q.at(s*5.295,d-.204)
        p.b('Column',0,0,h*.5,.433,.362,h,'glLatex')
        if not pc_room:
            shelf(q,s*(w-.442),d*.697,i+int(s),-s*T)
            if title not in ('Research Grid','Reference','Short loans','Film and Television'):shelf(q,s*(w-.442),d*.29,i+int(s)+1,-s*T)
    for x in (-3.372,0.,3.372):
        f=q.at(x,d-.217)
        daylight(f,0,0,1.827,1.624,1.834,2,blind=bool(i%2))
        radiator(f,0,1.789,.565)
    for x in (-3.607,.0,3.607):light(q,x,d*.5,h,84.,3.22)
    q.light('Collections | daylight',0,d-.591,2.471,116.,7.327,1.511,(0,.271,1.072),(.77,.866,1.))
    if pc_room:return
    ispc=title in ('Research Grid','Reference')
    if ispc:
        for s in (-1,1):
            for v in (-1,1):
                for j in range(3):
                    pc(q,s*2.896+v*.341,1.769+j*1.081,v*T)
    else:
        for s in(-1,1):
            table(q,2.633*s,d*.517,i*4+s+2,not e and i%2==0)
    for s in(-1,1):
        if i==1 or ispc:continue
        shelf(q,s*4.923,.678,int(s)+2*i,pi,s=.747)
    if title=='Short loans':
        q.ins('Library • locker bank',-5.518,1.846,0,T)
    elif title=='Film and Television':
        q.b('DVD stack',5.507,1.395,1.063,.482,2.17,2.117,'glWalnut')
        for j in range(7):
            q.b('Display shelf',5.194,1.437,.11+.269*j,.374,2.13,.056,'glWax')
            for k in range(30):
                q.b('Case',5.221,.444+k*.064,.242+.269*j,.184,.056,.204,old.BOOK[(k//3+j)%len(old.BOOK)])
def terminal(p,name,side,z):
    # Different floor assemblies under the northern reading room gallery.
    from gallery_scandinavian import SCAN
    north=side<0
    g.group(ZONE+name)
    if north and z==H:
        from gallery_scandinavian import room
        room();return
    if not north and z==H:
        from gallery_tuck import theatre
        theatre();return
    northheight=SCAN-F-.181
    h=northheight if north else 3.271 if z==H else H-F-.226
    p.wall(-7.072,8.387,0,0,h,'glCove',[(0,2.271,2.436)])
    frame(p,0,0,1.263,2.376,.262,2.518,.085,'glAsh',.006,bottom=False)
    board(p,0,-.144,2.613,2.749,.249,name,.117,'glBlue')
    p.b('Back',0,12.436,h*.5,16.538,.174,h,'glCove')
    p.b('Soffit',0,6.217,h+.062,16.513,12.501,.122,'glCove')
    for x in (-5.684,-3.746,-1.808,.131,2.07,4.009,5.948):
        shelf(p,x,12.063,round(x),h=.954)
    for s in(-1,1):
        for j in range(2):
            x=3.946*s
            table(p,x,3.113+j*4.694,int(s)+3*j,True)
            light(p,x,3.31+j*4.747,h,92.,3.021)
        for j in range(4):
            x=6.813*s
            shelf(p,x,1.376+j*2.506,int(s)+j,-s*T,s=.994,h=.966)
        for j in range(3):
            shelf(p,s*(1.984+j*1.918),.343,int(s)+j,pi,h=.952)
        for y in(4.573,9.837):
            p.b('Pier',s*2.271,y,h*.5,.406,.422,h,'glLatex')
            p.b('Cap',s*2.271,y,h-.122,.572,.595,.166,'glCove')
        p.b('Longitudinal',s*2.277,6.264,h-.14,.344,12.389,.306,'glLatex')
        light(p,0,2.886 if s<0 else 8.287,h,102.,3.666)
    if north:
        p.ins('Library • locker bank',-4.514,.946,0,pi)
        for s in(-1,1):
            pc(p,5.454,5.115+s*.614,-T)
    if name.startswith('Art'):
        for u in(-1,1):
            for j in range(3):
                y=2.94+3.879*j
                p.b('High transom',6.799*u,y,3.491,.041,2.442,.722,'glLit')
                p.b('Transom sill',6.739*u,y,3.118,.319,2.521,.103,'glLatex')
                p.light('Art | high daylight',6.537*u,y,3.236,96.,2.819,.72,(1.628*u,y,1.667),(.788,.879,1.))
            p.b('Pier skirting',2.277*u,4.587,.161,.479,.469,.323,'glAsh')
        p.b('Reading sign',0,11.958,3.272,3.234,.072,.476,'glBlue')
        p.txt('Art and Economics',0,11.911,3.301,.164,'glPaper')
        board(p.at(-6.367,5.152,T),0,0,2.338,1.079,.229,'Art AV',.121,'glUCL')
def vestibule(side,z):
    north=side<0
    x=side*50.93
    h=3.359 if z==H else H-F-.216
    g.group(ZONE+('English' if north else 'Art')+' lobby • '+str(1 if z==F else 2))
    q=Room(x,Y,0,z)
    for u,y in ((0.16,16.739),(0,20.987)):
        light(q,u,y-Y,h,74.,2.319)
    q.b('End window',0,6.941,h*.5,6.633,.163,h,'glLatex')
    daylight(q,0,6.746,1.865,2.221,1.883,3)
    radiator(q.at(0,6.697),0,2.213)
    if north:
        # The two audiovisual players stand to the left before the wooden stair.
        for i in(-1,1):pc(q,-2.691,3.751+i*.579,T)
        if z==F:board(q.at(-3.126,3.668,T),0,-.103,2.379,1.612,.299,'Audiovisual',.107,'glBlue')
    else:
        q.b('Gallery',0,-7.964,h*.5,6.599,.154,h,'glLatex')
        q.b('Plaster',-2.97,-5.498,h*.5,.211,5.647,h,'glCove')
        if z==H:
            p=q.at(1.68,5.713)
            p.b('Fountain',0,0,.643,.636,.744,1.319,'glGrey',.013)
            p.b('Back panel',0,.237,1.457,.639,.192,.523,J)
            p.b('Basin',0,-.046,1.311,.583,.431,.073,J,.013)
            p.col('Tap',0,.137,1.474,.034,.313,J)
            p.txt('Water',0,.129,1.657,.093)
        else:
            q.ins('Library • locker bank',0,-7.614,0,pi)
            for i in(-1,1):pc(q,i*.576,-6.354,pi)
        for i in((-1,1) if z==F else(-1,)):shelf(q,i*2.714,-4.216,int(i+1),-i*T)
        light(q,0,-4.998,h,86.)
    for i in(-1,1):shelf(q,1.866*i,6.626,int(i+1),s=.837)
    a=-T*side
    name=('English'if z==F else 'Scandinavian') if north else ('Art and Economics' if z==F else 'Comparative Philology')
    terminal(Room(54.178*side,Y,a,z),name,side,z)
def ranges():
    import gallery_library as l
    deskkit()
    for z in(F,H):
        for side in(-1,1):
            north=side<0
            floor='1' if z==F else '2'
            g.group(ZONE+floor+' • '+('North range'if north else 'South range'))
            # Structural slab stops at the stairwell at the north end of the second floor.
            a,b=sorted((11.893*side,66.762*side))
            t=H-.218 if z==F else 13.187
            if north and z==H:
                a=-54.19
                floor_cut=-51.183
                O.slab('North wing gallery',a,b,13.561,22.575,z-.189,z,'glStacks')
                O.slab('North west rooms',floor_cut+2.18,b,7.076,13.57,z-.189,z,'glStacks')
                O.slab('North return',a,floor_cut-2.173,7.076,13.57,z-.189,z,'glStacks')
                O.slab('Under tread',floor_cut-2.173,floor_cut+2.18,7.076,8.736,z-.192,z,'glStacks')
                l.floor_cut(l.NORTH)
            else:
                O.slab('Wilkins red linoleum',a,b,7.077,22.576,z-.183,z,'glStacks')
            aa,bb=sorted((11.924*side,47.649*side))
            O.slab('Coved plaster ceiling',aa,bb,7.077,22.576,t,t+.111,'glCove')
            x,X=sorted((47.419*side,54.179*side))
            if north:
                O.slab('Stair landing ceiling',x,X,13.589,22.576,t,t+.13,'glCove')
                if z==H:O.slab('Stair ceiling',x,X,7.077,13.619,t,t+.121,'glCove')
            else:
                O.slab('Vestibule ceiling',x,X,7.077,22.576,t,t+.121,'glCove')
            vault(Room(INNER*side,Y,-side*T,z),3*PITCH)
            for e in(0,1):
                for i,c in enumerate(CENTRES):
                    title=NAMES[side,z][e][i]
                    g.group(ZONE+floor+' • '+title)
                    study(Room(side*c,EAST if e else WEST,0 if e else pi,z),side,z,e,i,title)
            vestibule(side,z)
    # The guide specifies the largest library computer cluster and 57 networked workstations.
    g.group(ZONE+'2 • Computer cluster')
    for j in range(7):
        for s in (-1,1):
            for k in range(4):
                pc(Room(z=H),-14.583-j*3.212+s*.346,8.463+1.096*k,s*T)
    pc(Room(z=H),-35.177,10.323,T)
    p=Room(-35.556,10.321,T,H)
    p.b('Lining',0,0,1.684,6.422,.148,3.376,'glBone')
    p.panel(0,-.126,1.634,4.813,1.446,'glPacifica','glAsh')
    p.txt('UCL      |      Computer cluster',0,-.151,1.818,.242)
    p.txt('MAIN   LIBRARY         2',0,-.151,1.439,.091,'glParchment')
    p.light('Library | PC cluster wall',0,-1.563,2.953,51.,3.87,1.453,(0,.13,1.214))
def views():
    O.cam(719,'Main Library · Literature corridor',(-14.185,Y,F+1.633),(-44.631,Y,F+1.627),22.718)
    O.cam(720,'Main Library · Ancient History',(-29.467,18.086,F+1.683),(-32.541,20.894,F+1.397),20.011)
    O.cam(721,'Main Library · Art and Economics',(56.114,16.212,F+1.691),(60.991,19.841,F+1.537),20.193)
    O.cam(722,'Main Library · History corridor',(45.166,Y,H+1.621),(17.612,Y,H+1.629),27.834)
    O.cam(723,'Main Library · second floor computer cluster',(-13.554,12.616,H+1.724),(-27.109,9.98,H+1.351),21.51)
    for name,z,s in (('Literature to English',F,-1),('Philosophy to Art',F,1),('History to Palaeography',H,1),('Hebrew and Jewish Studies',H,-1)):
        a=55.593 if z==F else 52.133
        path('Main Library • '+name,[(s*x,Y,z)for x in ([3.626,10.411,12.735,20.319,37.354,46.877,50.903,a,60.037,64.521] if z==F else [11.298,13.61,27.54,35.956,45.394,48.171,51.927,a])])
    for s,z,j,e,title in ((-1,F,1,1,'Ancient History'),(-1,H,0,1,'Hebrew Reading Room'),(1,H,1,0,'American History'),(1,F,0,1,'Short loans')):
        x=s*CENTRES[j]
        p=1 if e else -1
        path('Main Library • '+title,[(x-2.451*s,Y,z),(x-.737*s,Y+.11*p,z),(x-.138*s,Y+.716*p,z),(x,Y+1.577*p,z),(x,Y+4.122*p,z),(x,Y+5.681*p,z)])
    path('Main Library • the computer cluster',[(-16.211,Y,H),(-17.538,15.289,H),(-17.979,14.793,H),(-18.03,13.817,H),(-18.047,12.954,H),(-18.479,12.707,H),(-20.981,12.71,H),(-23.928,12.711,H),(-27.055,12.707,H),(-29.889,12.701,H)])
    O.cam(800,'Main Library · reading Art',(56.158,19.311,F+1.617),(61.612,19.732,F+1.316),22.135)
    O.cam(801,'Main Library · English collection',(-59.446,17.059,F+1.619),(-60.868,20.728,F+1.249),19.123)
    O.cam(802,'Main Library · Philosophy',(42.186,15.629,F+1.667),(13.763,15.518,F+1.573),24.293)
    O.cam(803,'Main Library · reading Hebrew',(-18.431,18.029,H+1.694),(-15.307,21.61,H+1.356),22.671)
    O.cam(804,'Main Library · American History',(30.136,12.796,H+1.667),(27.132,8.786,H+1.261),22.987)
    O.cam(805,'Main Library · History stair from above',(8.106,13.898,H+1.623),(9.723,10.566,H-1.583),19.412)
    O.cam(806,'Main Library · the bridge',(-7.778,22.796,H+1.585),(6.923,22.638,H+1.406),22.721)
    O.cam(807,'Main Library · English landing',(-50.771,15.68,F+1.587),(-51.271,11.332,F+1.739),23.944)
    from gallery_scandinavian import views as scanviews
    scanviews()
