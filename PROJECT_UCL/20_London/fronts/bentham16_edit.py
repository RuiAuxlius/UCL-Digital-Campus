"""Open the actual wall under Donaldson, leaving the reading room intact.
Measured against physical islands in UCL_015. Save each donor before cutting.
"""
from bentham16_parts import BAY0, PITCH, g

def shutters(name,lo,hi):
    # The return at the far end of the room belongs to the east facade.
    # Rainwater heads, eaves and the Donaldson upper lights remain in place.
    import numpy as np
    cen=(lo+hi)*.5
    x=abs(cen[:,0]);y=cen[:,1]
    rain=(abs(x-12.23)<.23)&(abs(y-52.7986)<.086)&(name.startswith('Lead deck') or name.startswith('Holder'))
    # The circular granite feet of the discarded paired arcade had
    # survived below the bottom of the upper wall cut. Select this
    # dimension only, leaving the continuous granite course intact.
    base=(name.startswith('Cornice')&(abs(x-12.333)<.002)&
          (abs(lo[:,2]-.334)<.002)&(abs(hi[:,2]-.798)<.002)&
          (abs(hi[:,0]-lo[:,0]-.578)<.002))
    return base|((x>11.649)&(x<12.716)&(hi[:,1]-lo[:,1]<3.761)&(lo[:,2]>.513)&(hi[:,2]<4.742)&~rain)

CUTS=[dict(collections=['Donaldson range'],box=(-12.76,BAY0-.01,.54,12.76,55.313,4.721),filter=shutters)]
CROWN=5.62
def section(lo,hi):
    """Split the eight prisms which originally crossed the new fanlights."""
    import numpy as np
    w=hi-lo
    mid=.5*(lo+hi)
    x,y,z=mid
    if not 11.56<=abs(x)<=12.13 or hi[1]<48.1 or w[1]<4.3:return
    if abs(abs(x)-11.759)<.002 and abs(w[0]-.411)<.002 and lo[2]>.901 and lo[2]<4.03 and hi[2]>4.:pass
    elif lo[2]>4.77 and hi[2]<5.17 and w[1]>31.829 and w[1]<31.831:pass
    else:return
    rows=[]
    if lo[1]<BAY0:
        new=hi.copy();new[1]=BAY0
        rows.append((lo.copy(),new))
    if hi[2]>CROWN:
        a=lo.copy()
        a[2]=CROWN
        a[1]=max(BAY0,lo[1])
        rows.append((a,hi.copy()))
    return rows

def adjust(scene):
    import bpy,bmesh,numpy as np
    from retain14 import survey
    from types import SimpleNamespace
    # The cut and donor data both use the untransformed Wilkins frame.
    site=SimpleNamespace(foot=[(0.,0.)],ang=0.)
    report={'altered':[],'prisms':0,'rainwater':0,'through_lights':6}
    for ob in list(bpy.data.collections['Donaldson range'].all_objects):
        if ob.type!='MESH' or ob.hide_render:continue
        rain=ob.name.startswith(('Lead deck','Holder'))
        if not rain and not ob.name.startswith(('Library wall','Cornice')):continue
        groups,lo,hi=survey(ob,site)
        chosen={}
        shifted=[]
        for j,(a,b)in enumerate(zip(lo,hi)):
            if rain:
                x,y,z=.5*(a+b)
                if abs(abs(x)-12.23)<.23 and abs(y-52.7986)<.086:
                    shifted.append(j)
                continue
            spans=section(a,b)
            if spans is not None:chosen[j]=spans
        if not chosen and not shifted:continue
        old=ob.data
        assert not old.shape_keys and np.max(np.abs(np.asarray(ob.matrix_world)-np.eye(4)))<1.e-5
        bm=bmesh.new();bm.from_mesh(old)
        if shifted:
            dy=BAY0+3*PITCH-(39.43+31.83*.42)
            for v,move in zip(bm.verts,np.isin(groups,shifted)):
                if move:v.co.y+=dy
            report['rainwater']+=len(shifted)
        if chosen:
            delete=np.isin(groups,list(chosen))
            bmesh.ops.delete(bm,geom=[v for v,remove in zip(bm.verts,delete)if remove],context='VERTS')
            for spans in chosen.values():
                for a,b in spans:
                    x,y,z=a;X,Y,Z=b
                    points=[bm.verts.new((u,v,w))for w in(z,Z)for u,v in((x,y),(X,y),(X,Y),(x,Y))]
                    for face in g.CUBE:bm.faces.new([points[i]for i in face])
            report['prisms']+=len(chosen)
        bm.normal_update()
        new=old.copy();new.name='016 • Open fanlights • '+old.name
        bm.to_mesh(new);bm.free();new.update()
        assert len(new.polygons)>0
        old.use_fake_user=True
        ob['016 • prior mesh']=old.name
        ob.data=new
        report['altered'].append([ob.name,len(chosen),len(shifted)])
    assert report['prisms']==8,report
    print('JBR • Wall openings',report,flush=True)
    return report
