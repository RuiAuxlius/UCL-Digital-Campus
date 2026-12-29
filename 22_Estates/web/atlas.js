/* Read the local, versioned location ledger. No servers, cookies or geolocation. */
(() => {
  'use strict';
  const db=window.ESTATES,$=k=>document.getElementById(k);
  const entries=db.entries,sites=db.sites,records=db.records;
  const grade={A:'A · 轮廓核对',B:'B · 合用或近似',C:'C · 仅示街廓'};
  const status={all:'',gap:'未建立对应',maybe:'候选待核'};
  const parent='../20_London/atlas/index.html#';
  const pad=n=>String(n).padStart(2,'0');
  const esc=n=>String(n).replace(/[&"<>'\/]/g,c=>({'&':'&amp;','"':'&quot;','<':'&lt;','>':'&gt;',"'":'&#39;','/':'&#47;'}[c]));
  const plain=s=>s.normalize('NFKD').toLowerCase().replace(/[^a-z0-9\u3400-\u9fff]/g,'');
  const fmt=(x,d=0)=>Number(x).toLocaleString('en-GB',{minimumFractionDigits:d,maximumFractionDigits:d});
  const link=(target,body,cls='')=>`<a href="${esc(target)}" class="${cls}">${esc(body)}</a>`;
  const online=(target,body)=>`<a href="${esc(target)}" target="_blank" rel="noopener noreferrer">${body} ↗</a>`;
  const external=(target,body)=>online(target,esc(body));
  const tagged=(href,name)=>link(href,name,'linktag');
  const cite=k=>{
    const [name,url]=db.references[k];
    return online(url,`<strong>${esc(k)}</strong> ${esc(name)}`);
  };
  const select=(k,values,title)=>{
    $(k).innerHTML=`<option value="">${title}</option>`+Object.entries(values).map(([id,item])=>
      `<option value="${esc(id)}">${esc(item)}</option>`).join('');
  };
  const pairs=(list,fn)=>Object.fromEntries(list.map(x=>[x,fn(x)]));
  const photo=k=>'plates/'+k+'.webp';
  const names=Object.keys(entries), ids=Object.keys(records);
  const recordText=i=>{
    const r=records[i];
    return [i,r.title,r.en,r.postcode,r.note,r.explanation,r.state,r.status,
      ...r.places.map(p=>db.places[p]?.label),r.ref?.startsWith('@')?db.places[r.ref.slice(1)]?.label:''].join(' ');
  };
  const entryText=k=>{
    const e=entries[k],s=sites[e.site];
    return [e.en,e.zh,e.kind,e.era,e.note,e.site,s.en,s.zh,...e.blocks.map(i=>db.blocks[i].tags.name)].join(' ');
  };
  const search=pairs(names,k=>plain([entryText(k),...entries[k].ids.map(recordText)].join(' ')));
  const ledger=pairs(ids,i=>plain(recordText(i)+' '+(records[i].entry?entryText(records[i].entry):'')));
  const selected=(el,on)=>{
    el.classList.toggle('current',on);
    el.setAttribute('aria-pressed',String(on));
  };
  const modes=Array.from(document.querySelectorAll('[data-mode]'));
  let current='endsleigh', candidates=names, subset='all', mode='photo', unresolved=false;
  let generation=0, turn=null;
  function resetSelection(){
    $('query').value=$('kind').value=$('site').value='';
    subset='all';
  }
  function list(reveal=false) {
    const text=plain($('query').value),kind=$('kind').value,site=$('site').value;
    candidates=names.filter(k=>{
      const v=entries[k];
      return (!site || v.site===site)&&(!kind||v.kind===kind)&&search[k].includes(text)&&
        (!status[subset]||v.ids.some(i=>records[i].state===status[subset]));
    });
    for(const t of Object.keys(status))selected($(t),t===subset);
    $('num').textContent=`${candidates.length} / ${names.length}`;
    $('prev').disabled=$('next').disabled=!candidates.length||(candidates.length===1&&candidates[0]===current);
    $('cards').innerHTML=candidates.map(k=>{
      const e=entries[k];
      return `<a class="card ${current===k?'active':''}" href="#${k}" ${current===k?'aria-current="page"':''}>
       <img src="${photo(k)}" loading="lazy" decoding="async" alt="">
       <span><small>${pad(names.indexOf(k)+1)}　${esc(e.kind)}　·　${e.grade}</small>
       <b>${esc(e.en)}</b><em>${esc(e.zh)}</em></span></a>`;
    }).join('')||'<p>图集中未找到。也可查<a href="#registry">全部登记</a>。</p>';
    const box=$('cards'),chosen=box.querySelector('.active');
    if(reveal&&chosen){
      const item=chosen.getBoundingClientRect(),bound=box.getBoundingClientRect();
      if(item.left<bound.left||item.right>bound.right)
        box.scrollLeft+=(item.left+item.right-bound.left-bound.right)/2;
      if(item.top<bound.top||item.bottom>bound.bottom)
        box.scrollTop+=(item.top+item.bottom-bound.top-bound.bottom)/2;
    }else box.scrollLeft=box.scrollTop=0;
  }
  function step(d){
    if(!candidates.length)return;
    const j=candidates.indexOf(current),n=candidates.length;
    location.hash=candidates[j<0?(d===1?0:n-1):(j+d+n)%n];
  }
  function footprint(k) {
    // Footprints are supplied in local east/north metres, independent of
    // the previous film's rotated Blender grid. Paths retain all inner rings.
    const polys=entries[k].rings, pts=polys.flat(2), W=760, H=460;
    const x=pts.map(p=>p[0]),y=pts.map(p=>p[1]);
    const a=Math.min(...x),b=Math.max(...x),c=Math.min(...y),d=Math.max(...y);
    const scale=Math.min((W-130)/(b-a),(H-75)/(d-c));
    const map=([x,y])=>[(W/2+(x-(a+b)/2)*scale).toFixed(3),(H/2+((d+c)/2-y)*scale).toFixed(3)].join(',');
    const poly=polys.map(rings=>{
      const path=rings.map(r=>'M'+r.map(map).join(' L')+' Z').join(' ');
      return `<path stroke="#154646" stroke-width="1.8" fill="#33736e" fill-rule="evenodd" d="${path}"/>`;
    }).join('');
    const base=10**Math.floor(Math.log10(155/scale));
    const unit=[5,2,1].find(n=>n*base*scale<=155)*base;
    const bar=unit*scale;
    $('plan').innerHTML=`<svg aria-label="建筑外轮廓，北向上" role="img" viewBox="0 0 ${W} ${H}">
     <defs><pattern id="rule" width="${bar/2}" height="${bar/2}" patternUnits="userSpaceOnUse">
      <path d="M${bar/2} 0H0V${bar/2}" stroke="#dfddcf" stroke-width="1" fill="none"/></pattern></defs>
     <rect width="100%" height="100%" fill="url(#rule)"/>${poly}
     <g transform="translate(724 38)"><text text-anchor="middle" style="font-size:20px">N</text><path d="M0 6L12 48 0 38 -12 48Z" fill="#9a4b28"/></g>
     <g transform="translate(15 439)"><path d="M0 -7V0H${bar}V-7" fill="none" stroke="#1b4742" stroke-width="2"/>
     <text x="0" y="-14" style="font-size:18px">${unit} m</text></g>
    </svg>`;
    $('meter').textContent=`东西 ${fmt(b-a,1)} m · 南北 ${fmt(d-c,1)} m`;
  }
  function fallback(message) {
    view('photo');
    $('hint').textContent=message;
    console.warn(message);
  }
  async function view(nextMode) {
    const token=++generation, k=current,e=entries[k];
    const same=sites[e.site].entries.length>1;
    if(nextMode==='site'&&!same) nextMode='model';
    mode=nextMode;
    for(const b of modes){
      const m=b.dataset.mode;
      selected(b,m===mode);
      b.disabled=m==='site'&&!same;
      if(m==='site')b.title=same?'查看本坐标组内所有卡，其他建筑以浅色显示':'本组仅一张建筑卡';
    }
    if(turn)turn.stop();
    $('gl').hidden=$('zoom').hidden=true;
    $('plan').hidden=$('meter').hidden=mode!=='plan';
    $('hero').hidden=mode==='plan';
    $('hint').textContent='';
    if(mode==='plan')footprint(k);
    if(!['model','site'].includes(mode))return;
    $('hint').textContent='正在解开本地图版…';
    try{
      turn=turn||new window.Turntable($('gl'),fallback);
      const ok=await turn.show(k,e.site,mode==='site');
      if(!ok||token!==generation)return;
      $('hint').textContent='';
      $('gl').hidden=$('zoom').hidden=$('meter').hidden=false;
      $('hero').hidden=true;
      $('meter').textContent=mode==='site'?'本卡保留原色':'拖动旋转 · Shift 平移';
      turn.schedule();
    }catch(err){
      if(token===generation)fallback((err?.message||'三维载入失败').slice(0,90));
    }
  }
  function expand(on){
    $('plate').classList.toggle('wide',on);
    document.body.classList.toggle('lock',on);
    $('expand').setAttribute('aria-pressed',String(on));
    $('expand').textContent=on?'×':'⤢';
  }

  function evidence(item){
    const s=sites[item.site];
    const rows=item.blocks.map(i=>{
      const block=db.blocks[i], id=(i<0?'r':'w')+Math.abs(i);
      const url='https://www.openstreetmap.org/'+(i<0?'relation/':'way/')+Math.abs(i);
      const t=block.stats;
      const h=q=>Number.isFinite(q)?fmt(q,2):'—';
      const src=block.height==='osm'?'OSM':block.height.startsWith('design')?'推定':block.height.replace('h','P');
      return `<tr><td>${external(url,id)} ${block.atlas?link(parent+block.atlas,'前卷图') :''}</td>
       <td>${block.section==='component'?'分部':'外壳'}</td><td>${fmt(block.area,1)}</td><td>${fmt(t.cells)}</td>
       <td>${fmt(100*t.coverage)}%</td><td>${h(t.h50)}</td><td>${h(t.h95)}</td><td>${h(block.h)} · ${src}</td></tr>`;
    });
    const frame=s.grid==='Bloomsbury'?'UCL_011 主校区':s.grid==='UCL East'?'UCL_East_002 东校区':'独立局部';
    const [x,y]=s.frame.origin_lon_lat;
    const match=item.mask?link('geo/patch_011.json','旧通用体量编号')+' · 合入须另建副本。':'';
    const title=item.pose[0]+s.frame.bearing_of_y;
    $('sourceContent').innerHTML=`<div class="sourceLinks">${item.refs.map(cite).join('')}</div>
      <p>首个主轮廓的几何中心用于标注。表内相对高度取自英国环境署 1 m 高程合成数据，地表与地形相减。
       覆盖率仅表示内缩后通过高度筛选的栅格比例。参照高度用于控制屋身，图示总高还包含冠部、烟囱等造型。窗洞及楼层按外观节奏推定。</p>
      <div class="measure"><table><thead><tr><th>轮廓</th><th>类型</th><th>基底 m²</th><th>有效点</th><th>覆盖率</th><th>P50 m</th><th>P95 m</th><th>参照 m</th></tr></thead><tbody>${rows.join('')}</tbody></table></div>
      <p>${frame}坐标 · 原点经纬度 ${x.toFixed(7)}, ${y.toFixed(7)} · +Y 自真北顺时针 ${s.frame.bearing_of_y}°。轴测相机在建筑的真方位角 ${fmt(title%360,1)}°、仰角 ${item.pose[1]}°。${match}</p>
      <p>${link('geo/exterior.geojson','轮廓与高度')} · ${link('geo/elevation.json','源栅格清单')} · ${link('#about','分级和引用说明')}</p>`;
  }
  function card(k){
    const v=entries[k],site=sites[v.site];
    current=k;
    if(!candidates.includes(k)) resetSelection();
    list(true);
    $('gallery').href='#'+k;
    $('order').textContent=`${pad(names.indexOf(k)+1)} / ${names.length}　·　${site.en.toUpperCase()}`;
    $('name').textContent=v.en;
    $('cn').textContent=v.zh+'　·　'+v.kind;
    $('hero').src=photo(k);
    $('hero').alt=v.en+' 外观模型轴测图';
    $('grade').textContent=grade[v.grade];
    $('grade').classList.toggle('warn',v.grade!=='A');
    $('era').textContent=v.era;
    $('note').textContent=v.note;
    $('address').innerHTML=v.ids.map(i=>tagged('#'+i,i+' · '+records[i].title)).join('');
    $('asset').href='model/'+v.site+'.glb';
    $('asset').textContent=`本组 GLB · ${site.entries.length} 卡 · ${fmt(site.bytes/1e6,2)} MB`;
    if(db.blend){ $('allBlend').hidden=false; $('allBlend').href='https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/v1.1.0/UCL-Libraries.zip'; $('allBlend').textContent='Blender 组件包（含 Estates）'; }
    const [x,y]=v.point;
    const coord=`${Math.abs(y).toFixed(5)}°${y<0?'S':'N'}<br>${Math.abs(x).toFixed(5)}°${x<0?'W':'E'}`;
    $('stats').innerHTML=[['轮廓面积',fmt(v.groundArea)+' m²'],['模型总高',fmt(v.height,1)+' m'],
      ['三角形',fmt(v.triangles)],['主轮廓中心',coord]].map(([t,n],i)=>
       `<div><small>${t}</small><b${i===3?' class="pos"':''}>${n}</b></div>`).join('');
    evidence(v);
    $('neighbours').hidden=site.entries.length===1;
    $('other').innerHTML=site.entries.filter(j=>j!==k).map(j=>tagged('#'+j,entries[j].en)).join('');
    document.title=v.en+' · UCL / 22';
    view(mode);
  }
  function place(p){
    const v=db.places[p];
    if(v.link)return tagged(parent+v.link,'前卷 · '+v.label);
    return ' <small>前卷记录 · '+esc(v.label)+'</small> ';
  }
  function regline(i){
    const v=records[i];
    const sub=v.entry?entries[v.entry]:null;
    let jump=sub?tagged('#'+v.entry,sub.en):'';
    if(i==='A107')jump+=tagged('https://github.com/RuiAuxlius/UCL-Digital-Campus/blob/main/PROJECT_UCL/20_London/fronts/Malet.md','1–4 Malet Place · 厂房与排屋')+tagged('https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/v1.1.0/UCL-Rooms-GLB.zip','街面模型合集 GLB');
    if(i==='A114')jump+=tagged('https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/v1.1.0/UCL-Studios.zip','Huntley Street · Blender 分场景');
    if(v.ref)jump+=v.ref.startsWith('@')?place(v.ref.slice(1)):tagged('#'+v.ref,'周边 · '+entries[v.ref].en);
    jump+=v.places.map(place).join(' ');
    if(!jump&&v.atlas?.length)jump+=v.atlas.map(id=>tagged(parent+id,'前卷轮廓 '+id)).join('');
    const text=v.explanation||(sub?sub.note:v.note);
    const original=esc(v.state);
    const post=v.postcode?`<small> ${esc(v.postcode)}</small>`:'';
    return `<div class="regline ${location.hash==='#'+i?'target':''}" data-id="${i}">
     <a href="#${i}" class="ident">${i}</a><div><b>${esc(v.title)}</b>${post}
      ${v.en&&v.status!=='仅登记'?'<br><small>'+esc(v.en)+'</small>':''}
      <span class="status">${original}　→　${esc(v.status)}</span></div>
     <div>${jump}${text?'<p>'+esc(text)+'</p>':''}
     ${v.refs?`<div class="sourceLinks">${v.refs.map(cite).join('')}</div>`:''}</div></div>`;
  }
  function registry() {
    const word=plain($('rq').value),filter=$('rs').value;
    const matches=ids.filter(i=>(!filter||records[i].status===filter)&&ledger[i].includes(word)&&
      (!unresolved||[status.gap,status.maybe].includes(records[i].state)));
    $('rows').innerHTML=matches.map(regline).join('');
    $('matches').textContent=`${matches.length} / ${ids.length} 项 · 可按编号查看单条登记`;
    selected($('orphans'),unresolved);
  }
  function openRegister(id){
    unresolved=false;
    $('rq').value=id||'';
    $('rs').value='';
    registry();
  }

  function notes() {
    const refs=db.references;
    $('interpretation').innerHTML=`
      <p>本卷复核 UCL 设施管理名录中的 171 条地址记录。为 70 条地址制作了 64 张建筑卡，分成 20 组独立场景。卡片按共用外墙和院区关系划分，一张可能含有几栋楼，也可能只表示租用楼宇的公共立面。</p>
      <h2>原先未对应的 64 项和 5 项候选</h2>
      <p>在原 69 项中，27 项可以比对建筑轮廓，18 项只核实了共用楼宇或近似外壳，3 项仅能说明所在街廓。其他 21 项中，2 项确认了前卷已有的 ${link('#A045','Petrie Museum')} 和 ${link('#A067','The Huntley')}，另有 ${link('#A107','Malet Place')} 与 ${link('#A114','74 Huntley Street')} 两项街面专题。8 项未能分栋，8 项只保留登记，另有 1 项待核对历史名称。另为 22 项前卷通用体量补上了新外观。</p>
      <p>点开 ${link('#registry','管理地址索引')}，选择“原 64 + 5”可逐条查看证据和没有补楼的原因。每张卡上的地址标签可直达对应记录。</p>
      <h2>判断楼址与建筑年代</h2>
      <p><b>A · 轮廓核对</b>　楼名、门牌或明确校址和地图外墙相符。<br>
      <b>B · 合用或近似</b>　整座建筑、院区或连续排屋的范围可信，未证实具体单元或现状有变化。<br>
      <b>C · 仅示街廓</b>　只引用附近可辨认的街廓，不能从模型识别该行的独立建筑。</p>
      <p>等级只说明管理行与公开外观的关系。年代含建造、改造、启用及资料见载时间，未核实的年代保留近似或未知。所有门窗、材料、层数与屋面装饰均有推断。影像是本卷网格的计算图，不能作为现场记录使用。图示不涉及室内，也不表示设施可供公众进入。</p>
      <h2>如何看模型</h2>
      <p>“轴测”在本地读取 64 张静态着色图。“轮廓”按真北向上显示外墙和平面内院。“三维”载入当前卡，“同址”按原比例保留同组建筑，周围楼体以浅色表现。拖动旋转，按住 Shift 拖动平移，滚轮或双指缩放。聚焦画布后可用方向键转动、+ 和 − 缩放、Home 复位，Esc 收起大图。三维预览需要 WebGL 2 和浏览器内置 gzip 解压支持。</p>
      <p>将 GLB 作为米制 glTF 文件导入 Blender 时，保留原点和单位。四组沿用主校区 UCL_011 坐标，两组沿用 UCL_East_002 坐标。其余 14 组各自定义原点。独立场景请分开查看，勿直接叠在一起。合入主校区须在新副本中按轮廓抑制旧外壳，详见 ${link('https://github.com/RuiAuxlius/UCL-Digital-Campus/blob/main/PROJECT_UCL/22_Estates/README.md','使用与重建说明')}。</p>
      <h2>上游资料和归属</h2>
      <p>地图数据 © ${external('https://www.openstreetmap.org/copyright','OpenStreetMap contributors')} · ${external('https://opendatacommons.org/licenses/odbl/1-0/','ODbL 1.0')}。采用 ${external('https://download.geofabrik.de/europe/united-kingdom/england/greater-london.html','Geofabrik Greater London')} 前卷快照和单独的 Norfolk 地图轮廓。下载 ${link('geo/exterior.geojson','外观数据库')} 或 ${link('geo/register.json','证据索引')}。</p>
      <p>© Environment Agency 2022 · 1 m LiDAR composite · ${external('https://environment.data.gov.uk/dataset/9ba4d5ac-d596-445a-9056-dae3ddec0178','DSM')} · ${external('https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc','DTM')} · ${external('https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/','OGL v3')}。Contains OS data © Crown copyright and database right. 合成版本年份与各地实际测量日期不完全相同。</p>
      <p>${link('../index.html','项目首页')} · ${link('../20_London/atlas/index.html','校园与城市图集')} · ${link('https://github.com/RuiAuxlius/UCL-Digital-Campus/blob/main/PROJECT_UCL/20_London/east/README.md','东校区')} · ${link('https://github.com/RuiAuxlius/UCL-Digital-Campus/blob/main/PROJECT_UCL/21_Reading_Rooms/README.md','阅览室')} · ${link('https://github.com/RuiAuxlius/UCL-Digital-Campus/blob/main/PROJECT_UCL/00_Project_Management/LONDON_REGISTRY.md','前卷登记')} · ${link('QA.json','几何检查')}</p>
    `;
    $('sources').innerHTML=Object.keys(refs).map(cite).join('');
  }
  function locator(){
    $('keymap').innerHTML=db.locator;
    $('keymap').scrollLeft=Math.max(0,$('keymap').scrollWidth*422/1120-$('keymap').clientWidth/2);
    $('groups').innerHTML=Object.entries(sites).map(([k,s],j)=>
      '<a href="#group-'+k+'"><small>'+pad(j+1)+'　/　'+s.entries.length+' 张建筑卡　('+fmt(s.distance_km,1)+' km)</small>'+
      '<b>'+esc(s.en)+'</b><span>'+esc(s.zh)+'</span></a>').join('');
  }
  function route(){
    const hash=location.hash.slice(1);
    const id=Object.hasOwn(records,hash)?hash:null;
    const page=id||hash==='registry'?'register':hash==='about'?'notes':hash==='region'?'range':'detail';
    expand(false);
    for(const [article,tab] of [['detail','gallery'],['register','ledger'],['notes','about'],['range','geography']]){
      $(article).hidden=article!==page;
      $(tab).classList.toggle('on',article===page);
      if(article===page)$(tab).setAttribute('aria-current','page');
      else $(tab).removeAttribute('aria-current');
    }
    $('app').classList.toggle('alt',page!=='detail');
    const group=hash.startsWith('group-')?hash.slice(6):null;
    if(group&&Object.hasOwn(sites,group)){
      resetSelection();
      $('site').value=group;
      list();mode='photo';
      card(sites[group].entries[0]);
    }else if(page==='detail')card(Object.hasOwn(entries,hash)?hash:current);
    else {
      generation++;if(turn)turn.stop();
      document.title=(page==='register'?'管理地址索引':page==='range'?'校址':'证据与版本')+' · UCL / 22';
      if(page==='register')openRegister(id);
      else if(page==='range')locator();
      else notes();
    }
    window.scrollTo(0,0);
  }
  const kinds=Array.from(new Set(names.map(k=>entries[k].kind)));
  select('kind',pairs(kinds,q=>q),'全部用途');
  select('site',pairs(Object.keys(sites),k=>sites[k].zh),'全部校址');
  select('rs',pairs(Object.keys(db.counts.all),k=>k+' · '+db.counts.all[k]),'全部对应状态');
  $('query').oninput=$('kind').onchange=$('site').onchange=()=>list();
  $('query').onkeydown=e=>{
    if(!e.isComposing&&e.key==='Enter'&&candidates.length){
      $('query').blur();location.hash=candidates[0];
    }
  };
  for(const q of Object.keys(status))$(q).onclick=()=>{subset=q;list();};
  $('clear').onclick=()=>{resetSelection();list(true);};
  $('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
  $('expand').onclick=()=>expand(!$('plate').classList.contains('wide'));
  $('plus').onclick=()=>turn?.zoom(1.34);$('minus').onclick=()=>turn?.zoom(1/1.34);
  $('reset').onclick=()=>turn?.reset();
  for(const btn of modes)btn.onclick=()=>view(btn.dataset.mode);
  $('ra').onclick=()=>openRegister();
  $('rq').oninput=$('rs').onchange=registry;
  $('orphans').onclick=()=>{if(!unresolved){$('rq').value='';$('rs').value='';}unresolved=!unresolved;registry();};
  window.addEventListener('keydown',e=>{
    if(e.key==='Escape')expand(false);
    if($('detail').hidden||e.altKey||e.metaKey||e.ctrlKey||e.defaultPrevented||e.isComposing)return;
    if(/INPUT|BUTTON|SELECT|TEXTAREA|CANVAS/.test(e.target.nodeName))return;
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
      e.preventDefault();step(e.key==='ArrowRight'?1:-1);
    }
  });
  window.addEventListener('hashchange',route);
  route();
})();
