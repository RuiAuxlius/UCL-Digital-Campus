"""The street face. Cobalt returns, twin portals, black plaques and four treads.
Lengths in metres. See theatre16.md for the limits of the elevation study.
"""
from theatre16_parts import *
from form import D
def sign():
    # Re-use the existing model's hand-drawn paths, including the varying stroke
    # widths. Pull the return forward and insert a warm opal diffuser within it.
    # Parsing the dictionary avoids invoking the old build and its lights.
    import ast,sys,shapely as sh
    path=D/'architecture'
    original=ast.parse((path/'westend_arrival.py').read_text(encoding='utf8'))
    head=next(k for k in original.body if isinstance(k,ast.FunctionDef)and k.name=='sign')
    data=ast.literal_eval(next(k for k in head.body if isinstance(k,ast.Assign)and k.targets[0].id=='strokes').value)
    x=0;paths=[]
    for c in 'BLOOMSbURY THEAtRE':
        if c==' ':x+=.269;continue
        d,lines=data[c]
        paths.extend([[(x+i,z)for i,z in q]for q in lines])
        x+=d
    old=sys.path[:]
    try:
        sys.path[:0]=[str(path),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
        from gordon_light import drawing,layer
    finally:sys.path[:]=old
    word=drawing(paths,x)
    assert 9.8<word.bounds[2]-word.bounds[0]<10.1
    def inner(mm):
        body=word.buffer(-mm*.001,quad_segs=3,join_style='round')
        return sh.orient_polygons(sh.simplify(sh.set_precision(body,.00025),.00135))
    f=F(11.412,93.627,pi)
    layer(f,inner(1.6),.01095,.019,K('Halo'),'Cobalt acrylic return')
    layer(f,inner(5.7),.0188,.026,K('Opal'),'Inset warm diffuser')
    for u,z in ((-4.739,4.964),(-4.066,5.43),(-3.394,4.654),(-2.419,4.644),
                (-1.533,4.612),(-.387,4.742),(1.367,4.64),(2.846,4.738),(4.391,4.718)):
        f.b(u,-.247,4.678,.024,.031,.416,'Tin','Backing plate')
        f.r((u,-.248,4.737),(u,-.152,z),.008,'Channel','Supply tether')
    # Weather covers sit above the existing lighting rail.
    f.b(-.303,.122,3.786,11.681,.012,.027,'Tin','Drip')
    f.b(-.303,.124,3.734,11.681,.008,.012,'Slag','Drain')
    for j in range(6):
        u=11.412-(5.926+(j+.5)*1.942)
        f.b(u,-1.137,3.569,1.82,2.249,.014,'SmokeGlass','Secondary laminate')
        for x in (-.848,.848):
            f.b(u+x,-1.137,3.558,.037,2.351,.018,'Zinc','Glazing bar')
            for y in (-.25,-2.17):
                f.b(u+x,y,3.543,.107,.05,.011,'Nickel','Return lug')
                C(*f.p(u+x,y,3.535),.011,.009,'Tin','Clamp',6)
    # Conspicuous fins under the clerestory, with narrow flashings and clips.
    for i in range(-2,3):
        for j in range(4):
            x=10.544-(i+j/4)*3.319
            B(x,92.014,9.537,.049,.014,6.127,'Bronze','Blade face')
            for z in (6.64,7.46,9.103,9.842,11.607,12.442):
                B(x,92.021,z,.059,.008,.031,'Tin','Retainer')
        for h in (6.046,6.131):
            B(10.544-(i+.5)*3.319,91.934,h,3.29,.042,.009,'Tin','Floor shadow')
    # Formwork, small water stains and the paired service luminaires at the
    # weathered entrance pier. The actual pier remains in the older mesh.
    for x in (10.544,3.906):
        for j in range(18):
            h=5.613-j*.231
            B(x-.059+.007*(j%3),92.578,h,.014,.007,.095+.092*cos(j*.713),'Pore','Casting mark')
        for xoff in (-.062,.062):
            B(x+xoff,92.588,5.179,.007,.009,8.453,'Board','Board line')
        for z in ((2.779,5.781) if x>10 else (2.779,)):
            B(x+.118,92.266,z,.06,.117,.112,'Tin','Wall saddle')
            C(x+.176,92.294,z,.047,.281,'QuartzLamp','Wall tube',14)
            for s in (-1,1):C(x+.176,92.294,z+s*.137,.051,.011,'Satin','Diffuser clip',12)
    f=F(10.544,92.601,pi)
    f.b(0,0,1.983,.142,.021,.111,'Dusk','Address')
    f.text(0,.012,1.985,'15',.097,'Gilt',depth=.003)
def stairs():
    rng=Random(1968)
    # A lift beside the public flight already exists. Detail the doors, light
    # panel and apron here, leaving an open route through the two double leaves.
    for row in range(4):
        h=.091+.154*(row+1);y=95.026-.322*row
        B(10.929,y-.031,h+.004,5.096,.064,.013,'Palladium','Pale nosing')
        for j in (.012,.024,.036,.048):
            B(10.929,y-j,h+.011,5.094,.004,.002,'Tin','Grip')
        for i in range(65):
            x=8.379+5.1*(i+.5)/65
            m=rng.choice(['Iron','Ash','Soot','Paver','Flint','Ash','Smoke'])
            B(x,y+.006,h-.103,.074,.016,.092,m,'Soldier course')
            B(x,y-.193,h+.002,.074,.252,.006,m,'Tread pavior')
        if row==3:
            for j in range(11):
                for i in range(46):
                    y0=93.736-(j+.5)*.23
                    B(8.381+(i+.5)*.1108,y0,h+.003,.1065,.225,.007,
                      rng.choice(['Iron','Paver','Ash','Soot','Ash','Ash']),'Brick landing')
    # The western end of each street tread turns back through 90 degrees.
    # Step 4 coincides with the entire raised landing. The other three extend
    # to the pavement, diminishing by exactly one tread with every course.
    # Keep clear of the side door and the public walk through the centre bay.
    for row in range(4):
        run=.322*(3-row); x=13.489+run; y=95.026-.322*row
        z=.091+.154*(row+1); y0=91.305; span=y-y0
        if row<3:
            W(13.484,x,y0,y,.066,z,'Slate','Returned tread')
            B(13.489+run/2,y-.031,z+.004,run+.026,.064,.013,'Palladium','Mitred nosing')
            B(13.489+run/2,y+.004,z-.031,run,.008,.035,'Tin','Riser reveal')
            for j in (.012,.024,.036,.048):
                B(13.489+run/2,y-j,z+.011,run+.015,.004,.002,'Tin','Grip')
            for i in range(4*(3-row)):
                u=13.489+(i+.5)*.0805
                m=rng.choice(['Iron','Ash','Soot','Paver','Flint','Smoke'])
                B(u,y+.006,z-.102,.076,.017,.097,m,'Returned soldier course')
                if u<x-.307: B(u,y-.194,z+.002,.076,.25,.006,m,'Returned paver')
        B(x-.029,(y+y0-.064)*.5,z+.004,.066,span-.066,.013,'Palladium','Angled return')
        B(x+.004,(y+y0)*.5,z-.025,.009,span,.034,'Tin','Turned reveal')
        for j in (.012,.024,.036,.048):
            B(x-j,(y+y0-.067)*.5,z+.011,.004,span-.07,.002,'Tin','Grip')
        n=int(round(span/.077))
        for i in range(n):
            v=y0+(i+.5)*(span/n)
            m=rng.choice(['Iron','Ash','Soot','Paver','Flint','Ash','Smoke'])
            B(x+.007,v,z-.103,.017,span/n-.005,.095,m,'Side soldier course')
            if row<3 and v<y-.066:
                B(x-.193,v,z+.002,.252,span/n-.005,.006,m,'Side paver')
    # At the side the rail follows the return beside the address plaques.
    for axis in (8.473,10.506,12.518,None):
        def local(x,y,z):return (x,y,z)if x is not None else(14.455+y-95.026,91.532,z)
        path=[]
        for y,z,s in [(95.078,1.061,-1),(93.899,1.625,1)]:
            t=atan2(.154,.322)
            a0=pi if s==1 else 0.
            a1=pi/2-t
            r=.079
            yy=y-r*cos(a1)
            zz=z-r*sin(a1)
            q=[local(axis,yy+r*cos(a0+(a1-a0)*i/8),zz+r*sin(a0+(a1-a0)*i/8))for i in range(9)]
            level=.079 if s==-1 else .714
            x1,y1,_=q[0]
            q=[(x1,y1,level),*q]
            path.extend(q if s==-1 else q[::-1])
            C(x1,y1,level+.011,.056,.02,'Steel','Rosette',14)
            for d in (-.04,.04):C(x1+d,y1,level+.02,.006,.007,'Tin','Bolt',6)
        pipe(path,.024,'Nickel','Inclined rail',16)
        if axis==12.518:
            R((axis,94.85,1.143),(axis,93.902,1.596),.005,'QuartzLamp','Street rail strip',7)
    # Fine channel drain in front of the street threshold.
    W(8.311,13.523,95.041,95.095,.065,.079,'Casing','Channel')
    for j in range(223):B(8.324+j*.02336,95.066,.081,.008,.053,.004,'Tin','Heel guard')
def platform():
    f=F(7.288,92.296,pi)
    f.b(.022,-.016,.207,1.556,.142,.196,'Fawn','Lift sill')
    f.b(.022,.068,.35,1.511,.037,.081,'Nickel','Kick')
    f.frame(0,.015,1.884,1.483,.128,3.544,.077,'Fawn','Outer enclosure')
    f.frame(.024,.076,1.321,1.184,.089,2.345,.084,'Fawn','Gate')
    f.b(.024,.041,1.311,1.062,.019,2.161,'FlintGlass','Lift glass')
    f.b(.024,.064,1.426,1.041,.021,.033,'Etch','Vision marker')
    for j in range(2):f.b(0,.073,2.584+j*.516,1.47,.074,.056,'Fawn','Horizontal light')
    f.b(0,.071,2.624,1.039,.152,.089,'Nickel','Opener')
    f.b(.612,.13,1.127,.086,.031,.34,'Tin','Call plate')
    for k,z in enumerate((1.075,1.184)):
        f.disc(.612,.151,z,.026,.006,'Gasket','Button')
        f.disc(.612,.155,z,.019,.005,'Mint' if k else 'Palladium','Push button')
    f.b(-.174,.056,1.676,.233,.006,.304,'Paper','Notice')
    f.b(-.174,.06,1.77,.181,.002,.024,'Blue','Heading')
    for i in range(6):
        f.b(-.179,.06,1.708-i*.018,.116+.039*cos(i),.003,.004,'SmokeGrey','Print')
    for v in (-1,1):
        a=F(7.288+v*.876,91.698,v*pi/2)
        a.frame(0,0,1.938,1.247,.058,3.721,.069,'Fawn','Lift edge')
        for z in (.704,1.434,2.571,3.118):
            a.b(0,.008,z,1.246,.041,.047,'Fawn','Rails')
        for k in range(3):a.b(0,.009,.394+.09*k,1.202,.022,.043,'Tin','Plinth')
def signage():
    from theatre16_foyer import brick_wall
    # Slightly glazed plum brick with uneven firing and thin open joints.
    brick_wall(F(15.477,91.2885,pi),-2.279,2.279,.079,5.877,1968,
               ['DarkBrick','Flint','Smoke','DarkBrick','Iron','Flint','Chocolate'])
    brick_wall(F(12.975,91.231,pi),-.209,.197,V,5.733,1969)
    brick_wall(F(8.258,91.288,pi),-.107,.107,V,5.732,1967)
    f=F(15.379,91.294,pi)
    # Deep inset of a side lobby, dark paired leaves and a narrow reveal.
    f.b(-.819,.03,1.169,1.845,.073,2.218,'Slag','Recess')
    f.frame(-.819,.063,1.169,1.834,.139,2.224,.082,'Bronze','Side entrance')
    for k in (-1,1):
        q=f.turn(-.819+k*.411,.063)
        q.b(0,.042,1.162,.814,.06,2.065,'Zinc','Leaf')
        q.b(0,.074,.238,.776,.02,.196,'Tin','Kick')
        q.b(-k*.27,.081,1.144,.09,.019,.263,'Pewter','Push')
        q.b(0,.083,1.601,.164,.025,.196,'Scarlet','Fire label')
        q.b(0,.095,1.654,.134,.005,.014,'Paper','Heading')
        for j in range(4):q.b(0,.096,1.581-j*.014,.111,.004,.004,'Paper','Notice')
        q.disc(0,.08,1.367,.077,.016,'Ultramarine','Notice')
    q=f.turn(-.819,.22)
    q.b(0,0,2.689,2.461,.114,.786,'Block','Soffit sign')
    q.b(0,.058,2.689,2.406,.006,.737,'Casing','Display')
    q.disc(-.628,.065,2.722,.309,.016,'Blue','Union sign',40)
    q.disc(.519,.065,2.697,.319,.017,'Paper','Team sign',40)
    q.text(.516,.087,2.752,'TEAMUCL',.081,'Label',.02,maxw=.49)
    q.text(.557,.087,2.635,'GYM',.123,'Label',.055)
    q.poly([(.271,2.586),(.314,2.63),(.271,2.679),(.326,2.679),(.371,2.63),(.326,2.586)],.086,.091,'Brass','Arrow')
    for j,s in enumerate(('STUDENTS’','UNION','UCL')):
        q.text(-.62,.086,2.804-j*.097,s,.09,'Paper',.027,maxw=.472)
    for u in (-.966,.966):
        for y in (-.166,.041):R(q.p(u,y,3.082),q.p(u,y,3.59),.011,'Steel','Suspension')
    for i,u in enumerate((.635,1.183)):
        q=f.turn(u,.042)
        q.b(0,0,1.771,.486,.081,.613,'Zinc','Address frame')
        q.b(0,.047,1.771,.467,.015,.594,'Lacquer','Address')
        q.b(0,.057,1.515,.467,.018,.066,'Bronze','Foot')
        q.text(.094,.061,1.603,'UCL',.092,'Paper',.019,maxw=.249)
        for k,s in enumerate([['Bloomsbury','Theatre'],['Gordon','Street']][i]):
            q.text(-.012,.061,1.948-k*.066,s,.055,'Chalk',.022,maxw=.389,front=True)
        q.text(-.157,.061,1.702,'15',.084,'Paper',.01)
    f.b(1.726,.061,1.683,.435,.084,.382,'Casing','Entrance label')
    f.text(1.744,.105,1.749,'CCTV',.066,'Print',.011,maxw=.318,front=True)
    f.b(1.726,.108,1.532,.406,.013,.052,'Yellow','Line')
    for j in range(4):
        f.b(1.726,.106,1.682-j*.021,.348-.021*j,.008,.009,'Pale','Text')
    f.b(.48,.073,2.298,.048,.132,.174,'Bronze','Downlight')
    f.b(.48,.118,2.214,.068,.076,.016,'Glow','Light')
def threshold():
    # Brown anodised cover strips to the fixed frames. The four glazed
    # leaves, their opening angles and the passage through each stay intact.
    f=F(10.497,91.173,pi)
    f.b(0,.148,3.291,4.428,.018,.126,'Dusk','Transom')
    f.b(0,.16,3.244,4.433,.014,.012,'Bronze','Drip')
    f.b(0,.106,3.246,.171,.044,5.074,'Dusk','Intermediate post')
    for u,w in ((-1.217,2.02),(1.063,1.856)):
        q=f.turn(u)
        q.b(0,.081,3.264,w,.037,.078,'Bronze','Head')
        for s in(-1,1):
            q.b(s*(w/2+.044),.071,1.999,.082,.021,2.581,'Dusk','Fixed stile')
            q.b(s*(w/2+.023),.085,1.999,.009,.013,2.581,'Tin','Sealing strip')
            q.b(s*(w/2+.043),.087,.826,.082,.027,.213,'Bronze','Foot')
        q.b(0,.034,V+.008,w,.194,.011,'Nickel','Threshold')
        for j in range(3):q.b(0,.102-.019*j,V+.016,w,.007,.005,'Zinc','Grip')
    for x in (8.506,10.49,10.68,12.729):
        f=F(x,91.273,pi)
        for z in (1.102,1.887,2.87,3.167):
            f.b(0,.011,z,.118,.042,.072,'Bronze','Hinge bracket')
            C(x,91.313,z,.021,.121,'Nickel','Hinge barrel',10)
            for s in (-1,1):f.disc(s*.041,.033,z,.009,.009,'Tin','Fixing',7)
    # Exterior flight marker lights and the hung glass name rail after dark.
    for x in (9.404,11.776):
        B(x,91.289,3.18,.677,.103,.074,'Bronze','Closer')
        B(x,91.344,3.177,.372,.011,.043,'Tin','Motor')
        B(x,91.351,3.169,.023,.007,.011,'Mint','Pilot')
    for u in (8.453,12.756):
        B(u,91.334,1.793,.089,.051,.201,'Casing','Control')
        B(u,91.363,1.799,.063,.012,.091,'Rack','Display')
        B(u,91.371,1.848,.059,.004,.006,'Mint','LED')
def build():
    group('01 Handwritten opal and cobalt')
    sign()
    group('02 Four treads')
    stairs()
    group('03 Arrival and platform')
    platform();threshold()
    group('04 Address plaques')
    signage()
