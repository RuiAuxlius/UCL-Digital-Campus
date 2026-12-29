"""Clip the former Chadwick end bay and realign the original film camera.
Only explicit local collections in a copy of 014. Old mesh/action data kept.
No dependency on Blender while importing the GLB staging module.
"""
from south15_parts import X,Y
import math

REROUTE = (353,)
def reroute_eyes(k,v):
    """Metres relative to the gate. Rejoin the original courtyard walk."""
    import numpy as np
    if int(k)!=353:return v
    v=np.asarray(v,'d').copy()
    assert len(v)>12 and abs(v[0,0]-3.211)<.03 and abs(v[10,0]+1.353)<.03
    # Maintain a small clockwise drift into South Quad; no instantaneous
    # corner at the former false return, no change to the Foster approach.
    v[:10,:2]=np.asarray([(74.97,-68.571),(74.97,-66.435),(74.97,-63.194),
                          (74.97,-52.652),(74.957,-49.074),(74.902,-46.587),
                          (74.714,-42.191),(74.368,-36.873),(73.975,-31.207),
                          (73.745,-27.853)])-[X,Y]
    return v

def film(scene):
    import bpy
    o=next(o for o in scene.objects if o.name.startswith('CAM 21 · '))
    before=o.animation_data.action
    action=before.copy();action.name='015 • South Gate walk';before.use_fake_user=True
    o.animation_data.action=action
    fc={(curve.data_path,curve.array_index):curve for l in action.layers for s in l.strips
        for b in s.channelbags for curve in b.fcurves}
    fx,fy,yaw=fc['location',0],fc['location',1],fc['rotation_euler',2]
    amount=0
    for i,pt in enumerate(fx.keyframe_points):
        f,x=pt.co
        if f>845:break
        y=fy.evaluate(f)
        if y>=-23.72:break
        a=max(0.,min(1.,(-23.72-y)/2.99))
        a=a*a*(3.-2.*a)
        factor=1.-a*(78.18-X)/(78.18-71.85)
        # Move the effective heel of the film camera and correct yaw on the
        # curve into the quad. Preserve natural bob, pitch and frame timing.
        pt.co[1]=71.85+(x-71.85)*factor
        turn=yaw.keyframe_points[i]
        assert abs(turn.co[0]-f)<.1
        q=turn.co[1]
        turn.co[1]=q+math.remainder(math.atan2(factor*math.sin(q),math.cos(q))-q,math.tau)
        amount+=1
    fx.update();yaw.update()
    assert 141<amount<174 and abs(fx.evaluate(1)-X)<.004
    o['015 • prior action']=before.name
    return dict(object=o.name,source=before.name,action=action.name,keys=amount,
                duration=int(fx.keyframe_points[-1].co[0]),start_x_m=round(float(fx.evaluate(1)),4))

def adjust(scene):
    import numpy as np
    import bpy,bmesh
    d=bpy.data
    out={'clipped':{},'moved':{},'hidden':[]}
    def hide(o):
        o.hide_render=True;o.hide_viewport=True
        o['015 • replaced']='Gower Street South Gate'
        out['hidden'].append(o.name)
    def update(o,bm,key):
        old=o.data
        clone=old.copy();clone.name='015 • '+old.name;old.use_fake_user=True
        bm.to_mesh(clone);clone.update()
        assert len(clone.polygons)>0
        o['015 • prior mesh']=old.name;o.data=clone
        out[key][o.name]=[old.name,clone.name,len(old.polygons),len(clone.polygons)]
    def bounds(o):
        assert np.abs(np.asarray(o.matrix_world)-np.eye(4)).max()<1e-5 and not o.data.shape_keys,o.name
        x=[k[0]for k in o.bound_box];return min(x),max(x)
    def clip(o,x):
        lo,hi=bounds(o)
        if hi<=x:return
        if lo>x:return hide(o)
        bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                              dist=1.e-6,plane_co=(x,0,0),plane_no=(1,0,0),clear_outer=True)
        # A continuous solid backing from the replacement abuts both cuts.
        if bm.faces:update(o,bm,'clipped')
        else:hide(o)
        bm.free()
    # The former Gower fence was a single continuous component reaching
    # x=76.500 across the recalibrated South Gate. Keep the entire northern
    # run and end the last panel inside the new return post at x=73.251.
    c=d.collections['Cast iron · new returns']
    for n in ('Railing • iron','Low coping • granite'):
        old=c.objects[n]
        lo,hi=bounds(old)
        assert 76.49<hi<76.58 and lo<-82.9
        clip(old,73.253)
    c=d.collections['Chadwick Building']
    assert 'Structural core • stone.007' in c.objects
    for o in list(c.objects):
        if o.type=='MESH' and not o.hide_render:clip(o,73.33)
    c=d.collections['02 Floor 0']
    assert 'Partition • wallIvory.013' in c.objects
    for o in list(c.objects):
        if o.type=='MESH' and not o.hide_render:
            clip(o,73.759 if o.name.split(' • ')[0]in ('Slab','Floor','Ceiling','Partition')else 73.33)
    # Retain G08 centre aisle and lecturer position. A one-place right-side
    # desk replaces the former pair. Keep existing left side and all FF&E
    # clear of the opening. The remapped backing wall ends at x=73.76.
    c=d.collections['06 Classroom • G08']
    assert 'Carpet • tFelt.001' in c.objects
    for o in list(c.objects):
        if o.hide_render:continue
        if o.type=='EMPTY':
            if o.location.x>73.50:hide(o)
            elif o.location.x>73.27:
                assert 'table' in o.name
                o.location.x=73.135
                o.scale.x=.565
                out['moved'][o.name]='single desk'
        if o.type=='FONT' and o.location.x>=75.0:
            o.location.x-=1.57
            out['moved'][o.name]='board header'
        if o.type=='MESH':
            lo,hi=bounds(o)
            if hi<73.68:continue
            if lo>=75.0:
                o.location.x-=1.57
                out['moved'][o.name]='wall mounted'
                continue
            # Individually rigid wall fixtures; keep screen and board text
            # in their original aspect. Only trim the free board end.
            key=o.name.split(' • ')[0]
            if key in ('Carpet','Beam'):clip(o,73.761);continue
            bm=bmesh.new();bm.from_mesh(o.data)
            for p in bm.verts:
                x=p.co.x
                if key=='Speaker':
                    if x>74.:p.co.x-=1.57
                elif key in ('Luminaire','Diffuser'):
                    if x>72.8:p.co.x-=.51
                elif key in ('Motor','Tray','Rebate','Panel'):
                    if x>74.3:p.co.x-=1.21
                    elif x>73.65:p.co.x-=.363
                elif x>74.95:p.co.x-=1.57
                elif x>73.65:p.co.x-=1.25
            update(o,bm,'moved');bm.free()
    out['film']=film(scene)
    bpy.context.view_layer.update()
    return out

