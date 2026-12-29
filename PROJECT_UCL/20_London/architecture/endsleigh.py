"""Gordon Street and Endsleigh Gardens, see ../research/endsleigh.md.
Separate generator. Can be built without the original campus or added to its core modules.
"""
import geo as g
from north_parts import PALETTE as n_pal,apply_materials as n_mat
EXCLUDE={15703989,40253189,40253194,40253195,-661011,40205764}
PALETTE=dict(n_pal,eHide='8d3534',eOxblood='722326',eBeech='a25227',eChestnut='733f20',
             eBrandy='90461f',eScratched='4d2d1d',eSilk='c5b598',eSky='d7e9f3',
             ePearl='ebeee9',eChrome='858882',eNordic='638793',eCement='c4c7c7',eConcrete='746b63',eSoffit='a69e92',eWashed='8b8176',ePlastic='0081a5',eApple='77a442',eCoral='df571f',eApricot='f58a2c',eHoney='f7d851',eIvory='efefdb',eLime='c8dd46',ePear='a49940',eCaramel='b46232',eSmoke='586068',eStucco='c7bfb2',eIron='343637',eMark='ece297',eRubber='3f4244',ePaving='b99578')
def omit(group,name,mat,center,size):
    return group in ('09 Bloomsbury / Gordon House','09 Bloomsbury / Drayton House','09 Bloomsbury / Christopher Ingold Building')
# Only the legacy sheets spanning the basement are cut. Identifying slabs by name
# protects the separate public-realm and planting layers. This wrapper composes with SSEES.
EXCAVATION=(-133.488,119.701,-3.32,-109.231,145.683,.12)
CHEMISTRY=(-54.988,111.638,-3.769,-18.31,132.29,.113)
def carve_surface(func):
    if getattr(func,'drayton_split',False):return func
    def split(n,c,size,m,*args,**kw):
        if n not in ('Paved city','Test ground'):return func(n,c,size,m,*args,**kw)
        x,y,z=c;w,d,h=size
        rects=[(x-w*.5,y-d*.5,x+w*.5,y+d*.5)]
        for a,b,_,A,B,_ in (EXCAVATION,CHEMISTRY):
            next_rects=[]
            for u,v,U,V in rects:
                if u<a<A<U and v<b<B<V:
                    next_rects.extend(((u,v,a,V),(A,v,U,V),(a,v,A,b),(a,B,A,V)))
                else:next_rects.append((u,v,U,V))
            rects=next_rects
        for u,v,U,V in rects:
            func(n,((u+U)/2,(v+V)/2,z),(U-u,V-v,h),m,*args,**kw)
    split.drayton_split=True
    return split
def prepare():
    import sys
    from campus_api import excavate
    excavate('01 Site / Datum',EXCAVATION)
    excavate('01 Site / Datum',CHEMISTRY)
    if 'bloomsbury' in sys.modules:
        import bloomsbury
        bloomsbury.box=carve_surface(bloomsbury.box)
def apply_materials():
    """Grained leather upholstery and alternately sawn hardwood, satin and polished finishes."""
    n_mat()
    import bpy,finishes
    for k in set(PALETTE)-set(n_pal):
        m=bpy.data.materials.get(k)
        if not m:continue
        nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
        if not p or nt.nodes.get('Endsleigh • metric position'):continue
        def node(t,x,y,s):
            n=nt.nodes.new('ShaderNode'+t);n.location=x,y;n.name=s;n.label=s;return n
        link=nt.links.new
        c=finishes.rgb(PALETTE[k])
        if k=='eSky':
            p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=1.
            if hasattr(m,'cycles'):m.cycles.emission_sampling='NONE'
            continue
        if k in ('eConcrete','eWashed','eSoffit','eStucco'):
            v=node('NewGeometry',-1697,271,'Endsleigh • metric position').outputs['Position']
            a=node('VectorMath',-1442,311,'Rain streaks');a.operation='MULTIPLY';a.inputs[1].default_value=(4.2,4.84,.481);link(v,a.inputs[0])
            for j,(s,w,r,t) in enumerate(((1.12,a.outputs[0],.37,.59),(2.347,v,.28,.73),(88.,v,.24,.76))):
                pat=node('TexNoise',-1161,579-j*347,'Concrete variation')
                pat.inputs['Scale'].default_value=s;pat.inputs['Roughness'].default_value=.72;pat.inputs['Detail'].default_value=5.
                link(w,pat.inputs[0])
                ramp=node('ValToRGB',-881,566-j*347,'Binder and aggregate')
                for e,x,sc in zip(ramp.color_ramp.elements,(r,t),(.61,1.143)):
                    e.position=x;e.color=tuple(k0*sc for k0 in c[:3])+(1.,)if j<1 else (sc,sc,sc,1)
                link(pat.outputs['Fac'],ramp.inputs[0])
                if j:
                    mix=node('MixRGB',-613+j*112,421-j*197,'Exposed aggregate');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.886
                    link(prev,mix.inputs[1]);link(ramp.outputs[0],mix.inputs[2]);prev=mix.outputs[0]
                else:prev=ramp.outputs[0]
            link(prev,p.inputs['Base Color'])
            bump=node('Bump',-324,-197,'Grit')
            bump.inputs['Strength'].default_value=.44;bump.inputs['Distance'].default_value=.0061
            link(pat.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
            p.inputs['Roughness'].default_value=.69
            continue
        metal=k=='eChrome';hide=k in ('eHide','eOxblood');wood=k in ('eBeech','eChestnut','eBrandy','eScratched')
        v=node('NewGeometry',-1180,225,'Endsleigh • metric position').outputs['Position']
        a=node('VectorMath',-951,196,'Orientation of veneer');a.operation='MULTIPLY'
        a.inputs[1].default_value=(12,4,1.38) if wood else (1.,1.,1.);link(v,a.inputs[0])
        q=node('TexNoise',-720,211,'Grain')
        q.inputs['Scale'].default_value=4.8 if wood else 415 if hide else 53
        q.inputs['Detail'].default_value=4.;q.inputs['Roughness'].default_value=.67;link(a.outputs[0],q.inputs['Vector'])
        ramp=node('ValToRGB',-461,276,'Glaze variation')
        h=.44 if wood else .21 if hide else .09
        for e,t,l in zip(ramp.color_ramp.elements,(.194,.829),(1-h,1+h)):
            e.position=t;e.color=tuple(x*l for x in c[:3])+(1.,)
        link(q.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
        bump=node('Bump',-413,-40,'Embossing')
        bump.inputs['Strength'].default_value=.27 if hide else .16;bump.inputs['Distance'].default_value=.00078
        link(q.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
        p.inputs['Roughness'].default_value=.216 if metal else .32 if hide or wood else .485
        p.inputs['Metallic'].default_value=.92 if metal else .0
        if hide or wood:p.inputs['Coat Weight'].default_value=.37 if wood else .285
def build():
    import endsleigh_bentham, endsleigh_drayton,endsleigh_gordon
    endsleigh_bentham.build();endsleigh_drayton.build();endsleigh_gordon.build()
    import endsleigh_ingold,endsleigh_walk
    endsleigh_ingold.build();endsleigh_walk.build()
