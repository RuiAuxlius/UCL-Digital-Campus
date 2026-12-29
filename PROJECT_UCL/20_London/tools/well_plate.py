"""An unaltered pair of camera readings and their joint and aperture statistics."""
from order_plate import *
import json
def main():
 w=1840;h=1038;u=72
 img=Image.new('RGB',(w,h),'#F3F0E8')
 t=ImageDraw.Draw(img);blue='#2C515A';ink='#1D2F36';pale='#BDB9AF';warm='#854A31';stats=json.loads((P/'logs/raking_verify.json').read_text())
 def line(y):t.line((u,y,w-u,y),fill=pale,width=1)
 def title(x,y,s,k,colour=ink,serif=False,right=False):
  t.text((x,y),s,font=f('Baskerville.ttc' if serif else 'Avenir Next.ttc',k),anchor='rs' if right else 'ls',fill=colour)
 title(u,68,'B L O O M S B U R Y      /      W I L K I N S    B U I L D I N G',18,blue)
 title(w-u,68,'W  03     /     M A S O N R Y',18,blue,right=True)
 line(94)
 title(u,178,'Light under the steps',78,serif=True)
 title(w-u,174,'The return stair and the memorial',38,blue,True,True)
 for j,(k,a,b,c)in enumerate([
  (1890,'The north well','Eighteen panes between two stone returns','Above the landing, looking into the recess'),
  (1894,'The inscription',str(stats['rebuilt_stones'])+' dressed stones across the plinth, piers and parapet','Local weathering, bed joints and cut letters')]):
  photo=Image.open(P/f'tests/stoneB_{k}.png').convert('RGBA')
  x=u+j*870
  assert photo.width==826 and photo.height==535
  img.paste(photo,(x,222),photo)
  title(x,816,'0'+str(j+1),22,warm)
  title(x+66,816,a,42,ink,True)
  for i,caption in enumerate([b,c]):title(x+66,857+i*31,caption,22,blue)
 line(942)
 title(u,992,'P R O J E C T   U C L',19,blue)
 title(w-u,992,'Cycles    /    Isolated masonry    /    Profiles and positions inferred from photographs',20,blue,right=True)
 img.save(P/'proofs/detail/Wells.png')
if __name__=='__main__':main()
