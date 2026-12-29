/* Optional: call await require('./22_Estates/tools/test_page.cjs')(page)
 * with a disposable Playwright page already provided by a separate host.
 * No automatic launch, no network, no external hyperlinks or device changes.
 */
const path=require('node:path'),fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const check=require('node:assert/strict');
const root=path.join(__dirname,'..');
const url=pathToFileURL(path.join(root,'index.html')).href;
module.exports=async function run(page,options={}) {
  const out=path.join(root,'tests'), errors=[], states=[];
  const catcher=err=>errors.push(err.message);
  page.on('pageerror',catcher);
  const widths=options.widths||[1440,390];
  const shots=options.shots!==false;
  try {
    for(const width of widths){
      const height=width>768?900:844;
      const state={width,height};states.push(state);
      const shot=async mode=>{
        const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
        check(overflow<2,'Overflow '+mode+' +'+overflow);
        if(shots)await page.screenshot({path:path.join(out,'atlas_'+width+'_'+mode+'.jpg'),quality:88,type:'jpeg'});
      };
      await page.setViewportSize({width,height});
      await page.goto(url+'#endsleigh');
      await page.locator('#hero').evaluate(image=>image.decode());
      check.equal(await page.locator('#cards .card').count(),64);
      await shot('opening');
      await page.click('[data-mode=plan]');
      await page.locator('#plan svg').waitFor({state:'visible'});
      await shot('plan');
      if(options.webgl!==false&&width===widths[0]) {
        for(const mode of ['model','site']) {
          await page.click('[data-mode='+mode+']');
          await page.waitForFunction(()=>!document.getElementById('gl').hidden||
             Boolean(document.querySelector('[data-mode=photo].current')));
          const hint=await page.textContent('#hint');
          if(hint){state.fallback=hint;break;}
          await page.locator('#gl').waitFor({state:'visible'});
          const a=await page.locator('#gl').boundingBox();
          await page.mouse.move(a.x+a.width/2,a.y+a.height/2);
          await page.mouse.down(); await page.mouse.move(a.x+a.width/2+40,a.y+a.height/2-8);await page.mouse.up();
          await page.click('#plus');
          await page.waitForFunction(()=>document.getElementById('gl').width>300);
          await shot(mode);
          await page.click('#reset');
          state[mode]='visible';
        }
      }
      await page.click('[data-mode=photo]');
      await page.fill('#query','A075');
      await page.press('#query','Enter');
      await page.waitForFunction(()=>document.getElementById('name').textContent.includes('Here East'));
      await page.click('#geography');
      await page.locator('#groups a').first().waitFor({state:'visible'});
      check.equal(await page.locator('#groups a').count(),20);
      await shot('locator');
      await page.locator('#groups [href="#group-camden"]').click();
      await page.locator('a.card[href="#ifor"]').waitFor({state:'visible'});
      check.equal(await page.locator('#cards .card').count(),5);
      await page.click('#ledger');
      await page.locator('#rows .regline').first().waitFor({state:'visible'});
      check.equal(await page.locator('#rows .regline').count(),171);
      await page.click('#orphans');
      check.equal(await page.locator('#rows .regline').count(),69);
      await shot('registry');
      await page.goto(url+'#A045');
      await page.locator('.regline.target a[href$="p-petrie-museum"]').waitFor({state:'visible'});
      check.equal(await page.locator('#rows .regline').count(),1);
      await page.goto(url+'#about');
      await page.locator('#sources a').first().waitFor({state:'visible'});
      await shot('about');
      state.index='ok';
    }
    check.deepEqual(errors,[]);
    return {states,errors};
  }finally {
    page.off('pageerror',catcher);
    fs.writeFileSync(path.join(out,'browser.json'),JSON.stringify({states,errors},null,2)+'\n');
  }
};
