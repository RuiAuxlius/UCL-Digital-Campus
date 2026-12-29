'use strict';
// Read the index from a local file. Do not preload its 4K movies.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {pathToFileURL,fileURLToPath}=require('node:url');
const D=path.resolve(__dirname,'..'),dir=path.join(D,'tests','FilmIndex17');
const source=path.join(D,'..','影片总目.html'),log=path.join(D,'logs','Halls16'),report=JSON.parse(fs.readFileSync(path.join(log,'FilmIndex17.json'),'utf8'));
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
async function main(){
 fs.mkdirSync(dir,{recursive:true});assert.equal(sha(source),report.sha256);
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-gpu','--mute-audio','--disable-dev-shm-usage']});
 try{
  const p=await b.newPage({viewport:{width:1400,height:960},deviceScaleFactor:1,locale:'zh-CN'});
  const issues=[],images=[],views=[],active={},find=()=>p.locator('article:visible').count();
  p.on('pageerror',e=>issues.push(e.message));
  p.on('requestfailed',r=>issues.push(r.url()));
  p.on('request',r=>{if(!r.url().startsWith('file:')||/\.mp4/i.test(r.url()))issues.push(r.url())});
  await p.goto(pathToFileURL(source).href);
  const paths=await p.evaluate(()=>Array.from(document.querySelectorAll('a[href]'),a=>a.href));
  for(const s of paths)assert(fs.statSync(fileURLToPath(s)).isFile());
  assert.equal(await find(),report.summary.edits);
  const m=await p.evaluate(async()=>{
    for(const image of document.images){image.loading='eager';await image.decode()}
    return Array.from(document.images,i=>[i.naturalWidth,i.naturalHeight]);
  });
  assert(m.every(([x,y])=>x>100&&y>100));
  for(const [width,height]of [[1400,960],[1180,830],[820,920],[744,976],[390,844],[320,666],[844,390]]){
   await p.setViewportSize({width,height});
   const over=await p.evaluate(()=>[document, ...document.querySelectorAll('header,main,footer,.line,.part,.intro,.feature,.type,article')].flatMap(e=>{
    if(e===document)e=e.documentElement;
    const r=e.getBoundingClientRect();
    return e.scrollWidth>e.clientWidth+2||r.left<-.5||r.right>innerWidth+.5?[[e.className||e.id||e.tagName,e.scrollWidth,e.clientWidth]]:[];
   }));
   console.log(width,over);
   assert.deepEqual(over,[]);views.push([width,height]);
   if([1400,390,320,820].includes(width)){
    const dest=path.join(dir,width+'.png');await p.screenshot({path:dest,fullPage:false});images.push(sha(dest));
   }
  }
  for(const name of ['now','old','tall','long','all']){
   await p.locator('[data-pick="'+name+'"]').click();
   const n=await find(),checks=report.items.filter(item=>{
    const info=report.files[item.sources[0]],s=info.dimensions;
    return name==='all'||name==='now'&&item.group==='本辑'||name==='old'&&item.group==='前作'||name==='tall'&&s[1]>s[0]||name==='long'&&info.frames>=90*24;
   });
   assert.equal(n,checks.length);active[name]=n;
  }
  for(const [s,k]of [['Ramsay','arrival'],['IOE','arrival'],['Maths','arrival'],['Student Centre','quad'],['Malet Place','passage'],['乐池','call'],['温度','fields'],['@由此无结果','']]){
   await p.fill('#query',s);if(k)assert(await p.locator('article#'+k).isVisible(),s);else assert.equal(await find(),0)
  }
  await p.keyboard.press('Escape');assert.equal(await find(),report.summary.edits);assert.deepEqual(issues,[]);
  const result={index:report.sha256,script:sha(__filename),views,images,active,links:paths.length,issues};
  fs.writeFileSync(path.join(log,'FilmIndexBrowser17.json'),JSON.stringify(result,null,1)+'\n');
  console.log(active,paths.length,'links verified');
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});

