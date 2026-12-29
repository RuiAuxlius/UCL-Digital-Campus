"""An interpretive study of the two public commissions, after UCL Portico.
Use NOAA cloud observations over NASA Blue Marble for the globe, never a photo
of the installed work. Sculpture is drawn from bricks, roots and bare branches.
"""
from mg import *
ZONE='42 Marshgate / 06 Public art / '
GAIA='uBlueMarble'
PALETTE={GAIA:'3177bc','uLimeMortar':'85735f','uClamp1':'966748','uClamp2':'83563d','uClamp3':'996749',
        'uClamp4':'ae7659','uClamp5':'774d38','uBark':'433227','uBark2':'37291f'}
WORLD=(54.844,38.163,18.244)
SIZE=3.5
DIRECTORY=Path(__file__).resolve().parent/'assets'
def globe():
    g.group(ZONE+'Gaia')
    # Independent origin, so the axis of rotation is through the sphere centre.
    with g.prototype('Earth study'):
        O.ball('Earth',0,0,0,SIZE,GAIA,256,128)
    x,y,z=WORLD
    F.ins('Earth study',x,y,z,.228)
    top=z+SIZE
    F.col('Rig',x,y,top+.039,.196,.152,J,24)
    F.col('Motor',x,y,top+.202,.101,.223,B,16)
    F.rod('Tension wire',(x,y,top+.261),(x,y,34.642),.014,B,7)
    for i in range(3):
        a=i*tau/3
        F.rod('Clamp',(x+.191*cos(a),y+.191*sin(a),top+.01),(x,y,top+.394),.011,J)
    F.b('Cable support',x,y,34.643,.163,5.227,.173,'uChrome')
    for a in(0.,T,pi,3*T):
        p=F.at(x,y,a,z)
        p.light('Marshgate | globe halo',0,4.328,0.,17.,3.177,3.124,(0,6.,0.),(.488,.774,1.))
def apply_materials():
    import bpy,numpy as np
    from mathutils import Vector
    source=next((ob for ob in bpy.data.objects if ob.get('finish')==GAIA),None)
    if source is None:return
    mesh=source.data;mat=source.active_material
    # UV longitude is duplicated at the antimeridian. A separate per-point
    # linear colour channel is for the optional real-time campus renderer.
    v=np.empty(len(mesh.vertices)*3,'f4');mesh.vertices.foreach_get('co',v)
    x,y,z=(v.reshape(-1,3)/SIZE).T
    u=.5+np.arctan2(y,x)/tau;w=.5+np.arcsin(np.clip(z,-1,1))/pi
    idx=np.empty(len(mesh.loops),'i4');mesh.loops.foreach_get('vertex_index',idx)
    U=u[idx];V=w[idx]
    start=np.empty(len(mesh.polygons),'i4');mesh.polygons.foreach_get('loop_start',start)
    lng=np.repeat(np.maximum.reduceat(U,start),np.diff(np.r_[start,len(idx)]));U[lng-U>.5]+=1.
    for j in np.where((V<.000001)|(V>.999999))[0]:
        U[j]=.5*(U[j+1]+U[j+2])
    uv=mesh.uv_layers.new(name='Blue Marble • equirectangular')
    uv.data.foreach_set('uv',np.column_stack((U,V)).astype('f4').ravel())
    tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
    def node(t,x,y,label):
        n=tree.nodes.new('ShaderNode'+t);n.name=label;n.label=label;n.location=x,y;return n
    link=tree.links.new
    co=node('TexCoord',-1432,132,'Map coordinates')
    def satellite(file,y,title):
        im=bpy.data.images.load(str(DIRECTORY/file),check_existing=True)
        im.pack();tx=node('TexImage',-1131,y,title);tx.image=im;tx.interpolation='Linear'
        link(co.outputs['UV'],tx.inputs['Vector'])
        W,H=im.size
        c=np.empty(len(im.pixels),'f4');im.pixels.foreach_get(c)
        return tx.outputs[0],c.reshape(H,W,-1)[np.clip((w*H).astype(int),0,H-1),np.clip((u*W).astype(int),0,W-1),:3]
    base,lc=satellite('bluemarble-2048.png',321,'NASA / GSFC • Blue Marble')
    cloud,cv=satellite('cpc-clouds.jpg',-169,'NOAA CPC • cloud composite')
    def strength(tex,ref,m,y):
        grey=node('RGBToBW',-773,y,'Luminance '+str(y));link(tex,grey.inputs[0])
        a=node('Math',-566,y,'Limit '+str(y));a.operation='SUBTRACT';a.inputs[0].default_value=ref
        link(grey.outputs[0],a.inputs[1])
        b=node('Math',-358,y,'Opacity '+str(y));b.operation='MULTIPLY';b.use_clamp=True;b.inputs[1].default_value=m
        link(a.outputs[0],b.inputs[0]);return b.outputs[0]
    water=strength(base,.0385,26.,278);mist=strength(cloud,.949,3.446,-174)
    ocean=(.037,.176,.473,1);overcast=(.927,.948,.979,1.)
    a=node('MixRGB',-121,371,'Water radiance');a.inputs[2].default_value=ocean
    link(water,a.inputs[0]);link(base,a.inputs[1])
    b=node('MixRGB',43,163,'Clouds');b.inputs[2].default_value=overcast
    link(a.outputs[0],b.inputs[1]);link(mist,b.inputs[0])
    for input_ in('Base Color','Emission Color'):link(b.outputs[0],bs.inputs[input_])
    bs.inputs['Emission Strength'].default_value=1.43
    bs.inputs['Roughness'].default_value=.68
    if hasattr(mat,'cycles')and hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    def fade(c,ref,m):return np.clip((ref-c@np.array([.2126,.7152,.0722]))*m,0.,1.)[:,None]
    f=fade(lc,.0385,26.);t=fade(cv,.949,3.446)
    colours=(lc*(1-f)+np.asarray(ocean[:3])*f)*(1-t)+np.asarray(overcast[:3])*t
    attr=mesh.color_attributes.new(name='gaia_rgb',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.column_stack((colours,np.ones(len(colours)))).astype('f4').ravel())
    source['Image credits']='NASA/Goddard Space Flight Center Scientific Visualization Studio • Blue Marble. NOAA CPC • NASA Scientific Visualization Studio • cloud composite.'
    source['About']='Globe based on the view at Marshgate. Original artwork by Luke Jerram.'
    # Four-minute loop after the touring artwork. No runtime drivers or scripts.
    empty=next(ob for ob in bpy.data.objects if ob.instance_collection and ob.instance_collection.name=='Asset · Earth study')
    initial=empty.rotation_euler.z
    for frame,spin in ((1,0.),(5761,tau)):
        empty.rotation_euler.z=initial+spin;empty.keyframe_insert('rotation_euler',index=2,frame=frame)
    for layer in empty.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    for k in c.keyframe_points:k.interpolation='LINEAR'
    empty.rotation_euler.z=initial
def brick(q,w,h,holes,ends,seed):
    r=Random(899+seed)
    n=round(h/.076);joint=h/n
    for j in range(n):
        z=(j+.5)*joint
        width=w-.074*(j%2)
        if ends:
            width=w*(1-.48*(j/n)**2)-.026*(j%3)
            limit=-w/2+width
        else:limit=w/2
        start=-w/2
        if j%2:start-=.103
        while start<limit-.017:
            end=min(limit,start+.224)
            x=max(start,-w/2);y=end
            for u,a,b,c in holes:
                if b<=z<=c and x<u+a*.5 and y>u-a*.5:
                    if x<u-a*.5:y=u-a*.5
                    elif y>u+a*.5:x=u+a*.5
                    else:y=x
            if y-x>.026:
                q.b('Stock brick',(x+y)/2,r.uniform(-.011,.005),z,y-x-.006,.132,joint-.005,'uClamp'+str(r.randint(1,5)),.002)
                q.b('Mortar',(x+y)/2,.039,z,y-x,.105,joint,'uLimeMortar')
            start=end
    for i,(x,w,a,b)in enumerate(holes):
        q.b('Jamb',x,.034,.5*(a+b),w+.019,.091,b-a,'uBark2')
        frame(q,x,-.047,.5*(a+b),w,.173,b-a,.041,'uBark')
        q.b('Media',x,-.091,.5*(a+b),w-.081,.011,b-a-.083,'screenBlue')
        rng=Random(seed*9+i)
        for k in range(18):
            u=x+rng.uniform(.09-w/2,w/2-.09);z=rng.uniform(a+.14,b-.17)
            q.b('Film still',u,-.099,z,rng.uniform(.04,.128),.012,rng.uniform(.04,.211),rng.choice(['uBaltic','uAir','uGreen','uWater','uIce']))
        q.b('Sill',x,-.061,a,w+.107,.236,.078,'uClamp2')
def tree(q):
    r=Random(415)
    p=q.at(-.916,-1.926)
    p.col('Cavity',0,0,2.384,.229,4.795,'uBark2',13,.147)
    def branch(p0,p1,radius,n,depth=3):
        x,y,z=p0;dx,dy,dz=[b-a for a,b in zip(p0,p1)]
        m='uBark' if depth%2 else 'uBark2'
        for i in range(n):
            t=(i+1)/n
            p2=(x+t*dx+r.uniform(-.08,.08),min(1.611,y+t*dy+r.uniform(-.08,.08)),z+t*dz+r.uniform(-.047,.047))
            p.rod('Wood',p0,p2,max(.01,radius*(1.-i/n*.676)),m,max(5,depth*2+3),max(.005,radius*(1.-t*.676)))
            if depth>0 and i%2==0 and p2[2]<8.932:
                a=atan2(dy,dx)+r.choice((-1,1))*r.uniform(.318,1.438)
                h=r.uniform(.361,.847)*depth
                k=min(9.145,p2[2]+h*r.uniform(.01,1.201))
                end=(p2[0]+h*cos(a),p2[1]+h*sin(a),k)
                branch(p2,end,radius*r.uniform(.297,.568),4,depth-1)
            p0=p2
    branch((0,0,3.845),(.884,.636,8.883),.192,8)
    branch((0,0,4.941),(2.628,-1.256,7.767),.134,7)
    branch((0,0,4.925),(-2.682,.126,6.418),.118,7)
    branch((0,0,4.061),(-1.641,-1.271,6.521),.113,7)
    branch((-.076,0,4.005),(-.813,1.012,7.934),.129,7)
    for i in range(9):
        a=tau*i/9
        u=(.0,.0,4.389)
        for j in range(11):
            t=(j+1)/11
            v=((.199+1.294*t)*cos(a)+.442*t, min(.752,max(-.644,(.241+.773*t)*sin(a)-.226*t)),4.384*(1-t)+.093)
            v=(v[0]+r.uniform(-.094,.094),v[1]+r.uniform(-.071,.071),v[2])
            p.rod('Root',u,v,.084-.053*t,'uBark2',7,.073-.049*t)
            u=v
def installation():
    g.group(ZONE+'Trēow of Time')
    q=LOWER.q.at(-1.912,10.656,-T,.009)
    # Two returns, a broken gable and dark cavity behind the four apertures.
    brick(q.at(.0,-2.151),2.742,4.409,[(-.82,.581,.619,1.914),(.114,.597,.683,2.014),(.388,.803,2.639,4.156)],False,5)
    brick(q.at(1.311,-1.099,T),2.082,4.404,[(-.161,.891,.324,1.813)],True,4)
    brick(q.at(-1.319,-1.194,-T),1.916,3.757,[],True,3)
    q.b('Dark return',0,-1.013,1.968,2.156,1.862,3.931,'uBark')
    q.b('Lintel',.0,-2.146,2.284,2.854,.308,.157,'uBark')
    q.b('Post',-.322,-2.182,1.13,.153,.121,2.261,'uBark')
    q.b('Root bed',-.059,-1.555,.057,3.453,1.938,.116,'uBark')
    tree(q)
    r=Random(2026)
    for j in range(337):
        x=r.uniform(-2.033,1.915);y=r.uniform(-2.912,-.248)
        q.ball('Rubble',x,y,.091,(r.uniform(.054,.193),r.uniform(.05,.218),r.uniform(.033,.121)),r.choice(['uBark','uClamp4','uClamp5']),6,4)
    q.light('Marshgate | brickwork',1.803,-4.617,5.631,162.,3.492,2.612,(.084,-1.966,2.621))
    q.light('Marshgate | tree',-1.677,-2.816,8.369,74.,2.661,3.114,(.381,-.216,5.183),(.77,.893,1.))
def build():
    globe();installation()
