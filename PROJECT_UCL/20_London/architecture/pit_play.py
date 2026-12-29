"""Full orchestra arrangement for Bloomsbury Theatre. A rehearsed stage
picture with the pit down and the two removable front rows off the deck.
Stations and instruments are production design, not a permanent inventory.
"""
from math import *
from random import Random
import geo,campus_api as api
from geo import group,mesh,beam,box,cyl,prism,sphere,instance,prototype,label
import pit_shell as well,pit_desks as desk,pit_strings,pit_keys
from pit_shell import X,LOW,A,H,HALF,BAY,STAIR,Face
PALETTE={**well.P,**desk.P,**pit_keys.PALETTE,**pit_strings.PALETTE,
         'pitShield':'acb9c5','pitWire':'c7ad80','pitBlue':'79c5e9','pitScarlet':'b8393d',
         'pitGlassFeet':'5e5e67','pitFelt':'362c2b','pitPaper':'f7ecde','pitBlack':'25232e',
         'pitBack':'3a3a41','pitRed':'94283c','pitHoney':'af9b7a','pitTint':'ffca80'}
POD=BAY+'10 Conductor'
BAND=BAY+'11 Music stands'
GEAR=BAY+'12 Instruments'
RACK=BAY+'13 Power and accessories'
PRACT=BAY+'14 Pit lights'
BLUE=(.751,.826,1.)
LIGHT=(1.,.819,.61)
def local(x,y,r,u,t,z):
    return X+x+u*cos(r)-t*sin(r),y+u*sin(r)+t*cos(r),z
def place(asset,x,y,r=0.,z=LOW,scale=1):
    instance(asset,(X+x,y,z),r,scale)
def jointed(name,v,r,k,n=6):
    for x,y in zip(v,v[1:]):beam(name,x,y,r,k,n)
def stand(x,y,orientation,raised=0.,papers=True,colour=LIGHT,focus=False,wide=1.,height=1.):
    # Local -Y is the musician's side. Keep every emitter clear of the hood.
    r=orientation
    place(desk.LAMP if papers else desk.PAD,x,y,r,LOW+raised,(wide,1.,height))
    if not papers:return
    place(desk.PAGES,x,y,r,LOW+raised,(wide,1.,height))
    src=local(x,y,r,0,-.045,LOW+raised+1.184*height)
    target=local(x,y,r,0,.018,LOW+raised+1.003*height)
    if focus:
        api.area('Desk • twin shade',src,1.16 if height<1.25 else 1.58,.254,.047,target,colour)
def platform():
    group(POD)
    x=X;y=70.258
    # Low two-part conductor's rostrum. Brass foot rail and case corners.
    h=.168
    box('Rostrum',(x,y,LOW+h*.5),(1.162,.836,h),'pitBlack',bevel=.011)
    box('Rostrum cloth',(x,y,LOW+h+.005),(1.146,.818,.01),'pitFelt')
    for dy in (-.414,.414):
        box('Edge',(x,y+dy,LOW+h-.006),(1.162,.014,.024),'pitHoney')
        for s in (-1,1):
            box('Cap',(x+s*.55,y+dy,LOW+.031),(.069,.016,.05),'msPewter')
            for k in (-.015,.015):beam('Rivet',(x+s*.55+k,y+dy-.011,LOW+.031),(x+s*.55+k,y+dy+.011,LOW+.031),.003,'msBolt',6)
    for u in (-.537,.537):
        cyl('Rostrum rail',(x+u,y-.359,LOW+.639),.016,.954,'pitBlack',12)
        cyl('Rail fixing',(x+u,y-.359,LOW+.183),.049,.023,'msBolt',12)
    beam('Rest',(x-.55,y-.359,LOW+1.114),(x+.55,y-.359,LOW+1.114),.032,'msPad',12)
    # The podium stand stands on the main deck, independently of the riser.
    stand(0,70.94,0.,focus=True,wide=1.24,height=1.238)
    # Cue monitor offset to the conductor's left and an adjacent foot switch.
    box('Confidence monitor',(X-.413,70.827,LOW+.494),(.284,.127,.156),'pitBlack',(.32,0,.124),.009)
    box('Input',(X-.407,70.765,LOW+.477),(.244,.006,.127),'msEbony',(.32,0,.124))
    box('Standby light',(X-.307,70.744,LOW+.425),(.013,.004,.005),'pitBlue')
    cyl('Monitor tilt bracket',(X-.413,70.827,LOW+.242),.017,.458,'msPewter',9)
    cyl('Monitor stand',(X-.413,70.827,LOW+.017),.094,.034,'msEbony',16)
    box('Pedal',(X-.297,70.533,LOW+.198),(.083,.132,.038),'msBlack',bevel=.007)
    # A baton laid across a case. No floating or suspended players.
    box('Baton case',(X+.345,70.039,LOW+.209),(.142,.457,.062),'msCover',bevel=.007)
    beam('Baton',(X+.319,69.884,LOW+.262),(X+.378,70.242,LOW+.249),.005,'msVellum',10,.0017)
    beam('Pear handle',(X+.311,69.839,LOW+.263),(X+.325,69.927,LOW+.26),.016,'msVarnish',12,.011)
def placekeys(x,y,r):
    group(GEAR)
    place('Pit • Keys',x,y,r)
    u,v,z=local(x,y,r,.025,-.56,LOW)
    place(desk.SEAT,u-X,v,r)
    # The stand on this keyboard bolts to the bridge at the back.
    for t in (-.261,.091):
        beam('Keyboard book rest',local(x,y,r,t,.199,LOW+.615),local(x,y,r,t,.237,LOW+.861),.01,'msPipe')
    u,v,z=local(x,y,r,-.085,.245,LOW)
    place(desk.PAGES,u-X,v,r)
    box('Rack back',local(x,y,r,-.085,.331,LOW+.991),(.462,.294,.013),'pitBlack',(desk.ROT,0,r))
    box('Rack lip',local(x,y,r,-.085,.236,LOW+.861),(.471,.033,.013),'msEnamel',(0,0,r))
    api.area('Book light • keyboard',local(x,y,r,-.09,-.13,LOW+1.322),2.55,.481,.118,local(x,y,r,0,.011,LOW+.751),LIGHT)
def percussion():
    group(GEAR)
    u=-4.452;y=73.774
    place('Pit • Drums',u,y,pi+.142)
    # Freestanding four-panel acoustic shield.
    group(RACK)
    frame=[(-5.575,73.451),(-5.18,72.845),(-4.39,72.769),(-3.591,72.803),(-3.294,73.348)]
    for k,(a,b)in enumerate(zip(frame,frame[1:])):
        angle=atan2(b[1]-a[1],b[0]-a[0]);d=dist(a,b)
        x=X+(a[0]+b[0])*.5;z=(a[1]+b[1])*.5
        box('Acrylic panel',(x,z,LOW+.736),(d-.012,.009,1.434),'pitShield',angle,.003)
        box('Cast edge',(x,z,LOW+1.451),(d-.013,.011,.006),'pitGlassFeet',angle)
        box('U shoe',(x,z,LOW+.039),(d-.004,.055,.066),'pitGlassFeet',angle)
        for h in (.318,1.247):
            cyl('Hinge',(X+a[0],a[1],LOW+h),.011,.131,'msPewter',9)
        if k==2:box('Red tab',(x,z-.006,LOW+1.377),(.059,.002,.013),'pitScarlet',angle)
    # Seat / stand coordinates use the floor, so the cymbal legs sit in the mat.
    box('Drum mat',(X+u,y,LOW+.0016),(1.961,1.827,.0032),'pitFelt',.066,.001)

def closer():
    # Chairs angle towards the conductor. Keep a central gangway running
    # all the way to stage left, behind the desk and in front of the backline.
    group(BAND)
    for side in (-1,1):
        for i,(u,y,r) in enumerate([(1.51,70.327,.844),(2.826,70.453,.875),(4.11,70.682,1.071),(5.481,70.991,1.002)]):
            a=side*r;x=u*side
            place(desk.CHAIR,x,y,a)
            u,v,z=local(x,y,a,.098*side,.687,LOW)
            if (side,i)==(-1,2):u=X-2.938;v=70.922
            stand(u-X,v,a,papers=(side,i)!=(-1,2),focus=i in (0,2)or side>0 and i==1)
        # Back row below the apron. The orchestral position changes with
        # the rig. Synchronised playback is from the theatre's grand piano.
    for x,y,a in ((-2.25,74.282,3.386),(-1.207,74.341,3.262),
                  (-2.94,73.872,3.497),(.011,74.154,3.041),(2.715,74.04,2.972),
                  (3.421,74.332,2.717),(4.372,74.004,2.736),
                  (-5.917,72.364,-2.013),(-4.337,72.305,-2.121)):
        place(desk.CHAIR,x,y,a)
        u,v,z=local(x,y,a,.02,.769,LOW)
        stand(u-X,v,a,focus=True)
    group(GEAR)
    place('Pit • Cello',-3.442,71.119,2.55)
    place('Pit • Cello',-5.923,71.597,.147)
    place('Pit • Violin',-1.97,71.418,-2.48)
    place('Pit • Violin',-.775,73.042,-.06)
    place('Pit • Horn',4.04,71.493,-1.36)
    place('Pit • Reeds',3.01,71.277,2.76)
    place('Pit • Reeds',3.627,72.932,-.11)
    place('Pit • Guitar',5.209,73.926,-.094)
    place(desk.VALET,5.994,73.876)
    place('Pit • Guitar',-2.919,74.848,.118)
    place('Pit • Reeds',1.357,71.379,2.16)
    place('Pit • Horn',3.013,73.09,2.27)
    placekeys(1.457,73.721,pi-.167)
def cables():
    # Rubber looms gather at the rear, clear of the pit stairs.
    group(RACK)
    for j in range(4):
        p=[(1.419,73.994),(2.228,74.164),(2.441,74.445),(2.408,74.872),
           (2.678,75.049),(3.673,75.099),(4.228,75.051),(4.752,74.727)]
        pts=[(X+x+.012*j,y+.014*j,LOW+.006)for x,y in p]
        pts[0]=(X+1.9516+.02564*j,73.5930-.004322*j,LOW+.006)
        jointed('Audio loom',pts,.0048,'orCable',6)
    for y in (74.301,74.721):
        box('Gaffer',(X+2.453,y,LOW+.013),(.211,.042,.002),'orBaffle',-.185)
    for u,y in ((-5.843,73.5),(5.82,73.01),(4.637,74.761)):
        box('I/O box',(X+u,y,LOW+.041),(.289,.201,.08),'pitBlack',bevel=.004)
        for i in range(4):
            for j in (0,1):
                cyl('XLR collar',(X+u-.093+.062*i,y-.047+.081*j,LOW+.086),.013,.009,'msNickel',9)
                cyl('XLR socket',(X+u-.093+.062*i,y-.047+.081*j,LOW+.09),.01,.009,'pitBlack',9)
        cyl('Test',(X+u+.108,y+.082,LOW+.084),.004,.003,'pitBlue',7)
    for u,y,r in [(-5.844,73.076,.187),(5.772,72.711,.144),(4.099,74.824,.178)]:
        jointed('Rubber coil',[(X+u+(r-.019*i/36)*cos(tau*i/36),y+(r-.019*i/36)*sin(tau*i/36),LOW+.009)
              for i in range(109)],.006,'msBlack',5)
    # Rug covers a real patch of the substage rather than the open passage.
    for u,y in [(-5.843,74.034),(5.948,73.389)]:
        f=Face(X+u,y,.07)
        f.b(0,0,LOW+.273,.311,.302,.546,'pitBlack','Powered box',.014)
        f.b(0,.155,LOW+.258,.29,.012,.491,'msFold','Speaker baffle')
        for z,r in ((.192,.118),(.419,.051)):
            f.rod((0,.167,LOW+z),(0,.157,LOW+z),r,'orPlate',20)
            f.rod((0,.17,LOW+z),(0,.164,LOW+z),r*.91,'pitBlack',20)
            f.rod((0,.173,LOW+z),(0,.164,LOW+z),r*.32,'msFold',15)
def lights():
    group(PRACT)
    for sx in (-1,1):
        for i,x in enumerate((1.55,4.174)):
            p=(X+sx*x,74.614,3.)
            box('Batten',p,(1.135,.067,.053),'msBlack')
            box('Opal',(*p[:2],2.971),(1.106,.036,.006),'orLamp')
            api.area('Under apron',(*p[:2],2.958),14.4,1.089,.136,(p[0],73.359,1.884),(1.,.759,.542))
        api.area('Orchestra • side', (X+sx*6.091,71.178,6.334),53.,1.552,.958,(X+sx*2.719,71.685,LOW+.44),BLUE)
    api.area('Orchestra • wash',(X,71.72,5.873),97.,5.21,1.96,(X,71.357,LOW+.34),(.869,.855,1.))
def music(proof=False):
    desk.kits()
    if not proof:
        pit_keys.kits();pit_strings.kits()
    else:
        for label,w,d,h in [('Drums',1.72,1.54,1.39),('Guitar',1.,.5,1.22),('Violin',.86,.51,.315),
            ('Reeds',.417,.284,.752),('Keys',1.48,.65,.772),('Horn',.41,.442,.721),('Cello',.52,.459,1.362)]:
            with prototype('Pit • '+label):box('Bound',(0,0,h/2),(w,d,h),'msGold')
    platform();closer();percussion();cables();lights()

def sightlines():
    # Dedicated eyes are independent of the recital dolly. 2080 and 2088
    # deliberately have height, so both deck edges remain readable.
    for n,name,u,y,z,a,b,h,lens in [
       (2080,'Two curves', .003,66.256,9.362,.001,72.847,2.382,20.64),
       (2081,'In the band', 1.613,72.217,LOW+1.413,-3.561,73.367,1.986,22.74),
       (2082,'Behind the conductor',.037,70.149,LOW+1.744,0.,75.956,3.911,17.73),
       (2083,'The open pit',-3.885,74.251,5.042,.499,70.911,2.071,18.32),
       (2084,'A seat at the keys',1.279,74.633,2.645,1.463,73.497,1.915,22.45),
       (2085,'The pit band',.311,72.327,2.364,2.116,73.956,1.919,23.56),
       (2086,'Brass and reeds',2.92,72.47,2.372,3.19,71.33,1.538,20.5),
       (2087,'Under the apron',-3.201,72.133,2.754,-4.497,73.863,1.77,24.63),
       (2088,'Players ready',5.312,68.065,6.782,-.663,72.651,2.305,18.95),
       (2089,'A two-page score',-.106,70.481,2.759,-.009,70.995,2.405,32.8),
       (2090,'Strings before the call',-2.677,72.814,2.679,-2.679,71.247,1.725,18.93),
       (2091,'Side stair from the pit',4.972,72.074,2.59,7.347,71.644,2.561,18.54),
       (2092,'Audience on the other side',-1.903,73.217,2.749,.581,68.371,4.373,23.),
       (2093,'The standby guitar',4.425,73.011,1.763,4.946,73.841,1.463,31.5),
       (2095,'Between the cymbals',-4.034,74.406,2.76,-4.555,73.731,1.818,25.)]:
        api.camera(n,'Orchestra • '+name,(X+u,y,z),(X+a,b,h),lens)
    path=[(6.874,71.696,A),(6.544,71.697,A),(6.291,71.697,A),(6.147,71.697,A)]
    path.extend((X+well.SIDE-(i+.5)*well.GO,STAIR,A-i*(A-LOW)/well.STEPS)for i in range(well.STEPS))
    path.extend((X+u,y,LOW)for u,y in [(6.258,71.699),(6.049,71.748),(5.778,71.958),(5.433,72.209),
        (4.921,72.35),(4.093,72.343),(3.061,72.295),(2.111,72.277),(1.531,72.238),(.728,72.218),
        (.185,72.226),(-.374,72.249),(-1.345,72.242),(-2.225,72.226),(-2.863,72.162)])
    api.route('Bloomsbury Theatre • down into the orchestra pit',well.points(path))
def standby():
    music();sightlines()
def materials():
    import bpy,finishes
    pit_strings.apply_materials()
    for k,h in PALETTE.items():
        if k in pit_strings.PALETTE:continue
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree or m.get('pit_material'):continue
        m['pit_material']=True;nt=m.node_tree
        bs=nt.nodes['Principled BSDF'];p=bs.inputs
        tone=finishes.rgb(h)
        if k in ('msBulb','msWarm','pitBlue','pitTint','orLamp')or k.endswith('LED'):
            p['Emission Color'].default_value=tone
            p['Emission Strength'].default_value={'msBulb':4.5,'msWarm':2.78,'orLamp':2.61,'pitBlue':2.55}.get(k,3.1)
            if hasattr(m,'cycles')and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
            continue
        metal=k in ('msPewter','msPipe','msStud','msBolt','msNickel','orPin','orPlate','orRolled','pitGlassFeet','orStrip','pitWire')or k.endswith(('Steel','Copper','Brass','Chrome'))
        seat=k in ('msPad','msFelt','msThread','orScrim','pitFelt','orPocket')or k.endswith('Cloth')
        glass=k=='pitShield' or k.endswith('Glass')
        if k=='pitShield':
            p['Transmission Weight'].default_value=.953;p['Roughness'].default_value=.041
            p['IOR'].default_value=1.488
            p['Base Color'].default_value=(.971,.986,.996,1.)
            mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.266
            air=nt.nodes.new('ShaderNodeBsdfTransparent');nt.links.new(air.outputs[0],mix.inputs[1])
            nt.links.new(bs.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
            continue
        p['Roughness'].default_value=.273 if metal else .781 if seat else .097 if glass else .458
        if metal:p['Metallic'].default_value=.834
        if seat:p['Sheen Weight'].default_value=.194
        if glass or k in ('pkIvory','pkEbony','msEnamel','msBlack','pkPearl','orFrame')or k.endswith('Wood'):
            p['Coat Weight'].default_value=.371;p['Coat Roughness'].default_value=.143
        if seat or k in ('orLino','orDado','msFold','msCover','msVellum','orDeck','orBaffle','orScrim') or k.endswith(('Wood','Skin')):
            pos=nt.nodes.new('ShaderNodeNewGeometry');pos.location=(-960,40)
            noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-680,74)
            noise.inputs['Scale'].default_value=453 if seat else 112. if k.endswith('Wood') else 261.
            noise.inputs['Detail'].default_value=2.5;nt.links.new(pos.outputs['Position'],noise.inputs['Vector'])
            small=nt.nodes.new('ShaderNodeBump');small.name='Pit • microfinish';small.location=(-304,22)
            small.inputs['Distance'].default_value=.00081 if seat else .00033
            small.inputs['Strength'].default_value=.207 if seat else .146
            nt.links.new(noise.outputs[0],small.inputs['Height']);nt.links.new(small.outputs['Normal'],p['Normal'])
def confirm(s,report):
    light=[l for l in s.objects if l.type=='LIGHT'and l.name.startswith(('Desk •','Book light •','Orchestra •','Under apron'))]
    report['orchestra_pit']=dict(layout='Full',lift_depths_m=[well.E1,well.E2],opening_m=2*well.HALF,level_m=LOW,
       stairs=well.STEPS,removed_seats=48,circle_seats=156,stalls_seats=341,lamps=len(light),
       plan_fit='research/pit_fit.json',stations=[*range(2080,2094),2095])
    s['Bloomsbury • layout']='Full orchestra / rows A and B removed / CAM 2080'

