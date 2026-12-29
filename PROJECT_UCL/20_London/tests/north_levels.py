"""Recheck northern roof references against local Environment Agency DSM/DTM samples.
Read-only. Start in 20_London with ../../.venv/bin/python tests/north_levels.py
"""
from pathlib import Path
from statistics import median
import sys
U=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(U),str(U/'architecture'),str(U.parent/'19_Campus'),str(U.parent/'04_Scripts')]
from survey.topography import sample,DSM
from north_physics import P
from north_klb import K
for label,f,xs,ys in (
    ('KLB entrance • street',K,range(-42,45,9),(-6,-5,-4,-3)),
    ('KLB ridge',K,range(-42,45,9),(11,12,13)),
    ('Gower Court • longitudinal fall',P,range(0,28,3),(-5,-6,-7)),
    ('Physics • teaching block',P,range(5,27,2),(5,6,7,8)),
    ('Former University Hotel • street',P,range(-30,-7,3),(-33,-34,-35)),
    ('Former University Hotel • roof',P,range(-28,-8,3),(-22,-23,-24)),
    ('Rear projection',P,(-4,-5),range(-13,-5)),
    ('Rear theatre',P,(-8,-10,-12),range(-13,-5)),
):
    coords=[f.xy(x,y)for x in xs for y in ys]
    print(label,len(coords),'cells')
    for kind,values in [('DTM',[float(sample(*xy)) for xy in coords]),('DSM',[float(sample(*xy,DSM)) for xy in coords])]:
        print('   ',kind,'ODN m    min %5.2f    median %5.2f    max %5.2f'%(min(values),median(values),max(values)))
