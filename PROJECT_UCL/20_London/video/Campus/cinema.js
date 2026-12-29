'use strict';
(() => {
 const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
 const chapters=window.LECTURE_PLACES, posts=window.LECTURE_POSTS;
 const make=(el,cls='',txt='')=>{const item=document.createElement(el);if(cls)item.className=cls;if(txt)item.textContent=txt;return item};
 const button=(name,cls,method)=>{const b=make('button',cls);b.setAttribute('aria-label',name);b.type='button';b.onclick=method;return b};
 const pad=n=>String(n).padStart(2,'0');
 const time=t=>pad(Math.floor(t/60))+':'+pad(Math.floor(t%60));
 const active=(node,b)=>b?node.setAttribute('aria-current','true'):node.removeAttribute('aria-current');
 const directory=$('#directory'),track=$('#film'),tune=$('#music'),begin=$('#start'),error=$('#error'),cards=$('#cards');
 track.controls=false;
 let index=-1,spot=-1,clock=0,edition=0,change=0,writing=0,solo=false;
 const aliases={6012:'ramsay ramsey 宿舍 maple',6014:'cruciform 十字楼',6021:'主庭院 主广场 校门 main quadrangle',6022:'主楼 portico 穹顶',6031:'flaxman 弗拉克斯曼',6034:'dome 穹顶',6037:'阅览室 clock',6041:'physics 物理系',6043:'e28 massey lecture theatre',6046:'maths math building 数学楼',6048:'maths 706',6051:'bentham jbr',6052:'cafeteria canteen 餐厅 食堂',6061:'南门 gower',6063:'malet 南院',6067:'b40 生物',6071:'egypt petrie',6074:'making maker 材料库 工坊',6082:'archaeology 考古系',6085:'ioe',6086:'ioe 教院',6087:'ioe library newsam',6091:'student center sc',6095:'bartlett 建院',6101:'斯特拉特福德 stratford',6103:'gaia globe 地球 marshgate',6113:'phynieas phineas',6115:'theater 剧场',6121:'theatre pit 乐池 剧院 keyboard 键盘',6126:'wilkins flag 旗',6127:'quadrangle 主庭院 夜景'};
 const normalize=s=>s.normalize('NFKC').toLowerCase().replace(/[^a-z0-9\u3400-\u9fff]+/gu,'');
 const placelist=chapters.flatMap(ch=>ch.places.map(o=>({...o,chapter:ch.id,terms:normalize([o.en,o.zh,aliases[o.shot]||''].join(' '))})));
 function update(t){
  if(!Number.isFinite(t))return;
  clock=t;keepUp(t);
  let j=Math.min(Math.floor((t+1e-6)/24),11),c=chapters[j];
  if(j!==index){
   index=j;
   $('#chap').textContent=pad(c.id);$('#title').textContent=c.zh;$('#line').textContent=c.line;
   $('#prev').disabled=!j;$('#next').disabled=j===11;
   $('#stops').replaceChildren(...c.places.map(z=>{
    const jump=button(z.zh+' '+z.en+' '+time(z.at),'cue',()=>go(z.at));
    jump.title=z.zh;jump.dataset.shot=z.shot;
    jump.append(make('time','',time(z.at)),make('span','',z.en));return jump
   }));
   $$('.tile').forEach((e,k)=>active(e,k===j));
  }
  let current=c.places.filter(q=>q.at<=t+.001).pop()||c.places[0];
  if(spot!==current.shot){
   spot=current.shot;
   $$('.cue').forEach(cue=>active(cue,+cue.dataset.shot===spot));
  }
  $('#elapsed').textContent=time(t);
  $$('#meter button').forEach((e,k)=>{e.style.setProperty('--portion',Math.min(100,Math.max(0,(t-k*24)*100/24))+'%');active(e,k===j)});
 }
 function rescore(use){
  solo=use;track.muted=use;
  $('#solo').setAttribute('aria-pressed',String(use));$('#solo span').textContent=use?'恢复混音':'只听配乐';
  if(!use){tune.pause();return}
  tune.playbackRate=track.playbackRate;tune.currentTime=track.currentTime;
  if(!track.paused)tune.play().catch(e=>{if(e.name!=='AbortError')rescore(false)});
 }
 async function play(){
  begin.hidden=true;track.controls=true;error.hidden=true;
  try{await track.play()}catch(e){if(e.name==='NotAllowedError'){track.focus();return}if(e.name!=='AbortError')error.hidden=false}
 }
 function changeSource(){
  const s=++change,at=clock,run=!track.paused;
  tune.pause();track.pause();const f=$$('.quality button')[edition].dataset.src;
  $('#save').href=f;$('#error a').href=f;
  $$('.quality button').forEach((b,k)=>b.setAttribute('aria-pressed',String(k===edition)));
  error.hidden=true;
  track.addEventListener('loadedmetadata',()=>{
   if(s!==change)return;
   track.currentTime=Math.min(at,track.duration);if(run)play();
  },{once:true});
  track.src=f;track.load();
 }
 function go(t,up=false){
  if(directory.open)directory.close();
  track.currentTime=t;update(t);play();
  if(up){$('.house').scrollIntoView({behavior:'instant',block:'start'});track.focus({preventScroll:true})}
 }
 chapters.forEach((c,i)=>{
  let b=button('播放第 '+c.id+' 章 '+c.zh,'tile',()=>go(i*24,true));
  const img=make('img');img.src='frames/'+pad(c.id)+'.jpg';img.alt='';img.loading='lazy';
  const scene=make('span','thumb'),row=make('span','tile-line');
  scene.append(img,make('time','',time(i*24)));
  row.append(make('b','',c.zh),make('small','',pad(c.id)));
  b.append(scene,row,make('span','en',c.en));cards.appendChild(b);
  b=button(pad(c.id)+' '+c.zh,'programme',()=>go(i*24));
  b.title=c.zh+' · '+time(i*24);$('#meter').append(b)
 });
 $('#prev').onclick=()=>go(Math.max(0,index-1)*24);
 $('#next').onclick=()=>go(Math.min(index+1,11)*24);
 begin.onclick=()=>play();
 track.onplay=()=>{begin.hidden=true;error.hidden=true};
 track.onpause=()=>tune.pause();
 track.onwaiting=()=>tune.pause();
 track.onplaying=()=>{if(solo)rescore(true)};
 track.onratechange=()=>tune.playbackRate=track.playbackRate;
 track.onseeking=()=>{if(solo)tune.pause();update(track.currentTime)};
 track.onseeked=()=>{if(solo)rescore(true);update(track.currentTime)};
 track.onended=()=>{tune.pause();update(288);track.controls=false;begin.hidden=false};
 track.onerror=()=>{error.hidden=false;begin.hidden=true};
 track.ontimeupdate=()=>{
  if(track.readyState===0)return;
  update(track.currentTime);
  if(solo&&!track.paused&&!tune.paused&&Math.abs(track.currentTime-tune.currentTime)>.095)tune.currentTime=track.currentTime;
 };
 $('#solo').onclick=()=>{
  rescore(!solo);if(solo&&track.paused){if(track.ended)track.currentTime=0;play()}
 };
 $$('.quality button').forEach((b,i)=>b.onclick=()=>{if(i===edition)return;edition=i;changeSource()});
 function locations(){
  const query=normalize($('#query').value),list=$('#list');
  const hits=placelist.filter(e=>!query||e.terms.includes(query)||normalize(time(e.at))===query||String(e.shot)===query);
  $('#count').textContent=hits.length+' 处';
  list.replaceChildren(...hits.map(h=>{
   const li=make('div','place'),b=button('播放 '+h.zh+' '+h.en,'',()=>go(h.at,true));
   const names=make('span');names.append(make('b','',h.en),make('small','',h.zh));
   b.append(make('time','',time(h.at)),names);
   const link=make('a','','↗');link.href=h.url;link.target='_blank';link.rel='noopener noreferrer';link.setAttribute('aria-label','参考资料 '+h.en);
   li.append(b,link);return li
  }));
  list.scrollTop=0;
  if(!hits.length)list.append(make('p','','没有找到。可以搜中文名、英文名或房间号。'))
 }
 function browse(){
  track.pause();$('#query').value='';locations();directory.showModal();$('#query').focus()
 }
 $('#findBtn').onclick=browse;$('#all').onclick=browse;$('#query').oninput=locations;
 $('#close').onclick=()=>directory.close();
 $('#query').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();e.stopPropagation();$('#list button')?.click()}};
 directory.addEventListener('click',e=>{
  if(e.target!==directory)return;
  const d=directory.getBoundingClientRect();
  if(e.clientX<d.left||e.clientX>d.right||e.clientY<d.top||e.clientY>d.bottom)directory.close();
 });
 function show(i){
  writing=i;$('#status').textContent='';
  const [tab,title,body]=posts[i];
  $$('#outlets button').forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));
  $('#text').replaceChildren(make('strong','',title),document.createTextNode('\n\n'+body));
  $('#text').lang=tab==='English'||tab==='素材署名'?'en':'zh-Hans';$('#text').scrollTop=0;
 }
 posts.forEach((p,i)=>{
  const b=button(p[0],'',()=>show(i));b.textContent=p[0];$('#outlets').appendChild(b)
 });
 $('#copy').onclick=async()=>{
  const text=posts[writing].slice(1).join('\n\n');
  let ok=false;
  try{await navigator.clipboard.writeText(text);ok=true}catch{
   const area=make('textarea');area.value=text;
   area.style.cssText='position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;';
   document.body.append(area);area.select();try{ok=document.execCommand('copy')}catch{}area.remove();
  }
  if(!ok){const range=document.createRange();range.selectNodeContents($('#text'));const s=getSelection();s.removeAllRanges();s.addRange(range)}
  $('#status').textContent=ok?'已复制':'已选中，请复制'
 };
 const {images,moves}=window.LECTURE_IMAGES;
 $('#gallery small').textContent=images.length;
 const photoBox=$('#lightbox'),miniBox=$('#reel'),mini=$('#mini'),origin=$('#origin');
 let shown=0,here=moves[0],slideX=null;
 const cameraLabel=m=>(m.walk?'路线 ':'机位 ')+String(m.u).padStart(3,'0');
 const campus=m=>m.east?'东校区':'主校区';
 const findFrame=t=>moves.find(m=>t*24+.0001<m.start-1+m.length)||moves.at(-1);
 function keepUp(t){
  const m=findFrame(t);
  if(m!==here||!$('#originBtn').dataset.shot){
   here=m;
   $('#currentLens').textContent=cameraLabel(m);
   $('#originBtn').dataset.shot=m.shot;
   $('#originBtn').title='在 UCL London 查看'+campus(m)+cameraLabel(m)
  }
 }
 function modal(dialog){
  track.pause();tune.pause();dialog.showModal()
 }
 for(const box of [photoBox,miniBox,origin]){
  box.querySelector('[data-dismiss]').onclick=()=>box.close();
  box.addEventListener('click',e=>{
   if(e.target!==box)return;
   const b=box.getBoundingClientRect();
   if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)box.close()
  })
 }
 $('#openMini').onclick=()=>{
  modal(miniBox);
  if(mini.ended)mini.currentTime=0;
  mini.play().catch(()=>mini.focus())
 };
 miniBox.onclose=()=>mini.pause();
 $('#originBtn').onclick=()=>{
  const m=findFrame(track.currentTime);
  $('#waypoint').textContent=campus(m)+' · '+cameraLabel(m);
  $('#howTo').textContent='在漫游器里切到'+campus(m)+'，按 G 打开导览，按 ⌘'+(m.walk?'2 进入路线':'3 进入机位')+'，输入 '+m.u+'，再按回车。';
  $('#firstFrame').textContent=(m.walk?'这段取自路线的第 '+m.at+' 帧附近，影片按音乐节拍重新安排了速度。':'影片从这个机位附近出发，焦距与相机位置会随运镜改变。')+' 在 Blender 剪辑工程中找镜号 '+m.shot+'，首帧为 '+m.start+'。';
  const look=$('#openSphere'),hall=$('#openHalls');
  const pos=(window.UCL_VISTAS||[]).find(r=>r.id===m.shot);
  look.href='UCL in the Round.html'+(pos?'#'+pos.id:'');
  look.textContent=pos?'环顾这个机位 · '+pos.title+' ↗':'查看全景机位 ↗';
  hall.hidden=!((m.u>=2600&&m.u<=2699)||[2014,2005,2080,2084,2090,2051].includes(m.u));
  if(!hall.hidden)hall.href='../../fronts/Three Halls.html#'+m.u;
  const study=$('#openFinder');
  const page={6051:2705,6091:2701,6092:2701,6093:2702,6094:2702,6115:2706,6116:2706,6117:2706,6121:2707,6122:2707,6123:2707,6124:2707,6125:2707}[m.shot];
  study.hidden=!page;
  if(page)study.href='../../fronts/Viewfinder.html#'+page;
  const cut=$('#openCut');
  cut.hidden=![6051,6091,6092,6093,6094,6115,6116,6117,6121,6122,6123,6124,6125].includes(m.shot);
  if(!cut.hidden){
   const f=Math.max(1,Math.min(m.length,Math.floor(track.currentTime*24+.0001)-m.start+2));
   cut.href='../../sections/Halls.html?frame='+f+'#'+m.shot;
  }
  const copy=$('#takeNumber');copy.textContent='复制编号';
  copy.onclick=async()=>{
   try{await navigator.clipboard.writeText(String(m.u));copy.textContent='已复制 '+m.u}
   catch{copy.textContent=String(m.u);const r=document.createRange();r.selectNodeContents(copy);getSelection().removeAllRanges();getSelection().addRange(r)}
  };
  modal(origin);
 };
 function plate(i){
  shown=(i+images.length)%images.length;
  const p=images[shown],img=$('#plate');
  img.alt=p.zh+' · '+p.en;img.src=p.image;
  $('#negative').textContent='PLATE   '+pad(shown+1)+' / '+images.length;
  $('#printTitle').textContent=p.zh;
  $('#printInfo').textContent=p.en+'  ·  '+campus(p)+'  /  '+cameraLabel(p);
  $('#jumpPlate span').textContent=time((p.start-1)/24)+'  看这一镜';
  $('#saveFrame').href=p.image;$('#printLink').href=p.image;
  $('#saveFrame').download='UCL '+pad(shown+1)+' '+p.en+'.jpg';
 }
 $('#older').onclick=()=>plate(shown-1);
 $('#newer').onclick=()=>plate(shown+1);
 $('#jumpPlate').onclick=()=>{photoBox.close();go((images[shown].start-1)/24,true)};
 $('#gallery').onclick=()=>{
  const at=Math.max(1,Math.floor(track.currentTime*24)+1);
  const nearest=images.reduce((a,b)=>Math.abs(b.frame-at)<Math.abs(a.frame-at)?b:a);
  const chapter=images.filter(p=>p.chapter===here.chapter);
  const take=images.find(p=>p.shot===here.shot)||chapter.reduce((a,b)=>Math.abs(b.frame-at)<Math.abs(a.frame-at)?b:a,chapter[0])||nearest;
  plate(images.indexOf(take));modal(photoBox)
 };
 photoBox.addEventListener('keydown',e=>{
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();plate(shown+(e.key==='ArrowRight'?1:-1))}
 });
 photoBox.addEventListener('touchstart',e=>{slideX=e.touches.length===1?[e.touches[0].clientX,e.touches[0].clientY]:null},{passive:true});
 photoBox.addEventListener('touchend',e=>{
  if(!slideX||e.touches.length)return;
  const dx=e.changedTouches[0].clientX-slideX[0],dy=e.changedTouches[0].clientY-slideX[1];
  if(Math.abs(dx)>Math.max(43,1.8*Math.abs(dy))){if(e.cancelable)e.preventDefault();plate(shown-Math.sign(dx))}
  slideX=null;
 },{passive:false});
 update(0);show(0);
 // Open a shot at its actual first frame or the selected frame inside it.
 // The reader is silent until the visitor presses play.
 function enterTake(){
  const link=/^#take(\d{4})(?:-(\d{1,3}))?(-4k)?$/i.exec(location.hash);
  if(!link)return;
  const m=moves.find(row=>row.shot===Number(link[1]));
  if(!m)return;
  const frame=Math.min(m.length,Math.max(1,Number(link[2])||1));
  track.pause();tune.pause();
  begin.hidden=true;track.controls=true;
  const when=(m.start+frame-2+.15)/24;
  update(when);
  if(link[3]&&edition===0){edition=1;changeSource()}
  else track.currentTime=when;
 }
 enterTake();addEventListener('hashchange',enterTake);
})();
