"""Local diagnostics only. Subsample one image at a time, without retaining source arrays."""
from pathlib import Path
from PIL import Image
import sys,resource
base=Path(__file__).resolve().parent
source=Path(sys.argv[1]);width=int(sys.argv[2]);dest=base/(source.stem+'.jpg')
with Image.open(source)as im:
    print(im.size,im.mode)
    im.draft('RGB',(width,width))
    im.thumbnail((width,width),Image.Resampling.LANCZOS,reducing_gap=1.4)
    print(im.size,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    im.convert('RGB').save(dest,quality=96,subsampling=0)
