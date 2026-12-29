"""Small building kit for UCL East. Frames use local x right, y inwards.
All dimensions in m. No background images, texture projections or network I/O.
"""
from math import radians, degrees, atan2, hypot, pi,tau,cos,sin,sqrt,ceil
from random import Random
from pathlib import Path
import json
from shapely import Polygon,box as rect,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
import geo as g,campus_api as cap
from teaching_parts import Room,frame,edge,screen,O,T,notice,podium,strip,prototypes as academic
from teaching import PALETTE as TINTS,apply_materials as academic_finishes
# Site-specific colours. Prevent old teaching kit names overriding any East site palette.
COLOURS=dict(uCast='cecac2',uSawn='b0aba1',uDry='e8e5dc',uOyster='c2b8a5',
             uJoint='a7a096',uFloor='c3bcb0',uSmoke='43414a',uBurnt='383330',
             uEbony='322e2b',uPaper='e8e8e2',uPowder='919292',uSteel='4f5454',uBlack='1b1b24',
             uSteelBlue='758388',uChrome='a4a9a2',uMatt='c6bfaf',uCotton='dae0dc',uBronze='645042',
             uMaple='c0a782',uMilk='d4bda2',uBirch='c8b18d',uWarm='b88752',uMalt='715745',
             uWalnut='6d6158',uWalnut2='746860',uToast='9a6f4f',uVivid='d76534',
             uSaffron='e5b32b',uOlive='76774c',uKelp='6f7952',uBaltic='455567',
             uDarkBlue='253044',uCoal='43454a',uHeather='7b6a6a',uSangria='ad3032',
             uGreen='438780',uAtriumPane='aec1c7',uAir='adc6d1',uViolet='5e2e5b',uOchre='c99055',uWater='4d91ab',
             uOpal='ffefe0',uIce='dfeefe',uLED='fff6ea',uVeil='e6f3fa',uMesh='33424c',uOak='c19563')
PALETTE={**TINTS,**COLOURS}
C='uCast';D='uDry';B='uBlack';J='brushedMetal';M='uMaple';GL='clearPane';I='uDarkBlue';P='uPaper'
def apply_materials():
    import bpy,finishes
    academic_finishes()
    for key,h in COLOURS.items():
        m=bpy.data.materials.get(key)
        if not m or not m.node_tree:continue
        tree=m.node_tree; bs=tree.nodes.get('Principled BSDF')
        if not bs or tree.nodes.get('East • site coordinates'):continue
        def node(t,x,y,l):
            n=tree.nodes.new('ShaderNode'+t);n.name=n.label=l;n.location=(x,y);return n
        link=tree.links.new
        c=finishes.rgb(h)
        if key=='uAtriumPane':
            # Low-E external glazing. The two surfaces of each closed pane
            # carry a reduced Fresnel weight and a slight cool tint.
            bs.inputs['Roughness'].default_value=.062
            bs.inputs['Metallic'].default_value=.957
            bs.inputs['Base Color'].default_value=(.711,.832,.914,1.)
            t=node('BsdfTransparent',136,-118,'Transmission')
            t.inputs[0].default_value=(.939,.952,.968,1.)
            f=node('Fresnel',83,177,'Outer lite');f.inputs[0].default_value=1.571
            m0=node('Math',337,131,'Two-sided');m0.operation='MULTIPLY';m0.inputs[1].default_value=.531
            w=node('MixShader',638,163,'East • site coordinates')
            link(f.outputs[0],m0.inputs[0]);link(m0.outputs[0],w.inputs[0]);link(t.outputs[0],w.inputs[1]);link(bs.outputs[0],w.inputs[2])
            link(w.outputs[0],tree.nodes.get('Material Output').inputs[0])
            m.diffuse_color=(.374,.531,.623,.216)
            continue
        if key in ('uIce','uLED','uOpal','uVeil'):
            bs.inputs['Emission Color'].default_value=c
            bs.inputs['Emission Strength'].default_value={'uIce':2.03,'uLED':7.14,'uOpal':3.23,'uVeil':1.48}[key]
            bs.inputs['Roughness'].default_value=.376
            if hasattr(m,'cycles')and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
            if key=='uVeil':
                b=node('BsdfTransparent',459,93,'Diffusing layer');b.inputs[0].default_value=(.886,.921,.952,1)
                q=node('MixShader',812,93,'Roof glazing');q.inputs[0].default_value=.774
                link(bs.outputs[0],q.inputs[1]);link(b.outputs[0],q.inputs[2]);link(q.outputs[0],tree.nodes.get('Material Output').inputs[0])
            continue
        oak=key in ('uMaple','uBirch','uMilk','uMalt','uWarm','uWalnut','uWalnut2','uToast','uOak')
        wool=key in ('uSaffron','uKelp','uOlive','uBaltic','uHeather','uSangria','uCoal','uGreen')
        stone=key in ('uCast','uSawn','uOyster','uFloor','uMatt')
        metal=key in ('uPowder','uChrome','uBronze','uSteel','uSteelBlue','uMesh')
        v=node('NewGeometry',-1238,432,'East • site coordinates')
        freq=node('VectorMath',-1021,432,'Physical grain');freq.operation='MULTIPLY'
        freq.inputs[1].default_value=(19,13,.79) if oak else (1,1,1)
        if key in ('uWalnut','uWalnut2'):freq.inputs[1].default_value=(.753,16,8)
        link(v.outputs['Position'],freq.inputs[0])
        noise=node('TexNoise',-779,422,'Pores and fibres')
        noise.inputs['Scale'].default_value=3.95 if oak else 189 if wool else 7.53 if stone else 68.
        noise.inputs['Roughness'].default_value=.663;noise.inputs['Detail'].default_value=4.827
        if oak:noise.inputs['Distortion'].default_value=.676
        link(freq.outputs[0],noise.inputs[0])
        ramp=node('ValToRGB',-472,391,'Timber and aggregate')
        degree=.266 if oak else .322 if wool else .186 if stone else .072
        for e,u,k in zip(ramp.color_ramp.elements,(.232,.762),(1.-degree,1.+degree*.751)):
            e.position=u;e.color=tuple(i*k for i in c[:3])+(1.,)
        link(noise.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
        b=node('Bump',-239,-138,'Surface relief')
        b.inputs['Distance'].default_value=.000684 if oak else .0013 if stone or wool else .00024
        b.inputs['Strength'].default_value=.29 if oak or wool else .16
        z=noise
        if stone:
            z=node('TexNoise',-691,-62,'Fine aggregate')
            z.inputs['Scale'].default_value=138.2;z.inputs['Detail'].default_value=2.21
            link(v.outputs['Position'],z.inputs[0])
            tex=node('MixRGB',-206,311,'Mineral grains')
            tex.blend_type='MULTIPLY';tex.inputs[0].default_value=.228
            link(ramp.outputs[0],tex.inputs[1]);link(z.outputs[0],tex.inputs[2]);link(tex.outputs[0],bs.inputs['Base Color'])
        link(z.outputs[0],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.86 if wool else .312 if metal else .453 if oak else .636
        if wool:bs.inputs['Sheen Weight'].default_value=.245
        if metal:bs.inputs['Metallic'].default_value=.882
        if key in ('uFloor','uWalnut','uWalnut2'):
            bs.inputs['Roughness'].default_value=.369
            bs.inputs['Coat Weight'].default_value=.183
            bs.inputs['Coat Roughness'].default_value=.245
def mass(f,poly,z,Z,m=C,n='Slab'):
    if poly.is_empty or poly.area<.000001 or Z-z<.0001:return
    if poly.geom_type!='Polygon':
        for p in getattr(poly,'geoms',()):mass(f,p,z,Z,m,n)
    elif poly.interiors:mass(f,constrained_delaunay_triangles(poly),z,Z,m,n)
    else:f.poly(n,list(orient(poly,sign=1).exterior.coords)[:-1],z,Z,m)
def slab(f,points,holes,z,Z,m=C,n='Slab'):
    poly=Polygon(points) if isinstance(points,(list,tuple))else points
    for void in holes:
        q=Polygon(void) if isinstance(void,(list,tuple))else void
        poly=poly.difference(q)
    mass(f,poly,z,Z,m,n)
def cam(f,i,title,eye,tgt,lens=22.,shift=.0,ratio=None,ev=None):
    f.cam(i,title,eye,tgt,lens)
    if shift:cap.CAMERAS[i]['shift']=shift
    if ratio:cap.CAMERAS[i]['ratio']=ratio
    if ev:cap.CAMERAS[i]['ev']=ev
def path(f,title,pts):
    # Every supplied z is a walking surface level.
    f.walk(title,pts)
def plate(q,title,w=1.482,s=.119,base=I,text=P,h=.348,z=1.661):
    q.b('Letter rail',0,-.036,z,w,.048,h,base,.007)
    q.txt(title,0,-.065,z,s,text)
def door(f,w=1.716,h=2.357,opened=True,auto=False,finish=B,glass=True,marks=True):
    frame(f,0,0,h*.5,w+.153,.169,h+.134,.078,finish,.005,bottom=False)
    if auto:f.b('Sliding gear',0,0,h+.143,2*w+.061,.273,.162,finish,.006)
    for s in (-1,1):
        t=w/2
        q=f.at(s*(w-.057 if opened and auto else w/2),.132 if auto else .0,-s*1.543 if opened and not auto else 0)
        x=-s*(t/2)
        frame(q,x,0,h*.5,t-.007,.061,h-.016,.059,finish,.004)
        if glass:
            q.b('Laminated glass',x,0,h/2,t-.093,.019,h-.116,GL)
            if marks:
                for j in range(7):
                    q.b('Dots',x+(j-3)*(t-.194)/6,-.013,1.493,.026,.014,.029,'uPaper')
        else:q.b('Solid leaf',x,0,h*.5,t-.064,.045,h-.099,finish,.004)
        if auto:
            q.b('Foot',x,0,.119,t-.041,.067,.156,finish)
            continue
        for k in(-1,1):
            u=x-s*(t*.5-.116)
            q.rod('Pull',(u,.109*k,.934),(u,.109*k,1.375),.019,J)
            for z in(.967,1.34):q.rod('Return',(u,.027*k,z),(u,.115*k,z),.016,J)
            q.b('Kick strip',x,.036*k,.112,t-.064,.021,.171,J)
def shopfront(f,width,h,opens=(),m=B,pitch=1.438,sill=.088,top=.143,marks=True):
    last=-width*.5
    def patch(x,X,lo=.0):
        if X-x<.061:return
        n=max(1,round((X-x)/pitch));a=(X-x)/n
        ht=h-lo-sill-top
        for j in range(n):
            u=x+(j+.5)*a
            f.b('Clear laminate',u,.0,lo+sill+ht/2,a-.012,.026,ht,GL)
            f.b('Mullion',u-a/2,.0,lo+(h-lo)/2,.046,.117,h-lo,m)
            if not lo and marks:
                for k in range(6):f.b('Frit',u+(k-2.5)*(a-.117)/6,.023,1.442,.051,.003,.028,P)
        f.b('Sole rail',(x+X)*.5,0,lo+sill*.5,X-x,.12,sill,m)
        f.b('Head',(x+X)*.5,0,h-top/2,X-x,.131,top,m)
        f.b('Jamb',X,0,(h+lo)/2,.062,.119,h-lo,m)
    for x,w,H in sorted(opens):
        patch(last,x-w/2-.061)
        if h-H>.383:patch(x-w/2,x+w/2,H+.068)
        else:f.b('Head',x,0,(H+h)*.5,w+.111,.132,h-H,m)
        last=x+w/2+.061
    patch(last,width/2)
def guard(q,w,h=1.119,m='uCast',glass=False):
    if glass:
        n=max(1,round(w/1.492));pitch=w/n
        for i in range(n):
            q.b('Laminated guard',(i-(n-1)*.5)*pitch,0,.5*h,pitch-.015,.027,h,GL)
        q.b('Channel',0,0,.063,w,.131,.139,m)
        q.b('Cap',0,0,h,w,.081,.056,J,.006)
    else:
        q.b('Cast parapet',0,.0,h*.5,w,.246,h,m,.006)
        q.b('Oak cap',0,0,h+.031,w,.253,.062,'uBurnt',.005)
        q.b('Shadow gap',0,-.124,.088,w,.013,.053,'uJoint')
def screenwall(f,w,h,lo=.0,mt=C,pitch=2.393,ties=True,depth=.16):
    n=max(1,round(w/pitch)); dx=w/n
    m=max(1,round((h-lo)/3.761)); dz=(h-lo)/m
    f.b('Joint',0,depth*.5,(lo+h)*.5,w,depth-.018,h-lo,'uJoint')
    for i in range(n):
        x=(i-(n-1)*.5)*dx
        for j in range(m):
            z=lo+(j+.5)*dz
            f.b('Shuttering',x,0,z,dx-.009,.073,dz-.011,mt,.003)
            if ties:
                for k in(-1,1):
                    for s in(-1,1):
                        u=x+.349*k*dx
                        f.rod('Tie hole',(u,-.033,z+s*.304*dz),(u,-.042,z+s*.304*dz),.021,'uSawn',8)
def boarding(q,w,d,z,m=M,p=.239):
    n=max(1,round(d/p));pitch=d/n
    q.b('Acoustic felt',0,0,z+.084,w,d,.122,'uBurnt')
    for j in range(n):
        q.b('Acoustic panel',0,(j-(n-1)*.5)*pitch,z,w,pitch-.008,.064,m)
def plank(f,w,d,m='uWalnut',m2='uWalnut2',pitch=.187):
    n=max(1,round(d/pitch));dy=d/n
    r=Random(1976)
    for i in range(n):
        a=-w/2
        while a<w/2:
            b=min(a+r.uniform(1.418,2.353),w/2)
            f.b('Plank',(a+b)*.5,(i-(n-1)*.5)*dy,.008,b-a-.002,dy-.002,.016,r.choice([m,m,m2]))
            a=b
def pendant(f,w,h,d=.438,m='uBlack',lit='uLED',z=.0):
    for s in(-1,1):
        f.col('Suspension',s*.369*w,0,z+h,.007,d,m,6)
    f.b('Linear pendant',0,0,z+h-d/2,w,.077,.096,m,.006)
    f.b('Lens',0,0,z+h-d/2-.047,w-.023,.061,.024,lit,.005)
def utilities(f,w,d,h,m='uPowder',wide=True):
    # Exposed acoustic rafts, sprinkler main, trunking and open cable basket.
    for s in(-1,1):
        f.b('I-beam',0,s*d*.476,h-.218,w,.148,.436,'uPaper')
        f.b('Foot',0,s*d*.476,h-.42,w,.314,.047,'uPaper')
        f.b('Deck',0,s*d*.476,h-.032,w,.281,.057,'uPaper')
    for i in range(max(1,round(w/2.11))):
        x=-w*.5+(i+.5)*w/max(1,round(w/2.11))
        f.b('Purlin',x,0,h-.184,.115,d-.241,.367,'uPowder')
        f.b('Flange',x,0,h-.371,.265,d-.241,.052,'uPaper')
    a=.146*d
    f.rod('Duct',(-w/2,a,h-.673),(w/2,a,h-.673),.217,'uChrome',16)
    for i in range(max(1,round(w/1.331))):
        x=-w*.5+(i+.5)*w/max(1,round(w/1.331))
        f.rod('Coupler',(x-.037,a,h-.673),(x+.037,a,h-.673),.229,'uSteelBlue',14)
        if i%2:
            f.b('Strap',x,a,h-.553,.061,.029,.706,B)
            f.b('Bracket',x,a,h-.901,.122,.681,.037,B)
    for j in range(3):
        y=-(.13*d+.123*j)
        f.rod('Main',(-w*.5,y,h-.56),(w*.5,y,h-.56),.038,'uPaper',8)
    y=-.312*d
    for s in(-1,1):f.b('Tray',0,y+.213*s,h-.677,w,.049,.089,m)
    for i in range(int(w/.173)):f.b('Rung',-w*.5+.173*i,y,h-.714,.029,.399,.037,m)
    for j in(-1,1):pendant(f.at(0,.351*j*d),w-.671,h-.531,.611)
def chair(m):
    with g.prototype('East | chair '+m):
        # Curved moulded back and seat lip, with splayed powder-coated legs.
        for s in(-1,1):
            for k in(-1,1):
                O.rod('Leg',(s*.226,k*.222,.014),(s*.178,k*.151,.452),.016,B,8,.022)
                O.col('Foot',s*.226,k*.222,.019,.019,.033,B,7)
            O.rod('Rear upright',(s*.188,.179,.422),(s*.184,.25,.763),.014,B,7)
        O.b('Cushion',0,0,.452,.466,.452,.061,m,.022)
        for z,h,r,k in ((.688,.289,.247,m),(.817,.022,.258,m)):
            pts=[(x*.226,r-.067*x*x) for x in [i/8 for i in range(-8,9)]]
            O.poly('Back',pts+[(x,y+.046)for x,y in pts[::-1]],z-h*.5,z+h*.5,k,.008)
def table_kit():
    for m in (B,'uOlive','uMaple','uBaltic','uHeather','uSaffron','uSangria'):
        chair(m)
    with g.prototype('East | cafe round'):
        O.col('Table',0,0,.744,.593,.055,'uBurnt',32)
        O.col('Surface',0,0,.774,.591,.016,'uEbony',32)
        O.col('Post',0,0,.374,.066,.742,'uSteel',16)
        O.col('Base',0,0,.024,.356,.048,B,20)
    with g.prototype('East | cafe cup'):
        O.col('Saucer',0,0,.009,.092,.017,'uDry',20)
        O.col('Cup',0,0,.054,.043,.089,P,21,.067)
        O.col('Latte',0,0,.099,.059,.003,'uMalt',21)
        O.col('Foam',0,0,.102,.036,.002,'uMilk',18)
        O.path('Handle',[(.05,.0,.039),(.087,0,.055),(.091,0,.086),(.052,0,.094)],.007,P,6)
    with g.prototype('East | book'):
        O.b('Notebook',0,0,.014,.227,.297,.029,'uDry',.003)
        for i in(.002,.031):O.b('Cover',0,0,i,.234,.305,.004,'uGreen')
        O.rod('Pencil',(.152,-.116,.008),(.143,.081,.008),.007,'uSaffron')
    with g.prototype('East | laptop'):
        O.b('Keyboard',0,0,.014,.362,.219,.029,'uPowder',.008)
        O.b('Touchpad',0,-.064,.031,.113,.068,.011,'uSteelBlue')
        for k in range(5):O.b('Keys',0,-.009+.022*k,.03,.329,.018,.007,B)
        for y,v in((.108,'uSteel'),(.098,'tCivic')):
            O.tilt('Display',(-.168,.14),(.168,.14),y,.016,.241,v)
        O.b('Display',-.017,.086,.134,.21,.011,.143,'uPaper')
        for j in range(5):O.b('Type',-.052,.077,.173-j*.013,.125,.006,.004,'uSteelBlue')
def cafe(f,k=0,c=(B,'uMaple','uOlive')):
    f.ins('East | cafe round',.0,.0)
    n=3+(k%2)
    for i in range(n):
        a=tau*i/n+.751*k+.118*sin(i*3+jitter(k))
        f.ins('East | chair '+c[(i+k)%len(c)],.839*cos(a),.839*sin(a),.0,a-T)
    if not k%3:f.ins('East | cafe cup',.212,-.261,.781)
    if k%5==1:f.ins('East | laptop',.063,.037,.785,.189)
def jitter(k):return sin(k*2.681)
def desk(f,w=1.517,d=.747,m='uPaper',h=.759):
    f.b('Desktop',0,0,h-.023,w,d,.047,m,.009)
    f.b('Subframe',0,0,h-.1,w-.211,.078,.066,B)
    for i in(-1,1):
        x=i*(w*.5-.105)
        f.b('Beam',x,0,h-.098,.08,d-.08,.088,'uSteel')
        f.b('Post',x,0,.361,.097,.083,.682,'uSteel')
        f.b('Foot',x,0,.041,.068,d-.058,.075,'uSteel')
        for j in(-1,1):f.col('Leveller',x,j*(d/2-.068),.012,.024,.025,B,7)
def elevator(f,no,z=1):
    f.b('Lift',0,.057,1.159,2.103,.161,2.317,'uSteel')
    for j in(-1,1):f.b('Doors',.428*j,-.041,1.083,.849,.06,2.171,J)
    f.b('Floor beacon',0,-.049,2.316,.353,.071,.188,B)
    f.txt(str(z),0,-.091,2.316,.115)
    f.b('Caller',1.23,-.079,1.212,.147,.083,.344,J)
    f.b('Up',1.23,-.126,1.277,.049,.021,.041,'uLED')
    f.b('Down',1.23,-.126,1.132,.049,.021,.041,'uGreen')
    f.txt(no,-1.217,-.089,2.089,.146,B)
def kit():
    g.group('20 Public furniture')
    academic();table_kit()
