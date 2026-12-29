"""25 Gordon Street. Student-facing portions of the first and second floors.

Register AFTER maps_faculty. Hawkins/Brown's Support Hub plans place the
waiting area at the front bay on Gordon Street and the interview suite by
the E28 projection range. The 2019 opening account supersedes the old
D103 lecture-room listing. See research/maps_union.md.
"""
from maps_parts import *
from maps_math import M,su
from maps_envelope import edgeframe,window
from shapely.geometry import box
from shapely.ops import unary_union
from bartlett_ssees import extrude
EXCLUDE=set()
PALETTE=dict(adMint='7ebfb4',adJade='367b76',adInk='21213f',adSeal='582657',
             adPeach='ea8361',adStone='b5a598',adGlass='647e87',adDawn='f0dbe7',
             adPearl='eee7dc',adDusk='8f668c',adCarpet='6c6062',adGrape='865879',
             adLagoon='368381',adTeal='176961',adPaper='fffdfa',adOrchid='e2bcc7')
G=su.GH;H=su.GL
Z=(G,G+H,G+2*H)
FRONT=12.2423
BRICK='mpFacing';WHITE='adPearl';BASE='mpFelt';TIMBER='suBirch'
LOUNGE='54 Students’ Union UCL / 25 Gordon Street / 06 Advice Service / '
SOCIAL='54 Students’ Union UCL / 25 Gordon Street / 07 Social Impact / '
SEAL='adSeal';JADE='adJade';MINT='adMint';BLACK='adInk';GREY='adCarpet'
def floor(i):return M.at(z=Z[i])
def zone(i):return LOUNGE if i==1 else SOCIAL
def title(i):return 'Advice Service' if i==1 else 'Volunteering'
def tint(i):return SEAL if i==1 else JADE
def prepare():
    # Geometry replacement stays confined to the two lower floors of the
    # Union building. Keep existing routes through the staircase untouched.
    import maps_envelope as envelope
    if getattr(su,'ADVICE_INTERIOR',False):return
    su.ADVICE_INTERIOR=True
    old_shell=su.gordon_shell
    def shell():
        old_panel=su.panel
        old_extrude=su.extrude
        def panel(q,x,X,y,Y,z,top,m,*a,**k):
            if any(abs(q.z-u)<.002 for u in Z[1:]):
                if abs(x-6.292)<.002 and abs(y-11.076)<.002:return
                if abs(y-10.793)<.002 and abs(X-12.341)<.002:
                    old_panel(q,x,6.139,y,Y,z,top,m,*a,**k)
                    old_panel(q,8.294,X,y,Y,z,top,m,*a,**k)
                    return
            old_panel(q,x,X,y,Y,z,top,m,*a,**k)
        def lining(q,n,p,z,top,m,*a,**k):
            if n=='Lining' and any(abs(q.z-u)<.002 for u in Z[1:]):
                # Rebuild both contiguous front and return lengths in plaster
                # around the physical window reveals made below.
                p=p.difference(box(4.221,-.022,14.12,.319))
                p=p.difference(box(13.551,.306,14.11,14.561))
            old_extrude(q,n,p,z,top,m,*a,**k)
        su.panel=panel;su.extrude=lining
        try:old_shell()
        finally:su.panel=old_panel;su.extrude=old_extrude
    su.gordon_shell=shell
    class Lower(envelope.Walls):
        def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
            if n=='Hotel enclosure':
                u,v=M.un(self.x,self.y)
                if (abs(u)<.02 and abs(v)<.02 and x>6)or(abs(u-13.901)<.02 and abs(v-7.46)<.02):
                    # The retained 3rd floor is clad with the same material
                    # and its original sash instances stay in position.
                    Frame.b(self,n,x,y,1.687,w,d,3.826,BRICK,b,r)
                    Frame.b(self,n,x,y,12.829,w,d,4.29,BRICK,b,r)
                    return
            super().b(n,x,y,z,w,d,h,m,b,r)
        def poly(self,n,pts,z,top,m,b=0):
            u,v=M.un(self.x,self.y)
            if n=='Projecting bay' and abs(u-FRONT)<.005:
                super().poly(n,pts,z,3.599,m,b)
                super().poly(n,pts,10.684,top,m,b)
                return
            super().poly(n,pts,z,top,m,b)
        def ins(self,n,x,y,z=0,r=0,s=1):
            if n.startswith('University Hotel • light ') and 4.<z<10.:
                u,v=M.un(*self.xy(x,y));iv=z>7.
                if u>10.861 and v<.024:return
                if iv and abs(v)<.02 and 4.62<u<8.001:return
                if 13.871<u<13.933 and .066<v<14.843:return
            super().ins(n,x,y,z,r,s)
    envelope.Walls=Lower
def openings():
    g.group(LOUNGE+'01 Two levels / transparent bays')
    front,w=edgeframe(0);end,l=edgeframe(1)
    for i in (1,2):
        z=Z[i];h=z+1.958
        wall=box(4.221,z-.102,w*.5,z+H-.101)
        cuts=[box(FRONT-1.232,z+.048,FRONT+1.232,z+3.091)]
        if i==2:
            for x in (4.72,7.867):
                cuts.append(box(x-.656,h-1.013,x+.656,h+1.013))
                window(front,x,h,1.312,2.026,i)
        wall=wall.difference(unary_union(cuts))
        extrude(front,'Gordon Street backing',wall,0,.183,BRICK,True)
        extrude(front,'Lining',wall,.182,.281,WHITE,True)
        c=[]
        for j in range(5):
            if i==2 and j<3:continue
            x=l*((j+.5)/5-.5)
            c.append(box(x-.651,h-1.017,x+.651,h+1.017))
            window(end,x,h,1.302,2.034,i*2+j)
        wall=box(-l*.5,z-.102,l*.5,z+H-.101).difference(unary_union(c))
        extrude(end,'Return brick',wall,.0,.184,BRICK,True)
        extrude(end,'Return lining',wall,.181,.278,WHITE,True)
    # Slender projecting three-light bay. The Gordon Street frontage shares
    # the plan and plinth of the previously constructed student shop.
    q=front.at(FRONT)
    footprint=[(-1.297,0),(-.711,-.769),(.711,-.769),(1.297,0)]
    for k,(p,P) in enumerate(zip(footprint,footprint[1:])):
        a,d=edge(q,p,P)
        width=.707*d if k!=1 else d-.334
        face=box(-d*.5-.003,3.599,d*.5+.003,10.685)
        for i in(1,2):
            h=Z[i]+1.911
            face=face.difference(box(-width*.5,h-.987,width*.5,h+.987))
            window(a,.0,h,width,1.974,k+i,bay=True)
        extrude(a,'Bay',face,0,.172,BRICK,True)
        extrude(a,'Bay lining',face,.171,.223,WHITE,True)
    for z in Z[1:]:
        q.poly('Bay seat',footprint,z-.093,z+.049,GREY)
        q.poly('Plaster ceiling',footprint,z+3.082,z+3.186,WHITE)
def apply_materials():
    import bpy,finishes
    for k,c in PALETTE.items():
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        t=m.node_tree
        bs=t.nodes.get('Principled BSDF')
        if not bs or t.nodes.get('Advice | surface'):continue
        link=t.links.new
        def n(kind,x,y,name):
            a=t.nodes.new('ShaderNode'+kind);a.location=x,y;a.name=a.label=name;return a
        carpet=k in(GREY,'adDusk','adPeach','adLagoon')
        p=n('TexCoord',-861,189,'Advice | surface')
        a=n('TexNoise',-649,183,'Fibres'if carpet else'Paint roller')
        a.inputs['Scale'].default_value=94.6 if carpet else 19.861
        a.inputs['Detail'].default_value=2.71;a.inputs['Roughness'].default_value=.618
        link(p.outputs['Object'],a.inputs['Vector'])
        b=n('Bump',-198,-182,'Thread' if carpet else 'Surface')
        b.inputs['Distance'].default_value=.00214 if carpet else .00045
        b.inputs['Strength'].default_value=.27 if carpet else .083
        link(a.outputs[0],b.inputs['Height']);link(b.outputs['Normal'],bs.inputs['Normal'])
        s=n('ValToRGB',-366,201,'Tone')
        c=finishes.rgb(c)
        for i,e in enumerate(s.color_ramp.elements):
            e.position=.25+.5*i;e.color=(*(min(1.,x*(1.+(2*i-1)*(.28 if carpet else .086)))for x in c[:3]),1.)
        link(a.outputs[0],s.inputs[0]);link(s.outputs[0],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.768 if carpet else .589
        if carpet:bs.inputs['Sheen Weight'].default_value=.14
def build():
    openings()
    import maps_union_rooms
    maps_union_rooms.build()
