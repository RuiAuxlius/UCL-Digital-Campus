"use strict";
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const movies=PROGRAM.movies, scores=PROGRAM.scores, plates=PROGRAM.plates, player=$("#viewer"), audio=$("#record");
const icon=(kind)=>'<svg aria-hidden="true"><use href="#'+kind+'"/></svg>';
const text=(q,v)=>{(typeof q==='string'?$(q):q).textContent=v};
const zero=n=>String(n).padStart(2,"0");
function stamp(n,ceil=false){const s=ceil?Math.round(n):Math.floor(n||0);return Math.floor(s/60)+":"+zero(s%60)}
function el(tag,cls="",words=""){let n=document.createElement(tag);n.className=cls;n.textContent=words;return n}
function button(name,action,cls=""){let b=el("button",cls,name);b.type="button";b.addEventListener("click",action);return b}
let en=false,index=0,album=0,filmset="all",roll="all",expanded=false,showAll=false,active=0,isFilm=true,group=[];
const tr=(zh,eng)=>en?eng:zh, bi=words=>words[+en], inLang=q=>en?q.name:q.cn;
const labels=[
 ["校园短片","CAMPUS FILM"],["剧院短片","THEATRE FILM"],["动态模拟","SIMULATION"]];
const titles=["After the<br><i>Shower</i>","Before the<br><i>Call</i>","Weather in<br><i>the Quad</i>"];
const count=movies.filter(m=>["shower","call","fields"].includes(m.id)).length;
const labelsBySky={rain:["雨后","After rain"],april:["四月","April"],blue:["蓝调时刻","Blue hour"],overcast:["阴天","Overcast"],summer:["夏日","Summer"],autumn:["秋日","Autumn"]};
const archive=[
 ["Blender","布卢姆斯伯里主工程","Bloomsbury master","../10_Master_Scenes/"+PROGRAM.street+".blend"],
 ...(PROGRAM.street===PROGRAM.source?[]:[["Blender","电影与校园数据的原版","Film and data reference","../10_Master_Scenes/"+PROGRAM.source+".blend"]]),
 ["Blender","东校区工程","UCL East","../10_Master_Scenes/UCL_East_002.blend"],
 ["3D","22 个建筑剖面与 103 条路线","UCL in Section","sections/index.html"],
 ["3D","半乐池试琴与排练","Play the keys under the apron","half/index.html"],
 ["3D","乐池换场与随乐运镜","Lower the orchestra pit","stage/index.html#lift"],
 ["Audio","电影混音 · 立体声","Cinema mix · stereo","acoustics/mix/Screen.m4a"],
 ["Audio","电影混音 · 剧场 5.1","Theatre mix · 5.1","acoustics/mix/Theatre 5.1.m4a"],
 ["Audio","在剧院换个位置听","Three Seats · a listening study","acoustics/index.html"],
 ["3D","主院天气实验室 · 实时求解","Weather Room · live simulation","windroom/index.html"],
 ["GLB","14 时表温与瞬时风迹","Weather Room · 14 UTC","../17_Exports/London/Workshop/Weather Room.glb"],
 ["4K","对照影片查看八处测点","Read the weather frame by frame","observatory/film.html"],
 ["3D","主庭院的日照与温度","Solar study and temperatures","observatory/index.html"],
 ["3D","风过主院","Air over the Portico","wake/index.html"],
 ["3D","74 Huntley Street 西向窗的日照","West light · a day on Huntley Street","fronts/index.html"],
 ["3D","五馆阅览室与行走路径","Five reading rooms","../21_Reading_Rooms/index.html"],
 ["3D","宿舍与校址建筑图集","Buildings and halls","../22_Estates/index.html"],
 ["Blender","乐池、座席与升降台","Orchestra pit and seating","../17_Exports/London/Workshop/Orchestra.blend"],
 ["Blender","半乐池与击键动画","Under the Apron · five scenes","../17_Exports/London/Workshop/Under the Apron.blend"],
 ["Blender","《开演之前》时间线","Before the Call timeline","../17_Exports/London/Workshop/Before the Call.blend"],
 ["Blender","日照与热传导动画","Quad Clock timeline","../17_Exports/London/Workshop/Quad Clock.blend"],
 ["Blender","威尔金斯门廊与柱头","Wilkins portico study","../17_Exports/London/Workshop/Wilkins.blend"],
 ["Blender","三维瞬态风场","Wind through time","../17_Exports/London/Workshop/Air over the Portico.blend"],
 ["Blender","74 Huntley Street 与逐时曲线","Huntley Street and the solar clock","../17_Exports/London/Workshop/Huntley Street.blend"],
 ["Blender","Malet Place 厂房与街角排屋","Malet Place and Torrington Place","../17_Exports/London/Workshop/Malet Place.blend"],
 ["Blender","Gordon Square 16–26 号","16–26 Gordon Square","../17_Exports/London/Workshop/Gordon Square.blend"],
 ["Study","双宅、下沉采光井与后院","Gordon Square · evidence and uncertainties","fronts/Gordon.md"],
 ["Compare","Malet Place 更新对照","Revising Malet Place","tests/MaletCompare.jpg"],
 ["Blender","五馆阅览室","Reading Rooms","../21_Reading_Rooms/Reading Rooms.blend"],
 ["Blender","校址建筑外观","Estates","../22_Estates/Estates.blend"],
 ["Compare","实景和模型对照","Model and photographs","research/Wilkins.html"],
 ["GLB","分区三维模型","3D model library","../17_Exports/London/index.html"],
 ["CAM","楼宇、房间和路线索引","Venue index","research/Access.md"],
 ["Mac","漫游与操作说明","Interactive Mac viewer","Explore/Start.html"],
 ["Compare","移动中的台阶、栏杆和琴键","Motion and fine edges","Explore/OnFoot.html"],
 ["Map","伦敦与主院地图","London and campus maps","atlas/index.html"],
 ["Study","乐池的图纸与尺度","Pit plans and dimensions","research/Pit.md"],
 ["Source","参考资料与授权","Sources and licences","CORE.md"],
 ["Code","生成与复现","Rebuilding the project","Rebuild.md"],
 ["Vol. 01","主庭院","Main Quad","../Start.html"],
 ["Vol. 02","校园内部","Campus interiors","../19_Campus/Inside.html"]
];
function cover(i){
 index=(i+count)%count;let m=movies[index];
 let visual=$("#cover");visual.src=m.art;visual.alt=m.name+" / "+m.cn;
 text("#kind",bi(labels[index])+(m.proof?tr(" · 试映"," · PREVIEW"):""));
 text("#reelTime",stamp(m.sec,true));text("#number",zero(index+1));
 $(".counter").lastChild.textContent=zero(count);
 $("#gauge i").style.width=(100/count)+"%";$("#gauge i").style.transform="translateX("+(100*index)+"%)";
 $("#name").innerHTML=titles[index];text("#secondTitle",m.cn);
 text("#synopsis span",m.id==="call"?tr("走进乐池","Tour the pit"):m.id==="fields"?tr("逐帧读数","Read the film"):tr("影片笔记","Film notes"));
}
$(".turn .prev").onclick=()=>cover(index-1);$(".turn .next").onclick=()=>cover(index+1);
$("#screen").onclick=()=>openMedium(movies,index,true,true);$("#synopsis").onclick=()=>{
 const url={call:"stage/index.html",fields:"observatory/film.html"}[movies[index].id];
 if(url){location.href=url;return}
 openMedium(movies,index,true,false)
};
function tabs(container,items,selected,action){
 const row=$(container);row.replaceChildren();
 items.forEach(([val,zh,english])=>{
  let b=button(tr(zh,english),()=>{action(val);const t=$('#'+row.id+' button[aria-pressed="true"]');if(t)t.focus({preventScroll:true})});
  b.setAttribute("aria-pressed",selected===val);row.append(b)
 })
}
function art(q,vid){
 let half=el("span","art"),img=el("img");img.src=q.art;img.alt="";img.loading="lazy";img.decoding="async";
 half.append(img);
 if(vid){
  let d=el("span","length",stamp(q.sec,true));half.append(d);
  if(q.size[0]>=3840)half.append(el("span","format","4K"));
 }
 half.insertAdjacentHTML("beforeend",icon(vid?"play":"zoom"));return half
}
function filmList(){
 const opts=[["all","全部","All"],["film","短片","Shorts"],["walk","漫步","Walks"],["air","航拍","Aerials"],["east","东校区","UCL East"]];
 const kind=m=>({walk:"walk",turn:"walk",east:"east",thornton:"east",shower:"film",call:"film",fields:"film"})[m.id]||"air";
 tabs("#choices",opts.filter(q=>q[0]==="all"||movies.some(m=>kind(m)===q[0])),filmset,k=>{filmset=k;showAll=false;filmList()});
 const collection=$("#collection"),list=movies.filter(m=>filmset==="all"||kind(m)===filmset);
 collection.replaceChildren();
 list.slice(0,showAll?list.length:6).forEach((m,i)=>{
  let b=button("",()=>openMedium(list,i,true,true));
  b.append(art(m,true),el("span","itemName",m.name),el("span","itemSub",(m.proof?tr("试映片段 · ","Preview · "):"")+(en?m.format:m.cn)+"   ·   "+(m.music?tr("原创配乐","Original score"):tr("环境声","Soundscape"))));
  collection.append(b)
 });
 if(list.length>6){
  let next=button(showAll?tr("收起","Show fewer"):tr("全部影片","All films")+"  ("+list.length+")",()=>{showAll=!showAll;filmList();if(!showAll)$("#films").scrollIntoView()},"under morefilms");
  next.insertAdjacentHTML("beforeend",icon("arrow"));collection.append(next)
 }
}
function stillList(){
 let options=[["all","全部","All"],...Object.keys(PROGRAM.categories).filter(k=>plates.some(m=>m.cat===k)).map(k=>[k,...PROGRAM.categories[k]])];
 tabs("#filters",options,roll,k=>{roll=k;expanded=false;stillList()});
 let wall=$("#prints");wall.replaceChildren();
 const list=plates.filter(q=>roll==="all"||q.cat===roll);
 list.slice(0,expanded?list.length:6).forEach((q,i)=>{
  let b=button("",()=>openMedium(list,i,false)),legend=el("span","itemName",inLang(q));legend.append(el("small","","CAM "+q.id));
  b.append(art(q,false),legend);wall.append(b)
 });
 let more=$("#more");more.disabled=list.length<=6;
 text(more,list.length<=6?list.length+tr(" 幅"," plates"):expanded?tr("收起","Show fewer"):tr("浏览全部","All plates")+"  ("+list.length+")");
 if(!more.disabled)more.insertAdjacentHTML("beforeend",icon("arrow"));
 more.onclick=()=>{expanded=!expanded;stillList();if(!expanded)$("#plates").scrollIntoView()}
}
function chapterDisplay(video,chapters){
 let root=$("#chapters");
 if(!chapters.length)return;
 chapters.forEach(([t,cn,name])=>{
  let b=button(stamp(t)+"  "+tr(cn,name),()=>{video.currentTime=t;video.play().catch(()=>{})});
  root.append(b)
 });
 let before=-1;
 video.ontimeupdate=()=>{
  let i=chapters.findLastIndex(k=>k[0]<=video.currentTime+.016);
  if(i===before)return;
  before=i;
  [...root.children].forEach((b,j)=>b.setAttribute("aria-current",i===j));
  let b=root.children[i];if(!b)return;
  if(b.offsetLeft<root.scrollLeft+root.offsetLeft||b.offsetLeft+b.offsetWidth>root.scrollLeft+root.offsetLeft+root.clientWidth)root.scrollLeft=b.offsetLeft-root.offsetLeft-4;
 };
 video.ontimeupdate()
}
function clearMedia(){
 let old=$("#media video");if(old){old.pause();old.removeAttribute("src");old.onerror=old.ontimeupdate=null;old.load()}
 $("#media").replaceChildren();$("#chapters").replaceChildren()
}
function openMedium(list,idx,vid,run=false){
 group=list;active=(idx+list.length)%list.length;isFilm=vid;
 let q=group[active],box=$("#media");audio.pause();clearMedia();
 text("#mediumName",vid?q.name:inLang(q));
 let detail=vid?[q.format,q.size.join(" × "),"24 fps",stamp(q.sec,true)]:["CAM "+q.id,q.engine,q.size.join(" × "),q.lens?q.lens+" mm":"",bi(labelsBySky[q.weather]||[q.weather,q.weather])];
 text("#details",detail.filter(Boolean).join("   /   "));
 let tour=q.id==="call"||q.place==="bloomsbury-theatre",sun=q.id==="fields";
 $("#locate").hidden=vid&&!tour&&!sun;
 text("#locate span",tour?tr("走进乐池","Tour the pit"):sun?tr("逐帧读数","Read the film"):tr("地图定位","View on map"));
 $("#locate").href=tour?"stage/index.html":sun?"observatory/film.html":"atlas/index.html#p-"+q.place;
 $("#source").href=q.file;player.scrollTop=0;
 let note=vid?(en?q.en:q.zh):tr("点击图片切换原始像素，放大后可滚动查看。","Click to switch to actual pixels, then scroll to pan.");
 if(!vid)note=detail.filter(Boolean).join("  ·  ")+"     "+note;
 text("#note",note);
 if(vid){
  let v=el("video");v.controls=true;v.playsInline=true;v.poster=q.art;v.preload="metadata";v.src=q.file;
  v.onerror=()=>text("#note",tr("浏览器暂时无法播放，请点「打开原文件」。","Use Open file to play this film in a separate player."));
  box.append(v);chapterDisplay(v,q.chapters);
  if(run)v.play().catch(()=>{});
 }else{
  let im=el("img");im.src=q.file;im.alt=inLang(q);im.tabIndex=0;
  const zoom=(x,y)=>{
   const pos=im.getBoundingClientRect(),w=im.naturalWidth,h=im.naturalHeight,fac=Math.min(pos.width/w,pos.height/h);
   if(!w||!h)return;
   let u=.5+(x-pos.left-pos.width*.5)/(w*fac),v=.5+(y-pos.top-pos.height*.5)/(h*fac);
   if(im.classList.toggle("full")){
    box.scrollLeft=u*w-box.clientWidth*.5;box.scrollTop=v*h-box.clientHeight*.5;
   }else{box.scrollTop=0;box.scrollLeft=0}
  };
  im.onclick=e=>zoom(e.clientX,e.clientY);im.onkeydown=e=>{if(e.key==="Enter"){let r=im.getBoundingClientRect();zoom(r.x+r.width/2,r.y+r.height/2)}};
  box.append(im)
 }
 $(".actions .next").disabled=$(".actions .prev").disabled=list.length<2;
 if(!player.open)player.showModal();
}
$("#exit").onclick=()=>player.close();player.addEventListener("close",clearMedia);
player.addEventListener("click",e=>{let b=player.getBoundingClientRect();if(e.target===player&&(e.clientX<b.x||e.clientX>b.right||e.clientY<b.y||e.clientY>b.bottom))player.close()});
function step(d){openMedium(group,active+d,isFilm,isFilm&&$("#media video")&&!$("#media video").paused)}
$(".actions .prev").onclick=()=>step(-1);$(".actions .next").onclick=()=>step(1);
document.addEventListener("keydown",e=>{
 if(player.open&&e.target.tagName!=="VIDEO"&&!$("#media img.full")){
  if(["ArrowRight","ArrowLeft"].includes(e.key)){e.preventDefault();step(e.key==="ArrowRight"?1:-1)}
 }else if(e.key==="Escape")menu(false)
});
function present(){
 const v=audio.duration&&audio.currentTime/audio.duration||0;
 $("#scrub").value=Math.round(1000*v);
 text("#clock b",stamp(audio.currentTime));text("#clock span",stamp(audio.duration,true));
 $("#amount").setAttribute("width",v*1024);
}
function playIcon(){
 let b=$("#listen");
 b.innerHTML=icon(audio.paused?"play":"pause");b.setAttribute("aria-label",audio.paused?tr("播放","Play"):tr("暂停","Pause"));
}
function toggle(){if(!audio.paused)audio.pause();else audio.play().catch(()=>{text("#status",tr("请用 WAV 链接打开配乐。","Use the WAV link to play the score."))})}
function side(i,run=false,keep=false){
 let s=scores[i];album=i;text("#scoreName",s.title);text("#scoreNote",bi(s.about));$("#master").href=s.master;$("#midi").href=s.midi;
 if(!keep){audio.pause();audio.src=s.audio}
 let parts=s.bars.map((x,k)=>"M"+(2+k*4)+" "+(100-x*.86)+"v"+(1.72*x)).join(" ");
 $("#track").innerHTML='<defs><clipPath id="progress"><rect id="amount" width="0" height="200"></rect></clipPath><path id="bars" d="'+parts+'"/></defs><use href="#bars" stroke="#6e7a7c" stroke-width="2.4"/><use href="#bars" stroke="#e4bb87" stroke-width="2.4" clip-path="url(#progress)"/>';
 $("#sides").replaceChildren();
 scores.forEach((v,k)=>{
   let b=button("",()=>{if(k===album)toggle();else side(k,true)});
   b.setAttribute("aria-pressed",i===k);b.append(el("span","",zero(k+1)),el("span","",v.title),el("span","",bi(v.about)));$("#sides").append(b)
 });
 present();playIcon();if(run)toggle();
}
$("#listen").onclick=toggle;audio.ontimeupdate=audio.ondurationchange=present;
audio.onpause=audio.onplay=playIcon;audio.oncanplay=()=>text("#status","");
$("#scrub").oninput=e=>{if(audio.duration)audio.currentTime=audio.duration*Number(e.target.value)/1000};
function menu(open){$(".menu").setAttribute("aria-expanded",open);$("#mainNav").classList.toggle("open",open)}
$(".menu").onclick=()=>menu(!$("#mainNav").classList.contains("open"));
document.addEventListener("click",e=>{if(!e.target.closest(".menu"))menu(false)});
function language(keep=false){
 document.documentElement.lang=en?"en":"zh-Hans";
 document.title=tr("Bloomsbury · UCL 校园影集","Bloomsbury · A UCL film collection");
 all("[data-en]").forEach(n=>{if(!n.dataset.zh)n.dataset.zh=n.textContent;text(n,n.dataset[en?"en":"zh"])});
 text("#lang",tr("EN","中文"));$("#lang").setAttribute("aria-label",tr("English","中文"));
 for(let [sel,a,b]of [[".menu","菜单","Menu"],[".hero","首映","Premières"],["#exit","关闭","Close"],[".prev","上一项","Previous"],[".next","下一项","Next"],["#scrub","播放进度","Playback position"]])all(sel).forEach(n=>n.setAttribute("aria-label",tr(a,b)));
 cover(index);filmList();stillList();side(album,false,keep);
 $("#files").replaceChildren();
 archive.forEach(([format,cn,name,file])=>{
  const a=el("a");a.href=file;a.append(el("small","",format),el("span","",tr(cn,name)));a.insertAdjacentHTML("beforeend",icon("out"));$("#files").append(a)
 })
}
$("#lang").onclick=()=>{en=!en;language(true);try{localStorage.setItem("ucl_folio_language",en?"en":"zh")}catch{}};
try{en=localStorage.getItem("ucl_folio_language")==="en"}catch{}
language();
function reveal(){
 let slug=location.hash.slice(1);
 let j=movies.findIndex(m=>m.id===slug);
 if(j>=0){openMedium(movies,j,true);return}
 j=plates.findIndex(m=>"cam"+m.id===slug);
 if(j>=0)openMedium(plates,j,false);
}
window.addEventListener("hashchange",reveal);reveal();

