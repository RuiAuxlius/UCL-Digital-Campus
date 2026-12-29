"""Read-only Blender regression for UCL's three moving flag surfaces. Run with project Python."""
from pathlib import Path
import argparse, sys, json, hashlib, math, collections
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser()
ap.add_argument('scene',nargs='?',default='UCL_008')
args=ap.parse_args()
source=ROOT/'10_Master_Scenes'/(Path(args.scene).stem+'.blend')
output=ROOT/'16_QA'/('Flag_'+source.stem.split('_')[-1]+'.json')
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
digest=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source.resolve()))
s=bpy.context.scene
names=('University flag','Selvedge','Flag embroidery')
c=bpy.data.collections['06 Lantern and flag']
obs={n:next(x for x in c.objects if x.name.startswith(n)) for n in names}
print('Testing',[(k,len(v.data.vertices)) for k,v in obs.items()],flush=True)
requested=(1,20,43,85,168,337)
period=math.lcm(84,48)
extra=(2,336,338,356,379,421,504)
keynames=['Swell • sine','Swell • cosine','Flutter • sine','Flutter • cosine']
def read_co(verts):
    co=np.empty(3*len(verts),dtype=np.float32)
    verts.foreach_get('co',co)
    return co.reshape((-1,3)).astype('f8')
def norm(a):return np.linalg.norm(a,axis=-1)
def maxnorm(a):return float(norm(a).max())
def stats(o):
    keys=o.data.shape_keys
    seq=list(keys.key_blocks)
    assert [v.name for v in seq]==['Still air']+keynames
    action=keys.animation_data.action
    fc={f.data_path:f for layer in action.layers for strip in layer.strips for bag in strip.channelbags for f in bag.fcurves}
    curves=[fc[k.path_from_id('value')] for k in seq[1:]]
    b=read_co(seq[0].data)
    assert np.array_equal(b,read_co(o.data.vertices))
    offsets=np.array([read_co(k.data)-b for k in seq[1:]])
    return b,offsets,curves,dict(object=o.name,vertices=len(b),faces=len(o.data.polygons),action=action.name,shape_keys=[k.name for k in seq],drivers=len(keys.animation_data.drivers),
        channels=[dict(name=k.name,range=[k.slider_min,k.slider_max],keyframes=len(f.keyframe_points),frame_span=list(f.range()),modifiers=[m.type for m in f.modifiers],
            cyclic=any(m.type=='CYCLES' and not m.mute and m.mode_before=='REPEAT' and m.mode_after=='REPEAT' for m in f.modifiers)) for k,f in zip(seq[1:],curves)])
def values(crv,frame):return np.array([f.evaluate(frame) for f in crv])
def displacement(b,weights):
    x,y,z=b.T
    u=np.clip((-x-.03)/1.95,0.,1.)
    result=np.zeros_like(b)
    for j,(phase,amp) in enumerate([(6.66,.164),(12.1,.054)]):
        a,q=weights[2*j:2*j+2]
        phi=phase*u+.56*(z-25)
        v=amp*u*(a*np.sin(phi)+q*np.cos(phi))
        result[:,0]+=.132*v*u
        result[:,1]+=v
        result[:,2]+=.30*amp*u*(a*np.sin(phi-.74)+q*np.cos(phi-.74))
    return result
D={name:stats(o) for name,o in obs.items()}
check={}
check['three_meshes_visible']=not(c.hide_render or c.hide_viewport) and all(not(x.hide_viewport or x.hide_render) for x in obs.values())
check['twelve_unmuted_repeat_curves']=all(all(q['cyclic'] for q in d[3]['channels']) and not d[3]['drivers'] for d in D.values())
check['two_exact_periods_per_mesh']=all([int(b['frame_span'][1]-b['frame_span'][0]) for b in d[3]['channels']]==[84,84,48,48] for d in D.values())
weights=np.array([[values(d[2],f) for f in range(1,2*period+2)] for d in D.values()])
loop_error=float(np.max(np.abs(weights[:,:period+1]-weights[:,period:])))
sync_error=float(np.max(np.abs(weights-weights[:1])))
check['all_weights_repeat_over_two_cycles']=loop_error<1e-6
check['all_weights_match_across_meshes']=sync_error<1e-6
check['finite_weights']=bool(np.isfinite(weights).all())
faces=[list(p.vertices) for p in obs[names[0]].data.polygons]
def clothmetrics(cloth,edge,letters):
    grid=cloth.reshape(19,52,3)
    corners=grid[[0,-1]]
    rims=np.stack([corners[:,:-1,:],corners[:,1:,:]],axis=2)
    center=edge.reshape((2,51,2,5,3)).mean(axis=3)
    hem_error=maxnorm(center-rims)
    ink=letters.reshape((-1,6,3)).mean(axis=1)
    bvh=BVHTree.FromPolygons(cloth.tolist(),faces,all_triangles=False)
    gap=[bvh.find_nearest(q)[3] for q in ink]
    near=grid[:,0]-D[names[0]][0].reshape((19,52,3))[:,0]
    return dict(hem_max_centre_error_m=hem_error,letter_axis_max_cloth_gap_m=float(max(gap)),
        letter_axis_mean_cloth_gap_m=float(np.mean(gap)),hoist_max_displacement_m=maxnorm(near))
def geometry(pts):
    return {k:dict(rms_motion_m=float(np.mean(norm(v-D[k][0])**2)**.5),max_motion_m=maxnorm(v-D[k][0])) for k,v in pts.items()}
frames={};coordinates={};maxkeyerr=0;maxevalerr=0;maxidealerr=0
for fr in sorted(set(requested+extra)):
    s.frame_set(fr)
    dg=bpy.context.evaluated_depsgraph_get()
    coords={}
    for k,ob in obs.items():
        b,offset,keycurves,_=D[k]
        ev=ob.evaluated_get(dg)
        coords[k]=read_co(ev.data.vertices)
        actual=np.array([v.value for v in ob.data.shape_keys.key_blocks[1:]])
        w=values(keycurves,fr)
        maxkeyerr=max(maxkeyerr,float(np.max(np.abs(actual-w))))
        maxevalerr=max(maxevalerr,maxnorm(coords[k]-b-np.einsum('i,ijk->jk',w,offset)))
        maxidealerr=max(maxidealerr,maxnorm(coords[k]-b-displacement(b,w)))
    coordinates[fr]=coords
    if fr in requested:
        frames[fr]=dict(weights=w.tolist(),motion=geometry(coords),attachments=clothmetrics(*[coords[n] for n in names]))
        print('frame',fr,frames[fr]['attachments'],flush=True)
# Evaluate every sampled integer over a full repeat from the actual Blender F-curves.
# Compare their mixture to the unmodified dependency graph at the frames above.
trial=np.einsum('fi,ijk->fjk',weights[0,:period+1],D[names[0]][1])
travel=norm(np.diff(trial,axis=0))
spread=np.diff(trial,axis=0)
seam_change=maxnorm(spread[0]-spread[-1])
normal_change=norm(np.diff(spread,axis=0))
samples=D[names[0]][0][None,:,:]+trial
t=np.array([(q[0],q[1],q[2]) for q in faces]+[(q[0],q[2],q[3]) for q in faces],dtype=int)
areas=norm(np.cross(samples[:,t[:,1],:]-samples[:,t[:,0],:],samples[:,t[:,2],:]-samples[:,t[:,0],:]))/2
max_edge_drift=max(v['attachments']['hem_max_centre_error_m'] for v in frames.values())
max_ink_gap=max(v['attachments']['letter_axis_max_cloth_gap_m'] for v in frames.values())
max_hoist=max(v['attachments']['hoist_max_displacement_m'] for v in frames.values())
repeat={str(fr)+'→'+str(fr+period):{k:maxnorm(coordinates[fr][k]-coordinates[fr+period][k]) for k in names} for fr in (1,2,20,43,85,168)}
check['verified_blender_mixed_coordinates']=maxevalerr<1.e-5 and maxkeyerr<1.e-5
check['coherent_travelling_wave']=maxidealerr<1.e-5
check['geometry_matches_after_full_loop']=all(max(d.values())<1.e-5 for d in repeat.values())
check['no_degenerate_cloth_triangles']=bool(areas.min()>1.e-8)
check['anchored_hoist']=max_hoist<.001
check['hem_centres_on_cloth_edge']=max_edge_drift<.001
check['letter_axes_within_embroidery_radius']=max_ink_gap<.032
check['all_components_move_between_endpoints']=all(frames[f]['motion'][k]['max_motion_m']>.001 for k in names for f in (20,43,85,168))
check['continuous_at_frame_wrap']=seam_change<=float(normal_change.max())*1.12 and maxnorm(spread[-1])<.05
check['source_blend_unchanged']=digest==sha(source)
result=dict(source=source.name,sha256_source=digest,blender=bpy.app.version_string,frame_rate=s.render.fps/s.render.fps_base,
    method='Read-only Blender dependency-graph evaluation. Sampled positions checked against relative shape-key sums and analytic field. All integer action weights verified over two repeats. Edge and lettering axes measured at the six requested frames.',
    objects={k:d[3] for k,d in D.items()},frames=frames,periods_frames=[84,48],period_frames=period,period_seconds=period/(s.render.fps/s.render.fps_base),
    loop_comparisons_max_error_m=repeat,full_period=dict(peak_cloth_displacement_m=maxnorm(trial),peak_vertex_step_m=float(travel.max()),
    first_vertex_step_max_m=maxnorm(spread[0]),last_vertex_step_max_m=maxnorm(spread[-1]),seam_step_change_max_m=seam_change,
    interior_step_change_max_m=float(normal_change.max()),minimum_cloth_triangle_area_m2=float(areas.min()),maximum_hoist_motion_m=maxnorm(trial[:,::52])),
    max_weight_sync_error=sync_error,max_weight_repeat_error=loop_error,max_sampled_weight_error=maxkeyerr,max_sampled_shape_mix_error_m=maxevalerr,
    max_wave_equation_error_m=maxidealerr,max_hem_misalignment_m=max_edge_drift,max_ink_axis_gap_m=max_ink_gap,ink_radius_m=.032,
    checks=check,passed=all(check.values()))
output.write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps({'passed':result['passed'],'failed':[k for k in check if not check[k]],'stats':result['full_period'],'path':str(output)}),flush=True)
if not result['passed']:sys.exit(1)
