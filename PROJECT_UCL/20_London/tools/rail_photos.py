"""Local reference review. No source photos are packed or applied to the scene."""
from euston_pictures import *
from urllib.parse import unquote
from PIL import Image
from io import BytesIO
def photo(z):
 k,i=z
 u=json.loads((D/('euston_'+k+'.json')).read_text())[i].split('?')[0]
 if 'wikimedia.org/' in u and '/thumb/' in u:u=u.replace('/thumb/','/').rsplit('/',1)[0]
 fn=D/(f'rail_{k}_{i:02d}.jpg')
 try:
  if not fn.is_file():
   d=requests.get(u,headers=UA,timeout=18);d.raise_for_status()
   image=Image.open(BytesIO(d.content))
   fn.write_bytes(d.content)
  print(fn,Image.open(fn).size,unquote(u))
 except Exception as e:print('Miss:',str(e)[:82])
if __name__=='__main__':
 jobs=[('geograph',0),('underground',0),('category',21),('category',25),('category',26),('north',14),('north',17),('esh',1),('esh',2),('esh',3)]
 with ThreadPoolExecutor(max_workers=3)as ex:list(ex.map(photo,jobs))
