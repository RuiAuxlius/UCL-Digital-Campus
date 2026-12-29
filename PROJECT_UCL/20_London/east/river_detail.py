"""Walkable transitions through the Olympic Park. Position controls are the
unpadded OSM point layer, fixed campus boundaries and the saved footways.
"""
from east_parts import *
from shapely.geometry import Point
import mg,ops
import riverside as site,riverside_landmarks
PARK='02 Olympic Park / '
PALETTE=dict(rivTin='878e98',rivClaret='783542',rivLight='b0babd',rivPV='273346',
             rivSea='325561',rivWarm='b69977',rivAqua='9ebccc',rivZinc='82949c',
             rivSign='222c35',rivRust='b94b27',rivBike='266c82')
def prepare():
    # Let the two distant landmarks replace stock extrusions in this file only.
    orig=site.context
    def nearby():
        before=site.ways.copy()
        site.ways={k:v for k,v in before.items() if k!=1169737833}
        try:return orig()
        finally:site.ways=before
    site.context=nearby
    site.mesh=g.mesh
def kit():
    g.group(PARK+'03 Street furniture')
    with g.prototype('Park | timber bench'):
        for x in(-1.061,1.061):
            O.b('Support',x,.0,.224,.211,.597,.441,'uCast',.025)
            for k in(-1,1):
                O.rod('Foot',(x,k*.183,.0),(x,k*.183,.034),.094,'uSteel',8)
            O.rod('Upright',(x,.229,.394),(x,.324,.944),.045,J,8)
        for i in range(8):
            O.b('Slatted seat',.0,(i-3.5)*.089,.443,2.754,.079,.091,'uToast',.005)
            for s in(-1,1):O.col('Bolt',1.068*s,(i-3.5)*.089,.489,.009,.004,J,6)
        for i in range(3):
            O.b('Back',.0,.199+i*.022,.644+.121*i,2.741,.096,.107,'uOak',.01)
    with g.prototype('Park | bin'):
        O.col('Shell',0,0,.53,.323,1.068,'eDark',22)
        O.col('Lid',0,0,1.121,.356,.113,'uSteel',22,.298)
        O.col('Lid rim',0,0,1.055,.357,.043,'rivWarm',22)
        for i in range(24):
            q=O.at(a=tau*i/24)
            q.b('Oak',0,-.314,.414,.061,.047,.702,'uWarm')
        for k in range(2):
            q=O.at(a=pi*k)
            q.b('Slot',0,-.31,.911,.319,.034,.162,'uBlack')
    with g.prototype('Park | Sheffield stand'):
        O.path('Stand',[(-.461,.0,.011),(-.461,0,.719),(-.387,0,.831),(-.244,.0,.856),(.244,.0,.856),(.387,.0,.831),(.461,.0,.719),(.461,.0,.011)],.029,'uSteel',9)
        for k in(-1,1):
            O.col('Foot',k*.461,.0,.017,.067,.032,'uPowder',8)
            O.col('Band',k*.461,0,.671,.031,.111,P,9)
    for i,colour in enumerate(('rivRust','uSteel','rivBike')):
        with g.prototype('Park | cycle '+str(i)):
            for s in(-1,1):
                p=O.at(.584*s,.0)
                def pt(t,r):return r*cos(t),0,.341+r*sin(t)
                for j in range(20):
                    a=j*tau/20
                    p.rod('Tyre',pt(a,.329),pt(a+tau/20,.329),.024,B,6)
                    p.rod('Rim',pt(a,.301),pt(a+tau/20,.301),.012,J,5)
                    p.rod('Spoke',(.0,(-1)**j*.027,.341),pt(a,.297),.003,J,4)
                p.rod('Hub',(0,-.053,.341),(0,.053,.341),.048,'uSteel',9)
            for s in(-1,1):
                O.path('Seat stay',[(-.571,.047*s,.341),(-.218,0,.833),(-.096,.0,.319),(-.576,.051*s,.342)],.019,colour,6)
                O.rod('Fork',(.576,.029*s,.343),(.407,0,.846),.017,J,7)
                O.rod('Handle',(.334,.217*s,1.067),(.262,.294*s,1.081),.021,B)
            O.path('Down tube',[(-.092,0,.328),(.424,0,.748),(.407,0,.847),(-.227,0,.824)],.026,colour)
            O.rod('Stem',(.406,0,.782),(.335,0,1.064),.021,J)
            O.rod('Bar',(.335,-.261,1.056),(.335,.261,1.056),.021,J)
            O.rod('Seat post',(-.232,0,.794),(-.266,0,.947),.019,'uPowder')
            O.ball('Seat',-.242,0,.963,(.144,.079,.045),B,9,5)
            O.rod('Drive',(-.096,-.054,.337),(-.096,-.087,.337),.093,'uSteel',10)
    with g.prototype('Park | map'):
        O.b('Leg',0,0,1.419,.941,.219,2.859,'rivSign',.023)
        O.b('Header',0,0,2.773,.959,.237,.185,'uSaffron')
        for j in range(2):
            p=O.at(a=pi*j)
            p.b('Map',0,-.116,1.467,.804,.023,1.212,'uOyster')
            for i in range(4):
                p.b('Water',.044*i,-.136,1.084+.244*i,.094,.012,.256,'uWater')
                for a in(-1,1):p.b('Block',a*.21,-.134,1.181+.281*i,.142,.009,.11,'uSawn')
                p.b('Route',-.061,-.149,1.096+.224*i,.611,.018,.016,'uPaper')
            p.txt('Olympic Park',0,-.131,2.474,.102,P)
            p.txt('UCL East',0,-.134,2.276,.124,'uPaper')
def details():
    g.group(PARK+'04 Recorded benches and cycle parking')
    # Orient to the relevant water's edge or frontage. Keep the whole walking
    # line on both bridges clear. OSM records the point, not every cycle stand.
    pts=json.loads((site.D/'points.json').read_text())
    for t in pts:
        x,y=t['xy'];k=t['id'];m=t.get('amenity',t.get('tourism'))
        if abs(x)>143 or abs(y)>149:continue
        # Centre points fall along the surveyed line of the western path.
        # Unfold the bank of cycle stands towards the river, map to the verge.
        if k==10245581395:y+=1.431
        if m=='information' and abs(x-19.9)<.15 and abs(y+112.8)<.21:y-=1.584
        if m in('bench','lounger'):
            ang=1.869 if x<0 and y<10 else -1.311
            if x<-63:ang=.137 if y<5 else .823
            if x>31 and y>30:ang=.62
            p=Room(x,y,ang,.031)
            p.ins('Park | timber bench',0,0,.0,0,(.854,1.411,.85)if m=='lounger'else 1.)
        elif m=='waste_basket':O.ins('Park | bin',x,y,.029)
        elif m=='bicycle_parking':
            if k==10245581395:angle=.079
            elif k==10245581390:angle=mg.F.a
            elif x>40 and y>3:angle=.653
            else:angle=-1.297
            f=Room(x,y,angle,.017)
            for j in range(5):
                u=(j-2)*1.076
                f.ins('Park | Sheffield stand',u,0,0,T)
                if (k+j)%3!=1:
                    f.ins('Park | cycle '+str((k+j)%3),u+.183,.088,.0,T+.073*sin(j)+pi*(j%2))
        elif m=='information':
            O.ins('Park | map',x,y,.024,(.356 if y>5 else 1.871))
        elif m=='drinking_water':
            p=Room(x,y)
            p.col('Fountain',0,0,.527,.188,1.063,'uSteelBlue')
            p.col('Basin',0,0,1.113,.219,.093,'rivLight',18,.253)
            p.path('Tap',[(0,.157,1.073),(0,.174,1.27),(0,.059,1.264)],.021,J)
    # Additional map faces at the main entrances with real avenue names.
    for p,t in ((ops.ENTRY.at(-4.581,-2.457),'One Pool Street'),(mg.F.at(84.871,45.112,T),'Marshgate')):
        p.b('Plinth',0,0,1.016,.817,.21,2.016,'rivSign',.013)
        p.b('Crown',0,0,1.962,.821,.217,.177,'uSaffron')
        for k in (0,1):
            a=p.at(a=pi*k)
            a.txt('UCL',0,-.114,1.621,.246,P,.005)
            a.txt(t,0,-.118,1.348,.082)
            a.txt('Queen Elizabeth',0,-.119,.941,.078)
            a.txt('Olympic Park',0,-.119,.828,.078)
            a.b('Keyline',0,-.116,1.167,.703,.018,.018,'rivLight')
def cobbles(f,w,d,dx,dy,key):
    m=round(d/dy);n=round(w/dx);dx=w/n;dy=d/m
    r=Random(6676+key)
    f.b('Bed',0,0,-.034,w,d,.051,'uJoint')
    for i in range(m):
        y=(i-(m-1)*.5)*dy
        a=-w*.5
        while a<w*.5-.004:
            b=min(w*.5,a+(.5 if i%2 and a<=-w*.5 else 1)*dx)
            f.b('Flagstone',(a+b)*.5,y,-.017,b-a-.006,dy-.006,.036,'paving'+str(r.choice((2,3,3,4,4,5,5))))
            a=b
def paving():
    g.group(PARK+'05 Street surface and granite kerbs')
    q=mg.F.at(83.146,41.188,T,.054)
    cobbles(q,8.297,12.926,1.073,.516,1)
    p=mg.F.at(90.15,36.647,T,.05)
    cobbles(p,86.593,8.942,1.181,.579,2)
    for s in(-1,1):
        x=90.15+s*4.501
        mg.F.b('Edge strip',x,36.651,.039,.111,86.677,.021,'uPowder')
        for j in range(50):
            y=-5.827+1.722*j
            mg.F.b('Lipped kerb',x+.183*s,y,.031,.207,1.713,.059,'granite')
    for x,y,l in ((59.155,-.762,11.161),(79.741,35.348,6.714),(80.443,48.637,7.492)):
        q=mg.F.at(x,y,a=0 if x<63 else T,z=.048)
        q.b('Drain frame',0,.0,0,l,.191,.04,'uSteel')
        for j in range(round(l/.036)):q.b('Drain',.036*j-l*.5+.014,0,.021,.017,.152,.007,'uBlack')
    # Entrance strip extends all the way onto the recorded OPS forecourt.
    q=ops.ENTRY.at(.0,-7.204,z=.053)
    cobbles(q,12.158,14.461,1.131,.668,3)
    q=ops.ENTRY.at(-1.167,-.644,z=.055)
    q.b('Floor grille',-.08,.0,.0,4.857,.131,.021,'uSteel')
    for j in range(103):q.b('Drain',-2.487+.047*j,0,.012,.025,.123,.007,'uBlack')
    # Swept clear plaza retained. These benches are inside the facade recesses.
    for x,y in ((84.913,55.176),(84.917,28.034),(84.879,14.371)):
        mg.F.ins('Park | timber bench',x,y,.037,T)
    # Water-edge markers on the existing abutments.
    for j in(-1,1):
        for i in range(3):
            p=Room(-1.296,-5.011,.355).at((i-1)*27.399,j*6.66)
            p.b('Reflector',0,0,.056,.363,.093,.024,'uChrome')
    # Two short rows of lichens and ornamental grasses beside the benches.
    with g.prototype('Park | clump'):
        r=Random(81811)
        for j in range(47):
            v=r.uniform(0,tau);d=r.uniform(.137,.449);h=r.uniform(.236,.689)
            x,y=d*cos(v),d*sin(v)
            g.mesh('Sedge',[(x*.147,y*.117,0),(x*.217+.018,y*.146,.0),(x*.682+.02,y*.56,h*.796),(x,y,h),(x*.612,y*.558,h*.78)],[(0,1,2,4),(2,3,4)],('leaf3','leaf4','leaf2','uKelp','meadow')[j%5])
    for x,y,l,a in ((-34.852,-39.631,8.017,-1.285),(-24.118,-72.55,9.843,-1.218),(42.113,27.993,6.971,-1.124),(75.267,41.49,6.247,.652)):
        f=Room(x,y,a,.028)
        f.b('Low edging',0,0,.074,l,1.376,.164,'uSawn')
        f.b('Mulch',0,0,.16,l-.12,1.247,.037,'uBurnt')
        r=Random(round(x*y))
        for j in range(round(4*l)):
            f.ins('Park | clump',r.uniform(-l*.475,l*.475),r.uniform(-.598,.598),.184,r.random()*tau,r.uniform(.687,1.189))
def connections():
    # Touch exact route endpoints at each join, with eye heights included.
    R=cap.ROUTES
    river=R['Thornton Bridge • Marshgate to One Pool Street']
    door=R['Marshgate | into the atrium']
    entry=R['One Pool Street | inside the atrium']
    lead=[river[1],mg.F.p(88.12,41.202,1.67),mg.F.p(83.672,41.316,1.684),door[0]]
    cap.route('Waterworks River | from promenade into Marshgate',lead+door[1:])
    home=[river[-1],ops.ENTRY.p(.281,-6.492,1.665),ops.ENTRY.p(.0,-4.277,1.681),entry[0]]
    cap.route('Waterworks River | footbridge into One Pool Street',river[-4:]+home[1:]+entry[1:])
    # Original OPS forecourt track begins farther north. Guide it separately.
    cap.route('UCL East | atrium to atrium',door[:0:-1]+lead[::-1]+river[2:]+home[1:]+entry[1:])
    top=R['Marshgate | lower escalators']
    library=R['Marshgate | East Library and the help point']
    cap.route('UCL East | along the river to East Library',lead+door[1:9]+top+(library[1:] if mathdist(top[-1],library[0])<.032 else library))
    # North-to-south elevation from the Aquatics Centre's legacy roof.
    cap.camera(49,'UCL East • two sites from the Aquatics Centre',(84.872,149.963,36.713),(33.112,-36.714,17.692),22.973)
    cap.camera(204,'Olympic Park • the wave roof',(-91.76,77.214,19.034),(22.437,209.131,16.346),28.723)
    cap.camera(205,'Olympic Park • past the stadium',(-143.836,114.815,65.392),(-392.174,12.976,18.69),19.748)
    cap.camera(206,'UCL East • across the rooftops',(188.629,-114.148,99.041),(-27.618,-42.763,29.004),25.713)
def mathdist(a,b):return sqrt(sum((i-j)**2 for i,j in zip(a,b)))
def apply_materials():
    import bpy
    for key,metal,rough in (('rivLight',.537,.21),('rivTin',.749,.237),('rivPV',.42,.137),('rivBike',.551,.263),('rivZinc',.71,.3),('water',0.,.106)):
        m=bpy.data.materials.get(key)
        if not m or not m.node_tree:continue
        t=m.node_tree;bs=t.nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
        if key!='water':continue
        bs.inputs['IOR'].default_value=1.333
        bs.inputs['Base Color'].default_value=(.031,.067,.081,1.)
        bs.inputs['Coat Weight'].default_value=.493
        bs.inputs['Coat Roughness'].default_value=.131
        # Wind-streaked short waves in metres.
        p=t.nodes.new('ShaderNodeNewGeometry');p.location=(-1103,46)
        freq=t.nodes.new('ShaderNodeVectorMath');freq.operation='MULTIPLY';freq.inputs[1].default_value=(1.93,.78,1.);freq.location=(-881,65)
        t.links.new(p.outputs['Position'],freq.inputs[0])
        for i,k in enumerate((1.922,11.384)):
            noise=t.nodes.new('ShaderNodeTexNoise');noise.location=(-634,343-281*i)
            noise.inputs['Scale'].default_value=k;noise.inputs['Detail'].default_value=4.37
            noise.inputs['Distortion'].default_value=.467
            t.links.new(freq.outputs[0],noise.inputs[0])
            bump=t.nodes.new('ShaderNodeBump');bump.location=(-323+261*i,-191)
            bump.inputs['Strength'].default_value=.41 if not i else .215
            bump.inputs['Distance'].default_value=.044 if not i else .0096
            t.links.new(noise.outputs['Fac'],bump.inputs['Height'])
            if i:t.links.new(last.outputs[0],bump.inputs['Normal'])
            last=bump
        t.links.new(last.outputs[0],bs.inputs['Normal'])
def build():
    from stratford import fabric
    kit();riverside_landmarks.build();details();paving();connections();fabric()
    cap.CAMERAS[2]['lens']=29.674
    for i in (*range(2,9),*range(40,48),*range(49,60),204,205,206):
        cap.CAMERAS[i]['ev']=.328

from east_director import direct
