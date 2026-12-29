"""Howland / Charlotte / Bedford Passage. Public-facing architectural studies in m.
Read ../research/fitz_sources.md for the measured controls, exceptions and scope.
The two street frames are rotated independently from the Wilkins portico grid.
"""
from bartlett_parts import *
from bartlett_parts import PALETTE as common,apply_materials as common_materials
from bartlett_street import bike
EXCLUDE={137212354,1486043577,137212356,1486043578,1486043582,108251957}
F=Frame(149.111,-446.969,0,-pi/2+.0083)
A=Frame(229.309,-455.444,0,pi-.0203)
S='45 Howland Street / Sainsbury Wellcome / '
C='46 Charlotte Street / Astor College / '
P='47 Fitzrovia / '
L=88.62
PALETTE=dict(common,
 ftGlass='C2CBCC',ftVelvet='D9E0E0',ftShade='B1BBBF',ftOpal='E1E3D6',
 ftFold='A4AFB6',ftJoint='78868C',ftCool='B4C3C9',ftRail='E0E4E5',
 ftVent='A9AFAF',ftBlade='ECF1ED',ftCobalt='3F596E',ftPale='7B94A1',
 ftDark='2F4051',ftSwirl='698493',ftSilver='AAB1AE',ftFilm='C4CCCC',
 ftInk='323742',ftReed='9D9B69',ftRush='787F41',ftWillow='868B4C',ftTips='B1AE5D',
 ftSlim='7C6354',ftLime='8A975F',ftLeaf='5E6B43',ftFig='495E4A',
 ftTar='515357',ftRoad='494D52',ftGranite='818581',ftYellow='E6BD4C',ftMark='E4E1D5',
 ftAsh='868682',ftSand='BBBCB4',ftFlag='A8A9A4',ftChalk='DADCD6',
 ftCopper='AB4828',ftPlum='772B46',ftBerry='AB3547',ftJade='106E70',ftOcean='24647B',
 ftAzure='5BB4F1',ftViolet='8977CB',ftRose='ff5766',ftFire='FF9B54',ftAqua='53CFE6',
 ftIce='D6FAF5',ftGold='FAD65C',ftCrown='C11B26',ftStain='57312F',
 ftLinen='E3DACA',ftTerrace='A47757',ftSpall='93644F',ftPlinth='39373C',
 ftSage='3C8381',ftPetrol='2C6772',ftCeramic='306879',ftFlute='234858',
 ftOcre='D9B643',ftIris='354C73',ftCeladon='8AABA2',ftDuck='497E85',ftEvergreen='2F545B',
 ftPen='484243',ftAuburn='814630',ftCoral='CC644E',ftBrass='997C4E',ftPad='454440',
 ftBlush='D29C87',ftChartreuse='A49317',ftFlannel='B3B5AC',ftScarlet='98212A')
def apply_materials():
    """Separate satin channel glass, specular view boxes, glazed ceramic and bond."""
    common_materials()
    import bpy,finishes
    for key,hx in PALETTE.items():
        if not key.startswith('ft'):continue
        m=bpy.data.materials.get(key)
        if not m or not m.node_tree:continue
        nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
        if not bs or nt.nodes.get('Howland • m'):continue
        def nd(kind,title,x,y):
            n=nt.nodes.new('ShaderNode'+kind);n.name=n.label=title;n.location=(x,y);return n
        def add(v,n,t=0):nt.links.new(v,n.inputs[t])
        def rgba(f):return tuple(min(1.,c*f) for c in finishes.rgb(hx)[:3])+(1.,)
        glass=key in ('ftGlass','ftVelvet','ftShade','ftOpal','ftCool','ftFold')
        ceramic=key in ('ftSage','ftPetrol','ftCeramic','ftOcre','ftIris','ftCeladon','ftDuck','ftEvergreen','ftFlute')
        clear=key in ('ftCobalt','ftPale','ftDark','ftSwirl')
        metal=key in ('ftSilver','ftVent','ftJoint','ftRail','ftBlade','ftBrass','ftCrown')
        stone=key in ('ftLinen','ftChalk','ftGranite','ftFlag','ftAsh','ftSand','ftMark','ftYellow','ftTar','ftRoad')
        brick=key in ('ftTerrace','ftSpall','ftPlinth')
        fired=key in ('ftAzure','ftViolet','ftRose','ftFire','ftAqua','ftIce','ftGold')
        if not (glass or clear or ceramic or metal or stone or brick or fired):continue
        if fired:
            bs.inputs['Emission Color'].default_value=rgba(1.)
            bs.inputs['Emission Strength'].default_value=1.97
            bs.inputs['Roughness'].default_value=.235
            continue
        geo=nd('NewGeometry','Howland • m',-1690,90)
        vec=geo.outputs['Position']
        if glass:
            v=nd('VectorMath','Vertical draw',-1430,-346);v.operation='MULTIPLY'
            add(vec,v);v.inputs[1].default_value=(1.,1.,.067);vec=v.outputs[0]
        if brick:
            d=nd('VectorRotate','Set out • Charlotte Street',-1380,326)
            d.rotation_type='Z_AXIS';d.inputs['Angle'].default_value=.0203;add(vec,d)
            e=nd('SeparateXYZ','Station',-1138,330);add(d.outputs[0],e)
            n=nd('SeparateXYZ','Returns',-1320,114);add(geo.outputs['Normal'],n)
            t=nd('Math','Corner bond',-1080,94);t.operation='ABSOLUTE';add(n.outputs[0],t)
            c=nd('MixRGB','Elevation',-840,303);add(t.outputs[0],c);add(e.outputs[0],c,1);add(e.outputs[1],c,2)
            w=nd('CombineXYZ','Gauge',-623,303);add(c.outputs[0],w);add(e.outputs[2],w,1)
            b=nd('TexBrick','Stock • 215 × 102.5 × 65 mm',-390,302);add(w.outputs[0],b)
            b.inputs['Color1'].default_value=rgba(.4);b.inputs['Color2'].default_value=rgba(1.59)
            b.inputs['Mortar'].default_value=finishes.rgb('8c8781' if key=='ftPlinth' else 'b8ab98')
            b.inputs['Scale'].default_value=1.;b.inputs['Brick Width'].default_value=.225;b.inputs['Row Height'].default_value=.075
            b.inputs['Mortar Size'].default_value=.0046;b.inputs['Mortar Smooth'].default_value=.45
            b.offset=.5;b.offset_frequency=2
        a=nd('TexNoise','Surface variation',-330,-295);add(vec,a)
        a.inputs['Scale'].default_value=38. if brick else 23. if glass else 18. if ceramic else 2.8 if clear else 14.
        a.inputs['Roughness'].default_value=.56;a.inputs['Detail'].default_value=3.4
        ramp=nd('ValToRGB','Material tones',4,450);add(a.outputs[0],ramp)
        q=.335 if brick or stone else .154 if glass or clear else .093
        for el,s,h in zip(ramp.color_ramp.elements,(.18,.78),(1-q,1+q)):
            el.position=s;el.color=(h,h,h,1.) if brick else rgba(h)
        base=ramp.outputs[0]
        bump=nd('Bump','Microtexture',163,-206);add(a.outputs[0],bump,'Height')
        bump.inputs['Strength'].default_value=.28
        bump.inputs['Distance'].default_value=.00017 if clear else .0007 if glass or ceramic else .0021
        normal=bump.outputs[0]
        if brick:
            c=nd('MixRGB','Mottled faces',390,273);c.blend_type='MULTIPLY';c.inputs[0].default_value=.95
            add(b.outputs[0],c,1);add(base,c,2);base=c.outputs[0]
            r=nd('Math','Lime recess',141,89);r.operation='SUBTRACT';r.inputs[0].default_value=1.;add(b.outputs[1],r,1)
            p=nd('Bump','Raked bond',434,-136);add(r.outputs[0],p,'Height');add(normal,p,'Normal')
            p.inputs['Strength'].default_value=.84;p.inputs['Distance'].default_value=.0074;normal=p.outputs[0]
        add(base,bs,'Base Color');add(normal,bs,'Normal')
        bs.inputs['Roughness'].default_value=.095 if clear else .21 if glass else .25 if ceramic else .35 if metal else .72 if brick else .38
        bs.inputs['Metallic'].default_value=.51 if clear else .62 if metal else .03
        bs.inputs['Coat Weight'].default_value=.48 if glass or ceramic else .32 if clear else .16 if stone else 0.
        if glass:
            bs.inputs['Emission Color'].default_value=rgba(.075)
            bs.inputs['Emission Strength'].default_value=.53
        if key in ('ftTar','ftRoad','ftFlag','ftGranite','ftAsh','ftSand'):
            damp=nd('TexNoise','Residual wetting',-238,-704);add(geo.outputs[0],damp);damp.inputs['Scale'].default_value=.423
            d=nd('ValToRGB','Evaporation',50,-631);add(damp.outputs[0],d)
            for u,v,l in zip(d.color_ramp.elements,(.37,.602),(.13,.66)):u.position=v;u.color=(l,l,l,1)
            add(d.outputs[0],bs,'Roughness')
            bs.inputs['Coat Weight'].default_value=.17

def glazing(f,w,z,Z,pitch=.485,rail=True):
    """Channel section glass with expressed flanges. Street-facing edge is at y=0."""
    n=max(1,round(w/pitch))
    f.b(w*.5,.074,(z+Z)*.5,w,.151,Z-z,'ftGlass','Cast glass')
    for i in range(n+1):
        f.b(i*w/n,-.007,(z+Z)*.5,.023,.034,Z-z,'ftFold','Paired returns')
    if rail:
        for u in (z,Z):f.b(w*.5,-.013,u,w,.068,.057,'ftJoint','Pressed transom')

def skin():
    # Segments span 26 side/central bays. The central portion has twice as many waves per metre.
    g.group(S+'01 / Sinusoidal cast glass and glazed window boxes')
    f=F;rng=Random(2016)
    def phase(x):
        t=x*13/L
        return tau*(t if t<4.5 else t+4. if t>8.5 else 2*t-4.5)
    def edge(x):
        t=x*13/L
        return -2.12+.343*cos(phase(x))*(1.-.54*max(0.,min(1.,(t-4.26)/.48,(8.74-t)/.48)))
    # The tangent re-start at a change of frequency is eased by two neighbouring channels.
    N=208;h=L/N;datum=[4.19,9.49,13.77,18.05,22.81]
    for i in range(N):
        x=i*h;X=x+h;a=edge(x);b=edge(X);d=hypot(h,b-a)
        q=f.sub((x+X)*.5,(a+b)*.5,0,atan2(b-a,h))
        m=rng.choices(('ftGlass','ftVelvet','ftShade'),(8,2,1))[0]
        q.b(0,.068,13.5,d+.021,.144,18.62,m,'Channel')
        q.b(-d*.5,-.007,13.5,.021,.038,18.62,'ftFold','Finned seam')
        for z in datum+[4.82,22.46]:q.b(0,-.015,z,d+.018,.064,.049,'ftVent','Transom')
    # Return edge aligned with the curving face, independently of structural columns.
    for z in (4.122,22.79):
        pts=[(i*h,edge(i*h)) for i in range(N+1)]+[(L,15.74),(0,15.74)]
        f.slab(pts,z-.127,z,'ftRail','Sweeping perimeter')
    f.b(L*.5,8.79,13.498,L-.29,13.871,18.564,'ftDark','Shadow backing')
    for u in (0,L):
        v=1 if u==0 else -1
        f.b(u+.06*v,-1.658,13.53,.171,.716,18.614,'ftRail','Folded return')
        f.b(u+.08*v,.623,13.53,.148,3.888,18.614,'ftCobalt','Glazed slit')
        for i in range(4):f.b(u+.013*v,.623,datum[i]+.339,.043,3.887,.739,'ftSwirl','Spandrel')
    # Schedule derived from the architect's orthographic north elevation.
    xs=[4.9,8.66,11.74,15.18,18.69,21.91,24.46,25.66,28.7,31.48,33.29,36.71,38.08,40.17,41.69,
        43.47,45.1,46.94,48.55,50.17,51.9,54.94,56.85,59.65,60.43,61.98,63.67,66.02,69.35,72.79,75.97,79.42,83.06]
    for j,x in enumerate(xs):
        for level in range(4):
            if 30<x<59 and level==0:continue
            if 30<x<59 and level in (1,3) and j in (12,17,21):continue
            w=rng.choice((.482,.654,.745)) if 24<x<61 or x>82 else rng.choice((.694,.938,1.145))
            if j in (7,24,23):w=.397
            z=(7.16,11.664,15.881,20.13)[level];hh=2.12
            a=edge(x-w*.5);b=edge(x+w*.5)
            y=min(a,b,edge(x))-.075
            q=f.sub(x,y,z)
            for v in (-1,1):
                depth=edge(x+w*.5*v)-y+.07
                q.b(v*w*.5,depth*.5,0,.063,depth,hh+.079,'ftBlade','Splayed box side')
                q.b(0,.083,v*hh*.5,w,.311,.052,'ftRail','Pressed flashing')
                q.b(v*w*.5,0,0,.049,.061,hh+.064,'ftRail','Subframe')
            q.b(0,.057,0,w-.047,.027,hh-.021,'ftPale' if rng.random()<.25 else 'ftCobalt','Clear slot')
            if rng.random()<.38:
                q.b(0,-.039,0,w-.04,.069,hh-.063,'ftVelvet','Sliding opal shutter')
            elif rng.random()<.23:
                v=.632+rng.random()*.676
                q.b(0,.022,(hh-v)*.5,w-.046,.017,v,'ftCool','Internal blind')
            if rng.random()<.48:q.b(0,-.042,.061,w,.057,.042,'ftSilver','Rail')


def gallery(q,i):
    M=['ftCopper','ftBerry','ftPlum','ftJade','ftOcean'][i]
    neon=[['ftRose','ftFire','ftIce'],['ftRose','ftFire','ftAzure'],['ftViolet','ftRose','ftAzure'],
          ['ftAqua','ftFire','ftIce'],['ftAqua','ftGold','ftIce']][i]
    q.b(0,.085,2.044,1.572,.126,3.922,M,'Exhibition back')
    q.curtain(0,-.073,1.595,.145,3.985,1,'ftSilver','clearPane',3.15,'Showcase',.032)
    q.b(0,-.038,3.898,1.358,.029,.042,'opalWarm','Vitrine light')
    # Independent graphic studies. No photographs, proprietary imagery or people on the panels.
    for k in range(5):
        h=.868-.056*k;w=.646-.052*k
        points=[]
        for j in range(44):
            a=tau*j/44
            r=.969+.048*cos((i+3)*a+k*.317)+.046*sin(6*a+k*.047)
            points.append((w*cos(a)*r+.035*sin(k+i),1.594+h*sin(a)*r+.14-.061*k))
        q.section(points,-.027-k*.0045,-.025-k*.0045,neon[min(2,k//2)],'Abstract lightbox')
    for j in range(15):
        x=-.471+j*.068;d=.206*(sin(j*.5+i*1.53)**3)+.124
        q.b(x,-.014,3.526,.009,.007,d+.259,'ftLinen','Oscillation')
    q.text('%02i'%(i+1),0,-.051,1.776,.178,'ftDark')
    q.text(('VISION','NAVIGATION','DISCOVERY','SLEEP','PERCEPTION')[i],0,-.051,1.552,.059,'ftDark')
    for n in range(4):q.b(0,-.051,1.373-n*.033,.357 if n<3 else .225,.001,.006,'ftDark','Small print')
    q.text('SWC',0,-.003,.332,.096,'ftLinen')
    q.light('Howland  |  reflected wash',(0,-1.156,3.79),171,1.098,.567,(0,.013,2.323),(1,.56,.25))
def colonnade():
    f=F;rng=Random(1950)
    g.group(S+'02 / Colonnade, illustration cases and entry')
    pos=[1.276]+[4.721+i*6.617 for i in range(13)]+[87.39]
    for x in pos:
        f.c(x,-1.285,2.028,.334,3.975,'ftBlade','Ground colonnade',24)
        for h in (.11,3.953):f.c(x,-1.285,h,.347,.043,'ftRail','Column collar',24)
    # Ground storey is closed beyond the public frontage.
    f.b(44.31,11.588,2.017,88.55,8.163,3.992,'ftGlass','Closed silhouette')
    for x,X in [(0,12.86),(31.32,42.43),(44.09,49.036),(50.696,55.65),(57.31,62.263),(63.923,68.878),(70.54,L)]:
        q=f.sub(x,1.936);glazing(q,X-x,.235,3.996,.395,False)
        q.b((X-x)*.5,.116,.15,X-x,.312,.2,'ftRail','Shoe')
        q.b((X-x)*.5,2.749,2.0,X-x,5.318,3.986,'ftCool','Backing')
    for i,x in enumerate((43.26,49.87,56.48,63.093,69.71)):gallery(f.sub(x,1.976),i)
    for a in (0,L):
        q=f.sub(a,1.923,0,pi/2)
        glazing(q,5.851,.108,3.963,.422,False)
    f.curtain(19.01,1.935,12.28,.067,4.,8,'brushedMetal','clearPane',3.022,'Entry curtain',.042)
    f.curtain(30.211,1.935,2.191,.067,4.,2,'brushedMetal','clearPane',3.022,'Entry curtain',.042)
    for x in (14.27,17.44,20.65,23.98,30.277):
        f.b(x,4.97,3.706,.091,5.162,.069,'opalGlow','Ceiling cove')
        f.b(x,4.97,3.799,.309,5.264,.088,'ftSilver','Slot')
    f.b(21.777,4.811,3.891,18.796,5.631,.148,'ftSwirl','Reception soffit')
    f.b(22.08,7.46,2.03,18.56,.117,3.949,'ftRail','Entry backing')
    f.b(22.08,4.756,.004,18.531,5.826,.141,'btScreed','Foyer floor')
    f.b(19.69,5.98,.554,6.29,.925,1.004,'ftSilver','Desk',r=.009)
    f.b(19.69,5.91,1.093,6.39,.966,.129,'ftLinen','Desk top',r=.009)
    for x in (18.34,21.15):
        f.b(x,5.983,1.465,.709,.104,.421,'ftInk','Monitor')
        f.c(x,5.989,1.277,.051,.323,'ftSilver','Base')
    f.text('Sainsbury Wellcome Centre',20.689,7.393,2.345,.402,'ftCobalt')
    for x in (16.5,23.5,29.):f.light('Howland  |  entrance',(x,4.79,3.659),381,5.,3.7,colour=(.816,.914,1.))
    # Closed cylindrical glazed door under an anodised drum. No internal route.
    q=f.sub(27.125,1.962,.073)
    for z,h in ((3.236,.391),(.018,.023)):
        q.c(0,0,z,1.771,h,'ftSilver','Drum',48)
    for j in range(40):
        a=tau*j/40
        if j in (*range(7,13),*range(27,33)):continue
        def uv(t):return 1.665*cos(t),1.665*sin(t)
        q.wall(*uv(a),*uv(a+tau/40),.037,3.011,.012,'clearPane','Curved drum')
        if j%4==0 or j in (6,13,26,33):q.c(*uv(a),1.507,.029,3.026,'ftSilver','Glazing clamp',7)
    for j in range(4):
        t=q.sub(a=pi/4+j*pi/2);t.curtain(.811,0,1.622,.048,3.03,1,'btMill')
        t.b(.718,0,1.046,1.224,.103,.046,'ftSilver','Push rail')
    q.c(0,0,1.522,.114,3.065,'ftSilver','Spindle',12)
    for v in (-1,1):
        q.b(v*1.935,0,1.543,.23,.409,3.096,'ftRail','Frame')
        q.b(v*1.937,-.228,1.169,.149,.064,.234,'ftInk','Door control')
    q.b(0,.615,3.659,4.013,2.816,.549,'ftRail','Overdoor')
    q.text('SAINSBURY WELLCOME CENTRE',0,-.812,3.689,.167,'ftCobalt')
    # 95 transverse rails × 10 suspended A4-sized pieces. Three small repeating
    # graphic studies replace the score and portrait photographs in this scale representation.
    g.group(S+'03 / Colonnade pixel ceiling • 950 panels')
    for j in range(7):
        t=Frame();R=Random(1750+j)
        with g.prototype('HW • pixel bar %d'%j):
            t.b(0,0,0,.047,3.13,.046,'ftVent','Suspension channel')
            for i in range(10):
                k=t.sub(0,(i-4.5)*.287,-.205,-pi/2+R.uniform(-.042,.042))
                k.b(0,0,0,.211,.006,.299,'ftFilm','Polycarbonate')
                for u in (-1,1):k.b(.059*u,0,.177,.011,.009,.069,'ftSilver','Loop')
                for z in (.068,-.063):
                    for m in range(5):k.b(0,-.0037,z+(m-2)*.009,.199,.0012,.0025,'ftPen','Stave')
                    for m in range(4):
                        x=-.081+m*.05;y=z+R.randint(-2,2)*.008
                        k.b(x,-.0038,y,.019,.0012,.011,'ftInk','Head')
                        k.b(x+.009,-.0038,y+.021,.003,.0012,.043,'ftInk','Stem')
                for l in range(3):
                    u=R.uniform(-.039,.039);z=(l-1)*.094
                    k.b(u,.004,z,R.uniform(.029,.128),.0011,.091,R.choice(['ftPale','ftCool','ftSilver','ftFilm','ftCool']),'Tonal field')
    for i in range(95):
        x=.704+i*.926
        f.place('HW • pixel bar %d'%rng.randrange(7),x,.194,3.962)
    for i in range(16):
        x=1.344+5.686*i
        f.c(x,.063,3.977,.146,.053,'ftSilver','Recessed bezel',12)
        f.c(x,.063,3.943,.104,.018,'opalWarm','Soffit downlight',12)
        if i in (2,5,6,13,14):f.light('Howland  |  soffit',(x,.04,3.522),73,1.68,1.71)


def landscaping():
    t=Frame();r=Random(1961)
    for k in range(3):
        with g.prototype('HW • mixed border %d'%k):
            for i in range(19):
                o=tau*i/19;w=r.uniform(.046,.228);h=r.uniform(.109,.765)
                x=w*cos(o);y=w*sin(o);p=w*.8;u=cos(o)*p;v=sin(o)*p
                a=(x,y,0);b=(x+u*.46,y+v*.46,h*.63);c=(x+u,y+v,h)
                m=r.choice(('ftRush','ftLeaf','ftFig','ftWillow','ftLime'))
                for j in range(6):
                    a1=o+j*2.43;g1=r.uniform(.048,.124);d=.413*g1
                    q=(j+1)/7;xx=x+q*u;yy=y+q*v;zz=h*q
                    ee=g1*cos(a1);ff=g1*sin(a1);dw=d*cos(a1);dd=d*sin(a1)
                    g.mesh('Foliage',[(xx,yy,zz),(xx+.4*ee-dd,yy+.4*ff+dw,zz+.037),(xx+ee,yy+ff,zz+.093),(xx+.4*ee+dd,yy+.4*ff-dw,zz+.047),(xx+.4*ee,yy+.4*ff,zz+.061)],[(a,(a+1)%4,4) for a in range(4)],r.choice([m,m,'ftTips','ftRush']))
                t.rod(a,c,.005,'ftLeaf','Stem',4,.002)
    with g.prototype('HW • street bicycle'):bike(t,'ftCobalt')
    with g.prototype('HW • seat'):
        for v in (-1,1):
            t.b(v*1.269,0,.197,.123,.343,.376,'ftSilver','Seat support')
            t.b(v*1.269,0,.032,.243,.448,.064,'ftJoint','Baseplate')
        t.b(0,0,.369,3.732,.312,.067,'opalWarm','Under-light')
        t.b(0,0,.441,3.798,.482,.127,'ftChalk','Stone seat',r=.014)
        for i in range(5):
            t.b(0,(i-2)*.086,.514,3.732,.079,.033,'ftLinen','Seat slat',r=.004)
    with g.prototype('HW • mesh row'):
        # Secondary screen. Independently inclined, static in this still-air variant.
        for i in range(77):
            x=(i+.5)*.384
            g.box('Shield',(x,0,.144),(.373,.022,.271),r.choice(('ftVent','ftPale','ftSilver','ftShade','ftCool','ftJoint')),(r.uniform(-.084,.298),0,0))
        t.b(14.784,.019,.278,29.566,.036,.027,'ftJoint','Pivot rail')
def plant(f,x,y,z,r,scale=1):
    f.place('HW • mixed border %d'%r.randrange(3),x,y,z,r.uniform(0,tau),r.uniform(.71,1.28)*scale)
def roof():
    f=F;r=Random(1971)
    g.group(S+'04 / Tiered roof and planted terraces')
    # Recessed clerestory at levels picked from the composite DSM profile.
    f.b(L*.5,10.347,24.776,L-.309,11.167,4.096,'ftCool','Roof storey')
    f.b(L*.5,11.414,27.31,67.248,9.22,1.075,'ftShade','Inset parapet')
    for q in (f.sub(0,15.733,0,-pi/2),f.sub(L,2.527,0,pi/2)):
        glazing(q,13.206,.088,27.327,.452,False)
        for z in (4.176,9.452,13.786,18.009,22.764,26.293,27.302):q.b(6.604,-.048,z,13.292,.096,.078,'ftSilver','Transom')
        q.b(6.603,.627,15.013,13.205,1.213,24.591,'ftGlass','Recessed core')
    for x in (16.307,72.609):
        f.b(x,4.719,24.625,14.45,.182,3.518,'ftDark','Recess')
        for i in range(11):f.b(x+(i-5)*1.34,4.597,24.625,.077,.242,3.575,'ftRail','Roof mullion')
        f.b(x,8.478,28.841,14.401,15.082,5.352,'ftSwirl','Setback plant')
        f.b(x,8.502,31.44,14.557,15.35,.376,'ftRail','Roof coping')
        f.b(x,2.263,26.197,14.552,3.782,.273,'ftRail','Cantilevered fascia')
        for q,w in [(f.sub(x-7.261,.773),14.522),(f.sub(x-7.261,16.049,0,-pi/2),15.271),(f.sub(x+7.261,.774,0,pi/2),15.271)]:
            glazing(q,w,26.279,31.624,.461)
        for k in (-1,1):
            a=x+2.491*k
            f.b(a,.656,27.794,3.618,.22,1.717,'ftJoint','Vent')
            for i in range(12):f.b(a+(i-5.5)*.306,.531,27.794,.127,.321,1.739,'ftRail','Vertical louvre',.175)
        for i in range(6):
            y=3.113+i*2.017
            f.b(x,y,31.843,10.536,.923,.343,'ftVent','Vent bank')
            for v in (-1,1):f.b(x,y+.372*v,32.026,10.5,.034,.056,'ftSilver','Capping')
    for x in (10.66,20.166):
        f.b(x,9.562,32.442,2.407,7.403,1.638,'ftVent','Raised equipment')
        f.b(x,9.562,33.336,2.53,7.529,.168,'ftRail','Lid')
    for d in (0,L-8):
        f.b(d+4,3.532,24.622,7.9,4.451,3.813,'ftVelvet','Roof return')
        glazing(f.sub(d,1.234),7.998,22.786,26.621)
    f.b(45.88,4.738,24.771,34.445,.162,3.124,'ftPale','Terrace opening')
    for j in range(20):f.b(28.68+j*1.814,4.589,24.799,.113,.18,3.236,'ftRail','Garden glazing')
    # Planters with individually drawn stalks and folded leaves behind the undulating parapet.
    f.b(L*.5,-.539,22.967,86.718,1.345,.394,'ftRail','Planter')
    f.b(L*.5,-.538,23.175,86.633,1.182,.037,'ftLeaf','Topsoil')
    for j in range(219):
        x=1.146+j*.394
        plant(f,x,r.uniform(-1.035,-.094),23.171,r,r.uniform(.792,1.368))
    for i in range(68):
        x=1.507+i*1.275;f.b(x,1.239,23.503,.036,.122,1.338,'ftSilver','Balustrade stanchion')
    f.b(44.219,1.239,24.155,85.421,.084,.052,'ftRail','Terrace rail')
    g.group(S+'05 / Screened rear courts')
    f.b(44.33,15.807,12.502,88.527,.318,25.04,'ftSwirl','South elevation')
    # Two offset wings. Rear inner court is inferred from the DSM recess.
    for x,w,d,h in ((.089,6.507,21.203,26.77),(54.59,8.232,29.795,27.18),(62.822,17.995,29.796,18.25),(80.82,7.732,21.749,25.87)):
        f.b(x+.5*w,15.682+(d-15.682)*.5,h*.5,w,d-15.682,h,'ftShade','Setback')
        f.b(x+.5*w,d-.527,h,w+.039,1.05,.284,'ftRail','Coping')
        q=f.sub(x+w,d,0,pi);glazing(q,w,.087,h,.59)
        for k in range(1,int(h/4.24)+1):q.b(w*.5,-.088,4.203*k,w,.127,.077,'ftJoint','Rear transom')
    # 3,850 kinetic screen pieces on a separate frame, static. Repeated rows keep the scene compact.
    for k in range(50):f.place('HW • mesh row',50.781,16.408,5.334+k*.296,pi)
    for j in range(13):f.b(21.175+j*2.469,16.183,12.865,.095,.386,15.136,'ftVent','Mesh framework')
    for z in (4.218,9.462,13.742,18.09,22.649):f.b(30.511,16.007,z,48.093,.191,.232,'ftRail','Rear spandrel')
    for i in range(27):f.b(6.754+1.836*i,16.002,12.793,.067,.125,24.628,'ftJoint','Mullion')
def pocket():
    f=F;r=Random(1848)
    g.group(S+'06 / Cleveland Street pocket park')
    q=f.sub(L,15.037,.068,-pi/2)
    for i in range(4):
        q.place('HW • seat',2.264+4.026*(i%2)+.966*(i//2),1.361+3.526*(i//2),0,0)
    q.b(9.965,4.907,.286,2.297,1.053,.568,'ftChalk','Planter',r=.009)
    for i in range(21):plant(q,9.088+r.random()*1.765,4.482+r.random()*.841,.532,r,1.132)
    # Low planted return to the adjacent two-storey building.
    q.b(.189,3.469,1.779,.147,6.762,3.548,'ftFig','Green wall')
    for j in range(8):
        for k in range(16):plant(q,.298,.462+k*.403,.065+j*.403,r,.746)
    for i in range(3):
        q.b(1.097+i*3.706,6.123,.056,2.834,.099,.104,'ftSilver','Linear light')
        q.b(1.097+i*3.706,6.123,.111,2.692,.094,.016,'opalWarm','Lens')
    f.b(94.818,9.437,.014,2.135,8.581,.111,'ftSand','Service surround')


def flags(f,x,X,y,Y,seed=776,top=.068,pitch=.525,length=.967,palette=('ftSand','ftFlag','ftSand','ftSand','ftAsh')):
    r=Random(seed);n=max(1,round((Y-y)/pitch));d=(Y-y)/n
    f.b((x+X)*.5,(y+Y)*.5,top-.091,X-x,Y-y,.156,'ftJoint','Mortar')
    for i in range(n):
        a=x
        while a<X-.003:
            b=min(X,a+(length*.5 if i%2 and a==x else length))
            f.b((a+b)*.5,y+d*(i+.5),top-.031+r.uniform(-.0008,.0008),b-a-.009,d-.007,.061,r.choice(palette),'Paving slab',r=.004)
            a=b
def road(f,length,wide):
    ran=Random(674)
    f.b(length*.5,0,-.067,length,wide,.171,'ftRoad','Street resurfacing')
    for v in (-1,1):
        f.b(length*.5,v*(wide*.5-.242),.019,length,.422,.006,'ftTar','Gutter')
        for k in range(2):
            f.b(length*.5,v*(wide*.5-.134-.156*k),.026,length-.632,.078,.007,'ftYellow','Double yellow')
        n=round(length/.954)
        for i in range(n):f.b((i+.5)*length/n,v*wide*.5,.011,length/n-.012,.243,.123,ran.choice(['ftFlag','ftGranite','ftAsh']),'Granite kerb',r=.004)
    for i in range(round(length/6.)):
        f.b(i*6.+1.685,-.166,.026,1.657,.091,.006,'ftMark','Centre dash')
    for i in range(round(length/16.)):
        x=3.3+16.*i
        f.b(x,wide*.5-.539,.025,.518,.436,.018,'ftInk','Road gully')
        for j in range(9):f.b(x+(j-4)*.054,wide*.5-.539,.036,.029,.409,.014,'ftJoint','Cast grating')
def lane():
    g.group(P+'01 / Howland Street and cycle lane')
    f=F
    road(f.sub(-3.12,-11.24),99.64,9.32)
    flags(f,-3.21,97.35,-6.526,2.165,9302,.068,.616,1.213,('ftFlag','ftAsh','ftFlag','ftFlag','ftFlag'))
    flags(f,88.615,97.35,2.166,15.039,2390,.068,.581,1.209)
    flags(f,-3.21,96.35,-17.141,-16.016,2091,.071,.579,.902)
    f.b(45.486,-8.861,.027,90.938,.119,.005,'ftMark','Cycle lane')
    for x in (8.241,30.18,53.13,77.63):
        for v in (-1,1):g.torus('Cycle paint',f.p(x+.504*v,-7.843,.032),.307,.023,'ftMark',16,5)
        for a,b in [((-.504,0),(-.049,-.002)),((-.504,0),(-.163,.351)),((-.047,0),(-.191,.445)),((-.212,.391),(.243,.318)),((-.046,0),(.243,.318)),((.188,.451),(.504,0)),((.167,.447),(.431,.447)),((-.308,.441),(-.086,.441))]:
            f.wall(x+a[0],-7.843+a[1],x+b[0],-7.843+b[1],.03,.035,.051,'ftMark','Cycle stencil')
    for x in (4.819,34.185,75.38,89.26):
        q=f.sub(x,-5.862,.068)
        q.c(0,0,.741,.107,1.461,'btSmoke','Lighting column',12,.089)
        q.c(0,0,4.37,.082,5.862,'btMill','Shaft',12,.046)
        q.bar((0,0,7.237),(0,-1.539,7.453),.098,.067,'btDull','Outreach')
        q.b(0,-1.637,7.465,.28,.709,.089,'btSmoke','Streetlight',r=.009)
        q.b(0,-1.637,7.409,.238,.606,.027,'ftLinen','Diffuser')
    for x in (11.793,28.19,55.269,74.366):
        q=f.sub(x,-3.84,.069,.052)
        q.b(0,0,.004,.628,.672,.009,'ftInk','Access lid')
        for i in range(16):q.b((i-7.5)*.036,0,.011,.021,.613,.006,'ftJoint','Chequer')
    for i in range(3):
        q=f.sub(85.234, -5.628+i*.917,.068)
        for side in (-1,1):q.c(.402*side,0,.418,.029,.837,'ftJoint','Cycle stand',10)
        q.rod((-.404,0,.818),(.404,0,.818),.029,'ftJoint','Bar',9)
        if i!=1:q.place('HW • street bicycle',-.113,.139,0,.035)
    # Road and path continue around the corner. Outside this rectangle the existing street takes over.
    g.group(P+'02 / Charlotte Street')
    # Independent street and building datums. Road kerb is centred on mapped carriageway.
    h=Frame(229.427,-439.641,0,pi-.03225)
    road(h,85.964,7.847)
    flags(h,0,85.989,3.978,9.206,3181,.068,.581,.939)
    flags(h,0,85.989,-5.747,-3.992,1210,.068,.588,.977)
    # Slim offset transitions seal the skew between the SWC and Astor axes.
    f.b(-1.923,11.81,-.032,3.94,19.472,.185,'ftFlag','Return')
    flags(f,-3.346,.144,2.175,21.831,1802,.069,.608,1.006)
    # Cast pillar-box at the OSM post box position.
    k=Frame(151.574,-442.785,.068,pi-.036)
    for z,r,h,m in ((.129,.298,.258,'ftInk'),(.774,.264,1.068,'ftCrown'),(1.279,.282,.063,'ftCrown'),(1.343,.311,.085,'ftCrown'),(1.411,.277,.062,'ftCrown')):
        k.c(0,0,z,r,h,m,'Royal Mail',24)
    k.b(0,-.265,1.183,.324,.043,.067,'ftInk','Pillar box slot')
    k.b(0,-.278,1.237,.376,.109,.039,'ftCrown','Rain cover')
    k.b(0,-.276,.876,.227,.02,.289,'ftLinen','Collection plate')
    k.text('ROYAL MAIL',0,-.288,1.074,.034,'ftGold')
    k.text('E   R',0,-.276,.516,.088,'ftBrass')
    for i in range(9):k.b(0,-.29,.969-.021*i,.166 if i%2 else .112,.002,.007,'ftInk','Plate details')
def swc_views():
    f=F
    f.shot(220,'Howland Street • glass pleats',(-13.174,-15.317,3.719),(10.941,-.859,14.187),17)
    f.shot(221,'SWC • ocular boxes',(35.04,-12.771,2.064),(44.7,-1.637,11.785),26)
    f.shot(222,'Howland Street • the five vitrines',(38.391,-.294,1.594),(44.816,1.614,1.91),23)
    f.shot(223,'SWC • hanging pixels',(81.192,-.14,1.743),(74.811,.406,2.57),23)
    f.shot(224,'Sainsbury Wellcome Centre • entrance',(30.231,-5.455,1.721),(25.414,1.616,2.21),23)
    f.shot(225,'Cleveland Street • pocket park',(94.097,-3.061,1.715),(89.991,9.137,2.231),24)
    f.shot(226,'Fitzrovia • silver glass and London stock',(-14.42,-49.37,54.),(31.351,9.31,11.19),24)
    f.walk('Howland Street • entrance, five windows and Cleveland Street pocket park',
        [(4.005,-3.743,.068),(14.15,-3.118,.068),(21.46,-2.731,.068),(26.3,-2.493,.068),
         (29.901,-2.612,.068),(31.791,-2.176,.068),(32.992,-.206,.068),(35.112,.023,.068),
         (42.587,-.067,.068),(47.04,.217,.068),(53.36,.214,.068),(61.401,.092,.068),(67.53,-.17,.068),
         (74.002,.34,.068),(84.989,.156,.068),(87.49,.294,.068),(89.982,1.008,.068),
         (91.381,2.906,.068),(91.482,5.961,.068),(91.723,9.19,.068),(91.886,11.357,.068)])
def build(only='all'):
    landscaping()
    lane();junction()
    if only in ('all','SWC'):
        skin();colonnade();roof();pocket();swc_views()
    if only in ('all','Astor'):
        hall();astor_public();astor_views()


# Lower ground is recessed into the extended city datum, separate from the courtyard in the core.
G=1.085;B=-2.493
PIT=(170.743,-475.782,-3.331,188.451,-455.025,.019)
def carve_surface(fn):
    if getattr(fn,'astor_excavation',False):return fn
    def cut(n,c,size,m,*args,**kw):
        if n not in ('Outer datum','Test ground'):return fn(n,c,size,m,*args,**kw)
        x,y,z=c;w,d,h=size
        a,b,_,A,B,_=PIT
        if not(x-w/2<a<A<x+w/2 and y-d/2<b<B<y+d/2):return fn(n,c,size,m,*args,**kw)
        for u,v,U,V in ((x-w/2,y-d/2,a,y+d/2),(A,y-d/2,x+w/2,y+d/2),(a,y-d/2,A,b),(a,B,A,y+d/2)):
            fn(n,((u+U)/2,(v+V)/2,z),(U-u,V-v,h),m,*args,**kw)
    cut.astor_excavation=True
    return cut
def prepare():
    import sys
    if 'bloomsbury' in sys.modules:
        import bloomsbury
        bloomsbury.box=carve_surface(bloomsbury.box)
def sash(f,x,y,z,w,h,rng):
    q=f.sub(x,y,z)
    q.b(0,-.051,h*.5,w+.153,.119,h+.118,'ftInk','Recess')
    q.b(0,-.119,h*.5,w,.027,h,rng.choice(['ftSwirl','ftCobalt','ftDark','ftPale']),'Casement')
    if rng.random()<.45:
        a=rng.uniform(.189,.802)*h
        q.b(0,-.137,h-a*.5,w-.033,.008,a,rng.choice(('ftCool','ftFlag','ftSilver')),'Roller blind')
    for v in (-1,1):
        q.b(v*w*.5,-.161,h*.5,.045,.069,h+.065,'ftPen','Jamb')
    for k in (0,.315*h,h):q.b(0,-.163,k,w+.1,.101,.061,'ftInk','Transom')
    q.b(0,-.194,-.039,w+.15,.274,.077,'ftJoint','Window sill')
def hall():
    g.group(C+'01 / Original frame, stock masonry and limestone fins')
    f=A;r=Random(2019)
    # Retained high parapet and six levels of windows to the left of the deep grid.
    f.b(29.31,5.013,16.205,58.427,10.216,18.54,'ftTerrace','Original upper storeys')
    f.b(5.256,3.91,5.778,10.491,7.862,3.117,'ftTerrace','Spandrel')
    for i in range(4):
        x=1.412+2.479*i
        for k in range(7):sash(f,x,-.106,5.183+2.88*k,1.047,1.592,r)
    # 16 bays set out from the corner and party wall. Five openings above each ceramic pier.
    step=48.19/16
    f.b(34.516,-1.435,15.097,48.212,2.862,15.886,'ftTerrace','Recessed face')
    f.b(34.516,-1.804,23.039,48.448,3.417,.573,'ftLinen','Roof fascia')
    for i in range(17):
        x=10.421+step*i
        f.b(x,-3.123,15.192,.388,.904,15.812,'ftLinen','Honed limestone pilaster',r=.009)
        for k in range(5):
            z=7.396+3.034*k
            f.b(x,-3.577,z,.384,.006,.018,'ftSilver','Panel bed')
            if i==16:continue
            sash(f,x+.824,-2.867,z+.177,.997,1.941,r)
            f.b(x+step*.5,-3.003,z+.046,step-.322,.323,.163,'ftLinen','Lateral rail',r=.004)
            f.b(x+1.456,-2.99,z+1.569,.169,.281,2.872,'ftSpall','Brick return')
    f.b(10.422,-1.533,14.901,.271,2.935,15.823,'ftSpall','Cheek')
    # Rear extension and lower return are separate footprints in the local map.
    g.group(C+'02 / Rear wing and photovoltaic canopy')
    footprint=[(26.35,10.091),(38.6,10.091),(38.55,16.23),(41.08,16.26),(41.01,25.0),(26.24,24.84)]
    f.slab(footprint,-.17,22.811,'ftLinen','Rear extension')
    f.slab(footprint,22.811,22.998,'ftJoint','Coping')
    f.b(49.463,10.97,15.073,18.11,1.782,20.664,'ftSpall','Upper return')
    for q,n,dx,levels in ((f.sub(40.978,25.011,0,pi+.011),6,2.41,6),
                          (f.sub(26.176,24.787,0,-pi/2),5,2.868,6),
                          (f.sub(41.106,16.267,0,pi/2),3,2.84,6),
                          (f.sub(58.46,11.84,0,pi),6,2.984,7),
                          (f.sub(26.218,10.141,0,pi),9,2.878,7)):
        for k in range(levels):
            z=4.516+k*2.846
            for i in range(n):sash(q,(i+.5)*dx,0,z,1.164,1.592,r)
            q.b(n*dx*.5,-.053,z-.319,n*dx,.189,.166,'ftLinen','String')
    q=f.sub(38.397,25.018,0,pi)
    q.b(1.124,-.252,11.697,2.455,.157,21.864,'ftCobalt','Vertical glazing')
    for i in range(17):q.b(i*.14,-.408,11.688,.054,.188,21.911,'ftEvergreen','Louvre')
    court=[(24.21,13.96),(6.31,15.3),(6.99,24.09),(24.89,22.74)]
    f.slab(court,-.127,4.212,'ftSpall','Low podium')
    f.slab(court,4.205,4.364,'ftJoint','Sedum curb')
    f.slab(court,4.364,4.428,'ftLeaf','Planting')
    for i in range(59):plant(f,r.uniform(7.426,23.831),r.uniform(15.344,22.602),4.414,r,.557)
    for x in (0.199,58.289):f.b(x,5.066,25.753,.226,10.273,.674,'ftLinen','Roof coping')
    for y in (0.,10.084):f.b(29.231,y,25.753,58.368,.22,.674,'ftLinen','Roof coping')
    for i in range(16):
        for j in range(3):
            q=f.sub(3.048+i*2.769,2.289+j*2.778,25.842)
            g.box('Solar panel',q.p(0,0,.013),(2.594,1.826,.087),'ftCobalt',(.207,0,q.a))
            for v in (-1,1):
                q.bar((1.275*v,-.91,-.147),(1.275*v,.91,.236),.039,.042,'ftSilver','Frame')
                q.b(v*1.012,.739,-.078,.103,.098,.518,'ftJoint','Mount')
            for v in (-1,0,1):q.b(0,.884*v,.069+.186*v,2.578,.028,.018,'ftSilver','Panel division')
    ac_pods(f,48.683,3.915,25.488,5)
    for q,w in ((f.sub(47.626,2.061),9.682),(f.sub(47.626,7.711,0,-pi/2),5.65),(f.sub(57.308,2.061,0,pi/2),5.65)):
        q.b(w*.5,0,26.743,w,.074,2.487,'ftCool','Rooftop screen')
        for j in range(12):q.b(w*.5,-.117,25.646+j*.212,w,.096,.057,'ftSilver','Louvre')
        for i in range(5):q.b(w*i/4,-.158,26.749,.061,.103,2.587,'ftRail','Frame')
    # Street room at the Bedford Passage end. No inference of the present retail tenant.
    g.group(C+'03 / Bedford Passage return')
    q=f.sub(2.007,-4.761)
    q.b(4.158,2.488,4.138,8.62,5.241,.386,'ftLinen','Canopy')
    q.b(4.352,2.385,0,8.512,5.245,.202,'btScreed','Floor')
    q.curtain(4.195,0,8.283,.102,3.932,6,'ftDuck','clearPane',2.682,'Storefront')
    q.sub(.044,0,0,pi/2).curtain(2.422,0,4.793,.102,3.933,3,'ftDuck','clearPane',2.682,'Return')
    q.b(4.217,4.802,2.045,8.393,.246,4.056,'ftLinen','Backing')
    q.b(4.217,3.589,.586,6.233,.836,1.036,'btPly','Counter')
    q.b(4.217,3.589,1.114,6.329,.923,.058,'btCream','Counter top')
    q.b(4.217,.648,2.989,6.915,.139,.607,'ftDuck','Fascia')
    q.text('99   C H A R L O T T E   S T R E E T',4.217,.563,2.989,.234,'ftLinen')
    for i in range(4):
        x=1.087+2.026*i
        q.c(x,1.563,.494,.051,.764,'ftPen','Pedestal',10)
        q.c(x,1.563,.879,.342,.049,'ftLinen','Table',14)
        q.bulb(x,1.617,3.087,.179,'opalWarm','Lamp')
    q.light('Charlotte | shop',(3.94,1.868,3.727),241,4.292,2.42)
    f.b(18.211,5.008,3.412,15.617,10.034,6.991,'ftSpall','Private frontage')
    f.b(33.384,5.113,3.412,14.592,10.101,6.995,'ftLinen','Service strip')
    f.b(1.956,5.028,2.176,.249,10.055,4.358,'ftTerrace','Passage')
    f.b(5.861,9.909,2.156,8.355,.232,4.321,'ftSpall','Return')
    flags(f,.006,10.473,-7.146,10.185,1907,.071,.542,.933)
    for i in range(9):f.c(.271+.177*i,-4.49,1.236,.018,2.388,'ftPen','Passage gate',8)
    f.b(.962,-4.49,2.374,1.623,.089,.091,'ftInk','Gate')
    streetwall()
def ribs(f,x,X,y,z,Z):
    n=max(1,round((X-x)/.309));d=(X-x)/n
    f.b((x+X)*.5,y+.081,(z+Z)*.5,X-x,.158,Z-z,'ftFlute','Glazed ceramic backing')
    for i in range(n):
        u=x+d*(i+.5)
        f.b(u,y-.022,(z+Z)*.5,d-.008,.054,Z-z-.006,'ftCeramic' if i%9 else 'ftPetrol','Glazed panel')
        for j in range(6):
            f.b(u+d*((j+.5)/6-.5),y-.059,(z+Z)*.5,.013,.027,Z-z-.014,'ftDuck','Extruded rib')
def streetwall():
    f=A
    g.group(C+'04 / Baguettes, rain screen and arrival')
    f.b(26.231,-2.836,3.647,31.877,5.804,7.48,'ftEvergreen','Front volume')
    # Ceramic plinth steps out over the greeting area.
    for z,Z in ((5.301,5.829),(5.836,7.518)):ribs(f,10.317,58.67,-5.962,z,Z)
    ribs(f,10.317,19.56,-5.962,G,5.291)
    ribs(f,37.959,40.552,-5.962,G,5.291)
    ribs(f.sub(10.324,-5.935,0,pi/2),0,5.97,0,G,7.473)
    for lo,hi,count in ((19.56,37.959,6),(40.552,46.407,2),(49.163,58.662,3)):
        step=(hi-lo)/count
        for i in range(count):
            x=lo+step*i
            f.curtain(x+step*.51,-5.836,step,G,5.287,2,'ftInk','clearPane' if x>40 else 'ftSwirl',4.112,'Landing windows',.071)
            if x<40:
                f.b(x+step*.25,-5.915,3.26,.043,.126,3.767,'ftPen','Closer')
                f.b(x+step*.25,-5.916,2.824,step*.5,.129,.047,'ftPen','Sash')
            for j in range(11):
                u=x+step*(.537+j*.0434)
                m=('ftIris','ftOcre','ftCeladon','ftEvergreen','ftCeramic','ftIris','ftDuck','ftPetrol','ftCeladon','ftIris','ftCeramic')[j]
                f.b(u,-6.075,3.191,.063,.139,4.191,m,'Terracotta baguette',r=.004)
    # Main sliding doors, open for the reconstructed visit.
    f.curtain(47.785,-5.842,2.756,3.916,5.296,2,'ftInk')
    for v in (-1,1):
        q=f.sub(47.785+v*1.766,-5.915,G)
        q.curtain(0,0,1.282,0,2.794,1,'ftInk')
        for h in (1.09,1.533):q.b(0,-.013,h,1.201,.014,.037,'ftLinen','Film')
    f.b(47.785,-5.912,3.935,3.13,.224,.166,'ftPen','Operator')
    f.b(49.773,-6.142,2.504,.904,.174,2.813,'ftInk','Number fascia')
    f.text('99',49.773,-6.231,2.687,.423,'ftChalk')
    f.text('ASTOR COLLEGE',49.773,-6.231,2.347,.078,'ftChalk')
    f.b(49.773,-6.261,2.056,.225,.076,.297,'ftPen','Plaque')
    f.b(49.22,-7.217,5.317,18.934,2.799,.553,'ftLinen','Canopy',r=.009)
    f.b(49.22,-7.216,5.029,18.841,2.786,.079,'ftVent','Soffit')
    f.text('UCL     |     ASTOR COLLEGE',47.01,-8.624,5.321,.168,'ftPetrol')
    for x in (41.32,43.68,46.057,48.434,50.811,53.188,55.565,57.942):f.c(x,-7.549,4.981,.101,.048,'opalWarm','Entry spot',12)
    f.light('Charlotte | canopy',(47.985,-7.212,4.953),191,4.4,1.75)
    f.b(26.738,-6.806,.549,32.741,1.618,1.083,'ftPlinth','Staffordshire blue plinth')
    f.b(26.738,-6.791,1.117,32.79,1.73,.092,'ftInk','Coping')
    f.b(34.486,-3.547,.453,48.302,5.08,1.246,'ftPlinth','Base')
    f.b(46.342,-6.953,.478,6.712,2.216,1.214,'btScreed','Landing')
    for x in (18.891,25.312,31.731,38.137):
        f.b(x,-7.632,.428,.932,.071,.411,'ftInk','Airbrick')
        for i in range(6):f.b(x,-7.681,.282+i*.058,.863,.049,.019,'ftJoint','Slat')
    f.balustrade(10.43,-7.555,42.923,-7.555,1.134,1.134,'ftJoint')
    # Six treads plus step-free alternative. Rise and gradient are inferred from college photographs.
    feet=.068
    for i in range(6):
        y=-9.706+i*.318;z=feet+(i+1)*(G-feet)/6
        f.b(45.868,y,(z+.007)*.5,5.647,.334,z-.007,'ftGranite','Entry step')
        f.b(45.868,y-.139,z+.004,5.647,.043,.009,'ftMark','Contrast strip')
    for x in (43.152,48.563):f.balustrade(x,-9.735,x,-7.981,.206,G,'ftJoint')
    f.b(49.194,-8.014,.534,1.182,1.862,1.099,'ftGranite','Turn')
    f.section([(49.662,-.06),(58.61,-.06),(58.61,.068),(49.662,G)],-8.952,-6.864,'btScreed','Ramp')
    f.balustrade(49.697,-8.872,58.408,-8.872,G,.101,'ftJoint')
    f.balustrade(49.697,-6.954,58.408,-6.954,G,.1,'ftJoint')
    for x in (32.487,40.163,54.11):
        f.c(x,-11.547,4.007,.073,7.891,'ftInk','Lantern',12,.047)
        f.bar((x,-11.547,7.947),(x,-12.713,8.073),.075,.066,'ftInk','Arm')
        f.b(x,-12.815,8.059,.29,.653,.078,'ftPen','Head',r=.009)


def couch(f,m,seat=3,curved=False):
    # Each cushion and loose back receives a separate, softly rounded outline.
    for i in range(seat):
        dx=(i-(seat-1)*.5)
        q=f.sub(dx*.812,-dx*dx*(.113 if curved else 0),0,-dx*(.252 if curved else 0))
        for x in (-.337,.337):
            for y in (-.314,.314):q.c(x,y,.071,.019,.142,'ftPen','Leg',8)
        q.b(0,0,.209,.82,.872,.194,m,'Upholstery',r=.018)
        padding(q,0,-.075,.387,.809,.721,.173,'ftDuck' if curved and i==1 else m,'Loose cushion')
        padding(q,0,.342,.624,.816,.246,.644,m,'Back cushion',-.096)
        if i in (0,seat-1):
            x=.424*(-1 if i==0 else 1)
            padding(q,x,0,.507,.169,.874,.547,m,'Arm')
        if i!=1 or curved:
            c='ftChartreuse' if curved and i%2 else ('ftDuck' if curved else ('ftPetrol' if i in (0,3) else 'ftFlannel'))
            padding(q,.029,.043,.658,.498,.193,.454,c,'Pillow',-.362,.166*(1 if i%2 else -1),3.126,curved and i%2==0)
def chair(f,m,high=False):
    for i in (-1,1):
        for j in (-1,1):f.rod((i*.272,j*.274,.016),(i*.211,j*.212,.346),.019,'ftInk','Splayed leg',8,.024)
    padding(f,0,-.019,.369,.704,.729,.169,m,'Seat pad',p=3.08)
    # A continuous bucket shell, rolled shoulders on a higher back.
    p=[]
    for j in range(17):
        a=j*pi/16
        x=.336*cos(a);y=-.127+.434*sin(a)
        z=.642+.246*sin(a)**2+(.334*sin(a)**3 if high else 0)
        p.extend([f.p(x*.918,y*.817,.34),f.p(x*1.084,y*1.038+.041,z),
                  f.p(x*1.242,y*1.19+.079,z-.021),f.p(x*1.079,y*.931,.338)])
    h=[(j*4+i,j*4+(i+1)%4,j*4+4+(i+1)%4,j*4+4+i) for j in range(16) for i in range(4)]
    g.mesh('Bucket chair',p,h+[(0,3,2,1),(64,65,66,67)],m,True)
def coffee(q,h=.581,r=.355):
    q.c(0,0,h*.5,.199,h,'ftInk','Conical foot',14,.089)
    q.c(0,0,h+.02,r,.039,'ftLinen','Occasional table',24)
def lamp(q,scale=1):
    r=scale*.318
    # Hollow spun metal dome flared at its lower lip, downlight inset in the mouth.
    profile=[(.052,1.023),(.358,.963),(.644,.797),(.864,.476),(1.,0),(.943,0),(.765,.406),(.493,.67),(.132,.758)]
    n=20;v=[q.p(r*d*cos(i*tau/n),r*d*sin(i*tau/n),r*z)for d,z in profile for i in range(n)]
    faces=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n)for i in range(n)for j in range(len(profile)-1)]
    g.mesh('Spun lampshade',v,faces,'ftChalk' if scale>1.2 else 'ftInk',True)
    q.c(0,0,r*.108,r*.903,.022,'opalGlow','Lens',20)
def meeting():
    f=A.sub(z=G)
    g.group(C+'05 / Reception, slatted wall and lounge')
    # Main opening, stair enclosure with separate slab strips. Slabs have no internal clipping plane.
    for x,X,y,Y in ((42.055,58.676,-5.861,1.15),(40.301,43.862,1.15,3.36),
                    (50.346,58.678,1.15,3.36),(40.301,58.678,3.36,11.746)):
        f.b((x+X)*.5,(y+Y)*.5,-.109,X-x,Y-y,.218,'btScreed','Entry floor')
    f.b(49.916,2.913,5.105,17.431,17.764,1.795,'btScreed','Spandrel')
    f.b(50.275,3.506,2.098,16.757,.151,4.196,'wallIvory','Back wall')
    f.b(58.54,2.872,2.098,.187,17.657,4.2,'wallIvory','Return')
    f.b(41.673,2.592,2.094,.199,5.476,4.202,'wallIvory','Return')
    f.b(49.849,11.702,2.065,17.431,.218,4.231,'ftTerrace','Garden parapet')
    for i in range(5):
        sash(f.sub(58.511,11.848,0,pi),1.444+i*3.223,0,1.153,1.483,1.856,Random(92+i))
    f.b(49.981,-1.068,4.142,16.958,9.351,.216,'btDull','Exposed deck')
    for j in range(5):
        for i in range(3):
            x=43.931+3.179*j;y=-4.252+3.025*i
            f.b(x,y,3.887,2.996,2.781,.159,'wallIvory','Acoustic raft',r=.014)
            for d in (-1,1):
                f.c(x+.789*d,y+.541*d,3.794,.095,.025,'opalGlow','Downlight',12)
                f.b(x,y+1.388*d,3.918,2.953,.051,.037,'opalGlow','Edge cove')
            if i!=1:f.light('Astor | reception raft',(x,y,3.722),118,2.84,2.27,colour=(1,.849,.691))
    for j in range(4):f.rod((42.315,-2.796+j*.093,3.819),(58.381,-2.796+j*.093,3.819),.026,'ftJoint','Conduit')
    f.b(56.104,-4.604,2.021,.443,.483,4.053,'ftLinen','Retained column',r=.014)
    q=f.sub(58.396,-1.277,0,-pi/2)
    q.b(0,.044,1.51,8.946,.089,3.043,'ftPen','Dark backing')
    for i in range(96):
        q.b((i-47.5)*.09,-.043,1.524,.047,.099,2.996,'btPly' if i%3 else 'oakLight','Timber slat',r=.004)
    q.text('A S T O R',.614,-.121,1.798,.776,'btCream',depth=.011)
    q.b(0,-.098,.492,8.905,.324,.965,'ftLinen','Wainscot')
    q.b(0,-.364,1.016,8.855,.645,.093,'btCream','Bar',r=.014)
    r=Random(1847)
    for i in range(5):
        x=-3.7+i*1.724;z=r.uniform(1.579,2.343)
        for v in(-1,1):q.rod((x+.112*v,-.424,z+.109),(x,-.421,3.793),.005,'ftBrass','Hanger',5)
        q.c(x,-.421,z,.089,.233,'ftLinen','Suspended planter',10,.133)
        plant(q,x,-.414,z+.101,r,.335)
        q.c(x,-.943,.284,.228,.557,'ftPen','Pouffe',16)
        q.c(x,-.943,.569,.227,.045,'ftPad','Pad',16)
    for x in (-2.84,-1.11,.612):coffee(q.sub(x,-1.19,0),.67,.302)
    f.b(54.19,-3.383,.008,4.841,3.362,.017,'ftFlannel','Woven rug')
    couch(f.sub(54.198,-4.499,.015,pi),'ftPad',4)
    for i in (53.466,55.224):coffee(f.sub(i,-3.52,.011),.584,.411)
    chair(f.sub(55.876,-3.442,.014,-1.112),'ftScarlet',True)
    chair(f.sub(53.913,-2.074,.014,.311),'ftPen')
    t=f.sub(55.821,-4.457,.011,pi/1.44)
    t.c(0,0,.022,.247,.046,'ftSilver','Foot',16)
    prev=(0,0,.039)
    for j in range(16):
        a=(j+1)/16
        p=(1.67*(1-cos(2.381*a))*.58,0,2.875*sin(2.381*a))
        t.rod(prev,p,.017,'ftLinen','Arc lamp',9);prev=p
    lamp(t.sub(*prev),1.275)
    t.light('Astor | floor lamp',prev,37,.37,.37)
    # Check-in counter and wayfinding.
    q=f.sub(42.901,-2.752,0,pi/2)
    q.b(0,0,.489,4.087,.871,.977,'ftLinen','Desk',r=.018)
    q.b(0,-.021,1.017,4.169,.927,.089,'btPly','Top',r=.014)
    for j in range(39):q.b((j-19)*.101,-.451,.492,.037,.069,.921,'oakMid','Facing slat')
    for v in(-1,1):
        q.c(v*.961,0,1.169,.042,.237,'ftInk','Screen stand')
        q.b(v*.961,0,1.358,.569,.086,.358,'ftInk','Screen',r=.009)
    q.text('Reception',0,-.518,.559,.161,'wallIvory')
    f.b(47.79,-4.551,.008,3.766,1.906,.018,'ftInk','Entry mat')
    for i in range(22):f.b(47.79,-5.39+.081*i,.019,3.739,.012,.006,'ftPen','Rib')
    f.text('COMMON ROOM    ↓',46.623,3.423,1.563,.168,'ftEvergreen')
    # Section cut through the reception slab into the lower court. Actual room adjacency is inferred.
    g.group(C+'06 / Lower ground stair and landing')
    for v in(1,-1):
        y=2.256+v*1.048
        f.balustrade(43.72,y,50.594,y,0.,0.,'ftPen')
        f.balustrade(43.952,y,50.251,y,-.088,B-G,'ftJoint',False,.954)
    f.balustrade(50.517,1.189,50.517,3.303,0.,0.,'ftPen')
    x0=43.862;h=(G-B)/22;run=(50.346-x0)/22
    for i in range(22):
        x=x0+run*(i+.5);z=-(i+1)*h
        f.b(x,2.255,z-.143,run+.009,2.197,.286,'btScreed','Stair')
        f.b(x+run*.5-.038,2.255,z+.007,.061,2.18,.015,'ftInk','Stair nosing')
    for x in (45.5,48.3):f.light('Astor | stair',(x,2.231,1.79),82,1.49,1.321)


def common_room():
    f=A.sub(z=B)
    g.group(C+'07 / Common room')
    f.b(49.72,10.799,-.152,16.796,20.271,.304,'btScreed','Lower ground')
    f.b(49.714,.966,1.776,16.451,.224,3.667,'wallIvory','Stair enclosure')
    for x in (41.501,57.937):f.b(x,6.289,1.776,.213,10.746,3.667,'wallIvory','Party wall')
    for x,X in ((41.471,50.766),(53.028,58.042)):
        f.b((x+X)*.5,3.364,1.731,X-x,.147,3.524,'wallIvory','Protected return')
        f.b((x+X)*.5,3.468,.058,X-x,.137,.115,'ftPen','Skirting')
    f.b(51.896,3.364,2.964,2.277,.168,.901,'wallIvory','Lining')
    f.sub(51.896,3.354).glazeddoor(2.106,2.412,'ftInk',True)
    f.b(57.789,7.534,1.595,.095,8.218,3.192,'ftPetrol','Feature wall')
    q=f.sub(57.734,7.423,0,-pi/2)
    r=Random(9021)
    for i in range(77):
        x=r.uniform(-3.148,3.14);y=1.702+.347*sin(.96*x)+r.uniform(-.471,.46)
        q.bar((x,-.023,y),(x+.098,-.025,y+.063),.008,.031,r.choice(('ftDuck','ftLinen','ftOcre','ftFlannel')),'Mural dash')
    for i in range(15):
        a=i*tau/15
        q.b(.697*sin(a),-.069,1.817+.729*cos(a),.099,.032,.104,'ftOcre' if i%2 else 'ftCeladon','Mural')
    q.text('ASTOR',-1.029,-.084,1.583,.393,'ftLinen')
    # Yard-facing curtain wall and full-height folding opening. Private areas are not generated.
    for x,X,n in ((41.549,43.912,2),(46.148,57.932,9)):
        f.curtain((x+X)*.5,11.627,X-x,.012,3.278,n,'ftEvergreen','clearPane',2.69,'Common room glass')
        f.b((x+X)*.5,11.747,.038,X-x,.297,.075,'ftInk','Track')
    f.curtain(45.03,11.627,2.24,2.623,3.279,2,'ftEvergreen')
    f.sub(45.03,11.656).glazeddoor(2.103,2.496,'ftEvergreen')
    f.b(49.683,11.621,3.304,16.431,.299,.103,'ftPen','Head rail')
    for x in (43.229,49.373,55.462):
        f.b(x,10.432,1.655,.414,.417,3.317,'ftLinen','Retained column',r=.009)
        f.b(x,10.207,1.398,.212,.031,.307,'ftOcre','House notice')
    # Exposed slab, service runs, track lighting and spun metal pendants.
    f.b(49.675,7.458,3.295,16.206,8.079,.103,'btDull','Exposed concrete')
    for y in (4.139,7.123,10.651):
        for j in range(4):
            f.rod((41.677,y+j*.097,3.134),(57.732,y+j*.097,3.134),.04,'ftJoint','Conduit')
        for x in (43.177,47.287,51.365,55.418):
            f.b(x,y+.155,3.061,.049,.543,.05,'ftSilver','Cable saddle')
    for x in (43.17,45.883,48.596,51.31,54.023,56.736):
        for v in(-1,1):
            f.rod((x,7.399+2.436*v,3.238),(x,7.399+2.436*v,2.882),.008,'ftPen','Wire')
        f.b(x,7.399,2.901,.069,5.729,.092,'ftRail','Light trough')
        f.b(x,7.399,2.839,.056,5.693,.042,'opalGlow','Linear light')
        f.light('Astor | linear fitting',(x,7.399,2.799),147,.461,5.617,colour=(1,.914,.831))
    for x,y in ((44.059,8.147),(46.11,5.272),(53.168,8.55)):
        f.rod((x,y,3.223),(x,y,2.244),.011,'ftInk','Suspension')
        lamp(f.sub(x,y,1.947),.991)
        f.light('Astor | pendant',(x,y,1.939),48,.332,.332)
    f.light('Astor | court bounce',(50.138,11.269,2.279),215,4.691,1.951,(48.005,6.898,.911),(.712,.862,1))
    # Corner sectional, ottomans, bistro tables and long shared table.
    f.b(46.436,7.378,.013,4.374,3.873,.025,'ftInk','Rug')
    for j in range(47):
        f.b(44.327+j*.091,7.378,.026,.035,3.859,.003,'ftPad','Weave')
    couch(f.sub(49.356,7.206,0,-pi/2),'ftPad',4,True)
    q=f.sub(47.719,7.194,.02)
    q.b(0,0,.413,1.074,1.074,.063,'ftLinen','Coffee table',r=.009)
    for v in(-1,1):
        q.b(.488*v,0,.014,.039,1.019,.031,'ftInk','Rail')
        for a in(-1,1):q.b(.49*v,.49*a,.196,.041,.041,.39,'ftInk','Corner')
    chair(f.sub(46.331,5.984,.031,2.35),'ftChartreuse')
    chair(f.sub(44.457,7.673,0,1.41),'ftPen',True)
    chair(f.sub(43.511,9.325,0,.805),'ftPad')
    for x in (47.423,45.722):chair(f.sub(x,10.566),'ftScarlet')
    coffee(f.sub(46.544,10.503),.46,.337)
    for x,y in ((43.897,8.589),(46.731,8.84)):
        f.c(x,y,.189,.236,.374,'ftInk','Drum seat',16)
        f.c(x,y,.387,.241,.022,'ftPen','Drum top',16)
    for j in range(2):
        x=54.231+j*1.016
        f.b(x,7.392,1.036,1.016,4.546,.091,'btPly','High table',r=.009)
        for a in(-1,1):
            for d in(-1,1):f.b(x+.421*a,7.392+2.171*d,.506,.062,.066,1.013,'ftInk','Square leg')
    for side in(-1,1):
        x=54.739+1.417*side
        for j in range(5):
            y=5.731+j*.826
            f.c(x,y,.702,.231,.046,'ftPen','Stool',14)
            for k in range(3):f.rod((x+.222*cos(k*tau/3),y+.222*sin(k*tau/3),0),(x+.118*cos(k*tau/3),y+.118*sin(k*tau/3),.691),.019,'ftInk','Leg',6)
            g.torus('Foot rail',f.p(x,y,.257),.187,.012,'ftInk',12,4)
    for k in range(7):
        y=5.42+k*.642;h=r.uniform(1.876,2.344)
        f.rod((54.789,y,2.994),(54.789,y,h),.006,'ftPen','Cord')
        f.c(54.789,y,h+.01,.036,.087,'ftBrass','Socket',8)
        f.bulb(54.789,y,h-.104,.073,'opalWarm','Pendant',8)
def terrace():
    f=A.sub(z=B);r=Random(7393)
    g.group(C+'08 / Lower court')
    for x in (41.539,57.882):f.b(x,16.201,2.173,.195,9.336,4.358,'btScreed','Retaining concrete')
    f.b(49.711,20.713,2.293,16.471,.224,4.593,'btScreed','Retaining concrete')
    f.b(49.698,16.209,.013,16.178,9.224,.026,'btTan','Exposed aggregate')
    for j in range(5):f.b(42.496+j*3.551,16.186,.029,.123,9.149,.006,'ftLinen','Inset paving')
    for q,w in ((f.sub(41.703,11.907,0,pi/2),8.611),(f.sub(41.796,20.539),15.91),(f.sub(57.766,20.542,0,-pi/2),8.676)):
        # Front face is the negative Y side. Turn narrow end faces inwards.
        if w<10:q=q.sub(w,0,0,pi)
        for i in range(27):
            h=.156+.119*i
            q.b(.5*w,0,h,w,.061,.11,'ftPen' if i%6 else 'ftSlim','Wall battens')
            if i in (9,10,13,18,21):
                for j in range(2 if w>10 else 1):
                    dx=w*r.uniform(.193,.346)
                    x=(j*w*.465+dx*.55+r.uniform(0,.089*w))
                    q.b(x,-.046,h,dx,.027,.097,r.choice(('ftOcre','ftScarlet','ftSage','ftCeladon')),'Painted accent')
        q.b(w*.5,-.031,3.42,w,.163,.081,'ftSilver','Coping')
        q.b(w*.5,0,4.404,w,.521,.281,'btScreed','Planter')
        for j in range(int(w/.312)):plant(q,.171+j*.312,0,4.477,r,.772)
    # Cantilevered timber benches, deck and two picnic tables.
    for x in (44.132,50.167,55.299):
        for i in range(5):
            f.b(x,19.467+.109*i,.437,4.116,.098,.055,'btSand','Timber')
            f.b(x,19.98+.031*i,.514+.105*i,4.116,.058,.097,'btSand','Raked back')
        for v in(-1,1):f.b(x+1.584*v,19.67,.244,.361,.581,.411,'ftInk','Support')
    for x in (44.203,53.691):
        q=f.sub(x,15.681,.039)
        for i in range(8):q.b(0,(i-3.5)*.107,.766,2.394,.096,.049,'btPly','Table slat',r=.004)
        for v in(-1,1):
            q.b(0,.899*v,.431,2.124,.357,.069,'btPly','Bench')
            for d in(-1,1):
                q.b(.963*d,.337*v,.381,.056,.059,.729,'ftInk','Table leg')
                q.b(.91*d,.885*v,.211,.048,.319,.423,'ftPen','Seat support')
    q=f.sub(48.913,15.776,.034)
    q.c(0,0,.573,.959,1.146,'ftInk','Birch planter',32)
    q.c(0,0,1.141,.918,.044,'ftSlim','Mulch',32)
    for j in range(32):
        u=q.sub(0,0,0,tau*j/32)
        u.slab([(.944,-.091),(1.489,-.143),(1.489,.143),(.944,.091)],.408,.473,'btPly','Segment bench')
        if j%4==0:u.b(1.26,0,.224,.133,.069,.433,'ftSlim','Foot')
    for i in range(5):
        t=i*2.391;x=.217*cos(t);y=.217*sin(t);h=r.uniform(3.761,5.572)
        b=(x,y,1.088);v=(3*x,3*y,h);q.rod(b,v,.054,'ftLinen','Birch stem',9,.017)
        for j in range(8):
            a=t+j*2.13;v1=(x*(1+2*j/9),y*(1+2*j/9),1.088+(h-1.088)*(j+1)/9)
            v2=(v1[0]+.721*cos(a),v1[1]+.721*sin(a),v1[2]+r.uniform(.678,1.128))
            q.rod(v1,v2,.018,'ftSlim','Birch twig',6,.003)
            plant(q,*v2,r,.777)
    f.b(56.833,15.783,.174,1.722,7.673,.299,'btSand','Deck')
    couch(f.sub(57.123,15.491,.324,-pi/2),'ftFlannel',4)
    for x in (44.933,50.933):
        f.light('Astor | sky bounce',(x,15.846,5.118),341,5.461,4.627,colour=(.824,.89,1.))
def astor_public():meeting();common_room();terrace()


def astor_views():
    f=A
    f.shot(227,'99 Charlotte Street • limestone grid',(-3.216,-23.389,2.173),(26.667,-3.235,14.038),20)
    f.shot(228,'Astor College • blue-green plinth',(37.897,-15.916,1.638),(47.709,-5.611,4.084),24)
    f.shot(229,'Astor • arrival lounge',(51.560,-1.097,G+1.427),(55.987,-2.759,G+1.304),22)
    f.shot(230,'Astor • common room',(43.547,5.059,B+1.523),(49.994,7.878,B+1.224),22)
    f.shot(231,'Astor • birch courtyard',(42.367,12.762,B+1.541),(50.341,16.881,B+2.113),20)
    f.shot(232,'Charlotte Street • ceramic baguettes',(22.032,-9.986,1.684),(26.991,-5.872,5.387),24)
    f.shot(233,'Charlotte Street to Howland Street',(30.681,-22.701,2.115),(38.861,-2.723,11.493),17)
    f.walk('Charlotte Street • Bedford Passage to Astor College reception',
           [(3.165,-8.833,.068),(10.417,-8.839,.068),(17.901,-9.331,.068),(26.493,-9.47,.068),
            (35.617,-9.196,.068),(41.223,-9.698,.068),(44.181,-10.851,.068),(45.707,-10.709,.068),
            (46.007,-9.988,.068),(46.007,-9.654,.239),(46.007,-8.104,G),(46.282,-7.421,G),
            (47.544,-6.724,G),(47.832,-5.902,G),(47.838,-3.169,G),(48.463,-1.385,G),
            (50.832,-.689,G),(53.941,-.506,G),(55.516,-.535,G)])
    f.walk('Astor College • stair to common room and birch courtyard',
           [(53.941,-.506,G),(50.832,-.689,G),(45.804,-.512,G),(43.867,.183,G),
            (42.801,.872,G),(42.917,1.841,G),(43.565,2.208,G),(43.828,2.242,G),
            (44.038,2.242,G-.163),(50.207,2.242,B),(51.229,2.248,B),(51.799,2.578,B),(51.874,3.501,B),
            (51.852,4.239,B),(51.071,4.81,B),(48.061,4.925,B),(45.277,4.698,B),
            (44.098,5.336,B),(43.144,6.647,B),(42.392,8.016,B),(42.148,9.119,B),
            (42.288,10.663,B),(43.354,11.129,B),(44.453,11.093,B),(44.927,11.418,B),
            (45.012,12.51,B+.027),(45.183,13.397,B+.027),(46.084,14.071,B+.027),
            (46.669,15.817,B+.027),(46.891,17.592,B+.027),(48.774,18.066,B+.027),(52.834,18.077,B+.027)])


def padding(q,x,y,z,w,d,h,m,n,tilt=0,twist=0,p=5.9,chevron=False):
    # Rounded superellipsoids keep soft edges even with render bevels disabled.
    unit=(-1.,-.882,-.556,0.,.556,.882,1.)
    v=[];faces=[];ix={}
    def add(a,b,c):
        key=a,b,c
        if key in ix:return ix[key]
        r=(abs(a)**p+abs(b)**p+abs(c)**p)**(-1/p)
        u,vv,t=.5*w*r*a,.5*d*r*b,.5*h*r*c
        X=u*cos(twist)+t*sin(twist);T=t*cos(twist)-u*sin(twist)
        Y=vv*cos(tilt)-T*sin(tilt);Z=T*cos(tilt)+vv*sin(tilt)
        v.append(q.p(x+X,y+Y,z+Z));ix[key]=len(v)-1;return len(v)-1
    for k in range(3):
        for side in (-1.,1.):
            def idx(i,j):
                pt=[side,unit[i],unit[j]]
                return add(*pt[-k:],*pt[:-k]) if k else add(*pt)
            for i in range(6):
                for j in range(6):
                    t=(idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1))
                    faces.append(t if side>0 else t[::-1])
    g.mesh(n,v,faces,m,True)
    if chevron:
        # Follow the curved face rather than laying out flat rectangles.
        for row in range(9):
            for side in (-1,1):
                points=[]
                for i in range(9):
                    u=i*.105*side
                    for e in (0,.125):
                        a,b,c=u,-1.,-.887+.187*row+e+.16*(1-abs(u))
                        r=(abs(a)**p+abs(b)**p+abs(c)**p)**(-1/p)
                        U,V,T=.5*w*r*a,.5*d*r*b-.005,.5*h*r*c
                        X=U*cos(twist)+T*sin(twist);t=T*cos(twist)-U*sin(twist)
                        points.append(q.p(x+X,y+V*cos(tilt)-t*sin(tilt),z+t*cos(tilt)+V*sin(tilt)))
                g.mesh('Woven chevron',points,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(8)],('ftOcre','ftSage','ftFlannel','ftIris')[row%4],True)
def junction():
    g.group(P+'03 / Howland and Charlotte corner')
    g.prism('Junction',[(133.17,-443.978),(142.514,-443.897),(143.397,-440.772),(143.651,-432.913),(133.281,-432.511)],-.09,.0163,'ftRoad')
    g.prism('Kerb return',[(142.478,-443.971),(143.532,-443.985),(143.45,-440.777),(142.858,-441.761)],-.117,.061,'ftGranite')
    f=Frame()
    for i in range(4):
        f.b(134.309+2.214*i,-443.543,.024,.531,.109,.012,'ftMark','Crossing stud')
        f.b(143.11,-433.906-1.962*i,.024,.108,.508,.012,'ftMark','Crossing stud')
    f.b(141.34,-444.518,.024,2.142,.165,.011,'ftMark','Give way')
    f.b(139.327,-444.009,.025,5.898,.118,.009,'ftMark','Limit')
    for x,y,angle in ((143.732,-442.302,pi*.64),(145.856,-441.326,pi),(142.949,-445.83,-pi/2)):
        q=Frame(x,y,.067,angle)
        q.c(0,0,1.46,.042,2.911,'ftInk','Crossing mast',10)
        q.c(0,0,.148,.072,.257,'ftPen','Socket',10)
        q.b(0,-.066,2.431,.241,.138,.464,'ftInk','Pedestrian light')
        q.b(0,-.15,2.487,.109,.036,.136,'ftCrown','Signal')
        q.b(0,-.161,2.376,.235,.138,.029,'ftPen','Visor')
    # Traffic island and decorative tactile inserts at the public crossing.
    for a in range(8):
        for b in range(6):f.c(145.038+.111*a,-441.319-.111*b,.073,.023,.027,'ftFlag','Tactile blister',6)

