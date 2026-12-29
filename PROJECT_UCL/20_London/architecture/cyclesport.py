"""Gower Street cycling by the gates. In production the city scene imports a
self-contained, armature-driven group built with tools/cycling.py. Motion is
defined in this file so tests can run independently of the Blender session.
"""
from math import *
from pathlib import Path
import numpy as np
import streets,transport
from campus_api import camera,CAMERAS
D=Path(__file__).resolve().parents[1]
BANK=D/'data'/'cast'/'Runners.blend'
GEAR=(16,14,17)
CLOCK=(0.,4.1,7.7,15.21,18.41,30.734,34.964,41.72,44.68,53.03,56.13,60.)
D0=transport.distance(0.)
def smooth(t):
 u=min(1.,max(0.,t));return u*u*(3.-2.*u)
def rolling(t,k):
 # Lead foot at 2 o'clock. The chain overruns as both stream and bicycle
 # settle. The last half-turn is clocked to support the same planted foot.
 t=max(0.,min(t,60.))
 d=transport.distance(t)
 angle=.949+k*.197
 u=transport.distance(38.);v=transport.distance(60.)
 if d<u:
  angle+=tau*d*GEAR[k]/u
 else:
  angle+=tau*(GEAR[k]+(d-u)*[8,7,8][k]/(v-u))
 support=0.
 for close,depart in [(7.7,15.21),(34.964,41.72),(56.13,99.)]:
  support+=smooth((t-close+.781)/.928)*(1.-smooth((t-depart+.346)/1.024))
 return d,angle,support
def placement(r,t):
 d=transport.distance(t);sign=r['lane'];x=r['base']+sign*d
 u=(4.071+r['drift']+.039*sin(x*.311+.472*r['id']))*sign
 y=streets.centre(x)+u
 a=streets.bearing(x)-sign*pi/2+.005*sin(x*.491)
 return (x,y,streets.stz(u)+.002),a
def slots():
 return [dict(id=i,base=base,lane=sg,model=k,drift=a,label=f'Velo {i+1:02d} · Gower')for i,(base,sg,k,a)in enumerate([
 (-11.489,1,0,.026),(-52.106,1,1,.096),(-99.621,1,2,-.094),(59.313,1,2,-.048),(93.317,1,0,.093),(200.028,1,1,-.029),
 (-3.984,-1,1,-.126),(43.103,-1,2,.136),(81.541,-1,0,.072),(159.145,-1,1,-.048),(231.047,-1,2,.065),(347.821,-1,0,.127)])]
def stamps():return np.unique(np.r_[np.arange(0,1441,4),np.rint(np.array(CLOCK)*24)]).astype(int)
def build():
 for i,label,xyz,t,mm in [
 (796,'Cycleway by Cruciform',(-51.443,-67.884,1.066),(-42.217,-69.427,.972),70.),
 (797,'Northbound',(11.113,-79.731,1.258),(27.98,-78.296,1.057),86.),
 (798,'By the crossing',(-4.642,-66.703,1.187),(-11.462,-70.031,1.142),53.),
 (799,'Commuter light',(-23.74,-68.937,.602),(-42.83,-69.362,1.31),110.)]:
  camera(i,label,xyz,t,mm)
def animate(s,cam,report):
 import bpy
 with bpy.data.libraries.load(str(BANK),link=False)as(a,b):
  b.collections=[c for c in a.collections if c.startswith('Pedal ')]
 lookup={int(c.name.split()[1]):c for c in b.collections}
 for c in lookup.values():
  for part in c.objects:
   if part.get('study') and part.type=='MESH':
    import people
    ma=part.data.materials[0];people.tint(ma)
    p=bpy.data.materials.get('Twill • '+part['study'])
    if p and p.get('costume'):part.data.materials[0]=p
 col=bpy.data.collections.new('43 Moving traffic / Cycles');s.collection.children.link(col)
 plan=slots()
 shade=[(1.,1.,1.),(.65,.72,.37),(.34,.57,.69),(1.72,.65,.42),(.914,.44,.329),(.238,.268,.497),(.284,.617,.347),(.628,.839,.743),(1.039,.823,.726),(.473,.597,.883),(.94,.861,1.61),(.325,.362,.496)]
 for r in plan:
  c=bpy.data.collections.new(r['label']);col.children.link(c)
  root=bpy.data.objects.new(r['label'],None);root.empty_display_type='CIRCLE';root.empty_display_size=.311
  root['saddle']=True;root['road']='Gower Street';root['cyclist_id']=r['id']
  c.objects.link(root)
  source=lookup[r['model']];parts={}
  for o in source.objects:
   t=o.copy();parts[o]=t;c.objects.link(t)
   if t.get('study') and t.type=='MESH':t.color=(*shade[r['id']%len(shade)],1.)
  for ob,new in parts.items():
   new.parent=parts.get(ob.parent,root)
   for m in new.modifiers:
    if m.type=='ARMATURE'and m.object in parts:m.object=parts[m.object]
  from fastcurves import curves
  frames=[int(f)+1 for f in stamps()];positions,thetas=zip(*(placement(r,float((f-1)/24.)) for f in frames))
  curves(root,frames,{'location':positions,('rotation_euler',2):thetas})
  r['node']=root.name
  r['people']=next(t['study']for t in parts.values()if t.type=='ARMATURE')
 bpy.data.batch_remove(ids=[o for c in lookup.values()for o in c.objects])
 bpy.data.batch_remove(ids=list(lookup.values()))
 report['cycles']=plan
 print('Riding',len(plan),'bicycles',flush=True)

