"""Local stationing and smooth sightlines. Integer IDs are shared with the
campus viewer, whose playback timebase matches the Blender 24 fps clock.
"""
from sightlines import camera
from fastcurves import curves
def animate(cam,col,routes):
 result={}
 for i,(title,raw) in enumerate(routes.items(),90):
  if i>=120:i+=180
  if i>=400:i+=600
  if i>=1300:i+=700
  frames,xyz,angles,total,stats=camera(raw)
  ob=cam(i,title,xyz[0],xyz[-1],23.5,col)
  ob['frames']=int(frames[-1]);ob['walk_metres']=total;ob['Peak rotation ° per frame']=stats['angle_step']
  curves(ob,frames,{'location':xyz,'rotation_euler':angles})
  result[title]=dict(id=i,frames=int(frames[-1]),length=round(total,2),**stats)
 return result

