"""Two synchronized views of the new inner openings in the JBR film."""
from c8press16 import *
P=D/'tests/C8/Arcade/Before'
Q=T/'cycles/pilot/04'
REPORT=L/'Arch.json'
SHEET=D/'proofs/Halls/C8/Through the Arcade.png'
def expose(path,record):
 f=path/'F036.png';q=read(f.with_suffix('.json'));e=q['state']
 assert sha(f)==q['sha256'] and sha(record)==e['volume']
 assert e['scene']==read(record)['sha256'] and e['dimensions']==[2048,858] and e['seed']==23
 assert e['engine']=='CYCLES'and e['shot']==4 and e['frame']==36 and e['depth']==16
 with Image.open(f)as pic:
  assert pic.size==PLATE
  return q,pic.convert('RGB')
def print_sheet(check):
 a,old=expose(P,P/'Location2.json');b,new=expose(Q,L/'Location2.json')
 eold=a['state'].copy();enew=b['state'].copy()
 for key in ('volume','scene'):assert eold.pop(key)!=enew.pop(key)
 assert eold==enew and a['eye']==b['eye']and a['exposure']==b['exposure']
 k=read(L.parent/'Case2.json')
 assert k['sha256']==read(L/'Location2.json')['source']
 g=k['cases']['interior'];assert g['source']==sha(D/'fronts/bentham16_arc.json')
 assert g['solid']==8 and g['sections']==792 and g['fitted']==2
 box=(1096,38,1796,415)
 rgb=[q.crop(box)for q in [old,new]]
 delta=np.abs(np.asarray(rgb[0],dtype='f')-np.asarray(rgb[1],dtype='f'))
 assert np.sum(np.max(delta,axis=2)>24)>1050
 ink='#1D292B';rust='#A03626';page=Image.new('RGB',(1576,1402),'#F6EFE1');draw=ImageDraw.Draw(page)
 typein(page,(68,69),'PROJECT UCL      /      JEREMY BENTHAM ROOM',26,'sans',rust)
 typein(page,(1508,69),'04     ·     F 036      /      CYCLES',26,'sans',rust,'rs')
 draw.line((68,99,1508,99),fill='#A99882',width=2)
 typein(page,(65,188),'Through the Arcade',86,'ital',ink)
 typein(page,(1507,179),'从内拱望向露台',35,'zh',ink,'rs')
 page.paste(new.resize((1440,603),Image.Resampling.LANCZOS),(68,234))
 typein(page,(68,901),'01      /      平梁与外窗',30,'zh',rust)
 typein(page,(809,901),'02      /      柱间内拱与外窗',30,'zh',rust)
 for j,image in enumerate(rgb):page.paste(image,(68+740*j,922))
 typein(page,(68,1359),'UCL  016    ·    Wilkins Building   /   Jeremy Bentham Room',28,'book',ink)
 typein(page,(1507,1359),'700 × 377  PX    /    1 : 1',25,'sans',ink,'rs')
 SHEET.parent.mkdir(exist_ok=True,parents=True)
 buf=io.BytesIO();page.save(buf,'PNG')
 if check:assert buf.getvalue()==SHEET.read_bytes()
 else:SHEET.write_bytes(buf.getvalue())
 record=dict(eye=b['eye'],ev=b['exposure'],crop=box,control=eold,old=a['sha256'],new=b['sha256'],model=b['state']['scene'],
   case=sha(L.parent/'Case2.json'),arcade=g,result=sha(SHEET),code=sha(Path(__file__)))
 save(REPORT,record,check)
 print('Matched geometry layers',g,flush=True)
if __name__=='__main__':print_sheet('--check'in sys.argv)
