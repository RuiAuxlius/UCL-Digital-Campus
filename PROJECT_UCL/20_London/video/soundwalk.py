"""Remix the verified walking films. Keep every encoded video packet intact.
After campus.py created a scene, rerun this file to replace its stems following
an acoustic change. Previous reports stay in logs. No new video encoding.
"""
from pathlib import Path
import argparse,json,sys,subprocess as sp,time,wave
from campus import FILMS,D,FF,VIDEO,TEMP,sound,chapters,mux,levels,digest
def packets(src):
 args=[FF,'-hide_banner','-nostdin','-loglevel','error','-xerror','-i',src,
       '-map','0:v:0','-c:v','copy','-f','hash','-hash','sha256','-']
 return sp.check_output(args,text=True).split('=')[1].strip()
def stamp(f):
 return digest(f)[:12]
def run(name,release,refresh):
 film=FILMS[name];assert not film.flight
 data,cam,src=film.track()
 first,last=film.span or (1,cam['frames'])
 old=D/'logs'/('film_'+name+'.json')
 note=json.loads(old.read_text());mp4=D/note['file']
 assert mp4.parent==VIDEO and note['movie_sha256']==digest(mp4)
 assert note['sha256']==data['sha256'] and note['track_sha256']==digest(src)
 assert note['frames']==last-first+1==note['qc']['decoded_frames']
 job=TEMP/(name+'_audio')
 job.mkdir(parents=True,exist_ok=True)
 bank=D/'viewer/build/Soundwalk.ucl'; engine=D/'viewer/sound3.hpp'; mix=D/'viewer/foley3.hpp'
 law=dict(bank=digest(bank),synth=digest(engine),arrange=digest(mix),route=digest(VIDEO/'stroll.cpp'),mix=digest(VIDEO/'campus.py'))
 if note.get('spatial_mix',{}).get('files')==law and not refresh:
  print(name,'already checked',stamp(mp4));return
 cue=job/'chapters.txt';candidate=job/'Spatial.mp4';audio=job/'stereo.wav'
 pts=chapters(film,cam,first,last,cue)
 assert pts==note['chapters']
 meta=sound(film,src,first,last,audio,False)
 mux(mp4,audio,cue,candidate)
 v=packets(mp4);assert v==packets(candidate)
 test=sp.Popen([FF,'-hide_banner','-nostdin','-xerror','-i',candidate,'-map','0:a:0','-ar','48000','-ac','2','-f','s16le','pipe:1'],
       stdout=sp.PIPE,stderr=(job/'mix.log').open('wb'))
 count=0
 while buf:=test.stdout.read(65536):count+=len(buf)
 assert test.wait()==0 and count%4==0 and abs(count//4-2000*note['frames'])<=1024
 transcript=(job/'mix.log').read_text()
 assert all(c['name'] in transcript for c in pts)
 assert '3840x2160' in transcript and '24 fps' in transcript and 'bt709' in transcript
 assert '48000 Hz, stereo' in transcript and 'Audio: aac' in transcript
 levels_new=levels(candidate)
 print('Stream copy verified',v,'sound',levels_new,'AAC samples',count//4,flush=True)
 assert -31<levels_new['lufs']< -15 and levels_new['peak']<=-.7
 history=old.with_name('mix_'+name+'_'+note['movie_sha256'][:12]+'.json')
 note['spatial_mix']=dict(files=law,previous=note['movie_sha256'],video_packets_sha256=v,
                           description='Recorded and procedural foley, preserving the measured path and all picture packets',
                           date=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
 note['audio']=meta
 note['qc'].update(audio=levels_new,decoded_audio_samples=count//4)
 note['movie_sha256']=digest(candidate);note['bytes']=candidate.stat().st_size
 draft=job/'verified.json'
 draft.write_text(json.dumps(note,indent=1,ensure_ascii=False))
 if release:
  # These are only the generated files indexed by the exact source report.
  if history.exists():assert history.read_bytes()==old.read_bytes()
  else:history.write_bytes(old.read_bytes())
  assert digest(mp4)==note['spatial_mix']['previous']
  candidate.replace(mp4);draft.replace(old)
  for f in (audio,audio.with_suffix('.f32')):f.unlink(missing_ok=True)
  print('Verified and released',mp4,flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('films',nargs='+',choices=[k for k,v in FILMS.items() if not v.flight])
 a.add_argument('--release',action='store_true')
 a.add_argument('--refresh',action='store_true')
 cfg=a.parse_args()
 for key in cfg.films:run(key,cfg.release,cfg.refresh)

