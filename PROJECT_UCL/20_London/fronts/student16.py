"""Gordon Square / Student Centre. Reversible 016 insert for the London master.
See student16.md for photographic controls, scope and model limitations.
"""
from student16_parts import *
import student16_gordon as street
import student16_entry as entrance
import student16_roof as roof
import student16_forum as forum
import student16_side as side
import student16_study as study
import student16_details as details
import student16_terrace as terrace

name='Student Centre'
base='Student 16'
ang=0.
# Control polygon around way 681098586 in the project frame.
foot=[(X,Y),(21.567,88.287),(21.568,71.803),(14.125,71.79),
    (14.13,56.319),(14.124,55.046),(14.651,55.048),(16.339,55.056),
    (18.307,55.058),(20.548,55.066),(35.239,55.101),(41.285,55.119),
    (43.417,55.126),(47.505,55.135),(47.513,57.398),(47.505,72.392),
    (55.749,72.414),(55.747,87.218),(51.347,87.204),(46.815,87.195),
    (46.813,88.356)]
REPLACE=['Portland frame and bronze fins','Deep reveals and vent panels',
         'Clerestory, light beams and folded eaves']

def cut(collection,x0,x1,y0,y1,z0,z1,**kwargs):
    return dict(collections=[collection],box=point(x0,y0,z0)+point(x1,y1,z1),**kwargs)

def older_guard(name,lo,hi):
    return name.split(' • ',1)[0] in ('Recessed heel','Top rail','Rounded oak capping','Fin')
def older_herbs(name,lo,hi):
    return name.split(' • ',1)[0]=='Rosemary'

def raft_filter(x,y,z,w,d):
    # Each backing, timber blade and strip occupies a known connected island
    # in the original model. Avoid cutting other joinery in the same mesh.
    def select(name,lo,hi):
        m=name.rsplit(' • ',1)[-1].split('.')[0]
        offsets={'scSmoke':0.,'oakMid':-.085,'opalWarm':-.149}
        if m not in offsets:return False
        zz=z+offsets[m]
        dx=w*.5 if m=='oakMid' else .002
        dy=d*.5 if m=='opalWarm' else .002
        v=.5*(lo+hi)
        return (abs(v[:,0]+X-x)<dx)&(abs(v[:,1]+Y-y)<dy)&(abs(v[:,2]-zz)<.002)
    return select

CUTS=[
    cut('Social study and entrance',32.,38.31,84.37,86.68,.038,3.72),
    cut('Gordon entrance and forum',26.78,31.066,77.80,78.94,.05,1.12),
    cut('Study rooms.003',21.74,46.526,86.475,86.854,18.801,22.35),
    cut('Terraces and north lights',21.61,55.68,86.94,88.3,18.793,20.11),
    cut('Stock brick reveals and loggia',47.19,47.577,63.5,63.72,.033,19.0),
    cut('Study rooms.003',46.459,46.524,72.443,72.49,20.49,20.67),
    cut('Gallery and stair.003',34.541,44.183,65.087,65.112,18.803,19.904,filter=older_guard),
    cut('Gallery and stair.003',32.094,44.183,74.087,74.112,18.803,19.904,filter=older_guard),
    cut('Terraces and north lights',14.41,46.43,55.78,60.56,19.365,19.455,filter=older_herbs)]
for j,(x,y,z,w,d) in enumerate(forum.RAFTS):
    col='Gordon entrance and forum' if j<2 else 'Garden entrance' if j<6 else (
        'Study rooms','Study rooms.001','Study rooms.002')[(j-6)//3]
    CUTS.append(cut(col,x-w/2,x+w/2,y-d/2,y+d/2,z-.156,z+.006,
                    filter=raft_filter(x,y,z,w,d)))

RETAIN_FINISH=dict(fcStone='Taupe',fcIvory='Pale',fcFossil='Ivory',fcDove='Grey',
    fcWall='Fossil',fcPaste='Cast',fcVein='Joint',fcGrit='Tread',fcHand='Rail',
    fcHandrail='Frame',fcPore='Joint',fcLED='Tape',fcSeat='Oak',fcBoard='Flax',
    fcStudio='Sawn',fcCut='Honed',fcEdge='End',fcNickel='Inox',fcSilver='Silver',fcEnd='Edge',
    concreteFine='Fossil',terrazzo='Jute',stTrim='Frame',stOak='Sawn',
    stSteel='Graphite',stBronze='Anodised')

# Old linked furniture. All poses are in the pre-existing campus frame.
L4_MOVES=(
    ('shared station 2',30.556,84.97,30.556,83.182),
    ('shared station 2',37.693,84.97,37.693,83.182),
    ('shared station 2',43.806,84.97,43.806,83.182),
    ('planter',43.931,82.656,28.235,83.682),
    ('planter',34.641,82.656,33.113,81.938),
    ('printing station',22.837,83.16,22.442,80.458),
    ('smart lockers',34.754,82.985,34.208,84.317))

def fixture_location(obname,x,y,z):
    if ('terminal' in obname and abs(x-28.929)<1.4 and
            abs(y-78.362)<.02 and abs(z-1.099)<.01):
        return x,y,G+entrance.COUNTER+.0005
    if abs(z-L[3])<.01:
        for kind,u,v,a,b in L4_MOVES:
            if kind in obname and abs(x-u)<.01 and abs(y-v)<.01:
                return a,b,z

def adjust(scene):
    # Only direct meshes in the original Student Centre may change material.
    # No edit to reusable furniture collections, other buildings, bundled
    # characters or paths. The unmodified master keeps every original object.
    import bpy,sys,numpy as np
    from fabric import finish
    mod=sys.modules[__name__]
    d=bpy.data;edit=dict(retinted={},relocated={},trimmed={})
    upper=('Gallery and stair','Gallery and stair.001','Gallery and stair.002','Gallery and stair.003')
    for group in ('Gordon entrance and forum','Social study and terrace','Printing and smart lockers',*upper):
        for ob in d.collections[group].objects:
            if ob.hide_render:continue
            if ob.type=='EMPTY' and ob.instance_collection:
                x,y,z=map(float,ob.location)
                dst=fixture_location(ob.name,x,y,z)
                if dst is None:continue
                ob['015 • xyz']=(x,y,z)
                ob.location=dst
                edit['relocated'][ob.name]=[[x,y,z],list(dst)]
            if (group!='Gordon entrance and forum' and group not in upper) or ob.type!='MESH':continue
            # The slab used to meet a spandrel. The new unbroken tall windows
            # reveal its edge, so return it inside the sealed curtain wall.
            m=ob.name.split(' • ',1)[0]
            if m not in ('Slab','Floor finish','Recessed heel','Rounded oak capping'):continue
            if group in upper and m not in ('Slab','Floor finish'):continue
            old=ob.data
            mat=np.array(ob.matrix_world)
            v=np.empty((len(old.vertices),3),'f4')
            old.vertices.foreach_get('co',v.ravel())
            p=v@mat[:3,:3].T+mat[:3,3]
            if group in upper:
                # Existing slab corners on the two depths of the Gordon
                # elevation. Match the survey layer by y, so the corners
                # shared in x by the wing and the main bay stay watertight.
                broad=np.abs(p[:,1]-88.32)<.001
                east=np.abs(p[:,1]-87.20)<.001
                mask=broad|east
                if not mask.any():continue
                p[broad,1]=87.876
                p[east,1]=86.846
            else:
                mask=(p[:,1]>86.548)&(p[:,2]>2.732)&(p[:,2]<4.176)
                if not mask.any():continue
                # Keep the same pitch sequence on the shortened rails.
                factor=(87.865-86.548)/(p[mask,1].max()-86.548)
                if factor>=1:continue
                p[mask,1]=86.548+(p[mask,1]-86.548)*factor
            local=(p-mat[:3,3])@np.linalg.inv(mat[:3,:3]).T
            new=old.copy();new.name='016 • '+old.name
            new.vertices.foreach_set('co',np.ascontiguousarray(local,'f4').ravel())
            new.update()
            old.use_fake_user=True;ob['015 • untrimmed']=old.name;ob.data=new
            edit['trimmed'][ob.name]=[old.name,new.name,int(mask.sum())]
    omit={q.name for group in REPLACE for q in d.collections[group].all_objects}
    for ob in d.collections['23 Student Centre'].all_objects:
        if ob.type!='MESH' or ob.hide_render or ob.name in omit:continue
        old=ob.get('finish')
        if old not in RETAIN_FINISH or ob.data.users!=1 or len(ob.data.materials)!=1:continue
        src=ob.data.materials[0]
        new=k(RETAIN_FINISH[old])
        dst=finish(new,base,mod)
        src.use_fake_user=True;ob['015 • surface']=src.name;ob['015 • finish']=old
        ob.data.materials[0]=dst;ob['finish']=new
        edit['retinted'][old]=edit['retinted'].get(old,0)+1
    return edit

def build():
    street.elevation();entrance.build();roof.build()
    side.build();forum.build();study.build();details.build();terrace.build()

def cameras():
    shots=[
        (2600,'The three Gordon bays',(35.21,100.43,6.113),(35.177,88.39,8.61),11.38),
        (2601,'Folded skyline',(7.699,106.348,1.707),(31.79,88.38,10.887),20.3),
        (2602,'The bronze canopy',(37.45,93.86,2.17),(35.195,87.65,2.389),19.6),
        (2603,'Gathering place',(35.43,82.027,1.4),(36.,67.,5.1),18.5),
        (2604,'Oak tiers to clear sky',(34.66,75.39,1.065),(35.96,69.68,5.13),11.15),
        (2605,'Above the forum',(37.55,74.985,16.37),(38.13,67.71,22.75),17.),
        (2606,'North gallery',(37.6,64.1,13.6),(38.04,74.2,12.6),13.9),
        (2607,'Courtyard flank',(60.86,63.087,2.2),(47.,63.87,8.19),14.6),
        (2608,'Roof reading room',(40.447,63.64,20.21),(38.49,61.143,19.82),21.2),
        (2609,'Quiet corner',(25.76,81.22,20.15),(24.9,83.58,20.16),18.2),
        (2610,'Bronze opening lights',(30.837,94.817,12.311),(36.405,88.28,12.924),42.),
        (2611,'Paper and oak',(34.956,74.91,1.351),(32.983,73.448,.729),36.),
        (2612,'Hanging shades',(35.694,76.619,1.496),(37.15,64.293,6.424),29.),
        (2613,'At the threshold',(36.12,90.768,1.603),(35.35,86.41,1.73),21.),
        (2614,'Reverse stair',(34.032,63.481,4.734),(34.63,74.08,1.47),21.4),
        (2615,'Blades and stair void',(38.513,69.425,5.119),(37.812,69.556,25.134),20.6),
        (2616,'Evening study',(38.962,76.842,12.646),(36.4,74.147,12.087),24.),
        (2617,'Terrace carrels',(45.194,64.392,20.319),(45.594,67.339,19.85),19.),
        (2618,'Welcome',(33.848,82.033,1.584),(28.77,78.055,1.3),24.6),
        (2619,'Half landing',(35.46,69.672,3.137),(34.534,74.173,1.407),20.2),
        (2620,'The folded room',(35.892,82.13,20.541),(39.943,85.416,20.993),16.9),
        (2621,'Cards and garden',(36.644,65.8,4.475),(41.201,63.568,4.077),20.),
        (2622,'Gordon dusk',(51.611,99.003,4.395),(35.45,87.748,9.558),16.9),
        (2623,'Roof light',(26.866,79.608,30.715),(37.154,69.458,23.5),23.),
        (2624,'Towards the pendant line',(36.438,73.97,1.521),(35.3,65.137,5.47),18.),
        (2625,'Fourth floor bridge',(37.793,75.609,20.343),(37.66,65.34,20.989),16.3),
        (2626,'The computer galleries',(37.927,63.911,13.23),(37.99,74.11,12.6),21.3),
        (2627,'The half landing from above',(34.311,69.62,6.973),(34.311,69.854,1.602),28.3),
        (2628,'The crossing flights',(31.892,70.299,2.768),(38.305,69.677,3.647),17.0),
        (2629,'Under the bridge',(39.143,81.263,1.411),(38.94,70.08,3.14),23.4),
        (2630,'The timber side',(34.311,80.042,1.424),(34.039,67.809,3.287),28.87),
        (2631,'The forum spread',(36.037,81.966,1.603),(36.513,68.221,3.615),23.81),
        (2632,'Between the limes',(35.209,97.9,2.65),(35.18,88.17,4.65),17.62),
        (2633,'Student Centre lettering',(35.282,92.497,2.31),(35.182,88.453,3.125),21.55),
        (2634,'An approach from Gordon Square',(37.833,99.847,5.412),(35.22,88.18,8.39),11.66),
        (2635,'The second-floor view',(35.177,106.6,11.7),(35.177,88.39,11.56),14.4),
        (2636,'City of brick',(51.804,104.623,9.703),(35.497,87.775,10.806),17.88),
        (2637,'Silver and oak',(36.996,75.338,1.266),(35.381,73.112,1.268),24.54),
        (2638,'Rising to the gallery',(35.192,75.717,1.418),(36.184,68.441,3.465),25.31),
        (2639,'Bridge across the garden',(38.111,74.86,20.286),(38.175,65.126,21.473),13.62)]
    return [(i,s,point(*a),point(*b),lens)for i,s,a,b,lens in shots]

def lights():
    amber=(1.,.818,.623);linen=(1.,.893,.751);day=(.757,.859,1.)
    a=[]
    def add(title,x,y,z,w,d,power,c):
        a.append((title,point(x,y,z),w,d,power,c))
    add('Canopy',X,87.75,3.795,4.72,.98,89.,linen)
    add('Lobby',X,85.737,2.587,4.926,.818,35.,linen)
    add('Desk wash',28.89,79.035,2.517,3.115,.181,21.,linen)
    for i,(x,y,z,s)in enumerate(forum.DRUMS,1):
        add('Linen shade %02d'%i,x,y,z-.181,.301*s,.301*s,5.4 if y>74.1 else 8.3,amber)
    for i,(v,h) in enumerate(forum.RAMPS[:-1]):
        V,H=forum.RAMPS[i+1]
        if h==H:continue
        for j in range(3):
            f=(j+.5)/3
            add('Stair rail %d.%d'%(i+1,j+1),38.164,v+f*(V-v),h+f*(H-h)+.884,
                .101,.725,2.8,amber)
    add('Clerestory daylight',38.15,69.61,23.524,7.77,7.215,683.,day)
    for j,z in enumerate(L[:4]):
        add('Court daylight %d'%(j+1),45.655,67.537,z-.711,2.35,6.99,191.,day)
    for j,z in enumerate(L[:3]):
        add('Gallery desks %d'%(j+1),38.603,74.951,z+3.064,4.86,.439,71.,linen)
    add('Booth',24.657,83.463,21.424,2.703,.419,64.,amber)
    add('Reading lamps',39.936,61.379,20.131,4.77,.166,21.3,amber)
    return a

