from pathlib import Path
import sys,os,subprocess as sp
sys.path.insert(0,'video')
import lectures15 as m
e=m.A.ready()
base=m.W/'timing-test';base.mkdir(exist_ok=True)
print('Testing chapter data, muxer, speech clock, sound and SRT with a timing chart only')
cues=m.typeface.notes(e,base/'cues.txt')
labels=m.typeface.stamps(e,base)
t=base/'test.mp4'
sp.run([m.FF,'-nostdin','-v','error','-y','-f','lavfi','-i','testsrc2=duration=24:size=192x108:rate=24',
        '-threads','1','-c:v','libx264','-preset','ultrafast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','48',t],check=True)
(base/'print.txt').write_text(("file 'test.mp4'\n")*12)
m.P.assemble(base,m.sound.WAVE,base/'cues.txt',base/'proof.mp4')
print(m.read_movie(base/'proof.mp4',192,cues,base,e)['audio'],len(labels))

