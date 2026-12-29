"""Read back the real, matching exposures on either side of the window fix.
The crop is for inspection only. No source images enter the render.
"""
from c8press16 import *
P=D/'tests/C8/Window/Before'
W=D/'tests/C8/Window/Overcast'
Q=W/'02'
REPORT=L/'Glass.json'
SHEET=D/'proofs/Halls/C8/Across the Japanese Garden.png'
def expose(path,record):
 f=path/'F036.png';q=read(f.with_suffix('.json'));e=q['state']
 assert sha(f)==q['sha256'] and sha(record)==e['volume']
 assert e['scene']==read(record)['sha256'] and e['dimensions']==[2048,858] and e['seed']==21
 assert e['engine']=='CYCLES'and e['shot']==2 and e['frame']==36 and e['depth']==16
 with Image.open(f)as pic:
  assert pic.size==PLATE
  return q,pic.convert('RGB')
def print_sheet(check):
 a,old=expose(P,P/'Location1.json');b,new=expose(Q,W/'Location1.json')
 eold=a['state'].copy();enew=b['state'].copy()
 for key in ('volume','scene'):assert eold.pop(key)!=enew.pop(key)
 assert eold==enew and a['eye']==b['eye']and a['exposure']==b['exposure']
 k=read(L.parent/'Case1.json')
 assert k['sha256']==read(W/'Location1.json')['source']==read(L/'Location1.json')['source']
 assert sha(W/'Student Centre.blend')==read(W/'Location1.json')['sha256']
 assert read(L/'Location1.json')['prop'].get('solar',{}).get('overcast',sha(L/'Location1.json'))==sha(W/'Location1.json')
 g=k['cases']['across'];assert g['archive']==sha(L.parent/'Across16.json')
 box=(696,137,1396,480)
 rgb=[q.crop(box)for q in [old,new]]
 yr=[np.asarray(p.convert('L'),dtype='f')for p in (old,new)]
 # Two fields either side of the centre mullion, in the rear glass.
 windows=[(1032,348,1077,420),(1115,343,1187,426)]
 probes=[]
 for x,y,u,v in windows:
  values=[]
  for plate in yr:
   m=plate[y:v,x:u]
   values.append([round(float(m.mean()),3),round(float(m.std()),3),round(float(np.abs(np.diff(m,axis=1)).mean()),3)])
  probes.append(dict(rect=[x,y,u,v],values=values))
  print('Bulk, variation, horizontal step',probes[-1])
 assert all(q['values'][1][1]>q['values'][0][1]+1 for q in probes),probes
 ink='#1D292B';rust='#A03626';page=Image.new('RGB',(1576,1368),'#F6EFE1');draw=ImageDraw.Draw(page)
 typein(page,(68,69),'PROJECT UCL      /      STUDENT CENTRE',26,'sans',rust)
 typein(page,(1508,69),'02     ·     F 036      /      CYCLES',26,'sans',rust,'rs')
 draw.line((68,99,1508,99),fill='#A99882',width=2)
 typein(page,(65,188),'Across the Japanese Garden',86,'ital',ink)
 typein(page,(1507,179),'透过学生中心的玻璃门',35,'zh',ink,'rs')
 page.paste(new.resize((1440,603),Image.Resampling.LANCZOS),(68,234))
 typein(page,(68,901),'01      /      修订前',30,'zh',rust)
 typein(page,(809,901),'02      /      南回廊与屋面',30,'zh',rust)
 for j,image in enumerate(rgb):page.paste(image,(68+740*j,922))
 typein(page,(68,1325),'UCL  016    ·    Wilkins Building   /   South Cloister',28,'book',ink)
 typein(page,(1507,1325),'700 × 343  PX    /    1 : 1',25,'sans',ink,'rs')
 SHEET.parent.mkdir(exist_ok=True,parents=True)
 buf=io.BytesIO();page.save(buf,'PNG')
 if check:assert buf.getvalue()==SHEET.read_bytes()
 else:SHEET.write_bytes(buf.getvalue())
 record=dict(eye=b['eye'],ev=b['exposure'],crop=box,control=eold,old=a['sha256'],new=b['sha256'],model=b['state']['scene'],
   case=sha(L.parent/'Case1.json'),glass=g,areas=probes,result=sha(SHEET),code=sha(Path(__file__)))
 save(REPORT,record,check)
 print('Matched geometry layers',g,flush=True)
if __name__=='__main__':print_sheet('--check'in sys.argv)
