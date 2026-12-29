"""Independent local comparison sources, credits retained with the page index."""
from rail_photos import *
ids=[1396963,2649252,3928568,3928572,8007955,7168702,4090400,2610433]
def review(i):
 k='geo'+str(i);url='https://www.geograph.org.uk/photo/'+str(i)
 get((k,url))
 if (D/('euston_'+k+'.json')).exists():photo((k,0))
if __name__=='__main__':
 with ThreadPoolExecutor(2)as e:list(e.map(review,ids))
