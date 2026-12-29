"""Print a pair of 1:1 details from the same calibrated theatre camera."""
from c8press16 import *
sys.path.insert(0,str(D/'tools'))
from upholstery16 import error,nodes,OLD
P=D/'tests/C8/Return/Before'
NOW=D/'proofs/Halls/Horseshoe'
REPORT=L/'Edging.json'
SHEET=D/'proofs/Halls/C8/Velvet and Lacquer.png'
def validate(pic,record):
 j=read(pic.with_suffix('.json'));k=read(record)
 assert sha(pic)==j['sha256'] and j['spec']['blend']==k['sha256']
 assert j['spec']['photo']==k['files']['photo']==sha(L/'TheatreCamera.json')
 assert j['dimensions']==[3840,2559]and j['depth']==16
 with Image.open(pic)as im:
  assert im.size==(3840,2559)
  return j,k,im.convert('RGB')
def compare(check=False):
 name='Horseshoe 2807.png'
 before,k1,b=validate(P/name,P/'Horseshoe.json')
 after,k2,n=validate(NOW/name,L/'Horseshoe.json')
 st=before['spec'].copy();en=after['spec'].copy()
 for k in ('blend','code'):st.pop(k);en.pop(k)
 assert st==en and before['exposure']==after['exposure'] and st['samples']>=24
 assert k1['model']['supports']==k2['model']['supports'] and k1['tests']==k2['tests']
 report=k2['model']['patterns']
 assert report['stations']==45 and report['assemblies']==497
 assert report['old']==error(OLD)and report['new']==error(nodes(45))
 assert report['new']<.076<report['old']
 assert k2['controls']['gate_px']==k1['controls']['gate_px']
 ink='#1D292B';rust='#A03626';page=Image.new('RGB',(1576,1522),'#F6EFE1');draw=ImageDraw.Draw(page)
 typein(page,(68,69),'PROJECT UCL      /      BLOOMSBURY THEATRE',26,'sans',rust)
 typein(page,(1508,69),'2807      /      CYCLES',26,'sans',rust,'rs')
 draw.line((68,99,1508,99),fill='#A99882',width=2)
 typein(page,(65,188),'Velvet and Lacquer',87,'ital',ink)
 typein(page,(1507,179),'池座的红绒布与黑漆',35,'zh',ink,'rs')
 region=(1787,1567,2487,2034)
 top=(0,787,3840,2371)
 page.paste(n.crop(top).resize((1440,594),Image.Resampling.LANCZOS),(68,234))
 typein(page,(68,892),'01      /      初版',30,'zh',rust)
 typein(page,(809,892),'02      /      新的弧边、滚绳与铆钉',30,'zh',rust)
 for i,image in enumerate((b,n)):page.paste(image.crop(region),(68+i*740,915))
 # Locator on the overview with a 4 px gap and no marks on the crops.
 x0,y0,x1,y1=region
 d=[int(68+.375*x0),int(234+.375*(y0-top[1])),int(68+.375*x1),int(234+.375*(y1-top[1]))]
 for i in (1,-1):
  for j in (1,-1):
   x=d[0 if i==1 else 2]-4*i;y=d[1 if j==1 else 3]-4*j
   draw.line([(x+i*24,y),(x,y),(x,y+j*24)],fill='#fffbde',width=3)
 typein(page,(68,1467),'497 seats     ·     7 to 45 stations across the back',31,'book',ink)
 typein(page,(1507,1467),'700 × 467  PX    /    1 : 1',25,'sans',ink,'rs')
 buf=io.BytesIO();page.save(buf,'PNG')
 if check:assert buf.getvalue()==SHEET.read_bytes()
 else:SHEET.parent.mkdir(exist_ok=True,parents=True);SHEET.write_bytes(buf.getvalue())
 with Image.open(SHEET)as verify:
  for i,image in enumerate((b,n)):
   x=68+740*i
   assert verify.crop((x,915,x+700,1382)).tobytes()==image.crop(region).tobytes()
 receipt=dict(source=before['sha256'],result=after['sha256'],range=region,spec=st,samples=report,report=sha(L/'Horseshoe.json'),
  gate=k2['controls'],sheet=sha(SHEET),code=sha(Path(__file__)))
 save(REPORT,receipt,check)
 print('Same exposure',st['exposure'],'same lens',k2['controls'],'edge sweep',report['stations'],'before/after',report['old'],report['new'])
if __name__=='__main__':compare('--check' in sys.argv)
