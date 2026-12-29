"""Read-only tests on the active workspace. Test outputs live in a temporary project."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import contextlib,hashlib,io,json,shutil,struct,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
import reel17 as r
def test():
 table=r.recipes()
 assert len(table)==57 and sum(map(len,table.values()))==290
 assert r.summary([1,2,4,6,7,8])=='1–2,4,6–8'
 with TemporaryDirectory(prefix='UCL_reel_')as folder:
  root=Path(folder)
  mock=root/'bad.json'
  data=json.loads(r.DECK.read_text())
  data['qTakes17'][0][1]='tools/live17.py 7 --frames 9'
  mock.write_text(json.dumps(data))
  with patch.object(r,'DECK',mock):
   try:r.recipes()
   except ValueError:pass
   else:raise AssertionError('modified command was not caught')
  with patch.object(r,'D',root),patch.object(r,'ROLLS',{'Proof':('Check',[2])}),contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
   def fake(frame):
    pic=root/'tmp/films/Check/02'/('F%03d.png'%frame);pic.parent.mkdir(parents=True,exist_ok=True)
    buf=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBBB',2048,858,16,2,frame)
    pic.write_bytes(buf)
    state=dict(shot=2,frame=frame,mode='print',engine='CYCLES',dimensions=[2048,858],depth=16,spp=16,bounce=6,backend='METAL')
    marker=pic.with_suffix('.json')
    marker.write_text(json.dumps(dict(state=state,sha256=hashlib.sha256(buf).hexdigest(),bytes=len(buf))))
    return pic,marker
   assert r.scan('Proof',True)==3
   for n in range(1,73):fake(n)
   assert r.scan('Proof',True)==0
   pic,marker=fake(22)
   pic.write_bytes(pic.read_bytes()[:-1]+b'0')
   assert r.scan('Proof',False)==0 and r.scan('Proof',True)==1
   pic,marker=fake(22);marker.write_text('{}')
   assert r.scan('Proof',False)==1
   with patch.object(r,'ROLLS',{'Open':('Check',[2])}):
    margin=root/'tmp/films/perforations/02';margin.mkdir(parents=True)
    for i in range(1,73):
     pic,marker=fake(i)
     d=json.loads(marker.read_text());cfg=dict(d['state'],mode='open',tallgate='2'*64,dimensions=[2048,1152])
     ext=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBBB',2048,294,16,2,i)
     d['open_gate']=dict(capture=dict(state=cfg),scope_lines=[147,1005],projection_error_px=.000031,
       uncompressed_rgb48be=hashlib.sha256(pic.read_bytes()+ext).hexdigest(),edges=hashlib.sha256(ext).hexdigest())
     marker.write_text(json.dumps(d))
     if i<72:(margin/pic.name).write_bytes(ext)
    assert r.scan('Open',True)==1
    (margin/pic.name).write_bytes(ext)
    assert r.scan('Open',True)==0
    (margin/pic.name).write_bytes(ext[:-1]+b'0')
    assert r.scan('Open',False)==0 and r.scan('Open',True)==1
    (margin/pic.name).write_bytes(ext)
    d['open_gate']['scope_lines']=[146,1004];marker.write_text(json.dumps(d))
    assert r.scan('Open',False)==1
   calls=table['qTakes17r']
   with patch.object(r.subprocess,'run',side_effect=[subprocess.CompletedProcess([],0),subprocess.CompletedProcess([],58)])as f:
    assert r.execute('proof',calls,2)==58 and f.call_count==2
    assert f.call_args_list[0].args[0][3:]==calls[1][1]
    assert f.call_args_list[-1].kwargs['env']['UCL_RENDER_RESERVE']
 print('57 batches, 290 rows. Commands, frames, margins, metadata, digest, stop and restart passed.')
if __name__=='__main__':test()
