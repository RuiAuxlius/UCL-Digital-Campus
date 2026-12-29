"""A small interval at the orange cafe tables, scoped to the Noon study.
The table, notebook, paper ticket and takeaway cups are fictitious props.
Use the board coordinates for support; keep each rim editable.
"""
import os,json,math,numpy as np,bpy,bmesh
from math import sin,cos,pi,tau
from random import Random
from pathlib import Path
from mathutils import Vector,Matrix
from perennials16 import finish,solid
from stock16 import die,material
from letterpress16 import D,L,sha
from masonry16 import Pieces
LAYER='Gordon Street   /   Coffee break'
def on_table(s,key):
 f=sorted([o for o in s.objects if o.instance_collection and 'Gordon • orange table'in o.instance_collection.name],key=lambda q:abs(q.matrix_world.translation.x-key))[0]
 assert abs(f.matrix_world.translation.x-key)<.272
 return f.matrix_world@Matrix.Translation((0,0,.797))
def holder(c,title,t):
 a=bpy.data.objects.new(title,None);c.objects.link(a)
 a.empty_display_size=.017;a.empty_display_type='PLAIN_AXES'
 a.matrix_world=t
 return a
def turn(c,parent,name,profile,mat,n=80,offset=(0.,0.,0.),squash=1.):
 # Closed turned surface about the local vertical. The radius is kept
 # positive at the axis to make the central dimple in the base.
 vs=[];fs=[]
 for i,(r,z)in enumerate(profile):
  for j in range(n):
   a=tau*j/n
   vs.append((r*cos(a)+offset[0],r*sin(a)*squash+offset[1],z+offset[2]))
   k=(i+1)%len(profile);v=(j+1)%n
   fs.append((n*i+j,n*i+v,n*k+v,n*k+j))
 o=solid(name,c,vs,fs,[mat]);o.parent=parent
 for p in o.data.polygons:p.use_smooth=True
 return o
def cup(c,t,u,v,colors,j):
 a=holder(c,'Paper cup   '+str(j+1),t@Matrix.Translation((u,v,0.)))
 a['Foot radius']=.03;a['Stands on']='Gordon   /   Boarded cafe table'
 cream,ink,kraft,merlot,foil=colors
 turn(c,a,'Rolled fibre',[(.0005,.004),(.0298,.004),(.0298,.0),(.0306,.0),(.0317,.0024),(.0446,.113),(.0445,.1141),(.0439,.1141),(.0302,.0056),(.0005,.0056)],cream)
 turn(c,a,'Moulded seam',[(.0441,.1116),(.0458,.1121),(.0461,.1136),(.0453,.1146),(.0439,.1148),(.0431,.1136),(.0432,.1127)],cream)
 turn(c,a,'Paper sleeve',[(.034,.0252),(.0354,.0252),(.0417,.0774),(.04148,.0782),(.0401,.0782),(.0396,.0776),(.0338,.0256)],merlot if j==0 else kraft)
 for z in [.0287,.0301,.0737]:
  r=.03541+(z-.0252)*.12069
  turn(c,a,'Edge foil',[(r-.00011,z),(r+.00014,z),(r+.00033,z+.00049),(r-.00003,z+.00049)],foil)
 lid=ink if j==0 else cream
 p=[(.0007,.115),(.0435,.115),(.0448,.11),(.0461,.1097),(.04684,.1107),(.04673,.1138),(.0461,.1153),
    (.04365,.1156),(.0431,.1162),(.0416,.1226),(.04098,.1233),(.03216,.1233),(.03141,.1228),(.0303,.1189),(.0292,.11862),(.0007,.11862)]
 turn(c,a,'Lid',p,lid,104)
 turn(c,a,'Drinking recess',[(.0001,.12329),(.00647,.12329),(.00627,.12343),(.0001,.12343)],ink,48,(.0,.0364,.0),.353)
 turn(c,a,'Turned lip',[(.006,.12325),(.00707,.12323),(.00678,.12364),(.00637,.12381),(.006,.12368)],lid,56,(0,.0364,0),.391)
 turn(c,a,'Dimple',[(.023,.11853),(.024,.11856),(.02395,.11903),(.02313,.11907)],lid,72)
 return a
def front(c,t):
 # Face the ticket towards the chair. Keep all corners within one board.
 a=holder(c,'Counterfoil   /   Gordon Street',t@Matrix.Translation((-.023,.085,.000304))@Matrix.Rotation(pi+.117,4,'Z'))
 uv,faces,info=die();v=np.column_stack([.001*(uv[:,0]-79),.001*(uv[:,1]-33),np.zeros(len(uv))])
 v[:,2]=.00141*np.exp(-(((v[:,0]-.079)/.021)**2+((v[:,1]+.033)/.021)**2))
 xyz=np.vstack((v,v-[0.,0.,.000304]))
 g=bpy.data.meshes.new('Outdoor counterfoil')
 g.from_pydata(xyz.tolist(),[],faces);assert not g.validate()
 g.update();layer=g.uv_layers.new(name='Press')
 for face in g.polygons:
  face.material_index=int(face.index>=info['flat'])
  face.use_smooth=face.index<2*info['flat']
  for k in face.loop_indices:
   u,w=uv[g.loops[k].vertex_index%len(uv)]
   layer.data[k].uv=(u/158,w/66)
 g.materials.append(material());g.materials.append(finish('Deckle','D4C29E'))
 o=bpy.data.objects.new('Stalls C8   /   Gordon Street',g);c.objects.link(o);o.parent=a
 o['Perforations']=info['holes'];o['Die']=sha(L/'Letterpress.json')
 return a,info
def paper(c,t,colors):
 p=holder(c,'Seminar notes',t@Matrix.Translation((-.028,.164,0.))@Matrix.Rotation(.086,4,'Z'))
 cream,ink,kraft,merlot,foil=colors
 items=set(c.objects)
 g=Pieces(c)
 g.slab('Oxford linen',-.082,.082,-.111,.111,0.,.00127,merlot)
 g.slab('Off-white laid paper',-.080,.080,-.109,.109,.00127,.01334,cream)
 g.slab('Oxford linen',-.082,.082,-.111,.111,.01334,.01448,merlot)
 g.slab('Linen back',-.083,-.08,-.111,.111,0.,.01427,merlot)
 g.slab('Vertical ribbon',.061,.067,-.111,.111,.01448,.01513,ink)
 for i in range(45):
  g.slab('Stacked leaves',-.08002,.08002,-.10902,.10902,.00157+i*.000255,.00163+i*.000255,kraft)
 for y,n in [(.013,.023),(.009,.048),(.005,.034),(-.013,.029),(-.016,.014)]:
  g.slab('Hot-foil rule',-n*.5,n*.5,y-.00023,y+.00023,.01448,.01455,foil)
 g.draw()
 for ob in set(c.objects)-items:ob.parent=p
 pen=holder(c,'Drawing pen',t@Matrix.Translation((-.145,.169,.00551))@Matrix.Rotation(-.064,4,'Z')@Matrix.Rotation(pi/2,4,'X'))
 turn(c,pen,'Black lacquer',[(.00015,-.068),(.0043,-.068),(.0053,-.064),(.0053,.059),(.001,.071),(.00015,.071)],ink,24)
 turn(c,pen,'Ring',[(.0051,-.031),(.00551,-.031),(.00551,-.028),(.0051,-.028)],foil,24)
 return p
def apply(scenes):
 c=bpy.data.collections.new(LAYER);s=scenes[0]
 for a in scenes:a.collection.children.link(c)
 c.color_tag='COLOR_02'
 colors=[finish('Paper cup','EBDDCB'),finish('Coffee lid','282123',.36),finish('Kraft','AA7851'),finish('Claret','732435'),finish('Logo foiling','CEA369',.29,.75)]
 x=on_table(s,20.267);y=on_table(s,23.861)
 cup(c,x,.191,-.086,colors,0)
 cup(c,y,.183,.083,colors,1)
 a,info=front(c,x);paper(c,y,colors)
 s.view_layers[0].update()
 return dict(press=sha(L/'Letterpress.json'),code=sha(Path(__file__)),ticket=info,objects=len(c.objects),
  centre=np.array(a.matrix_world.translation).round(7).tolist())
def verify(s,info):
 c=bpy.data.collections[LAYER];n=info['objects']
 assert c.name in s.collection.children and len(c.objects)==n
 assert info['code']==sha(Path(__file__))and info['press']==sha(L/'Letterpress.json')
 ticket=c.objects['Stalls C8   /   Gordon Street']
 assert len(ticket.data.polygons)==info['ticket']['faces']==3448
 assert ticket['Perforations']==25
 bpy.context.window.scene=s;s.view_layers[0].update()
 g=bpy.context.evaluated_depsgraph_get();poses=[]
 for o in c.objects:
  if 'Foot radius'in o:
   poses.extend(o.matrix_world@Vector((.0302*cos(i*tau/13),.0302*sin(i*tau/13),0.))for i in range(13))
 poses.extend(ticket.matrix_world@Vector((x,y,-.000304))for x in (-.077,.0,.077)for y in (-.031,.031))
 dz=[]
 # Use the evaluated board mesh via the real transforms in the depsgraph.
 # A scene-level test can hit the base of the cup at exactly the same t.
 mats=[(str(q.object.original.name),q.matrix_world.copy())for q in g.object_instances if 'Boarded cafe table'in q.object.name]
 assert len(mats)>=2
 for pt in poses:
  ob,m=min(mats,key=lambda a:(a[1].translation-pt).length)
  ob=bpy.data.objects[ob].evaluated_get(g)
  start=m.inverted()@(pt+Vector((0.,0.,.007)))
  ok,p,_,_=ob.ray_cast(start,Vector((0.,0.,-1)),distance=.014)
  assert ok and 'Boarded cafe table'in ob.name,(pt,start,ob,ok)
  dz.append(1000*abs(pt.z-(m@p).z))
 assert max(dz)<.026
 return dict(tests=len(dz),worst_mm=round(max(dz),6))
