import sys,subprocess as sp,numpy as np
sys.path.insert(0,'video')
import lecture_type15 as t
def reel(name,frames):
 return np.frombuffer(sp.check_output([t.P.FF,'-v','error','-nostdin','-f','lavfi','-i','testsrc2=size=72x60:r=24:d=0.0416,format=yuv420p,loop=loop=576:size=1:start=0','-filter_threads','1','-vf',name,'-frames:v',str(frames),'-pix_fmt','yuv420p','-f','rawvideo','-']),dtype=np.uint8).reshape((frames,-1))
wide=reel(','.join(t.final_look()),576)
for i,j,start,end,*_ in t.END_LOOKS:
 aim=reel(','.join(t.final_look(i)),1)
 assert np.array_equal(wide[start:end],np.repeat(aim,end-start,axis=0))
 print(i,start,end,float(aim[:,:72*60].mean()))
