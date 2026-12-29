"""A lower-memory transport copy of an already cropped physical film set.
Only unpack the colour or scalar plane that is being filtered; retain the
original procedural materials, HDR radiance, mesh, vertex UVs, rig and lights.
For each packed 8-bit texture create a new, lossless PNG at the presentation
pixel budget. The source Blender data is not written. Use one separate cut
folder per treatment. Comparison requires the *same* shutter, set and frame.
"""
import hashlib, io, os
from pathlib import Path
from PIL import Image,UnidentifiedImageError
def prepare(limit):
 import bpy
 imgs=bpy.data.images
 reports=[]
 for src in list(imgs):
  if src.source!='FILE'or not src.packed_file or not src.users:continue
  pack=src.packed_file
  name=src.name;colorspace=src.colorspace_settings.name
  if src.filepath.lower().endswith(('.exr','.hdr')):continue
  try:old=Image.open(io.BytesIO(pack.data))
  except UnidentifiedImageError:continue
  with old:
   if max(old.size)<=limit or old.mode not in ('RGB','RGBA','L','LA'):continue
   if old.format not in ('JPEG','PNG','WEBP'):continue
   if old.format=='PNG' and int(pack.data[24])>8:continue
   nx,ny=old.size
   w,h=[max(1,round(q*limit/max(old.size)))for q in old.size]
   # Box for integer reduction. Non-integer scales need a wider footprint.
   ft=Image.Resampling.BOX if nx%w==0 and ny%h==0 else Image.Resampling.LANCZOS
   with old.resize((w,h),ft)as im:
    raw=io.BytesIO();im.save(raw,format='PNG',compress_level=4);body=raw.getvalue()
   path='//plates/tex-'+hashlib.sha256(body).hexdigest()[:16]+'.png'
   new=imgs.new('L1 | '+name,width=w,height=h,alpha='A'in old.mode,float_buffer=False)
   new.source='FILE';new.filepath_raw=path
   new.pack(data=body,data_len=len(body))
   new.alpha_mode=src.alpha_mode
   new.colorspace_settings.name=colorspace
   new.use_fake_user=False
   assert new.packed_file and new.packed_file.size==len(body)
   src.user_remap(new)
   imgs.remove(src)
   new.name=name
   reports.append(dict(image=new.name,colour=colorspace,source=[nx,ny],size=[w,h],
     bytes=len(body),relief_MB=round(4.e-6*(nx*ny-w*h),4)))
 print('Processed',len(reports),'planes;',round(sum(x['relief_MB']for x in reports),2),'MB decoded pixels avoided per copy',flush=True)
 return reports
def check(rows):
 import bpy
 for row in rows:
  im=bpy.data.images[row['image']]
  assert im.packed_file and im.packed_file.size==row['bytes']
  assert list(im.size)==row['size'] and row['colour']==im.colorspace_settings.name,(row,im.name,list(im.size))
  im.buffers_free()
 print('Verified',len(rows),'embedded maps',flush=True)

