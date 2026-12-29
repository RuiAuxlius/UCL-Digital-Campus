"""Optional loopback preview for high-resolution video. No directory
listing, uploads or shared resources. Use the static files directly on Mac,
or start this program from the project folder. Stop with Control-C.
"""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import unquote,urlparse
import os,sys,re,shutil
ROOT=Path(__file__).resolve().parents[2]
class Movies(SimpleHTTPRequestHandler):
 def list_directory(self,p):self.send_error(403)
 def send_head(self):
  self.left=None
  if self.headers.get('Host') not in ('localhost:'+str(self.server.server_port),'127.0.0.1:'+str(self.server.server_port)):
   self.send_error(403);return
  p=Path(self.translate_path(self.path)).resolve()
  if not p.is_relative_to(ROOT) or any(k.startswith('.') for k in p.relative_to(ROOT).parts):
   self.send_error(404);return
  if p.suffix.lower() not in ('.mp4','.m4a','.webm','.ogg','.wav') or not p.is_file():return super().send_head()
  n=p.stat().st_size; i=0;j=n-1
  r=self.headers.get('Range','')
  if r:
   m=re.fullmatch(r'bytes=([0-9]{0,14})-([0-9]{0,14})',r)
   if m and m[1]:i=int(m[1]);j=min(n-1,int(m[2]))if m[2]else n-1
   elif m and m[2]:i=max(0,n-int(m[2]))
   else:i=n
   if i>j:
    self.send_response(416);self.send_header('Content-Range','bytes */%d'%n)
    self.end_headers();return
  f=p.open('rb');f.seek(i);self.left=j-i+1
  self.send_response(206 if r else 200)
  self.send_header('Content-Type','audio/mp4' if p.suffix.lower()=='.m4a'else self.guess_type(str(p)))
  self.send_header('Content-Length',str(self.left))
  self.send_header('Accept-Ranges','bytes')
  if r:self.send_header('Content-Range','bytes %d-%d/%d'%(i,j,n))
  self.end_headers();return f
 def copyfile(self,f,o):
  try:
   if self.left is None:return super().copyfile(f,o)
   while self.left:
    block=f.read(min(self.left,256*1024))
    if not block:break
    self.left-=len(block);o.write(block)
  except (BrokenPipeError,ConnectionResetError):return
 def log_message(self,format,*args):
  if args and ' 4' in (format%args):super().log_message(format,*args)
if __name__=='__main__':
 os.chdir(ROOT);port=int(sys.argv[1])if len(sys.argv)>1 else 43856
 print('http://127.0.0.1:%s/20_London/London.html'%port,flush=True)
 with ThreadingHTTPServer(('127.0.0.1',port),Movies)as s:
  try:s.serve_forever()
  except KeyboardInterrupt:pass

