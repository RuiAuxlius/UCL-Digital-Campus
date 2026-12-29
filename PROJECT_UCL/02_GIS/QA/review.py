"""Rebuild the four street checks from a motion_export.py cache.
Run with .venv/bin/python review.py /path/to/cache on macOS with Metal.
A temporary track is used to preserve the original walkthrough.
"""
import sys,struct,tempfile,json,subprocess
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
source=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory(prefix='ucl_street_check_') as folder:
    tmp=Path(folder)
    for name in ('scene.ucl','atlas.ucl','skies.ucl'):(tmp/name).symlink_to(source/name)
    with (tmp/'track.ucl').open('wb') as fp:
        for pos,tgt,lens in [((.2,-68.15,1.65),(-.2,-84.1,5.),31),((-.3,-69.33,1.72),(-1.9,-110.,11.),22),((48.,-68.,2.8),(26.,-91.,12.2),22),((-.25,-46.,1.7),(-1.3,-102.,14.),29)]:
            eye=np.array(pos);look=np.array(tgt)-eye;look/=np.linalg.norm(look);right=np.cross(look,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,look)
            R=np.eye(4);R[:3,:3]=np.array([right,up,-look]);R[:3,3]=-R[:3,:3]@eye
            q=2*lens/36;n=.045;f=1200;P=np.array([[q,0,0,0],[0,q*16/9,0,0],[0,0,n/(f-n),n*f/(f-n)],[0,0,-1,0]])
            vp=P@R;fp.write(vp.T.astype('<f4').tobytes());fp.write(np.linalg.inv(vp).T.astype('<f4').tobytes());fp.write(struct.pack('<4f',*pos,1))
    subprocess.run([sys.executable,str(here.parents[1]/'04_Scripts'/'motion.py'),str(tmp),str(here/'Review.png'),'-width','1152'],check=True)
