"""Fetch CC0 radiance maps and mineral scans, verifying hashes from Poly Haven."""
import json,hashlib,requests,pathlib,concurrent.futures
R=pathlib.Path(__file__).resolve().parents[1]/'08_Textures'
def fetch(name):
    h={'User-Agent':'Project-UCL-architectural-study/1.0'}
    index=requests.get('https://api.polyhaven.com/files/'+name,headers=h,timeout=45).json()
    cat='skies' if 'hdri' in index else 'textures'
    info=json.loads((R/(cat+'.json')).read_text())[name]
    scans=['hdri'] if cat=='skies' else ['Diffuse','Rough','Displacement']
    rows=[]
    for k in scans:
        if k not in index: continue
        fmt='hdr' if k=='hdri' else 'jpg'
        sz='2k' if k=='hdri' or name=='old_sandstone_02' else '1k'
        if fmt not in index[k][sz]:fmt='png'
        link=index[k][sz][fmt];f=R/(name+'_'+k+'.'+fmt)
        if not f.exists():
            t=requests.get(link['url'],headers=h,timeout=90);t.raise_for_status()
            if 'md5' in link:assert hashlib.md5(t.content).hexdigest()==link['md5']
            f.write_bytes(t.content)
        print(f.name,flush=True)
        rows.append(dict(file=f.name,source='https://polyhaven.com/a/'+name,authors=info.get('authors'),licence='CC0-1.0',url=link['url'],sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    (R/(name+'.json')).write_text(json.dumps(rows,indent=2))
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch,['kloofendal_overcast_puresky','kloofendal_38d_partly_cloudy_puresky','qwantani_dusk_2_puresky','old_sandstone_02','asphalt_02','tree_bark_03','rough_plaster_03','mixed_brick_wall','worn_mossy_plasterwall']))
