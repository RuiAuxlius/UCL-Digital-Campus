'use strict';
const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s)),NS="http://www.w3.org/2000/svg";
const AV="../proofs/South/",link=(v,k)=>AV+"Pair/0"+v+"-"+k+".png",pic=k=>AV+"Cycles/Between Two Gates "+k+".png";
const ids=GUIDE.flatMap(c=>c.stops.map(s=>s[0])),pad=n=>('0'+n).slice(-2);
const add=(p,t,txt)=>{const b=document.createElement(t);if(txt)b.textContent=txt;p.append(b);return b};
const go=(p,url,txt)=>{const a=add(p,'a',txt);a.href=url;a.target='_blank';a.rel='noopener';return a};
const put=(sel,val)=>{$(sel).textContent=val};
const valid=n=>ids.includes(n);
let position=0,group=-1,cut=21;
const scale=k=>Number(k).toFixed(1);
const range=$('#compare'),sheet=$('#sheet');
function compare(n){
 cut=Math.min(100,Math.max(0,n));range.value=String(cut);
 $('#frame').style.setProperty('--ratio',cut+'%');
 const ratio=100*98/Math.max(1,$('#frame').clientWidth);
 $('.leg span:first-child').style.visibility=cut>ratio?'visible':'hidden';
 $('.leg span:last-child').style.visibility=cut<100-ratio?'visible':'hidden';
 $('#rule').hidden=cut===0||cut===100;
 range.setAttribute('aria-valuetext','新版占 '+Math.round(100-cut)+'%');
 for(const b of all('[data-cut]')){
  let value=Number(b.dataset.cut);
  b.setAttribute('aria-pressed',String(value===cut||value===50&&cut!==0&&cut!==100));
 }
 $('#image').href=link(cut===100?14:15,ids[position]);put('#image',cut===100?'旧版原图 ↗':'新版原图 ↗');
}
range.oninput=()=>compare(Number(range.value));
for(const b of all('[data-cut]'))b.onclick=()=>compare(Number(b.dataset.cut));
window.addEventListener('resize',()=>compare(cut));
for(const points of BLOOMSBURY.buildings){
 const p=document.createElementNS(NS,'polygon');p.setAttribute('points',points);$('#walls').append(p);
}
function orient(id,route){
 const [x,y,z,yaw,lens]=BLOOMSBURY.stations[id];
 const [distance,frames]=BLOOMSBURY.distances[route],time=Math.round(frames/24);
 $('#track').setAttribute('points',BLOOMSBURY.walks[route]);
 $('#pin').setAttribute('transform','translate('+x+' '+y+') rotate('+yaw+')');
 const half=Math.atan(18/lens),w=16*Math.sin(half),v=-16*Math.cos(half);
 $('#arc').setAttribute('d','M0 0 L'+(-w)+' '+v+' A16 16 0 0 1 '+w+' '+v+' Z');
 put('#walkno','路线 '+route);
 put('#metres',scale(distance)+' m　·　'+Math.floor(time/60)+'′'+pad(time%60)+'″');
 put('#lens',scale(lens)+' mm　·　标高 '+(z>=0?'+':'')+z.toFixed(2)+' m');
}
function reveal(el){
 const parent=el.parentElement;
 const b=el.getBoundingClientRect(),a=parent.getBoundingClientRect();
 if(b.left<a.left-1||b.right>a.right+1)parent.scrollLeft+=b.left-a.left-(a.width-b.width)/2;
}
GUIDE.forEach((c,i)=>{
 const tab=add($('#tabs'),'button');add(tab,'span',pad(i+1));tab.append(c.cn);
 tab.onclick=()=>choose(c.stops[0][0]);tab.title=c.name;
 go($('#drawings'),'../tests/'+c.plate+'/sections.png',c.name+' ↗');
});
function choose(id,push=true){
 if(!valid(id))return;
 const gi=GUIDE.findIndex(c=>c.stops.some(s=>s[0]===id)),g=GUIDE[gi];
 const local=g.stops.findIndex(s=>s[0]===id),[key,title,note,route]=g.stops[local];
 position=ids.indexOf(id);
 if(gi!==group){
  group=gi;$('#thumbs').replaceChildren();
  g.stops.forEach(([k,name])=>{
   const b=add($('#thumbs'),'button');b.title=name;b.setAttribute('aria-label',k+' '+name);
   const im=add(b,'img');im.alt='';im.src=AV+'Strip/'+k+'.jpg';add(b,'span',String(k));b.onclick=()=>choose(k);
  });
  const tabs=all('#tabs button');
  tabs.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===group)));reveal(tabs[group]);
 }
 const thumbs=all('#thumbs button');thumbs.forEach((b,i)=>b.setAttribute('aria-current',String(i===local)));
 reveal(thumbs[local]);
 $('#problem').hidden=true;
 for(const [el,ed]of [[$('#now'),15],[$('#past'),14]]){
  el.onerror=()=>{put('#problem','未找到 '+ed+' 版图像，请保留项目中的 proofs/South 目录。');$('#problem').hidden=false};
  el.alt=g.name+' — '+title+' / 0'+ed;el.src=link(ed,id);
 }
 put('#place',g.place);put('#folio','CAM '+id);put('#english',g.name);
 put('#name',title);put('#comment',note);put('#index','机位 '+pad(position+1)+' / '+ids.length+'　·　'+title);
 $('#drawing').href='../tests/'+g.plate+'/sections.png';
 orient(id,route||g.route);compare(cut);
 if(push){try{history.replaceState(null,'','#cam-'+id)}catch(e){/* offline URLs can restrict replaceState */}}
}
function move(delta){choose(ids[(position+ids.length+delta)%ids.length])}
$('#next').onclick=()=>move(1);$('#prev').onclick=()=>move(-1);
function expand(yes){
 sheet.classList.toggle('full',yes);document.body.style.overflow=yes?'hidden':'';
 const w=$('#wide');w.title=yes?'退出放大（Esc）':'放大对照图';w.setAttribute('aria-label',w.title);
 w.setAttribute('aria-pressed',String(yes));
 $('#wide path').setAttribute('d',yes?'M1 6h5V1m6 0v5h5m0 6h-5v5m-6 0v-5H1':'M1 7V1h6m4 0h6v6m0 4v6h-6m-4 0H1v-6');
 for(const selector of ['header','.folio','#tabs','#strip','#legend','#film','#angles','#desk','footer'])$(selector).inert=yes;
 compare(cut);
}
$('#wide').onclick=()=>expand(!sheet.classList.contains('full'));
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||e.isComposing||e.target.tagName==='VIDEO')return;
 if(e.key==='Escape'&&sheet.classList.contains('full')){expand(false);return}
 if((e.key==='ArrowLeft'||e.key==='ArrowRight')&&e.target===range)return;
 if($('#walk').getBoundingClientRect().bottom<64&&!sheet.classList.contains('full'))return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();move(e.key==='ArrowLeft'?-1:1)}
 if(['1','2','3'].includes(e.key))compare({1:100,2:50,3:0}[e.key]);
});
function jump(){const k=Number(location.hash.slice(5));if(valid(k)){choose(k,false);$('#walk').scrollIntoView()}}
const first=Number(location.hash.slice(5));
choose(valid(first)?first:2400,false);window.addEventListener('hashchange',jump);
const film=$('#cut'),chapters=all('#program button');
chapters.forEach(b=>b.onclick=()=>{film.currentTime=Number(b.dataset.t);film.play().catch(()=>{})});
film.ontimeupdate=()=>chapters.forEach((b,i)=>b.setAttribute('aria-current',String(Math.floor(Math.min(95.99,film.currentTime)/24)===i)));
const notes=[
 [2520,'南门合拢时','南门照片','https://commons.wikimedia.org/wiki/File:South_Gate,_Univ_Lond_Univ_Coll.jpg','竖幅。对照门扇上的圆饰、格窗、铭文与石缝。转轴和两扇门均可在工程中编辑。'],
 [2521,'隔街看灯柱','街角照片','https://commons.wikimedia.org/wiki/File:UCL_Engineering_and_Malet_Place.jpg','取自广角画面右下方的局部。观察门柱相对橙色外墙的位置和两盏灯之间的视差。'],
 [2522,'从另一侧看铁门','UCL 照片','https://www.ucl.ac.uk/arts-humanities/sites/arts_humanities/files/2025-08/33-35%20Torrington%20Place.jpg','这张从大图左下方取景。与上一张共用同一座三维门，门柱细节依照片推定。'],
 [2523,'旧砖拱与阳台','街巷照片','https://londonwithlittles.com/visiting-the-petrie-museum/','以拱口和檐线定位，核对前景立面、雨水管和窗列的收缩。背后的屋面细部为估计。'],
 [2524,'连廊下的台阶','通行指南','https://www.accessable.co.uk/ucl/access-guides/darwin-building','原图只有 200 × 150 像素。用门宽和踏步数约束入口，平台深度、侧墙细节仍有误差。'],
 [2525,'从门口望向工坊','材料库','https://www.instituteofmaking.org.uk/materials-library/about','用矮柜和梯子估计透视，再据铭牌两端的位置调整吊梁。原图宽 506 像素，铭牌参与了拟合。梯子、样品和吊车均为三维几何。'],
 [2526,'走出拱道','巷内照片','https://soundcloud.com/uclsound/malet-place-archway','照片里坡面是浅褐色，两侧墙脚各有一盏圆灯。用栏杆和灯的位置估计取景点，另用检修盖四角复核。夜间光源、招牌和路面维修因年代而异。'],
 [2527,'达尔文楼的老门廊','正面照片','https://viewer.mapme.com/d1ed4db2-1873-4dfb-b3b1-892a0e0341f4','从 Gower Street 看两组 UCL 徽饰、石材滴水槽与四扇门。门前展柜和告示经过简化。进入教学楼请走 Darwin Walk 一侧。'],
 [2528,'那双绿色手套','陈列柜近照','https://www.instituteofmaking.org.uk/materials-library/about','观察四个柜格上下层的分隔方式。切片、陶罐、纤维束和乳胶手套都能从侧面看。展品的具体品名和现有摆放不能根据这张旧照片确定。']
];
for(const [k,title,ref,url,desc]of notes){
 const f=add($('#reference'),'figure'),a=go(f,pic(k)),im=add(a,'img');
 im.alt=title+' · Cycles '+k;im.loading='lazy';im.src=AV+'Strip/'+k+'.jpg';
 const caption=add(f,'figcaption'),name=add(caption,'strong');
 add(name,'small',String(k));name.append(title);go(caption,url,ref+' ↗');
 add(f,'p',desc);go(f,'Registration.html#'+k,'照片叠影　↗').className='measured';
}
