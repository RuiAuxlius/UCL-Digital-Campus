"""No. 15, Gordon Street. Revised elevation from Survey of London, 2026, figs. 167–169.
The ten arches are above two storeys of bronze screen, not in the shopfront.
"""
from westend_parts import *
RIBS=10;STEP=3.319
FACE=Face(10.544,91.447,pi)
TOWER=24.293
def arcade():
    group(K+'01 Gordon Street / sports block')
    # The gym above the house has separate, existing north and south volumes.
    # Close the set-back interval to the Gordon Street elevation, leaving that gym intact.
    block('North infill',-22.691,-12.29,89.967,91.34,18.497,TOWER,'lodgebrick')
    block('South infill',8.426,17.541,88.331,91.34,18.491,TOWER,'lodgebrick')
    block('Upper façade',-12.313,8.442,84.82,91.34,18.466,TOWER,'lodgebrick')
    block('Rear roof',-22.639,17.478,85.862,91.36,TOWER-.041,TOWER+.129,'lead')
    block('Brick overhang',-22.793,10.652,91.029,92.543,14.888,TOWER+.109,'lodgebrick')
    block('Parapet capping',-22.882,10.77,92.139,92.598,TOWER+.119,TOWER+.233,'lead')
    block('Header',-22.804,10.669,91.222,92.533,14.574,14.913,'weRib')
    for x in (10.628,-22.759):
        box('Coping',(x,91.817,24.457),(.313,1.482,.118),'lead')
    for j in range(21):
        x=10.523-j*STEP/2
        cyl('Parapet post',(x,91.882,TOWER+.424),.027,.779,'weAsh',7)
        if j:
            for z in (.331,.807):beam('Roof guard',(x,91.882,TOWER+z),(x+STEP/2,91.882,TOWER+z),.024,'weWear',7)
    rng=Random(170)
    for i in range(RIBS):
        f=FACE.offset(STEP*(i+.5))
        # Slim load-bearing ribs, three-sided soffit and recessed clerestory.
        rad=STEP/2-.091;rise=1.491;spring=13.051
        p=[(rad*cos(pi*i/24),spring+rise*sin(pi*i/24))for i in range(25)]
        f.poly(p+[(-rad,14.596),(-STEP*.5,14.596),(-STEP*.5,14.657),
                  (STEP*.5,14.657),(STEP*.5,14.596),(rad,14.596)],-.086,1.084,'weRib','Fairfaced spandrel')
        for a,b in zip(p,p[1:]):
            # Exposed underside of the canopy in weathered, salt-stained concrete.
            mesh('Board-marked vault',[f.p(*q)for q in ((a[0],-.073,a[1]-.004),(a[0],1.082,a[1]-.004),(b[0],1.082,b[1]-.004),(b[0],-.073,b[1]-.004))],[(0,1,2,3)],'weSpall')
        arch(f,0,1.091,spring,rad-.015,rise-.023,.074,.121,'weAged',24)
        roundtop(f,0,-.026,spring,rad+.004,rise+.011,.034,'weGlass',24)
        for a in (-.83,0,.83):
            h=spring+rise*sqrt(1-(a/rad)**2)
            f.b(a,-.011,(spring+h)/2,.062,.082,h-spring,'weBronze','Clerestory mullion')
        f.b(0,.021,12.884,STEP,.241,.347,'weAged','Banding')
        f.b(0,1.095,14.872,STEP,.037,.081,'weAged','Drip')
        # A few accumulated deposits below the projecting masonry, lit from below.
        for j in range(24):
            h=.025+rng.random()**4*.224
            f.b((j-11.5)*STEP/24,1.095,14.861-.5*h,rng.uniform(.014,.078),.009,h,'weSpall' if j%4==0 else 'weAged','Drip trace')
    from gordon_light import clerestory
    clerestory()
    group(K+'01 Gordon Street / Supports')
    # Face of the columns lines up with the central pier of the entrance.
    for i in range(RIBS+1):
        f=FACE.offset(STEP*i)
        z0=.041 if i not in (1,8,9)else 6.015
        if i==1:z0=4.558
        f.l(0,.556,12.617,14.609,.196,1.071,'weRib','Arched bracket')
        f.l(0,.852,z0,12.681,.196,.491,'weRib','Concrete pier')
        f.l(0,1.094,z0,13.079,.124,.026,'weAged','Weathered face')
        for s in (-1,1):
            f.l(s*.087,1.109,z0,13.051,.024,.039,'weRib','Chamfer')
            f.l(s*.091,.728,z0,13.058,.02,.043,'weSpall','Construction line')
        if z0<1:
            f.b(0,1.124,.722,.197,.043,1.414,'weAged','Plinth')
            for j in range(3):f.b(0,1.121,1.44+j*.091,.162,.022,.027,'weSpall','Tide')
        if i not in (0,1,8,9,10):
            f.b(0,1.171,5.886,.139,.135,.332,'weWear','Sconce base')
            cyl('Exterior light',f.p(0,1.285,5.883),.071,.472,'weDay',12)
        if i in (2,4,6,7):
            area('Bay downlight',f.p(0,1.357,5.697),92,1.339,.688,target=f.p(0,1.789,.269),color=(1,.831,.637))
        if i%2==0:
            f.l(0,1.117,14.869,TOWER+.104,.023,.021,'weUmber','Mortar break')
    # Bronze frames on the adjacent wings; a few shallow tilted casements.
    group(K+'01 Gordon Street / bronze lights')
    for i in range(-2,RIBS):
        f=FACE.offset(STEP*(i+.5))
        f.b(0,.004,9.456,STEP,.241,6.593,'weBronze','Spandrel')
        for j in range(4):
            q=f.offset((j-1.5)*STEP/4)
            for k in range(2):
                z=8.112+3.088*k
                kind=(13*i+3*j+12*k)%23
                mat='weGlass' if kind>8 else 'darkglass' if kind>4 else 'glow' if kind<2 else 'glass'
                q.b(0,.139,z,STEP/4-.064,.026,2.135,mat,'Casement')
                q.b(0,.164,z-1.125,STEP/4,.148,.082,'weBronze','Flashing')
                if not k:q.b(0,.161,z-.11,STEP/4,.083,.047,'weSill','Rail')
                q.b(-.338,.164,z,.035,.084,2.129,'weAged','Reveal')
                for n in range(9 if kind<5 else 2):
                    q.b(0,.158,z+.984-n*.079,STEP/4-.153,.02,.017,'weAsh','Blinds')
                if kind in (10,18):q.rod((.341,.168,z+1.061),(.341,.387,z-1.076),.028,'weBronze',6)
            q.b(-STEP/8,.34,9.544,.045,.442,6.164,'weWear','Sun blade')
            q.b(-STEP/8,.562,9.546,.069,.021,6.163,'weAged','Edge')
        if i<0:
            f.l(0,.032,12.636,TOWER,STEP,.233,'lodgebrick','Side wall')
            f.b(0,.117,12.734,STEP,.214,.221,'weRib','Return')
        f.b(0,.219,6.095,STEP,.491,.271,'weAged','Floor edge')
    for j in range(53):
        x=-22.249+j*.773
        box('Cantilever soffit',(x,91.173,5.981),(.102,1.751,.269),'weSill')
def cyclebay():
    group(K+'06 Street / cycle stands')
    for k,m in enumerate(('weRed','weGreen','weWear')):
        with kit('WE bicycle '+str(k)):
            f=Face(0,0)
            for s in (-1,1):
                u=s*.541
                ring(f,u,0,.352,.329,.023,'weNearBlack',32)
                ring(f,u,0,.352,.303,.012,'brushedMetal',28)
                for j in range(15):
                    a=j*tau/15
                    f.rod((u,.017*(-1)**j,.352),(u+.301*cos(a),0,.352+.301*sin(a)),.003,'brushedMetal',3)
                boss(f,u,.059,.352,.039,.118,'weWear',8)
                boss(f,u,.069,.352,.019,.041,'brushedMetal',6)
            for s in (-1,1):
                t=.052*s
                f.rod((-.541,t,.352),(.031,.049*s,.287),.013,m,6)
                f.rod((-.541,t,.352),(-.179,0,.757),.014,m,6)
                f.rod((.541,t,.352),(.376,.017*s,.698),.018,m,7)
            f.rod((-.229,0,.91),(.031,0,.287),.023,m,8)
            f.rod((.031,0,.287),(.375,0,.687),.025,m,8)
            f.rod((-.151,0,.719-.224*(k==1)),(.342,0,.772-.112*(k==1)),.02,m,8)
            f.rod((.372,0,.651),(.307,0,.945),.023,'weWear',8)
            f.rod((.306,0,.944),(.401-.166*(k==1),0,1.009),.022,'brushedMetal',7)
            f.rod((.401-.166*(k==1),-.281,1.009),(.401-.166*(k==1),.281,1.009),.016,'brushedMetal',8)
            for s in (-1,1):
                f.rod((.401-.166*(k==1),.226*s,1.009),(.401-.166*(k==1),.303*s,1.009),.024,'weNearBlack',8)
                f.rod((.031,.078*s,.287),(.154*s,.089*s,.301+.112*s),.014,'brushedMetal',7)
                f.b(.154*s,.14*s,.301+.112*s,.081,.116,.025,'weNearBlack','Pedal')
            ring(f,.031,.074,.287,.089,.013,'weWear',15)
            for z in (-1,1):f.rod((-.541,.067,.352+z*.042),(.037,.074,.284+z*.088),.005,'weCharcoal',5)
            f.b(-.241,0,.917,.246,.141,.043,'weNearBlack','Saddle',.009)
            f.b(-.383,0,.862,.042,.073,.044,'weRed','Reflector')
            if k==1:
                f.b(-.586,0,.742,.511,.183,.036,'weWear','Rack')
                for s in (-1,1):
                    f.b(-.577,s*.151,.621,.326,.111,.286,'weUmber','Pannier',.012)
                    f.b(-.577,s*.209,.712,.321,.023,.023,'weAsh','Strap')
    for i in range(14):
        x=-11.689+i*1.271;f=Face(x,93.134,pi/2)
        for s in (-1,1):
            f.rod((s*.424,0,.08),(s*.424,0,.786),.026,'brushedMetal',8)
            cyl('Shoe',f.p(s*.424,0,.094),.061,.042,'weWear',10)
            for j in range(5):
                p=[(s*(.299+.125*cos(a*pi/10)),0,.786+.125*sin(a*pi/10))for a in (j,j+1)]
                f.rod(*p,.026,'brushedMetal',8)
        f.rod((-.301,0,.911),(.301,0,.911),.026,'brushedMetal',8)
        if i in (0,2,3,5,6,8,9,11,12):
            v=.186*(-1)**i
            put('WE bicycle '+str(i%3),x+v,93.157+.044*sin(i),.079,(pi/2+.062*cos(i))*(-1)**i)
            f.rod((.051,0,.889),(-.183,v,.627),.017,'weGolden' if i%3==1 else 'weCharcoal',6)
def views():
    camera(1350,'Bloomsbury • the ten arches',(24.389,102.243,2.172),(3.987,92.381,10.861),21.4)
    camera(1351,'Bloomsbury • after dark',(16.428,99.832,1.966),(11.463,91.943,4.235),20.7)
    camera(1352,'Bloomsbury • by bicycle',(-8.542,95.474,1.583),(3.874,92.84,2.065),23.6)
    camera(1353,'Bloomsbury • the curtain wall',(1.333,100.058,2.089),(2.691,92.406,9.902),18.5)
    camera(1354,'Bloomsbury • canopy and ribs',(6.962,95.678,1.49),(10.375,92.386,4.445),18.4)
def build():
    arcade();cyclebay();views()
