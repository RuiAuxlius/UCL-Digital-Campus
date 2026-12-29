"""A contact sheet of actual Blender rehearsal renders, at most native size."""
from order_plate import f,P,Image,ImageDraw
import sys,glob
def layout(name,title,strap,items,n=3):
 assert len(items)%n==0
 w=342;off=35;step=354;th=241
 W=n*step+2*off-12;H=len(items)//n*th+175
 canvas=Image.new('RGB',(W,H),'#f4f1e9');d=ImageDraw.Draw(canvas)
 def type(x,y,t,sz,c='#23303a',kind='Avenir Next.ttc',a='ls',i=0):
  ft=f(kind,sz,i)
  d.text((x,y),t,anchor=a,fill=c,font=ft)
  return d.textlength(t,font=ft)
 type(off,37,'B L O O M S B U R Y     /     S T U D Y    '+strap,13,'#284956')
 type(off,95,title,46,kind='Baskerville.ttc')
 type(W-off,36,'P R O J E C T    U C L      ◦      I I I',13,'#284956',a='rs')
 d.line((off,113,W-off,113),fill='#8b9795')
 for j,(path,no,caption)in enumerate(items):
  x=off+step*(j%n);y=132+th*(j//n)
  im=Image.open(P/path).convert('RGB');im.thumbnail((w,193),Image.Resampling.LANCZOS)
  canvas.paste(im,(x+(w-im.width)//2,y+(193-im.height)//2))
  type(x,y+215,str(no),14,'#955035','Menlo.ttc')
  assert type(x+51,y+215,caption,16)<288,caption
 d.line((off,H-41,W-off,H-41),fill='#a3a7a1')
 type(off,H-18,'Cycles   /   Low-resolution camera tests     ·     Interior dimensions partly inferred',13,'#486270')
 type(W-off,H-18,'GOWER COURT    /    GORDON STREET    /    SOUTH WING',12,'#486270',a='rs')
 canvas.save(P/'proofs/detail'/(name+'.jpg'),quality=96,subsampling=0)
def maps():
 items=[(1400,'Gower Court'),(1414,'Physics E, corridor'),(1404,'Harrie Massey, E28'),
 (1417,'First-year teaching laboratory'),(1418,'Collection outside Lab 1'),(1422,'Discharge tubes'),
 (1440,'Mathematics, 25 Gordon Street'),(1443,'Doctoral study space'),(1450,'Fourth-floor common room'),
 (1456,'Maths 500'),(1462,'Maths 505, linear systems'),(1475,'Maths 706, seminar'),
 (1724,'Graduate Hub'),(1732,'Kitchen, return units'),(1736,'Wing chairs and tables')]
 layout('Study','Physics, Mathematics & the Graduate Hub','01',
  [('tests/maps_'+('G9'if n>=1700 else 'M9')+'_'+str(n)+'.png',n,t)for n,t in items])
if __name__=='__main__':maps()
