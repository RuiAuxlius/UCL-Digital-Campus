'use strict';
const find=sel=>document.querySelector(sel),all=sel=>Array.from(document.querySelectorAll(sel));
const film=find('#feature'),music=find('#tune'),listen=find('#listen');
const cuts=[
 ['UCL 48s.mp4','Tall','Refrain','中英字幕'],
 ['UCL 48s EN.mp4','Tall','Refrain','English titles'],
 ['UCL 96s.mp4','Wide','Lanterns','英文分章'],
 ['UCL 15s.mp4','Tall','Crossing','无字循环']
];
let current=0,post=0;
function press(buttons,index){
 buttons.forEach((b,i)=>b.setAttribute('aria-pressed',i===index?'true':'false'));
}
function showPost(idx) {
 post=idx;
 const [_,headline,words]=copyDeck.posts[idx];
 find('#headline').textContent=headline;
 find('#words').textContent=words;
 find('#status').textContent='';
 press(all('.pills button'),idx);
}
copyDeck.posts.forEach(([label],idx)=>{
 const b=document.createElement('button');b.type='button';b.textContent=label;
 b.addEventListener('click',()=>showPost(idx));find('.pills').append(b);
});
function showCut(idx){
 const [file,poster,score,description]=cuts[idx],wide=idx===2;
 music.pause();film.pause();
 const time=current<2&&idx<2&&!film.ended?film.currentTime:0;
 current=idx;
 find('#stage').classList.toggle('wide',wide);
 film.setAttribute('aria-label','两扇门之间 · '+description);
 film.loop=idx===3;
 film.poster='UCL '+poster+'.jpg';film.src=file;
 film.onloadedmetadata=()=>{if(time>0&&time<film.duration)film.currentTime=time;};
 find('#details').textContent=(wide?'96 秒　/　1920 × 1080':(idx===3?'15':'48')+' 秒　/　1080 × 1920')+'　/　24 fps';
 find('.save').href=file;find('.save').firstChild.textContent=wide?'保存横版 ':'保存竖版 ';
 find('.master').href=wide?'../Between Two Gates 4K.mp4':'Refrain 4K.mp4';
 find('.master').textContent=wide?'4K 横版 ↗':idx===3?'48 秒原片 ↗':'4K 无字版 ↗';
 find('#song').href=music.src='../../score/'+score+'.m4a';
 find('#song').textContent=score+' ↓';
 press(all('.switch button'),idx);showPost(wide?3:idx===3?4:idx===1?2:0);
}
all('.switch button').forEach((b,i)=>b.addEventListener('click',()=>{if(current!==i)showCut(i);}));
film.addEventListener('play',()=>music.pause());
music.addEventListener('play',()=>{film.pause();syncMusic();});
function syncMusic(){
 const on=!music.paused&&!music.ended;
 listen.setAttribute('aria-pressed',String(on));
 listen.setAttribute('aria-label',on?'暂停独立配乐':'播放独立配乐');
 find('#playtext').textContent=on?'暂停配乐':'听原创配乐';
}
['pause','ended','error'].forEach(k=>music.addEventListener(k,syncMusic));
listen.addEventListener('click',async()=>{
 if(!music.paused){music.pause();return;}
 try{await music.play();}catch{find('#playtext').textContent='可从右侧打开音轨';}
});
async function send(text,node,status){
 let ok=false;
 try{await navigator.clipboard.writeText(text);ok=true;}catch{
  const temp=document.createElement('textarea');temp.value=text;temp.readOnly=true;
  temp.style.cssText='position:fixed;top:0;left:0;opacity:0;pointer-events:none';
  document.body.append(temp);const active=document.activeElement;
  try{temp.select();temp.setSelectionRange(0,text.length);ok=document.execCommand('copy');}catch{}
  temp.remove();if(active)active.focus({preventScroll:true});
 }
 if(!ok){
  const range=document.createRange();range.selectNodeContents(node);
  const selection=getSelection();selection.removeAllRanges();selection.addRange(range);
 }
 status.textContent=ok?'已复制':'已选中，请按 ⌘C 或 Ctrl+C 复制';
}
find('#copytext').addEventListener('click',()=>{
 const [label,title,t]=copyDeck.posts[post];
 send(post===1?t:title+'\n\n'+t,find('#words'),find('#status'));
});
find('#byline').textContent=copyDeck.credit;
find('#copycredit').addEventListener('click',()=>send(copyDeck.credit,find('#byline'),find('#done')));
const selected={'#en':1,'#wide':2}[location.hash];
if(selected)showCut(selected);else showPost(0);
