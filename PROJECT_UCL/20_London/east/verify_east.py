"""Inspect a saved East study without importing Blender. Keeps a hash trail
after copying to a second directory. This checks the existing Blender audit,
it is not a substitute for running build_east.py with --audit.
"""
import argparse,json,hashlib
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('file',type=Path)
parser.add_argument('--logs',type=Path)
parser.add_argument('--inputs',action='store_true')
args=parser.parse_args()
blend=args.file
root=Path(__file__).resolve().parents[2]
log=args.logs or blend.parent
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
meta=json.loads((log/(blend.stem+'.json')).read_text())
test=json.loads((log/(blend.stem+'_walk.json')).read_text())
if digest(blend)!=test.get('sha256') or meta.get('sha256')!=test['sha256']:
    raise ValueError('Blend / manifest / audit hashes differ')
if test['unpacked']:raise ValueError(test['unpacked'])
if set(test['traces'])!=set(meta['tracks']):raise ValueError('Incomplete walk audit')
if set(test['shots'])!=set(meta['cameras']):raise ValueError('Incomplete shot audit')
if test['events']:raise ValueError(test['events'])
if not test['full_bevel']:raise ValueError('Full audit requires --bevel')
for name,path in meta['tracks'].items():
    if test['traces'][name]['frames']!=path['frames'] or test['traces'][name]['flags']:
        raise ValueError(name)
if args.inputs:
    for p,v in meta['inputs'].items():
        path=root/p
        if not path.exists()or digest(path)!=v:raise ValueError('Changed input '+p)
print('SHA-256',meta['sha256'])
print('Source geometry',meta['source_faces'],'faces,',meta['placements'],'instances')
print('Saved project',meta['objects'],'objects including reference collections,',meta['packed_images'],'packed images')
print('Static views',len(test['shots']),'closest',round(min(p[0]for p in test['shots'].values()),3),'m')
print('Walks',len(test['traces']),'frames',test['sample_count'],'length including shared paths',round(sum(k['length']for k in meta['tracks'].values()),2),'m')
print('Smallest eye clearance',round(min(k['eye_clear_m']for k in test['traces'].values()),3),'m')
print('Smallest body clearance',round(min(k['body_clear_m']for k in test['traces'].values()),3),'m')
print('Floor to eye range',round(min(k['floor_range'][0]for k in test['traces'].values()),3),round(max(k['floor_range'][1]for k in test['traces'].values()),3),'m')
