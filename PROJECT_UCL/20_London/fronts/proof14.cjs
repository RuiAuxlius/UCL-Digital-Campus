async page=>{
 const issues=[], observed=[], saved='output/playwright/Room'
 const expect=(condition,label)=>{if(!condition) issues.push(label)}
 page.on('pageerror',e=>issues.push(e.message))
 page.on('console',m=>{if(m.type()==='error'&&!m.text().includes('favicon'))issues.push(m.text().slice(0,84))})
 const at=s=>page.locator('#'+s)
 const ids=[[2300,2308,2301,2303],[2325,2324,2326,2327],[2344,2347,2363,2367]]
 const read=()=>page.evaluate(async()=>{
  const m=id=>document.getElementById(id),imgs=[m('before'),m('after')]
  await Promise.all(imgs.map(e=>e.decode()))
  return {hash:location.hash.slice(1),imgs:imgs.map(im=>[im.naturalWidth,im.naturalHeight,im.src.split('/').pop()]),link:m('hires').href.split('/').pop(),single:m('frame').classList.contains('only'),margin:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth,split:+m('split').value}
 })
 await page.setViewportSize({width:1460,height:900})
 await read();await page.screenshot({path:saved+'0.png',fullPage:true})
 for(let k=0;k<3;k++){
  await page.locator('#buildings button').nth(k).click()
  for(let n=0;n<4;n++){
   await page.locator('#choices button').nth(n).click()
   const r=await read(),id=r.hash
   expect(ids[k].includes(+id),'lookup:'+id)
   expect(!observed.includes(id),'repeated:'+id);observed.push(id)
   expect(r.imgs.every((x,i)=>x[0]===1920&&x[1]===1080&&x[2]==='01'+(3+i)+'-'+id+'.jpg'),'definitions:'+id)
   expect(r.link==='014-'+id+'.png','full:'+id)
   expect(r.margin<=1,'wide')
  }
 }
 await page.keyboard.press('ArrowRight')
 expect((await read()).hash==='2344','key-next')
 let b=await at('split').boundingBox()
 await page.mouse.move(b.x+b.width*.18,b.y+b.height*.35)
 await page.mouse.down()
 await page.mouse.move(b.x+b.width*.73,b.y+b.height*.48,{steps:9})
 await page.mouse.up()
 expect(Math.abs((await read()).split-73)<1,'drag')
 await at('toggle').click()
 expect((await read()).single,'hide')
 await at('toggle').click()
 expect(!(await read()).single,'show')
 await at('split').focus()
 await page.keyboard.press('Home')
 expect((await read()).split===0,'home')
 await page.keyboard.press('End')
 expect((await read()).split===100,'end')
 await at('toggle').click();await at('toggle').click()
 await page.locator('#choices button').nth(2).click()
 await page.reload()
 expect((await read()).hash==='2363','address')
 await page.screenshot({path:saved+'1.png',fullPage:true})
 await page.setViewportSize({width:390,height:840})
 await page.locator('#buildings button').nth(1).click()
 await page.evaluate(()=>window.scrollTo(0,0))
 await read()
 await page.screenshot({path:saved+'2.png',fullPage:true})
 for(const w of [320,375,480,600,760,820,980,1024,1180,1512]){
  await page.setViewportSize({width:w,height:820})
  let x=await read();expect(x.margin<=1,'overflow:'+w+'+'+x.margin)
 }
 await page.setViewportSize({width:1270,height:750})
 const video=page.locator('#film video')
 await video.evaluate(v=>v.muted=true)
 await at('play').click()
 await page.waitForFunction(()=>{let v=document.querySelector('#film video');return v.readyState>=2&&v.currentTime>.03},null,{timeout:13500})
 const meta=await video.evaluate(v=>[v.videoWidth,v.videoHeight,v.duration,v.paused])
 expect(meta[0]===3840&&meta[1]===2160&&Math.abs(meta[2]-60)<.08&&!meta[3],'movie')
 await video.evaluate(v=>{v.pause();v.currentTime=41.7})
 await page.waitForFunction(()=>{let v=document.querySelector('#film video');return v.readyState>=2&&!v.seeking})
 await page.screenshot({path:saved+'3.png'})
 await at('close').click()
 expect(await video.evaluate(v=>v.paused&&!v.closest('dialog').open),'close')
 return {observed,meta,issues}
}
