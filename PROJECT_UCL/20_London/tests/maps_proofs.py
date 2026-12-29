"""Produce labelled contact sheets at native inspection resolution.
Use after S7 (25 Gordon Street) and E10 (Earth) in maps_test.
"""
import sys,os
from pathlib import Path
from tempfile import TemporaryDirectory
T=Path(__file__).resolve().parent
sys.path.insert(0,str(T.parents[1]/'19_Campus'/'tools'))
from index_sheet import make
S7={1741:'Advice Service reception',1743:'Corner bay',1744:'From the waiting area',
    1748:'Consultation room lobby',1751:'Shared worktable',1752:'Student projects',
    1755:'Volunteering',1757:'Student Social Impact',1758:'Resources and ideas'}
E10={1761:'North Junction ramp',1764:'Bridge and ASCR',1766:'Housman Room',
     1767:'Lower lounge',1768:'Jeffery octagonal table',1771:'Steps to upper level',
     1774:'Dining room bow window',1830:'Rock Room collection',1835:'Natural Sciences common room',
     1843:'Teaching Laboratory 1',1848:'Overhead services and folding wall'}
def run(tag,names,out,w,h):
    with TemporaryDirectory(dir=T) as td:
        tiles=[]
        for key,name in names.items():
            src=T/f'maps_{tag}_{key}.png';dest=Path(td)/f'{tag}   {key}   {name}.png'
            os.link(src,dest);tiles.append(dest)
        make(tiles,T.parent/'research'/f'maps_{out}_proof.jpg',w+12,3,h+9)
if __name__=='__main__':
    run('S7',S7,'union',378,213)
    run('E10',E10,'earth',398,224)
