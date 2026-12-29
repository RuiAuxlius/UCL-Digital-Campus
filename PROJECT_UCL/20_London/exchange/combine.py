"""Combine selected GLBs without opening Blender or resolving a single instance.
From the workspace root:
    .venv/bin/python PROJECT_UCL/20_London/exchange/combine.py B01 B02 B04 -o Quad.glb
    .venv/bin/python PROJECT_UCL/20_London/exchange/combine.py E01 E02 E03 -o East.glb --local-east
No third-party Python dependencies. The final file is created only when all inputs
match the catalogue hashes. Existing files are never overwritten.
"""
import argparse,hashlib,json,struct,os,sys,shutil,tempfile
from pathlib import Path
from collections import Counter
DEFAULT=Path(__file__).resolve().parents[2]/'17_Exports'/'London'
IDENTITY=[1.,0.,0.,0., 0.,1.,0.,0., 0.,0.,1.,0., 0.,0.,0.,1.]
KEYS='bufferViews accessors materials images textures meshes nodes'.split()

def read(part,record):
    sha=hashlib.sha256()
    with part.open('rb') as f:
        while block:=f.read(1048576):sha.update(block)
        if sha.hexdigest()!=record['sha256']:raise ValueError('Checksum mismatch for '+part.name)
        f.seek(0)
        magic,v,total,j,tag=struct.unpack('<4sIIII',f.read(20))
        assert magic==b'glTF' and v==2 and tag==0x4e4f534a and total==record['bytes']
        data=json.loads(f.read(j))
        n,btag=struct.unpack('<II',f.read(8))
        assert btag==0x004e4942 and n==data['buffers'][0]['byteLength'] and total==j+n+28
        assert not data.get('extensionsUsed') and not data.get('animations')
        return data,f.tell(),n

def combine(parts,out,folder,local):
    catalogue=json.loads((folder/'index.json').read_text(encoding='utf-8'))
    records={p['part'].split('_')[0]:p for p in catalogue['parts']}
    if len(parts)!=len(set(parts)):raise ValueError('Duplicate part code.')
    missing=set(parts)-records.keys()
    if missing:raise ValueError('Unknown part codes: '+', '.join(sorted(missing)))
    sites={records[k]['site'] for k in parts}
    if local and sites!={'East'}:raise ValueError('--local-east accepts only E parts.')
    if out.suffix.lower()!='.glb':raise ValueError('Use .glb output.')
    if out.exists():raise FileExistsError(out)
    if out.parent.resolve()==folder.resolve():raise ValueError('Keep assembled copies outside the distribution folder.')
    title='UCL · '+' + '.join(parts)
    main=dict(name=title,children=[])
    doc=dict(asset=dict(version='2.0',generator='Project UCL · combine.py'),scene=0,
             scenes=[dict(name=title,nodes=[0])],nodes=[main])
    counters=Counter();cols=[];fallback=set();sources=[];copyrights=[];byte_offset=0
    for code in parts:
        record=records[code]
        path=folder/record['file']
        if path.resolve().parent!=folder.resolve():raise ValueError('Unexpected asset location')
        data,skip,n=read(path,record)
        sources.append((path,skip,n))
        offset={k:len(doc.get(k,[])) for k in KEYS}
        metadata=data['asset']['extras']
        counters.update(metadata['counters'])
        fallback.update(metadata['fallbackColours'])
        cols.extend(metadata['collections'])
        text=data['asset']['copyright']
        if text not in copyrights:copyrights.append(text)
        for view in data['bufferViews']:view['byteOffset']+=byte_offset
        for ac in data['accessors']:ac['bufferView']+=offset['bufferViews']
        for img in data.get('images',[]):img['bufferView']+=offset['bufferViews']
        for tex in data.get('textures',[]):tex['source']+=offset['images']
        for mat in data['materials']:
            for group in (mat,mat['pbrMetallicRoughness']):
                for key,spec in group.items():
                    if key.endswith('Texture'):spec['index']+=offset['textures']
        for mesh in data['meshes']:
            for p in mesh['primitives']:
                p['indices']+=offset['accessors'];p['material']+=offset['materials']
                p['attributes']={k:v+offset['accessors'] for k,v in p['attributes'].items()}
        for node in data['nodes']:
            if 'mesh' in node:node['mesh']+=offset['meshes']
            if 'children' in node:node['children']=[v+offset['nodes'] for v in node['children']]
        for i in data['scenes'][data['scene']]['nodes']:
            main['children'].append(i+offset['nodes'])
            if local:data['nodes'][i].pop('matrix',None)
            data['nodes'][i].setdefault('extras',{}).update(source=path.name,sha256=record['sha256'])
        for k in KEYS:
            if k in data:doc.setdefault(k,[]).extend(data[k])
        byte_offset+=n
    docs=dict(title=title,site=' + '.join(sorted(sites)),part='+'.join(parts),metresPerUnit=1,
              wgs84OriginLonLat=catalogue['localEastWGS84'] if local else catalogue['wgs84OriginLonLat'],
              verticalDatum=catalogue['verticalDatum'],trueNorthGlTF=[0.,0.,-1.] if local else catalogue['trueNorthGlTF'],
              localToGlobalGlTF=IDENTITY,collections=cols,fallbackColours=sorted(fallback),counters=dict(counters),
              localEastOnly=local,quality=catalogue['quality'])
    doc['asset'].update(extras=docs,copyright=' '.join(x for x in copyrights if not any(x!=b and x in b for b in copyrights)))
    doc['buffers']=[dict(byteLength=byte_offset)]
    prefix=json.dumps(doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')
    prefix+=b' '*((-len(prefix))%4)
    total=28+len(prefix)+byte_offset
    if total>=2**32:raise ValueError('Over the GLB size limit. Choose fewer parts.')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=out.parent,prefix='UCL_',suffix='.part') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,total,len(prefix),0x4e4f534a));f.write(prefix)
        f.write(struct.pack('<II',byte_offset,0x004e4942))
        for path,skip,n in sources:
            with path.open('rb') as src:
                src.seek(skip);shutil.copyfileobj(src,f,1048576)
        f.flush()
        assert f.tell()==total
        # link is exclusive; the temporary name vanishes on successful exit.
        os.link(f.name,out)
    print(out,'%.2f MB'%(total/1e6),counters['triangles'],'triangles in storage')

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('parts',nargs='+',type=str.upper)
    p.add_argument('-o','--output',required=True,type=Path)
    p.add_argument('--catalogue',type=Path,default=DEFAULT)
    p.add_argument('--local-east',action='store_true',help='Place East parts back in the East master frame.')
    a=p.parse_args();combine(a.parts,a.output,a.catalogue,a.local_east)
if __name__=='__main__':main()

