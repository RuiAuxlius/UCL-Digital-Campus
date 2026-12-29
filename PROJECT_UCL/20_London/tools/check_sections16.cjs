'use strict';
// Re-open the portable 3D reader locally, decode the actual 1080p film,
// compare video presentation time with the 24 Hz camera on paused scrubs.
const {chromium}=require('playwright'),{pathToFileURL,fileURLToPath}=require('node:url');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const base=path.resolve(__dirname,'..'),book=path.join(base,'sections'),out=path.join(base,'tests','Pages16','Sections');
const src=pathToFileURL(path.join(book,'Halls.html')).href;
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const receipt=path.join(base,'logs','HallsSections16.json'),status=JSON.parse(fs.readFileSync(receipt,'utf8'));
const quick=process.argv.includes('--quick'),only=Number(process.argv.find(s=>s.startsWith('--width='))?.split('=')[1]);
const sizes=only?[[only,only<650?804:933]]:quick?[[1270,902],[374,810]]:[[1560,980],[1130,820],[768,1000],[390,844],[320,673]];
const report={source:hash(receipt),tests:[]};
const main=async()=>{
 fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 try{
  for(const [width,height] of sizes){
   const p=await b.newPage({viewport:{width,height}}),errors=[],pictures=[],samples=[],levels=[],clips=[],walks=[];
   const deep=!quick&&!only&&width===sizes[0][0];
   p.setDefaultTimeout(42000);
   p.on('pageerror',x=>errors.push(String(x)));
   p.on('requestfailed',r=>{if(!/ERR_ABORTED/.test(r.failure()?.errorText||''))errors.push(r.url())});
   await p.route(/^https?:/,r=>{errors.push(r.request().url());return r.abort()});
   const dump=async label=>{
    const name='frame-'+width+'-'+label+'.jpg';pictures.push(name);
    await p.screenshot({path:path.join(out,name),type:'jpeg',quality:89,fullPage:true,timeout:60000});
   };
   const screen=async()=>{
    await p.waitForFunction(()=>active&&!!latest&&!dirty&&!forced&&q('loader').hidden);
    const s=await p.evaluate(()=>{
     const areas=['twins','screen','picture','walk','frame','pair','toggle','overlay','model']
      .map(id=>q(id)).filter(e=>e.offsetWidth)
      .map(e=>{const a=e.getBoundingClientRect();return [e.id,a.x,a.y,a.width,a.height]});
     const gl=renderer.g,buf=new Uint8Array(4),colors=new Set();let fg=0;
     for(let u=1;u<14;u++)for(let v=1;v<11;v++){
      gl.readPixels(Math.round(model.width*u/14),Math.round(model.height*v/11),1,1,gl.RGBA,gl.UNSIGNED_BYTE,buf);
      colors.add(Array.from(buf.slice(0,3)).join('-'));if(buf[0]<205)fg++;
     }
     return {areas,variation:colors.size,fg,err:gl.getError(),canvas:[model.width,model.height],
      viewport:document.documentElement.clientWidth,page:document.body.scrollWidth,plate:plate.key,course:course.id,view};
    });
    assert(s.page<=s.viewport+1,JSON.stringify(s));
    for(const [name,x,y,w,h]of s.areas)assert(x>=-1&&x+w<=s.viewport+1&&w>0&&h>0,name+' overflow '+JSON.stringify(s));
    assert.equal(s.err,0);
    assert(s.variation>=5&&s.fg>0,'Flat section '+JSON.stringify(s));samples.push(s);
   };
   const seek=async frame=>{
    await p.locator('#frame').fill(String(frame));
    await p.waitForFunction(n=>!playing&&!dirty&&ready&&!film.seeking&&film.readyState>=2&&Math.floor(f)===n-1&&Math.floor(film.currentTime*24+1e-4)===course.first+n-1,frame);
    const data=await p.evaluate(()=>({i:course.id,local:Math.floor(f)+1,pts:film.currentTime,ready:film.readyState,
     absolute:course.first+Math.floor(f)+1,w:film.videoWidth,h:film.videoHeight,clip:q('uhd').href}));
    assert.equal(data.w,1920);assert.equal(data.h,1080);
    assert(fs.existsSync(fileURLToPath(new URL(data.clip))));
    assert.equal(Math.floor(data.pts*24+.0001)+1,data.absolute);
    return data;
   };
   await p.goto(src+'#6093',{waitUntil:'load',timeout:90000});
   await screen();await dump('opening');
   const index=await p.evaluate(()=>({s:S.sha256,ids:S.plates.map(p=>p.key),
    cuts:Object.values(S.tracks).map(t=>[t.id,t.frames,t.first]),
    order:S.plates.map(p=>p.tours.map(v=>v[0]))}));
   assert(index.s===status.master&&index.ids.length===6&&index.cuts.length===35);
   let done=new Set();
   for(const [i,label] of index.ids.entries()){
    if(!deep&&i!==0&&i!==2&&i!==4)continue;
    if(i!==0){
     await p.selectOption('#plate',label);
     await p.waitForFunction(k=>active&&plate.key===k&&q('loader').hidden,label,{timeout:90000});
     await screen();
    }
    assert(fs.existsSync(fileURLToPath(await p.locator('#part').evaluate(e=>e.href))));
    await dump('model-'+label);
    for(const n of index.order[i]){
     if(done.has(n))continue;
     if(!deep&&n!==index.order[i][0])continue;
     if(!quick&&width<=390&&n!==6093&&n!==6121&&!deep)continue;
     const [,frames,first]=index.cuts.find(t=>t[0]===n);
     await p.selectOption('#walk',String(n));done.add(n);
     await p.waitForFunction(k=>active&&course.id===k,n);
     if(first==null){
      assert(await p.locator('#pair').isHidden());
      await p.locator('#frame').fill(String(Math.ceil(frames/2)));
      await p.waitForFunction(()=>!dirty&&!forced&&follow&&!showing&&!playing);
      walks.push(n);
      continue;
     }
     if(!await p.evaluate(()=>showing))await p.click('#pair');
     const row={n,frames,times:[]};
     for(const f of deep?[1,Math.ceil(frames/2),frames]:[Math.ceil(frames/2)])row.times.push(await seek(f));
     if(n===6093||n===6051||n===6121){
      await seek(Math.ceil(frames/2));await screen();await dump('sync-'+n);
     }
     if(n===6093){
      await p.selectOption('#rate','2');
      await seek(1);await p.click('#toggle');
      await p.waitForFunction(()=>!playing&&!dirty&&film.paused&&Math.floor(f)===steps.length-1,{},{timeout:35000});
      assert.equal(await p.evaluate(()=>movieFrame()),frames-1);
      await p.click('#sound');assert.equal(await p.evaluate(()=>film.muted),false);await p.click('#sound');
      await p.click('#unpair');await p.click('#eye');await screen();await dump('eye');
      await p.click('#plan');await screen();
      await p.click('#axon');await p.click('#follow');
      await p.selectOption('#axis','1');await p.locator('#lateral').fill('26');await p.click('#china');
      await p.locator('#stops button').nth(3).click();await screen();await dump('axial');
      await p.click('#china');await p.click('#home');
      const download=p.waitForEvent('download');await p.click('#csv');const file=await download;
      const rows=fs.readFileSync(await file.path(),'utf8').trim().split('\n');
      assert.equal(rows.length,frames+1);assert(file.suggestedFilename().includes('016'));
      await file.delete();
     }
     clips.push(row);
    }
    levels.push(label);
   }
   if(deep){assert.equal(walks.length,22);assert.equal(clips.length,13);}
   await p.click('#help');assert(await p.locator('#explainer').isVisible());await p.keyboard.press('Escape');
   assert.deepEqual(errors,[]);
   const doneAt=await p.evaluate(()=>({runtime:renderer.g.getParameter(renderer.g.VERSION),banks:renderer.banks.size}));
   assert.equal(doneAt.banks,1);
   await p.close();
   report.tests.push({width,height,pictures,levels,samples,clips,walks,doneAt});console.log(width,levels.length,clips.length,walks.length);
  }
 }finally{await b.close();}
 if(!quick&&!only)fs.writeFileSync(path.join(base,'logs','HallsSectionsWeb16.json'),JSON.stringify(report,null,1)+'\n');
};
main().catch(e=>{console.error(e);process.exitCode=1;});
