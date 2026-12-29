"""In-file viewer. Select one existing scene, then a static CAM number or a walk.
Selecting a photograph temporarily removes timeline camera bindings in that scene.
Set CAMERA to 0 and run this again to walk. No external files are accessed.
"""
SITE = 'L14'             # L06 / L07 / L10 / L14 / L17
CAMERA = 0               # 0 for the walk. For L14 still cameras use 1401 .. 1409
WALK = 1                 # index of the timeline cut to visit

import bpy

sc = next((s for s in bpy.data.scenes if s.get('Reading room ID') == SITE), None)
if sc is None:
    raise ValueError('Unknown SITE')
cuts = sorted(sc.timeline_markers, key=lambda m: m.frame)
walk_cameras = [o for o in sc.objects if o.type == 'CAMERA' and 'Travel m' in o]
if CAMERA:
    ob = next((o for o in sc.objects if o.type == 'CAMERA' and o.get('Camera ID') == CAMERA), None)
    if ob is None:
        raise ValueError('Choose an existing camera number for the selected site.')
    for m in cuts:
        m.camera = None
else:
    if not 1 <= WALK <= len(cuts):
        raise ValueError('This scene has %d walks.' % len(cuts))
    for j, m in enumerate(cuts, 1):
        m.camera = next(o for o in walk_cameras if o.name.startswith(SITE+' W%d /' % j))
    sc.frame_set(cuts[WALK-1].frame)
    ob = cuts[WALK-1].camera
bpy.context.window.scene = sc
sc.camera = ob
for a in bpy.context.screen.areas:
    if a.type == 'VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.overlay.show_overlays=False
print(sc.name, ob.name)

