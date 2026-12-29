"""Non-destructive contact sheets from actual renders, for visual QA only."""
from PIL import Image,ImageDraw,ImageFont
import sys,math,glob
from pathlib import Path
D=Path(__file__).resolve().parents[1]
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',14)
def sheet(files,dest,width=450,cols=3):
    H=round(width*9/16)
    out=Image.new('RGB',((width+5)*cols+5,(H+31)*math.ceil(len(files)/cols)+5),(21,26,30));dr=ImageDraw.Draw(out)
    for j,f in enumerate(files):
        im=Image.open(f);im.thumbnail((width,H),Image.Resampling.LANCZOS)
        x=5+j%cols*(width+5);y=5+j//cols*(H+31);out.paste(im,(x,y));dr.text((x+4,y+H+5),Path(f).stem,fill=(224,229,224),font=font)
    out.save(dest,quality=92)
if __name__=='__main__':
    sheet(sorted(glob.glob(sys.argv[1])),sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 450,int(sys.argv[4]) if len(sys.argv)>4 else 3)
