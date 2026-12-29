'use strict';
(()=>{
 const $=id=>document.getElementById(id),book=ARCADE;
 let zoom=false,versions=false,newer=true,missing=false;
 const set=(id,s)=>$(id).textContent=s,press=(id,state)=>$(id).setAttribute('aria-pressed',String(state));
 const display=()=>{
  const cut=missing?0:Number($('ratio').value);
  $('field').style.setProperty('--x',cut+'%');
  $('split').hidden=cut===0||cut===100;
  $('ref').hidden=cut===0;
  $('current').hidden=cut===100;
  $('ratio').setAttribute('aria-valuetext',(versions?'原来的平梁':'晚宴照片')+'占画面 '+cut+'%');
 };
 function pair(v){
  missing=false;versions=v;
  $('ratio').value=v||zoom?'50':'25';
  $('ref').src=v?book.plain:book.reference;
  $('current').src=v?book.trial:book.study;
  $('ref').alt=v?'平梁版试渲':'UCL Laws，2015 年晚宴';
  $('current').alt=v?'内拱版试渲':'镜头 2804，讲座布置';
  press('photo',!v);press('versions',v);
  set('left',v?'原来的平梁':'晚宴照片');set('right',v?'柱间内拱':'讲座布置');
  set('legend',v?'两次试渲均为 768 × 512 像素，曝光相同':('照片 498 × 332　/　模型 '+book.width+' × '+Math.round(book.width*2/3)));
  display();
 }
 $('field').addEventListener('dblclick',()=>$('focus').click());
 $('ratio').addEventListener('input',display);
 for(const [id,n]of [['left',100],['right',0]])$(id).onclick=()=>{$('ratio').value=n;display()};
 $('flat').onclick=()=>{newer=false;diagram()};
 $('arch').onclick=()=>{newer=true;diagram()};
 $('focus').onclick=()=>{
  zoom=!zoom;
  $('field').classList.toggle('focus',zoom);
  set('focus',zoom?'完整画幅':'放大拱顶');press('focus',zoom);
  $('ratio').value=zoom?'50':'25';display();
 };
 $('ref').onerror=()=>{missing=true;display();set('warning','缺少本机对照图。可从 UCL Laws 查看参考。')};
 $('current').onerror=()=>set('warning','没有找到本机渲染图。请从项目原目录打开。');
 $('photo').onclick=()=>pair(false);$('versions').onclick=()=>pair(true);
 $('full').href=book.study;set('full',book.proof?'打开试渲图 ↗':'打开 3840 × 2560 原图 ↗');
 if(book.shot)$('film4').href=book.shot;else $('film4').hidden=true;
 $('archive').href=book.url;$('plan').href=book.plan;$('modern').href=book.event;
 $('corner').src=book.reference;
 function stroke(tag,cls,attrs){
  const o=document.createElementNS('http://www.w3.org/2000/svg',tag);o.setAttribute('class',cls);
  for(const [name,a]of Object.entries(attrs))o.setAttribute(name,String(a));
  $('plot').append(o);
 }
 function list(){
  $('mark').replaceChildren(new Option('全部取点','-1'));
  book.grid.forEach((q,k)=>{
   const out=book.check.includes(k);
   if(!out&&$('check').checked)return;
   $('mark').append(new Option((out?'复核点':'拟合点')+' '+String(k+1).padStart(2,'0'),k));
  });
  diagram();
 }
 function diagram(){
  press('flat',!newer);press('arch',newer);$('plot').replaceChildren();
  const g=newer?book.new:book.old,f=+$('mark').value;
  for(const p of g.paths){
   const d='M'+p.map(q=>q.join(',')).join(' L');
   stroke('path','edge ghost',{d});stroke('path','edge'+(newer?'':' old'),{d});
  }
  book.grid.forEach(([x,y],k)=>{
   if(($('check').checked&&!book.check.includes(k))||(f>=0&&f!==k))return;
   const [a,b]=g.nearest[k],v=f<0?1.6:2.5;
   stroke('line','line',{x1:x,y1:y,x2:a,y2:b});
   for(const cls of ['halo','obs'])stroke('circle',cls,{cx:x,cy:y,r:v});
   for(const cls of ['edge ghost','cross'])stroke('path',cls,{d:'M'+(a-v)+' '+b+'h'+(2*v)+'M'+a+' '+(b-v)+'v'+(2*v)});
  });
  set('rms',g.rms.toFixed(2));
  set('distance',f>=0?g.delta[f].toFixed(2)+' px':($('check').checked?'6 处':'16 处'));
 }
 $('check').onchange=list;$('mark').onchange=diagram;
 pair(false);list();
})();
