"""Checks for street-study cameras on the saved London master.
Included in audit_walk.py before its usual corridor pass. No scene edits.
The 35 test rays per lens are evaluated against that same mesh corridor,
with each full length added to the set of query points (step <= 0.44 m).
"""
from mathutils import Vector
import bpy,math,numpy as np

def prepare(master,index,frames):
    records={};net={};names=set()
    # The workshop cuts two datum layers which already contain the Gordon
    # Square aperture. Validate every intermediate mesh and the final link.
    successors={}
    for addition in master['street_studies'].values():
        adjustment=addition.get('fabric_edits',{}).get('site_adjustment',{}) or {}
        for ch in adjustment.get('datum',[]):
            obj=ch['object'];old=ch['source'];new=ch['cut']
            assert (obj,old) not in successors
            before=bpy.data.meshes[old];after=bpy.data.meshes[new]
            assert before.use_fake_user and before!=after and ch['changed_polys']>0
            assert (len(before.polygons),len(after.polygons))==(ch['original'],ch['result'])
            area=adjustment['footprint_m2']
            assert all(abs(float(a)-area*round(float(a)/area))<.007 and a>0 for a in ch['area_m2'].values())
            successors[obj,old]=new
    for obj,old in successors:
        seen=set()
        while (obj,old) in successors:
            assert old not in seen
            seen.add(old);old=successors[obj,old]
        assert bpy.data.objects[obj].data==bpy.data.meshes[old]
    for key,study in master["street_studies"].items():
        g=bpy.data.collections[study['collection']]
        assert not g.hide_viewport and not g.hide_render
        for former in study.get('superseded',[]):
            old=bpy.data.collections[former['collection']]
            assert old.hide_render and old.hide_viewport and len(old.all_objects)==former['objects']
            assert old['Superseded by']==g.name
        stamps={ob.name for ob in g.all_objects}
        assert len(stamps)>10
        # Also count source objects belonging to instanced collections.
        for name in study['added_objects']:
            ob=bpy.data.objects[name]
            if ob.type!='CAMERA':continue
            i=int(name.split(' · ')[0].split()[1])
            assert index[i]==ob
            row=master['cameras'][str(i)]
            # Detach the translation from Blender RNA before an optional compact audit.
            eye=ob.matrix_world.translation.copy();az=ob.matrix_world.to_quaternion();direction=az@Vector((0,0,-1))
            target=Vector(row['target']);v=target-eye;length=v.length
            delta=(Vector(row['eye'])-eye).length
            offset=(v.normalized()-direction).length
            assert abs(ob.data.lens-row['lens'])<.00001 and delta<.00005 and offset<.00005,(i,delta,offset)
            assert abs(length-ob.data.dof.focus_distance)<.00005
            rec=dict(camera=name,study=key,group=g.name,position_error_m=delta,direction_error=offset,
                   lens_mm=ob.data.lens,target_m=length,clip_m=ob.data.clip_start)
            rays=[];far=length+max(3.0,length*.4)
            for j in range(-2,3):
                for k in range(-3,4):
                    a=ob.data.sensor_width/(2*ob.data.lens)
                    n=az@Vector((.264*k*a,.224*j*a,-1.)).normalized()
                    rays.append((eye,n,far))
                    frames.extend(np.linspace(tuple(eye),tuple(eye+n*far),1+math.ceil(far/.44)))
            records[str(i)]=rec
            net[str(i)]=(rays,study['added_objects'])
        expected=study.get('installed_cameras')
        active={i for i,v in records.items()if v['study']==key}
        if expected:assert set(expected)==active
        else:assert len(active)==12
        if study.get('ground_revision'):
            rev=study['ground_revision']
            for edit in rev['datum']['edits']+rev['annexes']:
                saved=bpy.data.meshes[edit.get('source',edit.get('original'))]
                tag=edit.get('cut',edit.get('result'))
                new=bpy.data.meshes[tag]
                if (edit['object'],tag) in successors:assert new.use_fake_user
                else:assert new==bpy.data.objects[edit['object']].data
                assert saved.use_fake_user
                assert new!=saved
                if 'cut'in edit:assert len(new.polygons)==edit['result']
                else:
                    from .gordon_cut import indices
                    typ,osm=indices(new)
                    original,old=indices(saved)
                    ids=list(map(int,edit['deleted']))
                    assert typ==original and not np.isin(osm,ids).any()
                    assert np.array_equal(old[~np.isin(old,ids)],osm)
    return records,net

def trace(ctx,tree,label):
    records,net=ctx
    for nr,rec in records.items():
        rays,ids=net[nr];hits=[];direct=[]
        for v,n,limit in rays:
            p,norm,i,r=tree.ray_cast(v,n,limit)
            name=label(i)
            closest=any(name.endswith('/'+ob)or name.endswith(' @ '+ob) for ob in ids)
            hits.append([round(r,4)if p is not None else None,name,closest])
            if closest:direct.append(r)
        rec.update(central_ray=hits[17],blocked_near_clip=sum(1 for s,n,d in hits if s is not None and s<=rec['clip_m']),
                   min_contact_m=min((x[0] for x in hits if x[0]is not None),default=None),study_hits=len(direct),ray_count=len(hits),rays=hits)
    return records
