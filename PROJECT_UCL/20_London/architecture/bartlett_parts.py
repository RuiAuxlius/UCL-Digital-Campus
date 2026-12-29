"""Parametric components for 22 Gordon Street, 16 Taviton Street and adjacent paths.
Lengths in metres. The origin of each facade frame is a surveyed corner.
The street-facing side of each frame is -Y. Text, glass, handrails and paths
all inherit the same transforms, including the skewed Bartlett extension.
"""
from math import pi,tau,cos,sin,sqrt,hypot,atan2,ceil
from random import Random
import geo as g
from campus_api import area,camera,route

PALETTE = dict(
 btPink='966549',btHeader='ac573b',btAzure='87b1c6',btCoral='ef6743',btSlate='5d6063',btMica='DCD7CA',btLime='999590', btStock='a67955', btBrindle='916349',btClip='614B46',
 btMill='3C3738', btDull='4c5057',btOxide='624239',btSmoke='353237',
 btMoss='637058',btGBand='928c83',btWarm='d69d58',btSun='FFBD3B',
 btGlaze='92aab4',btMilk='b2b6b7',btScreed='918e87',btTan='be956d',
 btSand='c78758',btLeaf='91ad71',btCard='EDE0C2',btSnow='faf7e9',
 btPennant='beb7a5',btVein='74695a',btCut='4B5C57',btSalmon='ca6b59',
 btGold='a8976c',btRuby='962639',btBerry='5f2633',btWillow='627F75',
 btIndigo='2d404f',btCyan='128496',btBerryBlue='496e8c',btWorn='926F59',
 btFlagstone='c9c7bb',btFlame='d75c3a',btNotebook='ded8b6',btRed='bf3320',
 btTangerine='eda94d',btMarble='dfd7ca',btCheck='5b453e',btGrape='553859',
 btSeat='736F6B',btTape='fff5a3',btBrickSoffit='aa7e63',btMaroon='69383e',
 btCream='f2e7d6',btSienna='ac763b',btZinc='848783',btFacade='819299',
 btPort='692136',btRiser='793433',btCork='b08861',btInd='297eb3',btPly='d0ad79'
)
def apply_materials():
    """Full-scale 215 mm running bond with two fired tones, scratched sheet and polished screed."""
    import bpy,finishes
    def node(kind,name,x,y):
        a=nt.nodes.new('ShaderNode'+kind); a.label=a.name=name; a.location=(x,y)
        return a
    def link(fr,to):nt.links.new(fr,to)
    def mult(a,v):
        return tuple(min(1.,q*v) for q in a[:3])+(1.,)
    def sep(vec,index,x,y):
        n=node('SeparateXYZ','Component',x,y);link(vec,n.inputs[0]);return n.outputs[index]
    for k,hex in PALETTE.items():
        m=bpy.data.materials.get(k)
        if not m:continue
        nt=m.node_tree
        if not nt or nt.nodes.get('Gordon • SI'):continue
        bs=nt.nodes.get('Principled BSDF')
        if not bs:continue
        base=finishes.rgb(hex)
        bond=k in ('btLime','btStock','btBrindle','btBrickSoffit','btPink','btHeader')
        metal=k in ('btMill','btOxide','btSmoke','btZinc','btDull')
        hard=k in ('btScreed','btMarble','btCheck','btFlagstone','btGBand')
        if not (bond or metal or hard or k in ('btGlaze','btFacade','btMilk','btCork','btPly','btRiser')):continue
        geo=node('NewGeometry','Gordon • SI',-1600,160); xyz=geo.outputs['Position']
        if bond:
            # Orthographic mapping maintains constant bed heights around returns.
            r=node('VectorRotate','Set-out to building line',-1390,430)
            r.rotation_type='Z_AXIS'
            r.inputs['Angle'].default_value=.061 if k=='btLime' else 0
            link(xyz,r.inputs['Vector'])
            n=node('VectorMath','Face normal',-1370,0);n.operation='ABSOLUTE';link(geo.outputs['Normal'],n.inputs[0])
            sw=node('Math','Return',-935,30);sw.operation='GREATER_THAN';link(sep(n.outputs[0],0,-1160,60),sw.inputs[0]);sw.inputs[1].default_value=.7071
            f=node('MixRGB','Stretcher direction',-710,48);link(sw.outputs[0],f.inputs[0])
            d=node('SeparateXYZ','Plan',-1170,471);link(r.outputs[0],d.inputs[0]);link(d.outputs[0],f.inputs[1]);link(d.outputs[1],f.inputs[2])
            v=node('CombineXYZ','Bed joint',-482,209);link(f.outputs[0],v.inputs[0]);link(d.outputs[2],v.inputs[1])
            a=node('TexBrick','London stock • 215 × 65',-290,224)
            link(v.outputs[0],a.inputs['Vector'])
            a.inputs['Scale'].default_value=1.;a.inputs['Brick Width'].default_value=.225;a.inputs['Row Height'].default_value=.075
            a.inputs['Mortar Size'].default_value=.0047;a.inputs['Mortar Smooth'].default_value=.34;a.offset=.5;a.offset_frequency=2
            a.inputs[1].default_value=mult(base,.62 if k=='btLime' else .54);a.inputs[2].default_value=mult(base,1.35 if k=='btLime' else 1.4)
            a.inputs[3].default_value=finishes.rgb('8f8a84' if k=='btLime' else 'ad9a84')
            relief=node('Math','Recessed lime joint',137,-51);relief.operation='SUBTRACT';relief.inputs[0].default_value=1.;link(a.outputs['Fac'],relief.inputs[1])
        n=node('TexNoise','Mill scale' if metal else 'Aggregate',-272,-413)
        link(xyz,n.inputs['Vector']);n.inputs['Scale'].default_value=4.1 if metal else 35 if bond else 258 if k=='btCork' else 11.
        n.inputs['Detail'].default_value=4.;n.inputs['Roughness'].default_value=.62
        tint=node('ValToRGB','Surface patina',89,426)
        link(n.outputs['Fac'],tint.inputs[0]);q=.43 if metal or k=='btCork' else .23 if bond or k=='btFlagstone' else .11
        for v,t,col in zip(tint.color_ramp.elements,(.22,.77),(1-q,1+q)):
            v.position=t;v.color=mult(base,col) if not bond else (col,col,col,1)
        output=tint.outputs[0]
        if bond:
            mix=node('MixRGB','Firing and efflorescence',443,190);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.85
            link(a.outputs[0],mix.inputs[1]);link(output,mix.inputs[2]);output=mix.outputs[0]
        link(output,bs.inputs['Base Color'])
        bump=node('Bump','Minute grain',207,-350);bump.inputs['Strength'].default_value=.31
        bump.inputs['Distance'].default_value=.00065 if metal or hard else .002
        link(n.outputs['Fac'],bump.inputs['Height']);normal=bump.outputs[0]
        if bond:
            b=node('Bump','Slightly raked face',563,-216);b.inputs['Strength'].default_value=.66;b.inputs['Distance'].default_value=.008
            link(relief.outputs[0],b.inputs['Height']);link(normal,b.inputs['Normal']);normal=b.outputs[0]
        link(normal,bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.34 if metal else .29 if hard else .13 if k in ('btGlaze','btFacade') else .42 if k in ('btPly','btMilk') else .73
        if metal or k in ('btGlaze','btFacade'):bs.inputs['Metallic'].default_value=.73 if metal else .42
        if hard or k in ('btGlaze','btMilk','btPly'):bs.inputs['Coat Weight'].default_value=.32

class Frame:
    def __init__(self,x=0,y=0,z=0,a=0):
        self.x=x;self.y=y;self.z=z;self.a=a;self.ca=cos(a);self.s=sin(a)
    def p(self,x,y,z=0):
        return (self.x+x*self.ca-y*self.s,self.y+x*self.s+y*self.ca,self.z+z)
    def sub(self,x=0,y=0,z=0,a=0):
        return Frame(*self.p(x,y,z),self.a+a)
    def b(self,x,y,z,u,v,h,m,n='Panel',a=0,r=0):
        if min(u,v,h)<.0001:return
        g.box(n,self.p(x,y,z),(u,v,h),m,self.a+a,r)
    def wall(self,x,y,X,Y,z,Z,w,m,n='Partition',r=0):
        self.b((x+X)*.5,(y+Y)*.5,(z+Z)*.5,hypot(X-x,Y-y),w,Z-z,m,n,atan2(Y-y,X-x),r)
    def rod(self,a,b,r,m,n='Tube',side=8,r2=None):
        g.beam(n,self.p(*a),self.p(*b),r,m,side,r2)
    def bar(self,a,b,w,d,m,n='Rail'):
        x,y,z=a;X,Y,Z=b;h=hypot(X-x,Y-y)
        g.box(n,self.p((x+X)*.5,(y+Y)*.5,(z+Z)*.5),(hypot(h,Z-z),w,d),m,(0,-atan2(Z-z,h),self.a+atan2(Y-y,X-x)))
    def c(self,x,y,z,r,h,m,n='Pedestal',s=16,r2=None):
        g.cyl(n,self.p(x,y,z),r,h,m,s,r2)
    def bulb(self,x,y,z,r,m,n='Globe',s=12):
        g.sphere(n,self.p(x,y,z),r,m,s,7)
    def text(self,t,x,y,z,sz,m='white',a=0,angle=pi/2,depth=.002):
        g.label('Wayfinding',t,self.p(x,y,z),sz,m,(angle,0,self.a+a),extrude=depth,bevel=.00022)
    def slab(self,p,z,Z,m,n='Plate'):
        g.prism(n,[self.p(x,y)[:2] for x,y in p],z+self.z,Z+self.z,m)
    def section(self,p,y,Y,m,n='Extrusion'):
        if sum(x*v-z*u for (x,z),(u,v) in zip(p,p[1:]+p[:1]))>0:p=p[::-1]
        g.mesh(n,[self.p(x,a,z) for a in (y,Y) for x,z in p],g.ends(len(p)),m)
    def place(self,n,x,y,z=0,a=0,scale=(1,1,1)):
        g.instance(n,self.p(x,y,z),self.a+a,scale)
    def light(self,n,xyz,w,sx,sy=None,to=None,colour=(1,.863,.704)):
        # External campus API uses unrotated rectangular sources for overhead fill.
        if abs(self.s)>.7 and sy:sx,sy=sy,sx
        area(n,self.p(*xyz),w,sx,sy,self.p(*to) if to else None,colour)
    def shot(self,i,n,eye,aim,mm):camera(i,n,self.p(*eye),self.p(*aim),mm)
    def walk(self,n,line,eye=1.615):route(n,[self.p(x,y,z+eye) for x,y,z in line])
    def curtain(self,x,y,w,z,Z,n=2,rail='btMill',glass='clearPane',mid=None,name='Screen',th=.056):
        H=Z-z
        self.b(x,y,(z+Z)*.5,w,.014,H,glass,name+' / glass')
        for j in range(n+1):self.b(x-w*.5+w*j/n,y,(z+Z)*.5,th,.102,H,rail,name+' / upright')
        for h in [z+.034,Z-.035]+([] if mid is None else [mid]):self.b(x,y,h,w,.102,.064,rail,name+' / rail')
    def glazeddoor(self,w,h=2.5,rail='btMill',opened=True,caption=None):
        # Located at (0,0,0). Leaves swing away from the clear opening.
        for j in (-1,1):
            self.b(j*(w*.5+.035),0,h*.5,.071,.218,h,rail,'Rebated jamb')
            f=self.sub(j*w*.5,0,0,-j*1.48 if opened else 0)
            f.curtain(-j*w*.25,0,w*.5,0,h,1,rail,name='Hinged door')
            for v in (-1,1):
                f.c(-j*(w*.5-.125),v*.098,1.15,.017,.88,'brushedMetal','Door pull',10)
                for u in (.77,1.5):f.rod((-j*(w*.5-.125),v*.025,u),(-j*(w*.5-.125),v*.098,u),.015,'brushedMetal','Standoff')
            for i in range(5):f.b(-j*(.157+i*(w*.5-.314)/4),-.009,1.395,.032,.004,.029,'wallIvory','Manifestation')
        self.b(0,0,h+.065,w+.142,.2,.13,rail,'Door closer')
        if caption:self.text(caption,0,-.102,h+.064,.081)
    def balustrade(self,x,y,X,Y,z,Z,mat='btDull',infill=True,h=1.05):
        w=hypot(X-x,Y-y);n=max(1,ceil(w/1.42))
        self.rod((x,y,z+h),(X,Y,Z+h),.026,mat,'Handrail',12)
        if infill:self.bar((x,y,z+.103),(X,Y,Z+.103),.024,.035,mat,'Shoe')
        for j in range(n+1):
            q=j/n;a=x+(X-x)*q;b=y+(Y-y)*q;c=z+(Z-z)*q
            self.c(a,b,c+h*.485,.021,h*.974,mat,'Newel',10)
            if infill and j<n:
                for k in range(1,max(2,ceil(w/n/.126))):
                    u=q+k/(n*max(2,ceil(w/n/.126)))
                    self.c(x+(X-x)*u,y+(Y-y)*u,z+(Z-z)*u+h*.535,.009,h*.905,mat,'Baluster',6)

def ac_pods(f,x,y,z,n=3):
    for i in range(n):
        a=x+i*1.64;f.b(a,y,z+.61,1.495,1.21,1.14,'btZinc','Roof condenser',r=.014)
        f.b(a,y,z+1.208,1.53,1.25,.077,'btDull','Pressed lid')
        f.c(a,y,z+1.26,.5,.06,'btSmoke','Fan return',20)
        for j in range(8):f.b(a,y,z+1.305,.991,.018,.019,'brushedMetal','Wire cage',j*pi/8)
        for j in range(12):f.b(a,y-.616,z+.227+j*.071,1.32,.056,.04,'btDull','Vent')
        for v in (-1,1):f.b(a+.573*v,y,z+.025,.11,1.22,.084,'iron','Mount')
