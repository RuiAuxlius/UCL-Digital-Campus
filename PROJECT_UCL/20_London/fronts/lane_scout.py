"""Same public eye-height viewpoints for the different street revisions."""
from views14 import *
from angles14 import lens
from types import SimpleNamespace
street=SimpleNamespace(foot=[(0.,0.)],ang=0.)
# Gower, South Quad, Foster, the factory and the Torrington Place gatehouse.
angles=[
 ((78.181,-75.67,1.665),(78.18,-65.86,3.54),23),
 ((78.181,-58.95,1.61),(78.178,-43.0,2.828),25),
 ((78.181,-39.87,1.61),(78.478,-25.12,3.4),22),
 ((88.196,-6.89,1.61),(98.24,-6.428,5.36),22),
 ((113.21,-6.39,1.61),(163.8,-7.16,5.75),25),
 ((126.28,-5.29,1.61),(139.61,-13.91,3.2),23),
 ((132.8,-8.32,1.61),(149.21,-2.93,4.59),21),
 ((168.1,-6.98,1.61),(124.8,-5.53,4.7),25),
 ((151.881,-3.94,1.61),(163.877,-10.83,3.29),24),
 ((153.08,-6.57,1.61),(184.9,-9.719,5.34),24),
 ((193.65,-5.99,1.57),(174.964,-11.2,3.772),24),
 ((164.96,-6.09,1.63),(182.94,-11.73,4.991),21),
 ((181.35,-8.62,1.62),(177.977,-13.488,2.073),20.5),
 ((176.12,-7.98,1.62),(144.18,-6.683,3.232),27),
 ((169.178,-7.78,1.62),(169.203,-41.758,4.73),20),
 ((169.042,-44.89,1.62),(169.167,-53.512,3.359),22),
 ((166.324,-76.758,1.62),(158.21,-65.23,4.356),23),
 ((205.782,-7.82,1.62),(159.23,-6.034,4.68),27.4),
 ((213.641,-6.885,1.62),(236.658,-7.222,3.98),23.4),
 ((229.763,-7.35,1.62),(195.437,-6.538,4.374),25.6),
 ((239.783,-7.151,1.62),(230.028,-7.02,2.84),18.65),
 ((241.08,-13.977,1.62),(234.379,-8.36,2.784),23),
 ((244.386,-7.514,1.62),(234.55,-7.514,2.91),25),
 ((230.97,-6.213,1.62),(235.505,-9.87,1.723),20),
 ((204.61,-9.812,1.62),(194.253,-3.265,3.15),20),
 ((145.67,-6.142,1.62),(108.822,-6.6,4.36),28),
 ((119.166,-6.598,1.62),(101.825,-6.46,3.042),26)
]
def scene_list(tags,root,width,warm=3,weather=0,out=None):
 q=[]
 for k,tag in enumerate(tags):
  pos,aim,mm=angles[tag]
  mat=lens(street,pos,aim,mm)
  q.append(dict(label=f'malet{tag:02d}',pose=mat,width=width,weather=weather,preset=2,
    snapshot=True,still=True,exact=True,fixed=True,warm=warm,frames=1,png=str(root/f'M{tag:02d}.png')))
 return q
def take(key,dst,sel,width,warm=3,weather=0):
 src=B/('UCL_'+key)/'bloomsbury'
 dst=dst.resolve();dst.mkdir(exist_ok=True,parents=True)
 tasks=dst/'street.json';tasks.write_text(json.dumps(scene_list(sel,dst,width,warm,weather)))
 subprocess.run([B/'London','--pace',src,B/'london.metal',str(width),tasks],check=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('key');p.add_argument('sel',nargs='*',type=int);p.add_argument('--dest',default=None,type=Path)
 p.add_argument('--width',default=864,type=int);p.add_argument('--warm',default=3,type=int);p.add_argument('--weather',default=0,type=int)
 a=p.parse_args();take(a.key,a.dest or D/'tests'/('Malet'+a.key),a.sel or range(len(angles)),a.width,a.warm,a.weather)

