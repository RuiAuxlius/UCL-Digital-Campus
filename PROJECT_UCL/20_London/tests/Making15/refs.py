from pathlib import Path
import json, re, subprocess, concurrent.futures, sys
R=Path('research/making15')
a={
 "a17.jpg": "https://phoenixstoragelive.blob.core.windows.net/venueimages/a2847eb3-21a6-d242-b7f4-0f908cc82bde",
 "a18.jpg": "https://phoenixstoragelive.blob.core.windows.net/venueimages/713b0d4b-8c20-0841-ac66-f5736f8dcf81",
 "a64.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/21e98cdb-b233-b54d-b0d0-1732a403c2e3",
 "a65.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/a2e7ace0-189b-244f-b8b7-0d78051a5a93",
 "a66.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/c7a724aa-5e35-5642-aed6-257c08582d61",
 "a69.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/c94c397b-cf78-6243-94f2-9157e25e1c7c",
 "a71.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/4e0b2855-9ebc-cc4c-b097-597631437f5d",
 "a73.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/0586847f-82d8-a144-b117-8a435502040d",
 "a74.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/29d98a56-3682-fd44-8b7c-c2ffb4648b57",
 "a75.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/26584804-ba67-de42-a69e-06bfc0f3700f",
 "a76.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/c127f789-e0f6-4b4c-ba73-963d7e129ec3",
 "a79.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/040cd8f4-1df6-f84b-99dd-94ebf99ffa16",
 "a80.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/48e9f67d-4a73-e54b-b16c-d04399812703",
 "a81.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/1867e517-2502-e94f-ac6c-91c6005200f4",
 "a87.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/483f8d0c-e7d6-5445-aadb-fb889c695460",
 "a89.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/a9d20195-1535-774b-8934-63eb957b326c",
 "a91.jpg": "https://phoenixstoragelive.blob.core.windows.net/sectionimages/9d11b53d-9d79-ad43-96f6-e0ed6cb2385c"
}
for ref in re.findall('href="(assets/uploads/99058-.*?.jpg)"',(R/'grimshaw.html').read_text()):
 a[ref.split('/')[-1]]='https://grimshaw.global/'+ref
a['making.webp']=re.search('src="(https://cdn.instituteofmaking.org.uk/uploads/_article_image/.+?webp.+?)"',(R/'location.html').read_text())[1]
(R/'geometry_sources.json').write_text(json.dumps(a,indent=1)+'\n')
def one(row):
 k,url=row;p=R/k
 if p.exists() and p.stat().st_size>512: return
 ret=subprocess.run(['curl','-fsSL','--connect-timeout','7','--max-time','30',url,'-o',str(p)])
 print(k,ret.returncode,p.stat().st_size if p.exists() else 'missing',flush=True)
with concurrent.futures.ThreadPoolExecutor(3)as ex: list(ex.map(one,a.items()))
