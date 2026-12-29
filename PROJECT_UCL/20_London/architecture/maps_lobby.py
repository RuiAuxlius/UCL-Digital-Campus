"""Gower Court stair beyond the seven external steps, glazed vestibule,
and the public side of E15. The side stair ends at an unverified closed landing.
"""
from maps_physics import *
def prepare():
    old=ph.entrance
    class Entry(Frame):
        def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
            if x<-.835 and n in ('White glazed bricks','Skirting','Perp','Bed joint'):return
            super().b(n,x,y,z,w,d,h,m,b,r)
    def op():
        org=ph.P;ph.P=Entry(org.x,org.y,org.a)
        try:old()
        finally:ph.P=org
    ph.entrance=op
def approach(f):
    # Nine risers beside the glass door in AccessAble's photograph 2.
    # The tread plan after the half landing isn't visible, so the return stops here.
    h=.168;d=.282;u=-2.113;v=-.629
    start=.111;end=start+9*d
    f.slab('Outside landing',u-.016,-1.439,-.612,.513,-.209,0,'nSlate')
    f.slab('Side wall',u-.217,u-.044,.025,4.263,-.022,3.564,'mpIvory')
    f.slab('Band',u-.059,u-.019,.023,4.258,2.201,2.551,'mpFelt')
    f.slab('Return wall',u-.108,v+.147,4.092,4.283,-.061,3.561,'mpIvory')
    f.slab('Closed return',u-.031,v+.034,end,4.11,-.075,9*h,'nSlate')
    f.b('Dark corner',(u+v)*.5,4.04,2.201,v-u,.177,.338,'mpFelt')
    q=f.at((u+v)*.5)
    for j in range(9):
        z=(j+1)*h;y=start+.5*d+j*d
        q.b('Riser',0,y,z-.127,v-u,d+.002,.252,'nSlate')
        q.b('Tread',0,y-.003,z-.021,v-u+.042,d-.013,.042,'mpRiser')
        q.b('Yellow edge',0,y-.119,z+.004,v-u+.063,.072,.019,GOLD)
        q.b('Black groove',0,y-.068,z+.006,v-u+.059,.017,.009,INK)
    for i,x in enumerate((u,v)):
        # White stringers with a grey side plate, rails and black tread risers.
        t=f.at(x,start,T)
        t.tilt('Outer stringer',(.0,.041),(9*d,9*h-.061),.0,.078,.247,PAPER)
        t.tilt('Side rail',(.0,1.091),(9*d,9*h+1.012),.0,.087,.171,'mpWhite')
        t.tilt('Painted timber',(.009,1.184),(9*d,9*h+1.095),.0,.095,.042,INK,.004)
        t.tilt('Collar',(.0,.572),(9*d,9*h+.529),.0,.083,.102,'nWash')
        for j in(0,3,6,9):
            t.b('Baluster',d*j,0,h*j+.573,.094,.107,1.124,'mpWhite')
    # Side glazing faces into the reconstructed ground-floor lobby.
    a=f.at(-.489,2.119,T)
    a.b('Frame',0,0,1.774,4.077,.118,3.567,'nSlate')
    for j in range(4):
        x=(j-1.5)*.98
        screen(a,x,-.071,2.096,.979,2.738,1,2,METAL,'glass',.043)
        a.b('Safety band',x,-.134,1.396,.962,.014,.072,'nWash')
    a.dado(-2.03,2.03,-.074,'nIron')
    f.b('Reveal',-.561,.123,1.717,.139,.166,3.429,METAL)
    f.slab('Spandrel',-3.357,u-.079,.037,.327,.0,3.577,'mpIvory')
    f.b('Side fascia',-1.482,.143,3.102,1.896,.209,.943,'mpIvory')
    f.b('External grille',-1.436,.023,2.911,1.177,.057,.194,'nGrout')
    for j in range(7):f.b('Slat',-1.439,-.009,2.831+.027*j,1.171,.046,.016,METAL)
    f.b('Passage header',-1.362,4.042,2.897,1.318,.047,.164,'mpSlate')
    f.light('Physics | side stair',-1.343,.694,2.534,38.,1.052,.826,(-1.343,2.336,.881),(.851,.919,1.))
    # Glazed screen on the right of the door.
    f.b('Vision panel',2.291,.003,1.366,1.314,.071,1.722,'nOpal')
    frame(f,2.291,-.036,1.369,1.386,.121,1.786,.062,METAL,.003)
    f.b('Manifestation',2.291,-.074,.799,1.309,.017,.091,'mpWhite')
    # Over the open grille, the reflected colour inside the narrow clerestory.
    f.b('Shadow box',.344,.02,2.489,.913,.092,.247,INK)
    for j in range(3):f.b('Warm light',.313+.199*(j-1),-.032,2.524,.136,.031,.022,'mpGlow')
def hall(f):
    approach(f)
    q=f.at(-1.826,4.323,pi)
    q.b('Graphic',0,0,1.642,2.491,.107,2.127,'mpHague')
    q.txt('Physics & Astronomy',0,-.061,2.337,.181)
    q.txt('GOWER COURT',0,-.071,.893,.099,'mpIce')
    for i in range(10):
        q.path('Spectrum',[(x,-.087,1.533+(.217+i*.019)*sin(x*(i+3))) for x in [j*.048 for j in range(-22,23)]],.0055,'nAqua'if i%2 else'mpGold',5)
    left=f.at(-3.196,6.262,T)
    left.dado(-1.956,1.334)
    radiator(left,0,1.877)
    notice(left,'UNDERGRADUATE NOTICES',2.148,315,'mpHague')
    q=f.at(-3.182,8.974,T)
    q.b('Vertical panel',0,-.017,1.609,2.319,.067,3.167,'mpOxford')
    q.txt('E',.0,-.059,2.273,.799,'mpCorn')
    q.txt('G R O U N D   F L O O R',0,-.06,1.737,.107,'mpIce')
    q.txt('Physics & Astronomy',0,-.059,1.423,.164,WHITE)
    for j in range(17):q.b('Wave',.096*(j-8),-.057,.884,.027,.018,.093+.33*sin(j*.763)**2,'mpSlate')
    f.light('Physics | E gallery return',-1.492,8.87,3.137,52.,2.313,1.306)
    # Entering from the North Cloisters, the route passes the lift, turns left
    # and ends at the office on the left. This follows UCL HEP's directions.
    right=f.at(3.247,5.628,-T)
    right.b('Lining',0,.026,1.681,3.938,.147,3.414,'mpIvory')
    right.b('Recess',0,-.081,1.113,1.683,.071,2.217,INK)
    frame(right,0,-.149,1.152,1.809,.153,2.369,.167,METAL,.006,'Stainless steel',False)
    for side in(-1,1):
        right.b('Door',.353*side,-.166,1.095,.697,.052,2.18,'mpRail')
        right.b('Shadow',.701*side,-.196,1.095,.028,.019,2.173,INK)
    right.b('Lintel',0,-.148,2.291,1.508,.183,.214,METAL)
    right.b('Indicator',0,-.197,2.284,.436,.111,.148,INK)
    right.txt('G',.093,-.258,2.286,.108,'mpBell')
    right.shape('Arrow',[(-.14,2.257),(-.046,2.257),(-.093,2.324)],-.259,-.25,'mpBell')
    right.b('Call',1.151,-.094,1.216,.149,.104,.342,METAL,.006)
    for j in range(2):
        right.rod('Button',(1.151,-.138,1.159+.106*j),(1.151,-.173,1.159+.106*j),.039,INK,11)
        right.rod('Centre',(1.151,-.173,1.159+.106*j),(1.151,-.177,1.159+.106*j),.027,'mpIvory',11)
    right.b('Mat',0,-.472,.015,2.207,.863,.029,'mpDiamond')
    for j in range(6):right.b('Sill',0,-.261-.034*j,.03,1.783,.011,.007,METAL)
    # An opaque door at the documented office threshold.
    a=f.at(3.219,1.943,-T)
    a.b('Lining',0,.066,1.657,3.421,.127,3.329,'mpIvory')
    doorway(a,0,1.473,2.226,'oakMid',True,False,'oakMid')
    a.b('Opaque glazing',0,.052,1.373,1.426,.041,1.581,'nOpal')
    roomid(a.at(1.115,-.031),'E15','Departmental Office',.586,.281,1.52,'mpOxford')
    signs(a,'Physics & Astronomy',0,2.026,2.632,'mpHague',.163)
    f.light('Physics | E15',1.598,2.269,3.061,65.,2.313,1.878)
    f.dado(-.352,2.911,.393)
    v=f.at(.681,7.746)
    v.b('Sign',0,0,2.937,2.132,.116,.317,INK)
    v.txt('E3 / E7   |   North Cloisters',-.073,-.077,2.94,.126,WHITE)
    v.shape('Arrow',[(.86,2.873),(.959,2.937),(.86,3.003)],-.072,-.059,GOLD)
    for t in(-1,1):v.col('Drop',.872*t,.0,3.341,.012,.544,METAL,6)
    # Public route to the office terminates in the lobby.
    f.walk('Physics E | Wilkins corridor to E15',[(27.174,9.094,0),(19.141,9.083,0),(5.311,9.091,0),(2.264,9.018,0),(1.539,8.721,0),(1.233,8.119,0),(1.101,7.142,0),(1.071,3.535,0),(1.229,2.597,0),(1.647,2.119,0),(2.261,1.932,0)])
