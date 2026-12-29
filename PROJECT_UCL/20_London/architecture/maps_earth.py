"""North Junction, ASCR, covered walk and teaching wing of the Kathleen
Lonsdale Building. Load after maps_faculty. All earlier modules are read-only.
See ../research/maps_earth.md for the plan sources and limits of this model.
"""
from maps_parts import *
from north_parts import doorway,edge
import north_klb as k
from math import atan2,hypot
EXCLUDE={847930398}
PALETTE={
    'erGranite':'646268','erFossil':'ba724e','erStone':'e1c395','erAmethyst':'815d8f','erDeep':'235a5d',
    'erCordovan':'8e392c','erSpring':'68745a','erMustard':'d6ad53','erOrt':'875c47',
    'erPaper':'f5efdf','erPewter':'423d39','erHemp':'a69673','erChestnut':'734127',
    'erAsh':'e0bf8f','erSmoke':'c3b9ab','erJuniper':'194d46','erGrain':'eee0b8',
    'erTeal':'23818b','erPetrol':'185067','erTerra':'964b36','erMineral':'3c7479',
    'erFrost':'d0ebe2','erObsidian':'403739','erHaze':'9a8578','erBrass':'bd9754',
    'erCarpet':'6e7378','erSlate':'4d5b61','erCitrine':'db853b','erSodalite':'305591',
    'erChalk':'f2eede','erSteel':'848885','erSienna':'ab6748','erWine':'782940'
}
HALL=k.GROUP+'15 Housman Room / ASCR'
LINK=k.GROUP+'16 North Junction and covered walk'
KLB=k.GROUP+'17 East teaching range'
ROCK=k.GROUP+'18 G01 Rock Room'
STUDY=k.GROUP+'19 G25 Natural Sciences'
LAB=k.GROUP+'20 Room 126 / Teaching Laboratory 1'
G=.704;U=1.956;LG=k.G;UP=k.UP
H=Room(-55.364,23.014,pi)
B=Room(-55.212,25.647,pi)
K=Room(k.K.x,k.K.y,k.K.a)
E=K.at(z=LG);L=K.at(z=UP)
JOINT=-19.858
P1=B.xy(5.68,0)
P2=K.xy(JOINT,17.599)
C=Room(*P1,atan2(P2[1]-P1[1],P2[0]-P1[0]))
CL=hypot(P2[0]-P1[0],P2[1]-P1[1])
W='erChalk';BR='erBrass';RED='erCordovan';ASH='erAsh';WO='erChestnut';GREEN='erJuniper'
S='erSlate';INK='erPewter';IRON='erSteel';MOSS='erSpring';FLOOR='erCarpet';PAPER='erPaper'
SILL='erSmoke';BLUE='erPetrol';GLOW='mpGlow';PANE='clearPane'
def floor_at(x):return 1.852+(LG-1.852)*min(1.,max(0.,x/CL))
def globalwalk(title,points):cap.route(title,[(x,y,z+1.62)for x,y,z in points])
def group(n):g.group(n)
def shot(q,i,name,a,b,l=22.414,ev=-.163):
    cam(q,i,name,a,b,l,0.,ev)
def omit(group,name,mat,center,size):
    x,y,z=center
    if group=='03 Wilkins / North Junction' and z<5.87:
        if x< -67.11 and size[0]<2.11 and 7.27<y<22.63:return True
        if -62.22<x< -61.07 and 23.384<y<27.619 and size[0]<1.96:return True
    return False

def cut_wilkins():
    # The north side of the Wilkins ground floor and both end wall openings.
    cut='03 Wilkins / North Junction'
    for bounds in ((-68.012,6.926,.624,-55.346,22.986,5.713),
            (-55.449,14.239,.631,-54.813,16.935,3.95),
            (-67.636,22.674,1.657,-62.141,23.681,5.043),
            (-62.388,23.328,1.444,-55.208,27.833,5.386),
            (-55.396,24.274,1.493,-54.852,27.021,4.468)):
        cap.excavate(cut,bounds)
    old=physics.north_link
    class Junction(Frame):
        def at(self,x=0,y=0,a=0):return Junction(*self.xy(x,y),self.a+a)
        def slab(self,n,x,X,y,Y,z,Z,m,b=0):
            # Only the west lining and skirting are cut. Keep the seven
            # established Physics steps, the stair door and existing walk.
            if n in ('Return wall','Skirting'):
                p=[(14.385,16.79,3.846),(24.307,26.987,4.463)]
                for a,d,h in p:
                    if y>=Y or a>Y:break
                    super().slab(n,x,X,y,a,z,Z,m,b)
                    super().slab(n,x,X,a,d,h,Z,m,b)
                    y=d
            super().slab(n,x,X,y,Y,z,Z,m,b)
        def b(self,n,*args,**kw):
            if n=='Direction' and abs(self.x+55.003)<.01:return
            super().b(n,*args,**kw)
        def txt(self,*args,**kw):
            if abs(self.x+55.003)>.01:super().txt(*args,**kw)
    def link():
        f=physics.F;physics.F=Junction()
        try:old()
        finally:physics.F=f
    physics.north_link=link

class Bay(Frame):
    """Re-cut the backing solid in the east portion of the existing portico.
    +x in the original axis points *west*. Work on negative x only.
    """
    def at(self,x=0,y=0,a=0):return Bay(*self.xy(x,y),self.a+a)
    def slab(self,n,x,X,y,Y,z,Z,m,b=0):
        if n=='First floor backing west':
            # Ground passage runs under the left return, level 1 crosses
            # immediately opposite the top of the right-hand stair.
            for a,r,d,t in ((y,11.511,z,6.864),(14.351,Y,z,6.864),(y,Y,6.864,6.934),
                            (y,5.908,6.934,11.378),(8.743,Y,6.934,11.378),(y,Y,11.378,Z)):
                super().slab(n,x,X,a,r,d,t,m)
            return
        if n in ('Backing','Upper floors') and X<0:
            if n=='Backing':
                super().slab(n,x,X,y,Y,z,LG-.076,m)
                super().slab('Level divider',x,X,y,Y,6.614,UP-.111,m)
            return super().slab(n,x,X,y,Y,11.38,Z,m)
        if n=='Stock brick backing' and x<JOINT<X:
            super().slab(n,x,JOINT-1.359,y,Y,z,Z,m)
            super().slab(n,JOINT+1.359,X,y,Y,z,Z,m)
            super().slab(n,JOINT-1.359,JOINT+1.359,y,Y,z,LG-.076,m)
            return super().slab(n,JOINT-1.359,JOINT+1.359,y,Y,5.243,Z,m)
        super().slab(n,x,X,y,Y,z,Z,m,b)
    def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
        u,v=K.un(*self.xy(x,y))
        if n=='Window backing' and ((u< -30.8 and 7.6<z<10.51)or(u< -8.97 and 2.982<z<6.112)):return
        if 19.285<v<19.932 and JOINT-2.173<u<JOINT+1.742 and z<5.937:
            if n=='String course':
                # Split the projecting stone moulding at the bridge opening.
                super().b(n,-7.827,y,z,w*.5-1.92,d,h,m,b,r)
                super().b(n,7.889,y,z,w*.5-2.139,d,h,m,b,r)
            return
        super().b(n,x,y,z,w,d,h,m,b,r)
    def ins(self,n,x,y,z=0,r=0,s=1):
        if n.startswith('KLB • bay 2.') and x<0:
            k.wing_bay(self.at(x,y),(-8.92+36.83)/8,int(n[-1]),True)
            return
        super().ins(n,x,y,z,r,s)
class Hall(Frame):
    def at(self,x=0,y=0,a=0):
        # Group the cabinet and reception on the entrance side of the
        # near column so that people can pass behind the display case.
        if abs(x+2.453)<.0001 and abs(y-8.482)<.001:x,y=-2.681,7.654
        if abs(x+2.53)<.0001 and abs(y-5.21)<.001:y=4.862
        if abs(x+3.195)<.0001 and abs(y-7.031)<.001:y=9.898
        return Hall(*self.xy(x,y),self.a+a)
    def slab(self,n,x,X,y,Y,z,Z,m,b=0):
        if n=='Internal lining' and x<0 and y<11.51<Y:
            super().slab(n,x,X,y,11.509,z,Z,m)
            super().slab(n,x,X,11.509,14.346,4.883,Z,m)
            y=14.346
        if n=='Stair wall' and x<0:
            super().slab(n,x,X,y,6.341,z,Z,m)
            super().slab(n,x,X,6.341,8.203,9.754,Z,m)
            y=8.203
        super().slab(n,x,X,y,Y,z,Z,m,b)
    def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
        u,v=k.porch.un(*self.xy(x,y))
        if n in ('Gilded surround','Obscure pane')and u< -2.6:return
        if n in ('Side return','Dado band') and u< -2.9 and y-d*.5<11.513<y+d*.5 and z-h*.5<4.893:
            a=y-d*.5;c=y+d*.5
            super().b(n,x,.5*(a+11.507),z,w,11.507-a,h,m,b,r)
            super().b(n,x,.5*(14.347+c),z,w,c-14.347,h,m,b,r)
            if z+h*.5>4.88:super().b(n,x,12.927,.5*(4.88+z+h*.5),w,2.84,z+h*.5-4.88,m,b,r)
            return
        super().b(n,x,y,z,w,d,h,m,b,r)
def cut_klb():
    old=k.sash;door=k.doorway
    def window(f,x,y,z,w,h,n,through=False,m='sash',style=0):
        u,v=K.un(*f.xy(x,y))
        if v<4.5 and ((u< -30.8 and 7.6<z<10.5) or (u< -8.97 and 2.982<z<6.112)):through=True
        old(f,x,y,z,w,h,n,through,m,style)
    def landing(f,z,w,h,m,wide=True,opened=True,leaf=None):
        u,v=k.porch.un(f.x,f.y)
        if abs(z-UP)<.03 and abs(u+3.124)<.058:opened=True
        door(f,z,w,h,m,wide,opened,leaf)
    k.K=Bay(K.x,K.y,K.a)
    k.porch=Hall(*K.xy(-.212,0),K.a)
    k.sash=window;k.doorway=landing
def prepare():
    if getattr(k,'EARTH_ENABLED',False):return
    k.EARTH_ENABLED=True
    cut_wilkins()
    cut_klb()
def build():
    import maps_earth_link as link
    link.build()
    # The reference cases now sit just forward of the original columns.
    # Re-aim the earlier two views to include the complete cast again.
    for i,x,y,z in ((134,-1.946,8.361,1.833),(135,-2.63,7.837,1.696)):
        if i in cap.CAMERAS:cap.CAMERAS[i]['target']=list(k.porch.p(x,y,k.G+z))
    for module in ACTIVE:
        __import__('maps_earth_'+module).build()
ACTIVE=('house','wing','rock','study','lab')
def apply_materials():
    import bpy,finishes
    wood={WO,ASH,'erOrt','erGrain'}
    cloth={FLOOR,'erHemp','erDeep',MOSS}
    rough={'erGranite','erFossil','erStone','erMineral','erSodalite','erObsidian','erAmethyst','erCitrine'}
    for key,hexcolour in PALETTE.items():
        mat=bpy.data.materials.get(key)
        if not mat or not mat.node_tree:continue
        tree=mat.node_tree
        bs=tree.nodes.get('Principled BSDF')
        if not bs or tree.nodes.get('Earth | coordinates'):continue
        def node(t,x,y,n):
            a=tree.nodes.new('ShaderNode'+t);a.name=n;a.label=n;a.location=x,y;return a
        edge=tree.links.new
        xyz=node('TexCoord',-956,238,'Earth | coordinates')
        sc=node('VectorMath',-768,249,'Material grain');sc.operation='MULTIPLY'
        sc.inputs[1].default_value=((.126,1.232,1.873) if key in wood else (1.,1.,.517) if key in rough else (1.,1.,1.))
        edge(xyz.outputs['Object'],sc.inputs[0])
        n=node('TexNoise',-519,287,'Veining' if key in rough else 'Grain')
        n.inputs['Scale'].default_value=(24.7 if key in wood else 47. if key in rough else 22.)
        n.inputs['Detail'].default_value=4.21
        n.inputs['Roughness'].default_value=.739
        n.inputs['Distortion'].default_value=(2.371 if key in rough else .49)
        edge(sc.outputs[0],n.inputs[0])
        t=node('ValToRGB',-262,244,'Patina')
        color=finishes.rgb(hexcolour)
        amount=.65 if key in rough else .33 if key in wood else .19 if key in cloth|{RED} else .075
        for i,q in enumerate(t.color_ramp.elements):
            q.position=.256+.467*i
            q.color=(*(min(1.,c*(1+(2*i-1)*amount))for c in color[:3]),1.)
        if key in rough:
            e=t.color_ramp.elements.new(.571);e.color=(*(c*.65 for c in color[:3]),1.)
            e=t.color_ramp.elements.new(.583);e.color=(*(min(1.,.209+c) for c in color[:3]),1.)
        edge(n.outputs[0],t.inputs[0]);edge(t.outputs[0],bs.inputs['Base Color'])
        fine=node('TexNoise',-495,-91,'Tooth')
        fine.inputs['Scale'].default_value=292 if key in cloth|{RED} else 149.
        fine.inputs['Detail'].default_value=2.7
        edge(sc.outputs[0],fine.inputs[0])
        b=node('Bump',-233,-159,'Height')
        b.inputs['Strength'].default_value=.392 if key in rough else .231
        b.inputs['Distance'].default_value=.0027 if key in cloth|rough else .00063
        edge(fine.outputs['Fac'],b.inputs['Height']);edge(b.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.33 if key in wood|rough|{RED,IRON,BR} else .79 if key in cloth else .575
        if key in wood|rough|{RED}:
            bs.inputs['Coat Weight'].default_value=.286 if key==RED else .172
            bs.inputs['Coat Roughness'].default_value=.276
        if key in cloth:bs.inputs['Sheen Weight'].default_value=.28
        if key in {IRON,BR}:bs.inputs['Metallic'].default_value=.752
