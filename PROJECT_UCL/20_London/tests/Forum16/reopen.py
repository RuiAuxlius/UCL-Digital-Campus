import sys
sys.path.insert(0,'tools')
from forum16 import *
tmp=OUT.with_name('.mezzanine_next.blend')
info=inspect(tmp)
tmp.replace(OUT)
save(REPORT,info)
