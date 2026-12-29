"""The low Anatomy wing, exposed passage and shared court entrance.
Retain the full width of the final turn alongside the pop-up learning hub.
"""
from south15_parts import *

def rear_window(x,y,sill,h,w=1.392,c=4,r=3):
    pane=RAND.choice(('greyglass','smoke','glass','dusk'))
    B(x,-y-.026,sill+h/2,w,.086,h,pane,'Rear casement')
    grid(x,y+.075,w,h,sill,c,r,'Sash bars','ivory',.026)
    for s in (-1,1):
        B(x+s*w/2,-y-.055,sill+h/2,.08,.116,h+.126,'cob','Concrete reveal')
    B(x,-y-.084,sill-.076,w+.215,.245,.116,'grey','Cast stool',.005)
    B(x,-y-.036,sill+h+.086,w+.187,.152,.146,'brown','Arch')
    B(x,-y-.076,sill+h*.695,w,.058,.054,'sash','Meeting rail')
    B(x,-y-.122,sill-.021,w+.18,.176,.026,'flint','Drip')

def casement(y,z,h,w,m):
    # Westward facing side of the low wing. Sill nose, recessed stiles,
    # opaque inner pane and a chipped paired brick head.
    x=1.185
    B(x,-y,z+h/2,.098,w,h,m,'Borrowed light')
    for j in (-1,1):
        B(x-.082,-y-j*(w/2),z+h/2,.199,.094,h+.054,'grey','Jamb')
        B(x-.103,-y,z+h*(.5+j*.5),.247,w+.184,.094,'grey','Head and sill')
    for i in range(5):B(x-.067,-y+w*(i/4-.5),z+h/2,.073,.041 if i%2 else .059,h-.072,'ivory','Steel mullion')
    for j in range(3):B(x-.07,-y,z+h*(j/3+.003),.077,w-.04,.034,'ivory','Glazing bar')
    B(x-.077,-y,z+h*.68,.074,w-.073,.067,'cream','Top hung casement')
    B(.998,-y,z-.089,.256,w+.261,.091,'drip','Sill apron',.006)
    for i in range(14):
        B(1.161,-y-(i-6.5)*.151,z+h+.164,.12,.143,.216,
          RAND.choice(('sienna','buff','brown','yellow')),'Soldier brick')

def low_wing():
    grp('09 | Low Anatomy wing')
    # DSM/DTM median ~8.4 m; a few raised north lights and services. Keep
    # a setback beyond the gate so the covered walk opens to the sky.
    local_box(76.167,95.57,-48.602,-27.857,-.134,8.395,'stock','Low return')
    local_box(76.105,95.592,-48.391,-27.783,-.03,.403,'plinth','Low plinth')
    local_box(76.064,95.625,-48.394,-27.786,8.249,8.48,'coal','Parapet')
    local_box(75.992,95.669,-48.445,-27.732,8.461,8.576,'grey','Coping',.01)
    local_box(76.324,95.317,-48.255,-28.029,8.537,8.593,'lead','Flat roof')
    for i in range(6):
        y=18.856+i*3.349
        for z,h in ((1.579,1.607),(4.703,2.258)):
            casement(y,z,h,1.989,RAND.choice(('greyglass','smoke','glass','dusk')))
        if i%2==1:
            for j in range(9):
                B(1.092,-y,1.777+j*.136,.061,1.863,.082,'greyiron','Vent louvre',.002)
            for j in (-1,0,1):
                B(1.039,-y-j*.747,2.365,.068,.043,1.403,'lead','Louvre clip')
        else:
            for j in range(13):
                R((1.038,-y-(j-6)*.151,1.59),(1.038,-y-(j-6)*.151,3.18),.011,'iron','Security bar',6)
            B(1.036,-y,2.36,.027,1.912,.03,'iron','Security bar')
        # Shallow pilasters between the two tiers.
        for j in range(3):
            B(1.179,-y-1.58,1.517+j*2.523,.206,.359,2.533,'brick','Brick pier')
        B(1.131,-y-1.58,.314,.262,.437,.456,'plinth','Quoin')
        B(1.118,-y-1.58,7.735,.289,.414,.373,'brown','Cap')
    # Grey pipe sweeps with pair of black downpipes and sill-height branches.
    for i,y in enumerate((20.171,26.918,33.626,36.96)):
        for a,b,r,m in ((.123,1.081,.071,'greyiron'),(1.041,7.853,.051,'iron'),(7.817,8.21,.094,'lead')):
            R((.998,-y,a),(.998,-y,b),r,m,'Fall pipe',10)
        for j in range(6):
            R((.998,-y,.431+j*1.392),(.998,-y,.501+j*1.392),.067,'casing','Sleeve')
            B(1.084,-y,.47+j*1.392,.201,.169,.046,'iron','Cradle')
        R((1.,-y,.123),(.861,-y,.123),.071,'iron','Shoe',10)
        B(.903,-y,.052,.31,.323,.02,'greyiron','Trapped outlet',.005)
    for j in range(2):
        z=3.79+j*.204
        R((.96,-17.208,z),(.96,-37.614,z),.041 if j else .062,'copper'if j else 'lead','Flow and return',11)
        for k in range(13):
            B(1.029,-17.445-k*1.619,z,.262,.064,.043,'greyiron','Channel')
    for i in range(6):
        x=2.866+i*3.224
        rear_window(x,37.508,1.25,1.916,1.637)
        rear_window(x,37.508,5.148,1.763,1.704)
        for z,h in ((9.63,2.466),(13.86,2.729)):
            rear_window(x,16.852,z,h,1.725)
    for z in (5.661,8.735,11.628,14.471):
        rear_window(-.114,16.984,z,1.67,1.34,3,2)
    for x in (-1.42,1.161):
        R((x,-17.065,.232),(x,-17.065,16.86),.071,'greyiron','Downpipe',11)
        for j in range(8):
            R((x,-17.065,.493+j*1.738),(x,-17.065,.567+j*1.738),.084,'lead','Collar',10)
    # North lights with a low upstand. Nearest roof has occupied clerestories.
    for k in range(4):
        for i in range(3):
            u=3.196+k*4.907;v=19.755+i*5.968
            B(u,-v,8.796,2.556,3.716,.414,'lead','Roof upstand',.013)
            B(u,-v,9.016,2.337,3.461,.086,'greyglass','Rooflight')
            for j in range(7):
                B(u,-v+(j-3)*.568,9.07,2.363,.053,.075,'zinc','Capping')
            for j in (-1,0,1):
                B(u+j*1.159,-v,9.079,.047,3.5,.064,'casing','Glazing bar')
    # East return wall and a ventilator above the 1964 passage.
    B(0,-17.014,4.039,2.484,.359,.883,'portland','Return panel')
    B(0,-17.174,4.478,2.507,.18,.092,'grey','Course')
    for i in range(5):
        B(.873-i*.219,-17.218,4.012,.168,.047,.369,'joint','Face vent')
        for j in range(4):
            B(.873-i*.219,-17.248,3.884+j*.083,.174,.063,.026,'pearl','Blade')

def yard_paving():
    grp('10 | Court flags and gully')
    ex=[-5.187,-4.318,-3.46,-2.66,-1.72,-.836,.017,.811,1.257]
    B(-2.,-27.423,-.073,6.529,21.756,.191,'seam','Subbase')
    for j in range(31):
        y=16.91+j*.683
        for i,(l,r)in enumerate(zip(ex,ex[1:])):
            b=RAND.choice(('sett','wet','tile','grit','flag','asphalt','kerb'))
            B((l+r)/2,-y-.34,.027+RAND.uniform(-.0018,.0018),r-l-.009,.673,.032,b,'Repair flag',.002)
    for i in range(17):
        y=17.481+i*1.223
        B(.703,-y,.048,.093,1.221,.018,'drain','Slot drain')
        for j in range(14):
            B(.702,-y+(j-6.5)*.083,.057,.095,.038,.011,'lead','Tie')
    for i in range(4):
        y=19.68+i*5.426
        B(-.935,-y,.046,.657,.684,.021,'greyiron','Inspection cover')
        B(-.935,-y,.057,.604,.621,.009,'lead','Lid')
        for j in range(8):
            B(-.935,-y-.251+j*.072,.064,.556,.014,.008,'iron','Rib')
        for j in (-1,1):
            B(-.934+j*.243,-y,.064,.031,.123,.014,'iron','Handle')
    # Rub and rust marks below each downpipe. Narrow dimension in Z.
    for i in range(49):
        y=RAND.uniform(17.22,36.85)
        B(.981,-y,.046,RAND.uniform(.049,.22),RAND.uniform(.046,.283),.004,'wet','Stone stain')

def cabinets():
    grp('11 | Plant and cycle stands')
    # Low built-up volumes along the opposite side of the lane (DSM 2–3 m).
    for i,(y0,y1,h)in enumerate(((18.829,22.565,2.336),(22.669,26.421,2.335),
                                (26.531,30.384,2.193),(30.484,34.291,2.631))):
        y=(y0+y1)*.5
        B(-3.37,-y,h/2,2.219,y1-y0,h,'greyiron','Plant room')
        B(-3.371,-y,.169,2.281,y1-y0+.019,.319,'plinth','Plinth')
        B(-3.354,-y,h+.044,2.36,y1-y0+.058,.12,'lead','Rain hood',.005)
        for j in range(3):
            u=y+(j-1)*1.205
            B(-2.238,-u,h*.538,.053,1.163,h-.4,'casing','Cabinet door',.006)
            B(-2.202,-u,h*.532,.033,1.048,h-.653,'iron','Intake')
            for k in range(13):
                z=.486+k*(h-.837)/12.
                g.box('Tilted blade',(-2.17,u,z),(.091,1.041,.04),M('zinc'if i%2 else 'greyiron'),(0,.432,0))
            for s in (-1,1):
                B(-2.16,-u+s*.531,h*.516,.071,.041,h-.47,'zinc','Channel')
            B(-2.134,-u-.408,1.196,.084,.058,.132,'black','Latch',.006)
            B(-2.08,-u-.41,1.199,.051,.026,.059,'alum','Lever')
        for k in range(17):
            B(-3.35,-y+(k-8)*.221,h+.113,2.276,.032,.029,'casing','Seam')
        for j in range(10):
            B(-3.329-j*.081,-y1-.012,h*.487,.031,.022,h-.393,'lead','Rib')
        if i==0:
            B(-3.264,-y1+.853,h+.233,.656,.707,.306,'zinc','Extract')
            B(-3.265,-y1+.855,h+.405,.764,.794,.097,'casing','Cap')
    # Galvanised bent rails at the court end. Keep clear of the turn in 21.
    for i in range(4):
        y=34.822+i*.75
        for s in (-1,1):
            x=-3.131+s*.335
            R((x,-y,.063),(x,-y,.737),.032,'zinc','Stand',10)
            B(x,-y,.072,.152,.151,.038,'casing','Flange',.006)
            for j in range(5):
                u=j*pi*.1;v=u+pi*.1
                R((-3.131+s*(.241+.094*cos(u)),-y,.737+.094*sin(u)),
                  (-3.131+s*(.241+.094*cos(v)),-y,.737+.094*sin(v)),.032,'zinc','Return',9)
        R((-3.372,-y,.831),(-2.89,-y,.831),.032,'zinc','Rail',10)
        R((-3.455,-y,.506),(-2.806,-y,.506),.021,'lead','Tie',8)

def build():
    low_wing()
    yard_paving()
    cabinets()
    import south15_screen
    south15_screen.build()

