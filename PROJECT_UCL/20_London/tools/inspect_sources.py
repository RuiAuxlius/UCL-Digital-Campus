import urllib.request as url
from html.parser import HTMLParser
from urllib.parse import urljoin
from pathlib import Path
class P(HTMLParser):
 def handle_starttag(self,t,a):
  if t=='img':
   p=dict(a);v=p.get('data-src',p.get('src',''));print(urljoin(src,v)[:230],p.get('alt','')[:34])
for key,src in [('uch','https://manchesterhistory.net/architecture/2000/UCHospital.html'),('gibbs','https://www.hopkins.co.uk/projects/workplace/gibbs-building-wellcome-trust/'),('BT','https://historicengland.org.uk/listing/the-list/list-entry/1350342')]:
 try:
  s=url.urlopen(url.Request(src,headers={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15'}),timeout=9).read().decode('utf8','replace')
  Path('research/'+key+'.html').write_text(s)
  P().feed(s)
 except Exception as e:print(e)
