"""Opt-in keyed London day for the last twelve seconds of either edited camera."""
def animate_day(s,cam):
    if cam not in (11,28):raise ValueError('Choose CAM 11 or CAM 28 for the day sequence.')
    start=2401 if cam==11 else 1153
    L=bpy.data.lights;sun=bpy.data.objects['Solar key'];nt=s.world.node_tree.nodes
    # Lighting keys are additive to the saved geometry and camera actions.
    # One overcast sky is used across the clip to avoid hard image switches.
    times=[(0,'rain',14.7),(1,'winter',7.1),(42,'overcast',9.3),(105,'summer',13.1),(169,'summer',15.2),(206,'autumn',16.55),(244,'blue',18.2),(287,'night',20.6)]
    for df,name,hr in times:
        f=start-1 if df==0 else start+df
        apply(s,name);nt['Radiance'].image=tex(SKIES[0]+'_hdri.hdr')
        if df:
            p=solar(258,hr);sun.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler()
            if p.z<0:sun.data.energy=0
        for node,idx in [('Background',1),('Skylight',2)]:
            nt[node].inputs[idx].keyframe_insert(data_path='default_value',frame=f,group='London day')
        sun.keyframe_insert(data_path='rotation_euler',frame=f,group='London day')
        for k in ['color','angle']:sun.data.keyframe_insert(data_path=k,frame=f,group='London day')
        for light in L:light.keyframe_insert(data_path='energy',frame=f,group='London day')
        s.view_settings.keyframe_insert(data_path='exposure',frame=f,group='London day')
        for m in bpy.data.materials:
            if m.node_tree and (n:=m.node_tree.nodes.get('Practical intensity')):n.outputs[0].keyframe_insert(data_path='default_value',frame=f,group='London day')
    apply(s,'rain');s['Weather']='diurnal';s.frame_set(1)
