"""Print thumbnails of existing files as a visual QA index, in filename order."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,math
def make(files,output,w=320,n=4,h=None):
    h=h or int(.6*w); im=Image.new('RGB',(w*n,(h+23)*math.ceil(len(files)/n)),(21,23,27));dr=ImageDraw.Draw(im)
    for i,p in enumerate(files):
        with Image.open(p) as img:
            img.thumbnail((w-4,h-2))
            x,y=(i%n)*w,(i//n)*(h+23);im.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2))
            dr.text((x+5,y+h+1),p.stem.split('CRU_')[-1],fill=(231,227,209),font_size=13)
    im.save(output,quality=90)
if __name__=='__main__':
    make([Path(p) for p in sys.argv[4:]],sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
