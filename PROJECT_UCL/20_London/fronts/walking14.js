'use strict'
const titles = [
 {label:'IOE',name:'Institute of Education',road:'20  /  BEDFORD WAY',source:'institute-of-education-bedford-way-20',
  views:[
   [2300,'入口大堂','进门后，橡木接待台在左手，透过闸机可以看到中间的方柱和楼梯。留意接待台上方的木格栅与灯带。',104],
   [2308,'下沉门厅','回头看进门时的标高。六级灰色台阶把门厅分成上下两部分，旁边的玻璃升降台保留在低处。',104],
   [2301,'主楼梯','沿着黑色圆管扶手上楼。深色方砖与黄铜踏步边缘在平台短暂中断，然后沿混凝土栏板继续上升。',104],
   [2303,'图书馆通道','四层走道沿着窗墙展开。地板换成人字铺法，导视牌、木墙和闸机把视线引向 Newsam Library。',104]]},
 {label:'Ramsay Hall',name:'Ramsay Hall',road:'20  /  MAPLE STREET',source:'ramsay-hall-london',
  views:[
   [2325,'接待大堂','绕过玻璃转角，木框服务窗在眼前展开。前台内侧加了公告、时钟和信件格，左侧是带黄绿坐垫的等候区。',370],
   [2324,'转角玻璃门','从蓝色门架进入 London Block。门后转向服务台，右边的楼梯通往宿舍，玻璃隔断分出两个方向。',373],
   [2326,'庭院楼梯','自然光从院子一侧照进楼梯间。沿外露砖墙上楼，深色踏步边、墙面扶手和首层标牌在转台汇合。',373],
   [2327,'宿舍走廊','上到一楼，卧室门、窄窗、暖气片和软木公告板依次排在走道两侧。门牌和房间分布按示例处理。',373]]},
 {label:'Mathematics',name:'Mathematics',road:'25  /  GORDON STREET',source:'gordon-street-25',
  views:[
   [2344,'学生会前台','街门后先穿过玻璃门斗。橙色背景墙和浅木色 Welcome 柜台标出接待区，边上是数学系的通道。',1023],
   [2347,'双梯厅','底层改成两部并排电梯和独立梯间。观察层号、分层目录、呼梯面板和蓝色地面的衔接。',1023],
   [2363,'四楼梯井','白色竖杆托住顺楼梯转弯的深色木扶手。透过梯井可以看到下一层和直纹曲面展品。',1023],
   [2367,'六楼走廊','沿办公室门口的管道和指示牌往前走。靠墙的红色等候椅、告示板和尽头的系办公室入口提供方向。',1029]]}
]
const root='../proofs/WalkingIn/',el=s=>document.getElementById(s),split=el('split'),frame=el('frame')
const small=(id,which='014')=>root+'Compare/'+which+'-'+id+'.jpg'
const hires=id=>root+'014-'+id+'.png'
let building=0,index=0
function button(parent,on,action){
 const btn=document.createElement('button')
 btn.type='button'
 btn.setAttribute('aria-pressed',String(on))
 btn.onclick=action
 parent.append(btn)
 return btn
}
function compare(on){
 frame.classList.toggle('only',!on)
 el('toggle').textContent=on?'只看新版':'对比旧版'
 el('toggle').setAttribute('aria-pressed',String(!on))
 document.querySelector('.hint').textContent=on?'拖动白线，对比相同视角下的两版模型。':'014　·　新模型全幅'
}
function move(v){
 split.value=v
 frame.style.setProperty('--centre',split.value+'%')
 const fraction=Number(split.value)
 document.querySelector('.stamp.left').hidden=fraction<18
 document.querySelector('.stamp.right').hidden=fraction>82
 split.setAttribute('aria-valuetext','旧版 '+fraction+'%，新版 '+(100-fraction)+'%')
}
function present(b,i,link=true,focus=false){
 building=b;index=i
 const site=titles[b], [id,name,text,route]=site.views[i]
 el('after').src=small(id);el('before').src=small(id,'013')
 el('after').alt=site.label+' '+name+' 新模型';el('before').alt=site.label+' '+name+' 旧模型'
 el('hires').href=hires(id);el('hires').target='_blank'
 el('street').textContent=site.road
 el('heading').textContent=site.name
 el('story').textContent=text
 el('route').textContent=route
 el('walk').textContent='在 UCL London 按 G 搜索路线，按 ⌥ 回车播放。'
 el('source').href='https://www.accessable.co.uk/ucl/access-guides/'+site.source
 for(let j=0;j<3;j++) el('buildings').children[j].setAttribute('aria-pressed',String(j===b))
 const opts=el('choices')
 opts.replaceChildren()
 site.views.forEach(([n,title],k)=>{
  const btn=button(opts,k===i,()=>present(b,k,true,true))
  const shot=new Image()
  shot.alt='';shot.src=small(n)
  const label=document.createElement('span'),number=document.createElement('em'),v=document.createElement('b')
  number.textContent='CAM  '+n;v.textContent=title
  label.append(number,v);btn.append(shot,label)
 })
 if(focus)opts.children[i].focus({preventScroll:true})
 if(link)try{history.replaceState(null,'','#'+id)}catch(e){}
 document.title=site.label+' · '+name+' | Walking In'
}
titles.forEach((s,i)=>{
 const b=button(el('buildings'),i===0,()=>present(i,0))
 const n=document.createElement('small');n.textContent='0'+(i+1)
 b.append(n,s.label)
})
function load(){
 const id=Number(location.hash.slice(1))
 for(const [j,s]of titles.entries()){
  const i=s.views.findIndex(t=>t[0]===id)
  if(i>=0){present(j,i,false);return}
 }
 present(0,0,false)
}
window.addEventListener('hashchange',load)
el('toggle').onclick=()=>{compare(frame.classList.contains('only'));if(+split.value===0||+split.value===100)move(36)}
split.oninput=()=>move(split.value)
function grab(e){
 const r=frame.getBoundingClientRect()
 move(Math.max(0,Math.min(100,100*(e.clientX-r.left)/r.width)))
}
split.addEventListener('pointerdown',e=>{if(e.button!==0)return;e.preventDefault();split.setPointerCapture(e.pointerId);grab(e)})
split.addEventListener('pointermove',e=>{if(split.hasPointerCapture(e.pointerId)&&e.buttons)grab(e)})
split.addEventListener('pointerup',e=>{if(split.hasPointerCapture(e.pointerId)){grab(e);split.releasePointerCapture(e.pointerId)}})
const film=el('film'),video=film.querySelector('video')
el('play').onclick=e=>{
 if(!film.showModal||e.metaKey||e.ctrlKey||e.altKey)return
 e.preventDefault()
 film.showModal()
 if(!video.src)video.src=el('play').href
 video.play().catch(()=>{})
}
el('close').onclick=()=>film.close()
film.addEventListener('close',()=>video.pause())
film.addEventListener('click',e=>{if(e.target===film)film.close()})
document.addEventListener('keydown',e=>{
 if(film.open||e.target===split||e.metaKey||e.ctrlKey||e.altKey)return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
  const step=e.key==='ArrowRight'?1:-1
  const n=titles[building].views.length
  present(building,(index+step+n)%n,true,true)
 }
})
load();move(36);compare(true)
