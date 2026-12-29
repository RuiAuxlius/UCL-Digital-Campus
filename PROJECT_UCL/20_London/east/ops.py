"""One Pool Street. OPS GF scaled from LDS ground plan. Q.x points
leftwards and Q.y down on published plan. E and W orient the wings.
"""
from east_parts import *
import pool as old
PERIM=next(k['xy'] for k in json.loads((old.ROOT/'ways.json').read_text())if k['id']==964277508)
def angle(a,b):return atan2(b[1]-a[1],b[0]-a[0])
wa=angle(PERIM[27],PERIM[26]);ea=angle(*PERIM[6:8])
Q=Room(*PERIM[0],wa-T)
W=Room(*PERIM[0],wa).at(21.27,6.884)
E=Room(*PERIM[6],ea).at(19.42,-7.361)
ENTRY=Room(*old.midpoint(*PERIM[3:5]),angle(PERIM[4],PERIM[3]))
def cv(a,b,x,y,z=0):
    return (*b.un(*a.xy(x,y)),a.z+z-b.z)
def at(a,b,x=0,y=0,z=0,ang=0):
    return Room(*b.un(*a.xy(x,y)),a.a-b.a+ang,a.z+z-b.z)
def plan(a,b,pts):return [b.un(*a.xy(x,y))for x,y in pts]
BAY=Polygon([Q.un(*u) for u in PERIM]).buffer(-.123,join_style=2)
G,H,A,R,S=.094,4.427,8.478,12.59,16.003
G0=Q.at(z=G)
SH='51 One Pool Street / '
LEVEL=(G,H,A,R,S)
PAL=dict(opLamp='dfe8eb',opScarlet='da2543',opSea='02c19b',opIndigo='1837a2',
         opHoney='ffac24',opRose='e487af',opPeach='ed6952',opViolet='7c4dba',
         opWine='822c3c',opRed='bc3140',opRed2='902435',opDark='512332',opInk='17171c',
         opPew='537486',opWarm='b0815d',opCork='6d645e',opSage='b0bc64')
PALETTE=PAL
# The lower-ground short flight is at the back of the atrium. Only this
# portion of the campus mesh is undercut, retaining the general site grade.
LG=rect(-31.64,18.964,-27.061,31.192)
VOID=rect(-21.442,-.027,-12.641,10.063)
ST=rect(-28.844,10.912,-23.228,17.122)
CIN=rect(-27.928,18.273,-13.238,34.827)
CORE=rect(-2.229,-4.759,2.229,.118)
def prepare():
    if getattr(old,'added_002',False):return
    old.added_002=True
    old.north=lambda f,L:None
    old.mesh=g.mesh
    # Replace only the parts of the envelope through which the new rooms pass.
    block=old.F.b
    solid=old.F.prism
    def wall(f,n,x,t,z,w,d,h,m,b=0,r=0):
        if n=='Curtain wall':m='uAtriumPane'
        if hypot(f.x-ENTRY.x,f.y-ENTRY.y)<.005 and z<3.1 and n in ('Sill band','Curtain wall','Glazing upright'):return
        if n=='Lower mullion':return
        if z<old.TRANSFER+old.PITCH and n in ('Room glazing','Common room light','End bay'):
            if abs(W.un(f.x,f.y)[0])<22.5 and abs(W.un(f.x,f.y)[1])<6.45:m='uAtriumPane'
        block(f,n,x,t,z,w,d,h,m,b,r)
    def plate(f,n,pts,z,Z,m):
        if n=='Perimeter of transfer storey':return
        if hypot(f.x-W.x,f.y-W.y)<.006:
            if n=='Dark continuous envelope':z+=old.PITCH
            if 15.32<z<16.02:
                slab(W,[(x,-t)for x,t in pts],[CORE],z,Z,m,n)
                return
        solid(f,n,pts,z,Z,m)
    old.F.b=wall;old.F.prism=plate
    old.landscape=lambda a,b:None
    # Excavate under the short flight in the walk surface of the old site.
    import riverside
    lo,bot,hi,top=Polygon([Q.xy(x,y)for x,y in LG.exterior.coords]).bounds
    cap.excavate(riverside.W,(lo-.04,bot-.04,-.867,hi+.04,top+.04,.052))
def omit(group,name,mat,centre,size):
    return group.startswith(old.P) and name in ('Floor plate','Opaque ground return','Teaching core','Ground plate')
def slot(q,a,b,m=C,h=1.074):
    f,w=edge(q,a,b)
    f.b('Flat bar',0,0,h,w,.077,.067,B,.005)
    f.b('Base',0,0,.03,w,.069,.069,B)
    k=round(w/.109)
    for j in range(k+1):
        u=w*(j/k-.5)
        f.b('Steel picket',u,0,h/2,.016,.044,h,B)
    f.b('Shoe',0,0,-.212,w,.179,.431,m)
def structure():
    g.group(SH+'00 Structure')
    slab(Q,BAY,[LG],-.093,G,'opCork','Floor bricks')
    slab(Q,LG,[],-.881,G-.648,'uFloor','Lower ground')
    for j,z in enumerate((H,A,R)):
        holes=[ST,VOID]+([CIN] if z==A else [])
        slab(Q,BAY,holes,z-.247,z-.057,'uCast','Exposed flat slab')
        slab(Q,BAY,holes,z-.057,z,('uCoal','uSteel','uSawn')[j],'Floor')
        q=Q.at(z=z)
        pts=list(VOID.exterior.coords)
        for p,b in zip(pts,pts[1:]):slot(q,p,b)
        for x,y in ((-12.642,-.027),(-12.642,10.059),(-21.444,-.027),(-21.444,10.059)):
            Q.col('Cast column',x,y,z-2.15,.357,4.295,C,28)
        for i in range(3):
            for x,y in ((-2.796,9.844+i*7.691),(-10.139,12.11+i*8.117),(-22.047,19.371+i*6.883)):
                if z==H or not CIN.contains(rect(x-.01,y-.01,x+.01,y+.01)):
                    Q.col('Perimeter column',x,y,z-2.168,.281,4.337,C)
        for x in(-19.583,-12.38,-5.139,2.139,9.07,16.139):
            if x==-5.139 and z>H:continue
            for y in (-11.695,-4.327,4.918):
                E.col('Perimeter column',x,y,z-2.121,.282,4.242,C)
    # Glazed roof over the ground reception.  Rib sections have shallow pitched caps.
    f=Q.at(-17.041,5.019,z=R)
    for i in range(7):
        for j in range(5):
            p=f.at((i-3)*1.256,(j-2)*2.018)
            p.b('Skylight',0,0,.117,1.254,2.017,.031,'uVeil')
            p.b('Cap',0,-1.008,.142,1.333,.071,.084,B)
            p.b('Tee',-.627,0,.066,.067,2.041,.203,J)
            p.b('Glazing seal',-.628,0,.151,.091,2.039,.079,B)
    for j in range(-2,4):
        f.b('Rafter',0,j*2.015-1.008,-.118,8.879,.151,.427,'uPowder')
    for s in (-1,1):f.light('OPS | rooflight',2.14*s,.0,-.429,718.,3.911,8.134,c=(.826,.901,1.))
    # Shallow entrance floor joints in herring-solid brickwork.
    f=Q.at(z=G)
    for j in range(90):
        y=-1.81+j*.155
        f.b('Clay joints',-17.234,y,.002,13.273,.006,.005,'uSmoke')
        for i in range(22):f.b('Stagger',-23.613+i*.591+.299*(j%2),y+.074,.002,.005,.151,.005,'uSmoke')
    p=Q.at(-29.356,18.963,z=G)
    p.wall(-2.334,2.385,0,0,3.922,D,[(.0,1.958,2.613)])
    p.wall(-2.334,2.385,12.362,-.648,3.862,'uMilk')
    for s in (-1,1):
        p.b('Lobby side',2.313*s,6.132,1.661,.128,12.461,4.782,D)
        p.b('Side of stair',1.025*s,.843,1.175,.147,1.697,3.797,'uDry')
        p.rod('Return',(.868*s,-.121,.936),(.868*s,1.393,.289),.033,J)
        p.rod('Return',(.868*s,1.393,.289),(.868*s,1.663,.289),.033,J)
        for i in range(3):
            y=i*.577
            p.rod('Fixing',(.868*s,y,.887-y*.409),(.988*s,y,.806-y*.409),.021,J)
    for i in range(4):
        p.b('Step',.0,.17+i*.34,-.161*i-.416-i*(-.081),1.966,.34,.832-.162*i,'uSmoke')
        p.b('Step strip',.0,i*.34+.311,-.162*i,1.909,.053,.015,P)
    p.b('Soffit',.0,6.192,2.721,4.673,12.442,.214,'uDry')
    for y in (1.427,4.262,7.128,10.165):
        p.col('Recessed light',.0,y,2.593,.083,.039,'uLED')
    for s in (-1,1):
        for i in range(3):
            a=p.at(2.184*s,3.133+3.247*i,-s*T,z=-.648)
            door(a,1.451,2.196,False,False,M,False)
            plate(a.at(1.041,-.029),('Studio','Workshop','Store')[i],.415,.058,B,h=.289)
    p.light('Pool Street | lobby',.0,5.819,2.412,187.,2.828,8.19)
    cam(p,70,'Lower ground • four steps',(-.473,3.472,.861),(.0,-1.11,1.591),19.3)
def build():
    structure()
    import ops_hall,ops_studio,ops_home
    for m in (ops_hall,ops_studio,ops_home):m.build()
def apply_materials():
    import bpy,finishes
    for n,c in PAL.items():
        m=bpy.data.materials.get(n)
        if not m or not m.node_tree:continue
        tree=m.node_tree;bs=tree.nodes.get('Principled BSDF')
        if not bs:continue
        col=finishes.rgb(c)
        bs.inputs['Base Color'].default_value=col
        bs.inputs['Roughness'].default_value=.594
        if n in ('opInk','opDark','opWine','opRed','opRed2','opPew','opCork'):
            bs.inputs['Sheen Weight'].default_value=.289 if n!='opCork'else 0.
            noise=tree.nodes.new('ShaderNodeTexNoise');noise.location=(-543,215);noise.inputs['Scale'].default_value=169 if n!='opCork'else 59.
            p=tree.nodes.new('ShaderNodeNewGeometry');p.location=(-809,178)
            tree.links.new(p.outputs['Position'],noise.inputs[0]);r=tree.nodes.new('ShaderNodeValToRGB');r.location=(-267,216)
            for e,k in zip(r.color_ramp.elements,(.64,1.34)):e.color=tuple(min(1.,u*k)for u in col[:3])+(1.,)
            tree.links.new(noise.outputs[0],r.inputs[0]);tree.links.new(r.outputs[0],bs.inputs['Base Color'])
            z=tree.nodes.new('ShaderNodeBump');z.location=(-83,-184)
            z.inputs['Distance'].default_value=.0019;z.inputs['Strength'].default_value=.154
            tree.links.new(noise.outputs[0],z.inputs['Height']);tree.links.new(z.outputs[0],bs.inputs['Normal'])
        elif n not in ('opWarm','opSage'):
            bs.inputs['Roughness'].default_value=.297;bs.inputs['Coat Weight'].default_value=.448
