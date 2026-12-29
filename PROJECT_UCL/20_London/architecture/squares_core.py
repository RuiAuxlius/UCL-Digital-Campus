"""Registered geometry and street-level components shared by the three garden squares."""
from queen_support import *
from queen_garden import prototypes as foundry, fence
from shapely.geometry import Point,LineString,MultiPolygon
from shapely.ops import unary_union,nearest_points
from shapely.geometry.polygon import orient
from random import Random
import json
W={a['id']:a for a in json.load(open(ROOT.parent/'19_Campus'/'geo'/'ways.json'))}
N=json.load(open(ROOT.parent/'19_Campus'/'geo'/'points.json'))
F=Frame()
def shape(i):return Polygon(W[i]['xy']).buffer(0)
def edge(a,b):
    (x,y),(u,v)=a,b
    return Frame(x,y,0,atan2(v-y,u-x)),hypot(u-x,v-y)
def path(id):return W[id]['xy']
def surface(p,b,t,m,n):extrude(F,n,p,b,t,m)
def xy(seq,h=.113):return [(x,y,h)for x,y in seq]
def walk(n,seq,h=.113):
    pts=[]
    for a in seq:
        q=tuple(a) if len(a)==3 else (*a,h)
        if pts and hypot(q[0]-pts[-1][0],q[1]-pts[-1][1])<.1:continue
        pts.append(q)
    F.walk(n,pts)
def groundstrip(a,b,w,top=.112,m='qsSand',n='Path'):
    t,L=edge(a,b)
    t.b(L*.5,0,top-.144,L+.023,w,.288,m,n)
def flattext(f,x,y,z,label,h,mat='qsWhite'):
    f.text(label,x,y,z,h,mat,angle=0)
def plant(f,x,y,z,height=1.,m='qsLeaf'):
    f.c(x,y,z+.226*height,.174*height,.448*height,'qsRust','Planter',12,.245*height)
    f.c(x,y,z+.429*height,.257*height,.072*height,'qsRust','Rim',12)
    f.c(x,y,z+.463*height,.225*height,.009*height,'oakDark','Compost',12)
    for j in range(17):
        a=j*2.409;r=(.209+.02*(j%7))*height
        f.rod((x,y,z+.457*height),(x+r*cos(a),y+r*sin(a),z+(.646+.051*(j%9))*height),.037*height,m if j%3 else'qsMoss','Leaf',5,.002)
def fixtures_library():
    foundry()
    q=Frame()
    with g.prototype('SQ | table'):
        q.c(0,0,.433,.056,.614,'qsInk','Iron post',8)
        q.c(0,0,.077,.263,.116,'qsInk','Iron foot',16,.106)
        q.c(0,0,.734,.374,.053,'oakLight','Cafe table',20)
        q.c(0,0,.761,.112,.013,'qsLime','Saucer',12)
        q.c(0,0,.805,.047,.082,'qsWhite','Cup',10,.069)
        q.c(0,0,.848,.057,.009,'oakDark','Coffee',10)
        for a in(-.309,pi+.151):
            f=q.sub(.598*cos(a),.598*sin(a),0,a+pi/2)
            for v in(-1,1):
                for k in(-1,1):f.rod((v*.219,k*.252,0),(v*.165,k*.184,.442),.019,'qsDark','Chair leg',6)
                f.rod((v*.181,-.182,.419),(v*.197,-.263,.789),.015,'qsInk','Back',6)
            for j in range(5):f.b(0,-.163+.081*j,.456,.43,.073,.024,'oakMid','Seat')
            for j in range(3):f.b(0,-.193-.026*j,.562+.104*j,.426,.044,.089,'oakMid','Back')
    with g.prototype('SQ | litter bin'):
        q.c(0,0,.488,.299,.924,'qsInk','Bin',12)
        for h in(.11,.704,.903):q.c(0,0,h,.311,.032,'qsGold','Band',12)
        q.c(0,0,.973,.309,.108,'qsDark','Top',12,.147)
        for j in range(4):
            a=q.sub(a=j*pi*.5)
            a.b(0,-.299,.812,.279,.029,.154,'qsLead','Opening')
    for j in range(3):
        with g.prototype('SQ | border %d'%j):
            r=Random(229+j)
            for i in range(26):
                u,v=r.uniform(-.649,.649),r.uniform(-.435,.435)
                h=r.uniform(.211,.388)
                q.c(u,v,h*.5,.009,h,'qsMoss','Stem',5)
                for k in range(5):
                    a=k*2.399+i
                    q.rod((u,v,h*.374),(u+.138*cos(a),v+.138*sin(a),h-.023*k),.056,
                        ('qsLeaf','qsMoss','sqHolly')[(k+i)%3],'Pointed leaf',4,.001)
                if i%2==1:
                    for t in range(4):
                        a=t*pi/2
                        g.sphere('Petal',(u+.038*cos(a),v+.038*sin(a),h+.02),(.047,.041,.03),('qsOrange','qsWhite','qsRed')[j],5,3)
                    q.bulb(u,v,h+.031,.036,'qsGold','Pollen',5)
    with g.prototype('SQ | briar'):
        r=Random(928)
        for i in range(10):
            h=r.uniform(.366,.829);u=r.uniform(-.672,.672);v=r.uniform(-.384,.384)
            q.rod((u*.377,v*.442,.026),(u,v,h),.025,'oakDark','Stem',5,.013)
            g.sphere('Briar',(u,v,h),(.445,.364,.308),('sqHolly','sqLichen','qsLeaf')[i%3],7,4)
            for t in range(17):
                a=t*2.4;v1=v+.318*cos(a);u1=u+.363*sin(a)
                q.rod((u1,v1,h),(u1+.081*cos(a),v1+.084*sin(a),h+.091),.056,'qsMoss' if t%3 else 'sqHolly','Leaf',4,.003)
def stone(f,x,y,z,w,h,t,m='qsLime',n='String'):
    f.b(x,y,z,w,t,h,m,n)
def bust(x,y,a,height,label,female=False):
    # Generic small-scale sculptural reliefs; no portrait or scan data.
    q=F.sub(x,y,.093,a)
    for k,b,h,w,d in ((0,0,.113,.988,.927),(1,.113,.124,.734,.686),(2,.237,.94,.649,.581),(3,1.177,.104,.722,.613)):
        q.b(0,0,b+h/2,w,d,h,'qsLead' if female else'qsSand','Memorial pedestal',r=.011)
    q.b(0,-.302,.775,.498,.021,.418,'sqBronze','Dedication')
    q.text(label,0,-.319,.811,.032,'qsGold')
    a=q.sub(z=1.287)
    g.sphere('Sculpture · shoulders',a.p(0,.015,.153),(.345,.166,.171),'sqBronze',14,8)
    a.c(0,0,.286,.107,.216,'sqBronze','Neck',12)
    g.sphere('Head',a.p(0,.0,.538),(.139,.141,.191),'sqBronze',14,9)
    a.rod((0,-.103,.581),(0,-.18,.52),.028,'sqBronze','Relief',6,.021)
    if female:
        a.c(0,.015,.712,.169,.077,'qsTeal','Form',9,.109)
    else:
        a.c(0,-.103,.361,.061,.242,'sqBronze','Beard',10,.13)
        for j in range(14):
            a0=-.625+4.321*j/13
            a.bulb(.117*cos(a0),.116*sin(a0),.47+.021*(j%3),.046,'sqBronze','Casting',7)
def garden_mat():
    import bpy
    for name,mul,rough in [('sqBronze',.819,.447),('sqWater',.093,.086),('sqChrome',.788,.172)]:
        m=bpy.data.materials.get(name)
        if not m or not m.node_tree:continue
        s=m.node_tree.nodes.get('Principled BSDF')
        if s:s.inputs['Metallic'].default_value=mul;s.inputs['Roughness'].default_value=rough
        if name=='sqWater' and s:s.inputs['Transmission Weight'].default_value=.29;s.inputs['IOR'].default_value=1.333

def stonework():
    """Brick and Bath stone courses turn the corners of each block."""
    import bpy,finishes
    for key in ('sqBath','sqDeepBath','sqBathOld','sqBathLight','sqStock','sqSoot','sqOchre','sqRusset'):
        mat=bpy.data.materials.get(key)
        if not mat or not mat.node_tree:continue
        nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
        if not bs or nt.nodes.get('GS • grain'):continue
        def n(k,x,y,name):
            a=nt.nodes.new('ShaderNode'+k);a.name=a.label=name;a.location=x,y;return a
        def bind(src,out):nt.links.new(src,out)
        brick=key in ('sqStock','sqSoot','sqOchre','sqRusset')
        pos=n('NewGeometry',-1512,86,'GS • grain')
        pt=pos.outputs['Position']
        v=n('SeparateXYZ',-1266,106,'Local position');bind(pt,v.inputs[0])
        norm=n('SeparateXYZ',-1266,361,'Wall vector');bind(pos.outputs['Normal'],norm.inputs[0])
        a=n('Math',-1093,463,'Across the terrace');a.operation='ABSOLUTE';bind(norm.outputs[0],a.inputs[0])
        m=n('MixRGB',-859,414,'Axis');bind(a.outputs[0],m.inputs[0]);bind(v.outputs[0],m.inputs[1]);bind(v.outputs[1],m.inputs[2])
        C=n('CombineXYZ',-638,421,'Courses');bind(m.outputs[0],C.inputs[0]);bind(v.outputs[2],C.inputs[1])
        wall=n('TexBrick',-406,581,'Yellow London stock' if brick else 'Ashlar')
        bind(C.outputs[0],wall.inputs[0]);wall.offset=.5;wall.offset_frequency=2
        for j,t in [('Scale',1.),('Mortar Size',.0048 if brick else .0032),('Mortar Smooth',.25),('Brick Width',.224 if brick else .636),('Row Height',.075 if brick else .321)]:
            wall.inputs[j].default_value=t
        rgb=finishes.rgb(finishes.PALETTE[key])
        for i,val in enumerate((.59,1.377,1.098)if brick else (.913,1.069,.694),1):
            wall.inputs[i].default_value=tuple(min(1.,v*val)for v in rgb[:3])+(1.,)
        vec=n('VectorMath',-1201,-122,'Downward streaks');vec.operation='MULTIPLY';bind(pt,vec.inputs[0]);vec.inputs[1].default_value=(1.424,1.424,.413)
        grime=n('TexNoise',-982,-131,'Soot and efflorescence');bind(vec.outputs[0],grime.inputs[0])
        grime.inputs['Scale'].default_value=1.147;grime.inputs['Detail'].default_value=6.
        mix=n('MixRGB',-146,442,'Stone weathering');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.492
        bind(wall.outputs[0],mix.inputs[1]);bind(grime.outputs[0],mix.inputs[2]);bind(mix.outputs[0],bs.inputs['Base Color'])
        micro=n('TexNoise',-635,-453,'Grain');bind(pt,micro.inputs[0]);micro.inputs['Scale'].default_value=96.;micro.inputs['Detail'].default_value=4.12
        b=n('Bump',-377,-376,'Pores');bind(micro.outputs[0],b.inputs['Height']);b.inputs['Distance'].default_value=.0015;b.inputs['Strength'].default_value=.413
        q=n('Bump',-158,-56,'Tooled joint');q.invert=True;bind(wall.outputs[1],q.inputs['Height']);bind(b.outputs[0],q.inputs['Normal'])
        q.inputs['Strength'].default_value=.671;q.inputs['Distance'].default_value=.00617
        bind(q.outputs[0],bs.inputs['Normal']);bs.inputs['Roughness'].default_value=.69

