"""Optional city stage. Reuse the native district generators with an array sink.
External façades follow the same tile and aperture catalogue as the Blender scene.
No GN evaluation, flattening or scan-polyline resampling.
"""
import sys,json,gzip,gc
from pathlib import Path
from collections import Counter
from array import array
import numpy as np

from build import HERE,trace,material_context,save_json
from exchange_glb import geo
from spool import Bounded
with material_context():
    import city,blocks,bloomsbury

RULES={
 'L01':('L01_Landscape','London · DTM, civic street network, water and open spaces'),
 'L02':('L02_Roofs','London · stepped rooflines and building envelopes'),
 'L03':('L03_Window_Orders','London · frontages near UCL and detailed terraces'),
 'L04':('L04_Window_Middle','London · middle distance windows'),
 'L05':('L05_Window_Far_A','London · distant elevations, local X < 0'),
 'L06':('L06_Window_Far_B','London · distant elevations, local X ≥ 0')
}

def transfer(record,name,p,g):
    if not record.starts:return
    starts=np.asarray(record.starts,'i4')
    counts=np.diff(np.r_[starts,len(record.idx)]).astype('i4')
    order=np.asarray(record.order,'i4')
    mats=np.repeat(order,counts)
    vs=np.asarray(record.pos,'f4').reshape(-1,3);ids=np.asarray(record.idx,'i4')
    for m,i in record.mats.items():
        k=(p,g,m,False,0.)
        if k not in geo.DATA:geo.DATA[k]=array('f'),array('i'),array('i'),name
        vertices,indices,loops,_=geo.DATA[k]
        lens=counts[order==i]
        if not len(lens):continue
        src,tri=np.unique(ids[mats==i],return_inverse=True)
        origin=len(vertices)//3
        loops.frombytes((np.cumsum(lens,dtype='i4')-lens+len(indices)).astype('i4').tobytes())
        indices.frombytes((tri+origin).astype('i4').tobytes())
        vertices.frombytes(vs[src].tobytes())

class Batch(blocks.Batch):
    def write(self,name,collection,meta=True):
        if not self.starts:return
        if name.startswith('Roof'):
            group='L02 Envelopes / '+name
        else:
            group='L01 Terrain / '+name.split('  ')[0]
        transfer(self,name,None,group)

class Openings(blocks.Openings):
    def build(self,make,colls):
        labels=[];levels=[]
        for code,i in self.catalog.items():
            assert i==len(labels)
            label='London · '+'·'.join(map(str,code))
            source=make(code)
            transfer(source,label,label,label)
            labels.append(label);levels.append(code[1])
            counters['detail_source_faces']+=len(source.starts)
        for tile,rows in self.rows.items():
            for x,y,z,sx,sy,sz,ang,i,uid in rows:
                level=levels[i]
                region='L03' if level<2 else 'L04' if level==2 else 'L05' if x<0 else 'L06'
                geo.REFS.append((None,region+' Frontages / '+tile,labels[i],(x,y,z),ang,(sx,sy,sz),int(uid)))
        return len(labels),sum(len(v) for v in self.rows.values())

class SurveyArchive:
    """Intercept native provenance output so published logs stay untouched."""
    def __truediv__(self,_):return self
    def write_bytes(self,data):
        self.summary=json.loads(gzip.decompress(data))
        return len(data)
class Objects:
    # Empty native scene. We count exported opening library faces in Openings.build instead.
    objects=()

def build():
    import types
    global counters
    counters=Counter()
    plan=json.loads((HERE/'district_plan.json').read_text())
    geo.DATA=Bounded()
    bloomsbury.EXTRA=set(plan['exclude'])
    if 'fitz' in plan['modules']:bloomsbury.EXTRA.update((-20292805,-20292806))
    city.used={int(k):v for k,v in plan['used'].items()}
    city.coveredRoads=set(plan['covered']);city.has_town=True
    city.Batch=Batch;city.Openings=Openings;city.folder=lambda title,parent:title
    city.bpy=types.SimpleNamespace(data=Objects())
    city.D=SurveyArchive()
    report=dict(name='London')
    city.blocks(None,None,report)
    report['district']['detail_source_faces']=counters['detail_source_faces']
    assert report['district']['block']==len(city.D.summary['rows'])
    trace('District',report['district'])
    geo.DATA.retire(True)
    city.land(None,None,report)
    geo.DATA.retire(True)
    city.Q.clear();city.index.clear();city.Z.clear();gc.collect()
    trace('Terrain',report['terrain'])
    save_json(HERE/'district_stats.json',dict(district=report['district'],terrain=report['terrain']))
    return [city]

