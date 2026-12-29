"""Gallery kit: local metric coordinates +X right, +Y depth, +Z above floor."""
from teaching_parts import *
from math import radians,atan,acos,asin
import campus_api as cap
import wilkins_inside as old
from wilkins_inside import G,F,D,B,Y
# G cloister level, F first landing, D Donaldson, B upper refectory, H history.
H=9.817
COLOURS=dict(glFloor='a35042',glStacks='9f4746',glTerrazzo='bba58b',glSlate='2e2925',glCeramic='baa789',glKatz='4f5255',glTan='917763',glScholar='c9bfaf',glScarlet='ae342f',glWax='95633c',glReaders='966e4b',glWarmTimber='a36435',glMaple='be8c55',glPacifica='354952',
             glFawn='bcac91',glInk='312a28',glWalnut='573624',glAsh='79503a',glBottle='375c49',glBlue='253547',glBole='844241',
             glLatex='e6dfd6',glCove='efe7d9',glPutty='e0d4c3',glBone='ddcdbb',glStone='968773',glRelief='f7f2e7',glCast='eae4dd',
             glCoffin='2e272b',glParchment='e6d9b9',glPort='4b303d',glGilt='b18b56',glGalvanized='494042',glGrey='706c63',
             glWine='853345',glWall='9a4052',glDome='d6bda4',glDomeLine='958675',glAubergine='3d2c39',glUCL='592566',
             glLit='fbfaf3',glStrip='f6e6cc',glLavender='9254ef',glLED='ffdfa5',glPaper='f3ecda',glRose='bc6554',glLake='326c76')
def finishes():
    import bpy,finishes as f
    for key,h in COLOURS.items():
        mat=bpy.data.materials.get(key)
        if not mat or not mat.node_tree:continue
        tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
        if not bs or tree.nodes.get('Gallery • scale'):continue
        def node(t,x,y,label):
            n=tree.nodes.new('ShaderNode'+t);n.location=x,y;n.name=label;n.label=label;return n
        link=tree.links.new
        v=node('NewGeometry',-1138,269,'Gallery • scale')
        c=f.rgb(h)
        if key in ('glLit','glStrip','glLavender','glLED'):
            bs.inputs['Emission Color'].default_value=c
            bs.inputs['Emission Strength'].default_value=dict(glLit=1.16,glStrip=2.76,glLavender=4.61,glLED=6.42)[key]
            continue
        wood=key in ('glReaders','glWax','glMaple','glWarmTimber','glWalnut','glAsh')
        old=key in ('glCove','glRelief','glCast','glLatex','glDome','glPutty')
        printmat=key in ('glPaper','glParchment')
        metal=key in ('glGilt','glGalvanized')
        flat=key in ('glFloor','glScarlet','glWax','glStone','glStacks','glTerrazzo','glSlate')
        scale=node('VectorMath',-934,282,'Grain')
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(.37,4.19,6.738) if wood else (1,1,1)
        link(v.outputs['Position'],scale.inputs[0])
        n=node('TexNoise',-731,291,'Surface variation')
        n.inputs['Scale'].default_value=11.7 if wood else 19. if flat else 49. if old else 193. if printmat else 26.
        n.inputs['Roughness'].default_value=.627;n.inputs['Detail'].default_value=4.9
        if wood:n.inputs['Distortion'].default_value=.899
        link(scale.outputs[0],n.inputs[0])
        ramp=node('ValToRGB',-468,263,'Natural tint')
        for e,p,a in zip(ramp.color_ramp.elements,(.251,.767),((.54,1.244)if wood else(.714,1.16)if flat else (.851,1.046))):
            e.position=p;e.color=tuple(v*a for v in c[:3])+(1.,)
        link(n.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
        b=node('Bump',-321,-78,'Fine grain')
        b.inputs['Distance'].default_value=.000493 if wood else .000318
        b.inputs['Strength'].default_value=.342 if wood else .121
        link(n.outputs[0],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.274 if metal else .283 if flat else .361 if wood else .639
        if flat or wood or metal:
            bs.inputs['Coat Weight'].default_value=.327 if wood else .39
            bs.inputs['Coat Roughness'].default_value=.252 if wood else .173
        if key=='glKatz':
            n.inputs['Scale'].default_value=162.
            b.inputs['Strength'].default_value=.518
            b.inputs['Distance'].default_value=.0016
            bs.inputs['Roughness'].default_value=.895
        if key in ('glTerrazzo','glSlate','glCeramic'):
            bs.inputs['Roughness'].default_value=.374
            bs.inputs['Coat Weight'].default_value=.209
            bs.inputs['Coat Roughness'].default_value=.303
        if key=='glStacks':
            bs.inputs['Roughness'].default_value=.406
            bs.inputs['Coat Weight'].default_value=.129
            bs.inputs['Coat Roughness'].default_value=.258
        if key=='glReaders':
            bs.inputs['Roughness'].default_value=.527
            bs.inputs['Coat Weight'].default_value=.084
        if metal:bs.inputs['Metallic'].default_value=.89
        if key in ('glCast','glRelief'):
            bs.inputs['Subsurface Weight'].default_value=.086
            bs.inputs['Subsurface Scale'].default_value=.0021
def path(name,pts):
    cap.route(name,[(x,y,z+1.62) for x,y,z in pts])
def angle(f):return old.A(f.x,f.y,f.a)
def ring(q,x,y,z,r,b,m,n=28):
    q.tor('Fillet',x,y,z,r,b,m,n,6)
def roll(q,x,y,z,width,depth,n=3,m='glAsh'):
    for j in range(n):q.b('Reed',x,y-.011*j,z+.041*j,width+.047*j,depth+.035*j,.039,m,.006)
def articulated_column(f,h,r,mat='glRelief',n=14):
    f.col('Column',0,0,.5*h,r,h,mat,24,r*.898)
    for a,b,d in ((.021,1.43,.176),(.064,1.214,.127),(.111,1.097,.038),(.911,1.097,.044),(.934,1.207,.057),(.967,1.453,.097)):
        f.col('Collar',0,0,h*a,r*b,d,mat,20)
    f.b('Pedestal',0,0,h*.027,r*3.017,r*3.017,h*.054,mat,.009)
    f.b('Abacus',0,0,h-.063,r*3.209,r*3.208,.128,mat,.008)
    for i in range(n):
        a=i*tau/n
        p=f.at(r*.95*cos(a),r*.95*sin(a),a)
        p.rod('Fluting',(0,0,.125*h),(0,0,.893*h),.009,mat,5)
        p.rod('Leaf',(0,0,h*.927),(r*.445,0,h*.97),r*.161,mat,6,r*.08)
        p.ball('Tip',r*.384,0,h*.961,(r*.111,r*.171,r*.166),mat,7,4)
def board(q,x,y,z,w,h,title,size=.091,m='glBlue',t='glPaper'):
    q.b('Sign',x,y,z,w,.057,h,m,.004)
    q.txt(title,x,y-.035,z,size,t)
def placard(q,x,y,z,w=.317,h=.216,m='glPaper',ink='glInk',title='UCL',s=.033,seed=0):
    q.b('Interpretation',x,y,z,w,.018,h,m)
    q.txt(title,x-.17*w,y-.018,z+.266*h,s,ink)
    rng=Random(seed+243)
    for i in range(5):
        d=rng.uniform(.482,.87)*w
        q.b('Printed rule',x-.43*w+d*.5,y-.011,z+.074*h-i*.091*h,d,.004,.013*h,ink)
