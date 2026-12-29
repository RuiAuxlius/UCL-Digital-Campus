"""Optional, editable keyboard performance for Workshop/Recital.blend.
The auditorium in the campus assembly has an empty bench and keys at rest.
Start times come from our humanised two-handed part, including the delays
used to generate the music stems. No synthesiser or add-on is required.
"""
from pathlib import Path
from math import sin,cos,asin,pi
import numpy as np, json
D=Path(__file__).resolve().parent
Q=60/80
FPS=24.
LENGTH=60
PIVOT=.052
def note_name(n):return 'C Db D Eb E F Gb G Ab A Bb B'.split()[n%12]+str(n//12-1)
def key_type(n):return n%12 in (1,3,6,8,10)
def tracks(v=None):
    if v is None:v=json.loads((D/'cues.json').read_text())
    keys={i:[]for i in range(21,109)}
    for r in v:
        if r['unit']!='piano':continue
        # performance.py pre-rolls each physical sample to centre its contact
        contact=r['start']+(.0074 if r['n']>63 else .012)
        assert abs(contact-r['beat']*Q-r['delay'])<1e-5
        keys[r['n']].append((contact,r['dur']*Q,r['vel'],r['part']))
    for i,notes in keys.items():
        c=[];max_angle=asin((.00825 if key_type(i)else .00991)/((.2760 if key_type(i)else .37)-PIVOT))
        for j,(t,d,vel,part)in enumerate(sorted(notes)):
            # Depress before the attack, then stop the key. The recorded
            # resonance carries on after the finger releases it. Held bass notes
            # stay down longer than the articulated figure in the upper part.
            r=.088-.056*vel/127
            hold=min(.733 if part==1 else .512,.426*d+.041)
            if j+1<len(notes): hold=min(hold,notes[j+1][0]-t-.264)
            assert hold>.045,(t,i,hold)
            u=t+hold;m=max_angle*(.924+min(.076,vel*.001))
            c.extend([(t-r,0.),(t-.72*r,.14*m),(t-.31*r,.66*m),(t,m),
                      (t+.033,m*.971),(u,m*.99),(u+.047,.474*m),
                      (u+.083,.102*m),(u+.105,0.),(u+.131,.037*m),(u+.158,0.)])
        q=np.array(c).reshape(-1,2)
        if len(notes):
            q[:,0]=q[:,0]*FPS+1
            assert np.diff(q[:,0]).min()>.001 and 1<q[0,0]<q[-1,0]<1441,(i,q[-1,0],np.diff(q[:,0]).min())
            assert np.min(q[:,1])>=0. and np.max(q[:,1])<=max_angle
        yield i,notes,q
def rig(s,collections,r,with_score=True):
    from mathutils import Matrix, Vector
    from fastcurves import curves
    import bpy
    f=r.Face(*r.ANCHOR)
    data={};played=0;n_parts=0
    # Each key receives its own origin at the balance rail. Join natural
    # top and body by parenting, preserving the small bevel on each piece.
    for i,notes,q in tracks():
        key=tuple((r.G+'03 Keyboard / Key %03d'%i).split(' / '))
        col=collections[key];col.name='%03d    %s'%(i,note_name(i))
        objects=sorted(col.objects,key=lambda o:-len(o.data.vertices))
        assert len(objects)==(1 if key_type(i)else 2),[i,*objects]
        n_parts+=len(objects)
        u=[]
        for v in objects[0].data.vertices:
            x,y,_=v.co
            u.append((x-f.x)*f.c+(y-f.y)*f.s)
        pivot=f.p((min(u)+max(u))/2,PIVOT,r.DECK+.002+.726)
        axis=Matrix.Translation(Vector(pivot))@Matrix.Rotation(f.a,4,'Z')
        ob=objects[0];ob.location=pivot;ob.rotation_euler[2]=f.a
        for child in objects:
            child.data.transform(axis.inverted())
            child.data.update()
            if child!=ob:child.parent=ob
        ob.name='Key  %03d  ·  %s'%(i,note_name(i))
        ob['MIDI']=i;ob['Attacks']=len(notes);ob['Pivot']='Balance rail • study'
        if len(notes):
            curves(ob,q[:,0],{('rotation_euler',0):q[:,1]},'Piano    /    '+ob.name)
            data[i]=len(notes);played+=len(notes)
        else: ob.rotation_euler[0]=0.
    if with_score:
        editor=s.sequence_editor_create()
        music=editor.strips.new_sound('Borrowed Light   ·   48 kHz',str(D/'Borrowed Light.wav'),channel=1,frame_start=1)
        assert music.frame_final_duration==1440,music.frame_final_duration
        if hasattr(music.sound,'pack'):music.sound.pack()
        else:bpy.ops.file.pack_all()
        assert music.sound.packed_file
        s.render.use_sequencer=False
        s.sync_mode='AUDIO_SYNC'
    s['Piano attacks']=played;s['Active keys']=len(data);s['Articulation']='Interpretation • held sound includes resonance'
    return dict(keys=88,mesh_parts=n_parts,attacks=played,sounding=len(data),by_note=data)
def validate(s):
    import bpy
    ob={o['MIDI']:o for o in s.objects if 'MIDI'in o}
    assert len(ob)==88
    # At fractional attack times on the actual evaluated Blender actions.
    errors=[];travel=[]
    for i,notes,q in tracks():
        for f,r in q[3::11]:
            s.frame_set(int(f),subframe=float(f%1))
            errors.append(abs(ob[i].rotation_euler.x-r))
            tip=(-.276 if key_type(i)else -.37)+PIVOT
            travel.append(-1000*tip*sin(ob[i].rotation_euler.x))
    s.frame_set(1)
    assert max(errors)<5e-6 and min(travel)>7.6 and max(travel)<10.1
    return dict(attacks_checked=len(errors),max_angular_error_rad=max(errors),range_mm=[min(travel),max(travel)])
if __name__=='__main__':
    seq=list(tracks());print(len(seq),'keys',sum(len(x)for _,x,_ in seq),'notes',sum(bool(x)for _,x,_ in seq),'active')

