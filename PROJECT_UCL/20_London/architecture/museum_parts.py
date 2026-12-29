"""Shared units, ornament prototypes, finishes and carved stonework for the museum."""
from bartlett_parts import *
from bartlett_parts import PALETTE as bt,apply_materials as applied
import json
from pathlib import Path
from math import atan,sqrt,asin,acos
from shapely.geometry import Polygon,box as rectangle
from bartlett_ssees import extrude
ROOT=Path(__file__).resolve().parents[2]
W={q['id']:q for q in json.loads((ROOT/'19_Campus/geo/ways.json').read_text())}
M=Frame(742.109,60.061,0,pi/2+.016)
G=2.067;D=.074;P='51 British Museum / ';C='52 Great Court / ';Q='53 Round Reading Room / '
def uv(x,y):return (x-M.x)*M.ca+(y-M.y)*M.s,(M.x-x)*M.s+(y-M.y)*M.ca
def poly(i):return Polygon([uv(*p)for p in W[i]['xy']]).buffer(0)
PALETTE=dict(bt,bmAsh='B6AA96',bmShell='DED9C3',bmFossil='CAC2A8',bmLime='D9D3B9',bmGrey='ABA89C',bmCream='ECE6D6',
    bmSalt='E1DCCB',bmBone='BEB1A0',bmWeep='978E77',bmRubble='B6AEA1',bmSoot='817C70',bmGrit='C1BBA8',bmCourt='E2DFD5',
    bmMirror='6A7883',bmGlass='B4D7DC',bmRoof='DFE7E7',bmZinc='70767C',bmSeal='444F53',bmPort='717976',bmShine='73888C',bmSlate='43565D',bmHaze='A1ACAD',
    bmMoss='60654C',bmInk='242332',bmOxford='262743',bmAqua='126777',bmGilt='CBA750',bmTarnish='786542',bmBronze='48473E',
    bmTide='465060',bmText='F5ECE2',bmSeat='604A3A',bmBlue='20416E',bmNight='182843',bmCopper='4C5F59',bmUmber='73513E',
    bmOchre='CD9F4F',bmRose='8D5040',bmPlaster='DFCDB4',bmLapis='254973',bmVelvet='843B35',bmWheat='B99870',bmTeal='438B87',
    bmBlack='27282B',bmIvory='F8EDDA',bmBand='999387',bmSilk='D1C4AD',bmScroll='7B6747',bmGranite='746B65',bmMarble='A4998F',
    bmMap='A75B33',bmChestnut='78543F',bmOak='BB8963',bmCloud='819691',bmPool='5C7686',bmSkylight='DDEFEF',bmTicket='C33322')
def apply_materials():
    import bpy,finishes
    applied()
    for k,v in PALETTE.items():
        if not k.startswith('bm'):continue
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        nt=m.node_tree;s=nt.nodes.get('Principled BSDF')
        if not s or nt.nodes.get('British Museum • m'):continue
        def N(t,title,x,y):
            a=nt.nodes.new('ShaderNode'+t);a.name=a.label=title;a.location=(x,y);return a
        def put(v,a,i=0):nt.links.new(v,a.inputs[i])
        def rgba(f):return tuple(min(1.,c*f) for c in finishes.rgb(v)[:3])+(1.,)
        geo=N('NewGeometry','British Museum • m',-1278,280)
        stone=k in ('bmAsh','bmShell','bmFossil','bmLime','bmGrey','bmCream','bmSalt','bmBone','bmWeep','bmRubble','bmSoot','bmGrit','bmCourt','bmBand','bmSilk','bmGranite','bmMarble','bmPlaster','bmRose')
        metal=k in ('bmRoof','bmZinc','bmSeal','bmGilt','bmTarnish','bmBronze','bmCopper','bmBlack','bmScroll')
        wood=k in ('bmSeat','bmChestnut','bmOak','bmUmber')
        glass=k in ('bmPort','bmShine','bmSlate','bmHaze','bmCloud','bmPool','bmGlass','bmMirror')
        if k=='bmSkylight':
            s.inputs['Emission Color'].default_value=rgba(1.);s.inputs['Emission Strength'].default_value=1.16
        if not(stone or metal or wood or glass):continue
        vec=geo.outputs['Position'];hard=k in ('bmGrit','bmCourt','bmMarble','bmBand','bmGranite','bmBone')
        q=N('VectorMath','Weathering direction',-1020,388);q.operation='MULTIPLY';put(vec,q)
        q.inputs[1].default_value=(1.,.97,.157) if not hard and stone else (.021,1.,.85) if wood else (1.,1.,1.)
        n=N('TexNoise','Surface colour',-806,444);put(q.outputs[0],n)
        n.inputs['Scale'].default_value=3.711 if stone else 26.2 if wood else 2.01
        n.inputs['Detail'].default_value=6.;n.inputs['Roughness'].default_value=.65
        a=N('ValToRGB','Subtle tones',-489,423);put(n.outputs[0],a)
        dark=.39 if k in ('bmAsh','bmFossil','bmSoot','bmWeep','bmLime') else .31 if wood else .22 if hard else .148
        for e,f,c in zip(a.color_ramp.elements,(.217,.671),(1.-dark,1.+dark*.617)):e.position=f;e.color=rgba(c)
        put(a.outputs[0],s,'Base Color')
        rough=.047 if k=='bmMirror' else .41 if metal else .094 if glass else .23 if hard else .48 if wood else .66
        s.inputs['Roughness'].default_value=rough
        s.inputs['Metallic'].default_value= .978 if k=='bmMirror' else .764 if metal and k!='bmRoof' else .33 if glass else .05
        if stone or wood or metal:
            n=N('TexNoise','Limestone pores',-647,-118);put(vec,n)
            n.inputs['Scale'].default_value=83.0 if stone else 64.;n.inputs['Detail'].default_value=3.
            b=N('Bump','Surface stipple',-252,-86);put(n.outputs[0],b,'Height')
            b.inputs['Strength'].default_value=.33;b.inputs['Distance'].default_value=.00047 if metal or hard else .002
            put(b.outputs[0],s,'Normal')
        if k in ('bmMarble','bmGranite','bmCourt','bmGrit','bmBlack'):
            s.inputs['Coat Weight'].default_value=.264
            s.inputs['Coat Roughness'].default_value=.206
        if k=='bmGlass':
            tr=N('BsdfTransparent','Low iron transmission',-24,-385);tr.inputs['Color'].default_value=(.858,.938,.976,1.)
            fr=N('Fresnel','Glancing reflection',-62,-657);fr.inputs['IOR'].default_value=1.379
            mix=N('MixShader','Glass',403,123);put(fr.outputs[0],mix);put(tr.outputs[0],mix,1);put(s.outputs[0],mix,2)
            out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL');put(mix.outputs[0],out)
def lathe(f,name,profile,mat,count=36,flute=False):
    vs=[];fs=[]
    for k,(z,r) in enumerate(profile):
        for j in range(count):
            a=tau*j/count
            # Rounded channel; flats leave a narrow arris between successive flutes.
            rho=r*(1-.042*max(0.,sin(pi*(j%5)/5))**.721) if flute else r
            vs.append(f.p(cos(a)*rho,sin(a)*rho,z))
            if k:
                i=count*k+j;l=k*count+(j+1)%count
                fs.append((i-count,l-count,l,i))
    g.mesh(name,vs,fs,mat,True)
def oval(f,x,y,z,a,b,c,m,n=12,t=8,rot=0):
    v=[];faces=[];q=f.sub(x,y,z,rot)
    for i in range(t+1):
        s=pi*(i/t-.5);r=max(.0001,cos(s))
        for j in range(n):
            u=j*tau/n
            v.append(q.p(r*a*cos(u),r*b*sin(u),c*sin(s)))
            if i:
                h=i*n+j;k=n*i+(j+1)%n;faces.append((h-n,k-n,k,h))
    g.mesh('Carving',v,faces,m,True)
def arch(f,x,y,w,z,spring,rise,mat,depth=.061):
    pp=[(x-w*.5,z),(x+w*.5,z)]+[(x+w*.5*cos(i*pi/24),spring+rise*sin(i*pi/24)) for i in range(25)]
    f.section(pp,y,y+depth,mat,'Round head')
def stone_arch(f,x,y,w,z,spring,rise,d,mat):
    for j in range(17):
        def pt(i,g):return x+(w*.5+g)*cos(i*pi/17),spring+(rise+g)*sin(i*pi/17)
        f.section([pt(j+.019,0),pt(j+.981,0),pt(j+.981,d),pt(j+.019,d)],y,y+d,mat,'Voussoir')
    for a in (-1,1):f.b(x+a*(w+d)*.5,y+d*.5,(z+spring)*.5,d,d,spring-z,mat,'Jamb')
def ionic(m,dark=False):
    q=Frame();b='bmBlack' if dark else 'bmLime';c='bmTarnish' if dark else 'bmShell'
    q.b(0,0,.117,2.194,2.194,.234,b,'Plinth',r=.014)
    lathe(q,'Torus and scotia',[(.231,1.024),(.272,1.057),(.338,1.052),(.397,.971),(.437,.941),(.489,.903),(.544,.87),(.604,.899),(.639,.939),(.722,.958),(.794,.903),(.826,.836),(.917,.801)],c,40)
    if dark:
        lathe(q,'Polished shaft',[(.88,.798),(1.136,.767),(5.393,.746),(10.763,.688),(12.958,.656),(13.104,.706)],b,36)
    else:
        lathe(q,'24 flutes',[(.877,.813),(.982,.781),(1.182,.768),(3.489,.757),(5.841,.746),(9.314,.718),(12.643,.665),(12.817,.667),(12.974,.694)],b,120,True)
        for i in range(1,8):
            z=1.+1.499*i
            rr=.767-.0048*(z-1)-.000355*(z-1)**2
            lathe(q,'Drum joint',[(z-.007,rr+.001),(z+.009,rr+.001)],'bmBone',120,True)
    lathe(q,'Echinus',[(12.893,.659),(12.951,.702),(13.013,.714),(13.058,.675),(13.127,.741),(13.181,.775),(13.287,.823),(13.457,.869)],c,40)
    for i in range(24):
        t=tau*i/24
        oval(q,.783*cos(t),.783*sin(t),13.244,.071,.083,.124,c,7,5,t)
    q.b(0,0,13.557,1.81,1.639,.173,b,'Bolster',r=.014)
    for sign in (-1,1):
        q.rod((.883*sign,-.813,13.299),(.883*sign,.813,13.299),.345,b,'Volute roll',24)
        for direction in (-1,1):
            k=q.sub(.883*sign,.831*direction,13.299)
            old=None
            for i in range(33):
                angle=i*tau/16;r=.353-.305*i/32
                p=(sign*r*sin(angle),direction*.013,r*cos(angle))
                if old:k.rod(old,p,.024 if i<16 else .016,c,'Ionic volute',6)
                old=p
            k.rod((0,0,0),(0,direction*.065,0),.061,c,'Eye',10)
    q.b(0,0,13.706,2.154,1.834,.163,c,'Abacus',r=.014)
    q.b(0,0,13.836,2.218,1.932,.118,b,'Cap')
def props():
    q=Frame();r=Random(1846)
    with g.prototype('BM • Ionic'):ionic('bmLime')
    with g.prototype('BM • black marble'):ionic('bmBlack',True)
    with g.prototype('BM • rail'):
        q.c(0,0,1.368,.024,2.736,'bmBlack','Ironwork',7)
        q.c(0,0,2.697,.065,.086,'bmBlack','Collar',8)
        q.c(0,0,2.864,.071,.256,'bmBlack','Spear finial',6,.002)
    with g.prototype('BM • trabeation'):
        q.b(0,.152,.409,.778,.303,.701,'bmLime','Pedestal')
        q.b(0,.141,.802,.876,.369,.115,'bmShell','Cap')
        for i in range(4):q.b(0,.084,.209+i*.171,.778,.011,.009,'bmWeep','Bed')
    with g.prototype('BM • marble lion'):
        # Reserve a clear silhouette for the recumbent stone lions.
        q.b(0,0,.149,3.198,1.243,.294,'bmShell','Bed',r=.028)
        oval(q,0,0,.872,1.371,.517,.618,'bmBone',20,12)
        for v in (-1,1):
            oval(q,-.862,.316*v,.688,.459,.272,.462,'bmBone')
            oval(q,-.631,.426*v,.423,.623,.168,.146,'bmBone')
            oval(q,.947,.334*v,.456,.573,.159,.173,'bmShell')
            oval(q,1.331,.344*v,.396,.206,.171,.093,'bmBone')
        oval(q,.784,0,1.196,.527,.593,.792,'bmBone')
        for i in range(24):
            a=i*2.4;z=.746+.047*i
            w=.574*max(.41,1.-(z-1.281)**2*.871)
            oval(q,.777+w*cos(a),w*sin(a),z,.16,.131,.243,'bmBone' if i%4 else 'bmShell',7,5,a)
        oval(q,.969,0,1.57,.406,.393,.458,'bmShell')
        oval(q,1.274,0,1.465,.243,.266,.181,'bmBone')
        oval(q,1.246,0,1.354,.202,.246,.133,'bmBone')
        oval(q,1.43,0,1.571,.118,.163,.086,'bmWeep')
        for v in (-1,1):
            oval(q,.963,v*.296,1.824,.109,.121,.146,'bmShell')
            oval(q,1.272,v*.216,1.685,.091,.059,.043,'bmSoot',9,4)
            oval(q,1.253,v*.206,1.749,.109,.103,.054,'bmShell')
    with g.prototype('BM • rooflight'):
        q.b(0,0,.033,3.134,6.949,.066,'bmZinc','Base')
        for v in (-1,1):
            g.box('Rooflight',q.p(.749*v,0,.456),(1.723,6.889,.057),'bmHaze',(0,.501*v,0))
            for i in range(8):q.bar((0,-3.424+i*.978,.914),(1.558*v,-3.424+i*.978,.069),.051,.046,'bmSeal','Glazing bar')
def pillar(f,x,y,z,H,r=None,dark=False,turn=0):
    scale=H/13.895;a=scale if r is None else r/.769
    f.place('BM • black marble' if dark else 'BM • Ionic',x,y,z,turn,(a,a,scale))
def cornice(f,w,z,size=1.,m='bmLime',dentils=True):
    for h,d,t in ((.076,.312,.151),(.238,.206,.175),(.371,.097,.103),(.542,.183,.244),(.736,.487,.136),(.863,.621,.124)):
        f.b(0,-d*size*.5,z+h*size,w+d*size,d*size,t*size,m,'Order')
    if dentils:
        n=round(w/(.313*size))
        for j in range(n):f.b(w*((j+.5)/n-.5),-.272*size,z+.572*size,.163*size,.235*size,.221*size,'bmShell','Dentil')
def pediment(q,w,h,z,depth=1.391,ornate=False):
    q.section([(-w*.5,z),(w*.5,z),(0,z+h)],0,depth,'bmFossil','Tympanum')
    for j in (-1,1):
        for y,b,v,d in ((-.092,.037,.243,.224),(-.279,.219,.386,.143),(-.336,.326,.437,.087)):
            q.bar((0,y,z+h+b),(j*(w*.5+.421),y,z+b-.069),v,d,'bmShell','Raking cornice')
        if ornate:
            for i in range(1,47):
                t=i/47
                q.b(j*w*.5*t,-.221,z+h*(1.-t)-.059,.114,.194,.181,'bmLime','Raking dentil')
    q.b(0,-.119,z-.123,w+.924,.557,.245,'bmShell','Foot cornice')
def leafdoor(q,w,h):
    for v in (-1,1):
        u=q.sub(v*w*.5,0,0,-v*pi*.47)
        u.b(-v*w*.25,0,h*.5,w*.5,.089,h,'bmChestnut','Door')
        for i in range(4):
            u.b(-v*w*.25,-.063,(i+.5)*h/4,w*.437,.083,h*.202,'bmUmber','Panel')
            u.b(-v*w*.25,-.114,(i+.5)*h/4,w*.373,.038,h*.161,'bmSeat','Field')
        u.c(-v*(w*.5-.135),-.202,1.179,.021,.824,'bmGilt','Pull',10)

