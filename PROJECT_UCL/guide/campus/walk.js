(() => {
  'use strict'
  const $=id=>document.getElementById(id)
  const canvas=$('world'), menu=$('views')
  const params=new URLSearchParams(location.search)
  let english=params.get('lang')==='en'
  const say=(zh,en)=>english?en:zh
  const touch=matchMedia('(pointer:coarse)').matches
  // Camera positions and aim points in the glTF frame, converted from the
  // Bloomsbury scene ledger and the separate East guide. Distances in metres.
  const outside=[
    ['quad','Main Quad',[0,2.16,49],[0,11.9,-.5],'weather'],
    ['portico','Wilkins Portico',[-15.2,1.8,22.5],[1,9.9,3.8],'hall'],
    ['overhead','Bloomsbury · aerial',[73,87,123],[0,4,5],'atlas'],
    ['cruciform','Cruciform Building',[9.12,1.76,69.26],[-1.1,6.26,91.1],'atlas'],
    ['huntley','The Huntley',[-111.05,2.66,44.34],[-101.26,4.73,45.36],'atlas'],
    ['physics','Physics · Gower Court',[-70.24,1.74,-59.6],[-60.68,3.25,-60.06],'atlas'],
    ['union','Mathematics · Gordon St',[-78.5,1.7,-99.8],[-76.1,2.3,-92.2],'atlas'],
    ['theatre','Bloomsbury Theatre',[14.65,1.88,-100.61],[11.43,3.66,-92.31],'theatre'],
    ['student','Student Centre',[40.39,2.43,-101.53],[34.83,8.88,-88.33],'student'],
    ['garden','Garden Room',[41.14,2.36,-29.86],[48.13,2.48,-36.55],'hall'],
    ['south','South Gate',[74.56,1.55,69.78],[74.98,2.29,65.25],'atlas'],
    ['darwin','Darwin Building',[146.39,1.73,83.13],[168.47,8.67,66.15],'atlas'],
    ['malet','Malet Place',[246.6,1.9,9.2],[235.24,3.2,7.88],'atlas'],
    ['making','Institute of Making',[177.78,1.55,5.92],[176.55,2.45,12.45],'atlas'],
    ['gordon','Gordon Square',[189,1.7,-165],[210,4.5,-184],'library'],
    ['ioe','IOE · Bedford Way',[393.65,2.19,-251.95],[378.26,8.38,-234.17],'library'],
    ['ramsay','Ramsay Hall',[40.98,1.72,391.89],[31.58,2.82,396.51],'atlas'],
    ['museum','British Museum',[754,42,128],[786,6,33],'atlas'],
    ['east','UCL East · aerial',[188.63,99.04,114.15],[-27.62,29,42.76],'film'],
    ['bridge','Thornton Bridge',[5.58,1.72,4.31],[-60.15,24.67,73.89],'film'],
    ['marshgate','Marshgate',[15.44,4.45,39.08],[-41.23,25.1,70.1],'film'],
    ['pool','One Pool Street',[-11.74,4.79,-5.62],[74.27,30.76,7.98],'film'],
    ['park','Olympic Park',[-64.6,146,-136.3],[2.5,12,41.2],'film']
  ]
  const rooms=window.uclVisits||{}
  const visits=Object.keys(rooms)
  const studyKey=visits.includes(params.get('visit'))?params.get('visit'):''
  const study=rooms[studyKey]
  const doors=Object.fromEntries(visits.map(k=>[rooms[k].street,k]))
  function visitURL(key,street='quad'){
    const url=new URL(location.href)
    url.search=''
    if(key)url.searchParams.set('visit',key)
    if(english)url.searchParams.set('lang','en')
    url.hash=key?rooms[key].views[0][0]:street
    return url.href
  }
  function viewLabel(i){
    return study?study.views[i][english?1:2]:views[i][1]
  }
  const views=study?study.views.map(([id,en,zh,eye,target,lens])=>[id,en,eye,target,'out',lens]):outside
  const eastAt=study?views.length:views.findIndex(x=>x[0]==='east')
  if(study){
    document.body.classList.add('visit')
    document.title=study.title+' · UCL Digital Campus'
    $('map').hidden=true
    $('count').hidden=false
  }
  const links={
    atlas:['20_London/atlas/index.html','校园地图','Campus atlas'],
    weather:['20_London/windroom/index.html','庭院天气','Weather Room'],
    theatre:['20_London/sections/rooms/index.html#3209','进剧院','Enter theatre'],
    student:['20_London/sections/rooms/index.html#3001','走进大厅','Go inside'],
    hall:['20_London/sections/rooms/index.html#3101','杰里米·边沁厅','Bentham Room'],
    library:['21_Reading_Rooms/index.html','找一间阅览室','Reading rooms'],
    film:['index.html#cinema','校园放映','Campus films']
  }
  const times=[['晨光','Morning'],['午后','Afternoon'],['黄昏','Dusk'],['阴天','Overcast']]
  const steps=[
    // The short guide keeps its dolly above roof level until the courtyard descent.
    [0, 114,124,172, 6,6,7],
    [6, 35,104,146, -4,5,1],
    [11, -33,82,113, 0,6,2],
    [17, -55,54,77, -2,9,3],
    [22, -17,30,52, 0,10,0],
    [27, .4,7,45, 0,10,1],
    [33, 0,2.4,31, 0,9,1],
    [38, -6.6,2.2,20.6, 0,8,2],
    [43, -12,3.4,15, .5,8.4,1]
  ]
  const river=[
    [0, 188,114,164,-36,21,51],
    [7, 109,103,133,-32,21,58],
    [14, 49,69,78,-38,16,73],
    [22, 25,34,21,-64,23,89],
    [29, 5.58,3.6,4.31,-60,24,74],
    [35, -5.4,9,-5,10,15,25],
    [43, -11.74,12,-5.62,74,25,8]
  ]
  const cam={study:!!study,eye:[0,2,48],yaw:0,pitch:0,light:1,east:false,fov:1.03}
  const clamp=(x,lo,hi)=>Math.max(lo,Math.min(hi,x))
  const match=()=>Math.max(0,views.findIndex(v=>v[0]===location.hash.slice(1)))
  let index=match(), loadedSite=null, renderer, ready=false, viewSerial=0
  let route=null, frame=0, last=0, idleTimer=0, statusTimer=0, activeLink
  let xStick=0,zStick=0, altStick=0, drag=null, stick=null, loadedOuter=false
  const keys=new Set()
  function text(id,txt){$(id).textContent=txt}
  function label(id,zh,en){
    $(id).title=say(zh,en)
    $(id).setAttribute('aria-label',say(zh,en))
  }
  function notice(msg,ms=3500){
    clearTimeout(statusTimer);text('status',msg);$('status').hidden=false
    if(ms)statusTimer=setTimeout(()=>{$('status').hidden=true},ms)
  }
  function info(){
    document.documentElement.lang=english?'en':'zh-Hans'
    $('home').href='../../index.html'+(english?'?lang=en':'')
    label('rise','上升 · E','Rise · E');label('lower','下降 · Q','Descend · Q')
    label('restore','回到所选机位 · R','Restore view · R')
    label('light','切换光线 · L','Change light · L')
    label('prev','上一个机位','Previous viewpoint');label('next','下一个机位','Next viewpoint')
    label('screen','全屏 · F','Fullscreen · F');label('help','怎样漫游','Controls')
    label('map','点击地图，飞到上方','Click the map to fly above a point')
    label('views','选择机位','Choose a viewpoint')
    label('home','回到导览页','Campus guide')
    label('world','校园三维视图','3D campus view')
    text('howTitle',say('怎样逛校园','Exploring the campus'))
    text('language',say('English','中文'));text('credits',say('资料来源','Sources'))
    text('hint',say('拖动转身　WASD 移动　Shift 加速　Q / E 升降','Drag to look · WASD to move · Shift to run · Q / E to fly'))
    const lines=english?[
      'Drag to look around. Use WASD or the touch joystick to move and Shift to run. Q and E change height. The wheel changes your field of view.',
      'Choose a landmark at the top, or click the map to fly above a point. R returns to the current view. L changes the lighting. Space starts a 43-second flight. Move to take control.',
      'The two sites use separate coordinates. This is a free camera in a simplified scale model. It can pass through walls. Use the purple links to visit detailed interiors or try the climate experiments.'
    ]:[
      '拖动视角转身，用 WASD 或左下摇杆移动，Shift 加速。Q 下降、E 升高。滚轮调整视野。',
      '左上角选择地点，电脑上可点小地图飞到上空。R 回到所选机位，L 换光线。按空格看 43 秒空中导览，随时可以自己接着走。',
      '两个校区分别建模。室外用的是简化的比例模型，自由相机可以穿过建筑。紫色按钮能带你进入精细室内或切换到天气实验。'
    ]
    if(study){
      lines[1]=say('点箭头或从左上角菜单选机位，也可以选择另一栋楼。空格键依次看各处，拖动就能停下来。按 R 回到当前位置，按 L 换光线。',
        'Use the arrows or choose a view or another building in the menu. Space shows each stop in sequence. Drag to take control. R resets the camera and L changes the light.')
      lines[2]=say('这里单独加载了建筑细模。部分楼层、外围街道和家具没有建模。自由相机可以穿墙。点「回到街上」返回室外漫游。',
        'This is a separate building study. Some floors, adjacent buildings and furniture are omitted. The camera can pass through walls. Back outside returns you to the district.')
    }
    const group=$('buildingList')
    group.label=say('建筑细部','Building studies')
    if(study){
      for(let i=0;i<views.length;i++)menu.options[i].text=viewLabel(i)
      $('outsideOption').text=say('回到街上','Back outside')
    }
    for(const k of visits){
      const item=$('door-'+k)
      if(item)item.text=say('细看 · ','Explore · ')+rooms[k].title
    }
    label('share','分享所选机位','Share this viewpoint')
    text('copyTitle',say('分享所选机位','Share this viewpoint'))
    text('copyAction',say('复制链接','Copy link'))
    text('copyNote',say('打开后会回到当前机位的起点。','This link opens the starting camera for the selected view.'))
    $('howText').replaceChildren(...lines.map(s=>{const p=document.createElement('p');p.textContent=s;return p}))
    syncRoute()
    activeLink=''
    updateUI()
  }
  function syncRoute(){
    $('route').querySelector('span').textContent=route?say('停止导览','Stop tour'):
      study?say('依次看','Play views'):say('空中导览','Aerial tour')
    $('route').querySelector('use').setAttribute('href',route?'#stop':'#run')
    $('route').setAttribute('aria-pressed',route?'true':'false')
  }
  function updateUI(){
    text('name',viewLabel(index))
    if(study)text('count',(index+1)+' / '+views.length)
    text('where',study?study.title:cam.east?'Stratford':'Bloomsbury')
    text('lightName',times[cam.light][english?1:0])
    text('altitude',Math.round(cam.eye[1])+' m')
    menu.value=String(index)
    let key=views[index][4]
    if(study){
      if(activeLink!=='out'){
        activeLink='out'
        $('into').href=visitURL('',study.street)
        $('into').querySelector('span').textContent=say('回到街上','Back outside')
      }
      return
    }
    let door=doors[views[index][0]]
    if(!cam.east && !route){
      const [x,y,z]=cam.eye
      let score=Infinity
      for(const view of views.slice(0,eastAt)){
        const [a,b,c]=view[2], dist=Math.hypot(x-a,z-c)
        if(dist<Math.min(21,score) && y<16 && b<16){
          key=view[4];door=doors[view[0]];score=dist
        }
      }
    }
    if(door){
      if(activeLink===door)return
      activeLink=door
      $('into').href=visitURL(door)
      $('into').querySelector('span').textContent=['south','malet'].includes(door)?say('细看门廊','Gate details'):say('走进楼里','Go inside')
      return
    }
    if(activeLink!==key){
      activeLink=key
      let [url,zh,en]=links[key]
      if(english&&url.startsWith('index.html#'))url=url.replace('#','?lang=en#')
      $('into').href='../../'+url
      $('into').querySelector('span').textContent=say(zh,en)
    }
  }

  function aim(eye,target){
    cam.eye=[...eye]
    const [dx,dy,dz]=eye.map((q,k)=>target[k]-q)
    cam.yaw=Math.atan2(dx,-dz)
    cam.pitch=Math.atan2(dy,Math.hypot(dx,dz))
  }
  function toggleTour(){
    if(!ready)return
    if(route){stopTour();return}
    route=study?{start:index,elapsed:0}: {nodes:cam.east?river:steps,elapsed:0}
    cam.fov=1.02
    syncRoute();requestDraw()
  }
  function stopTour(){
    if(route){route=null;syncRoute();requestDraw()}
  }
  const focal=v=>study?clamp(2*Math.atan(11.1/v[5]),.52,1.3):1.03
  function travel(dt){
    if(study){
      route.elapsed+=dt
      const n=Math.floor(route.elapsed/5.5)
      if(n>=views.length){stopTour();return}
      const next=(n+route.start)%views.length
      if(index!==next){
        index=next
        if(location.protocol.startsWith('http'))history.replaceState(null,'','#'+views[index][0])
      }
      const v=views[index]
      aim(v[2],v[3])
      const u=(route.elapsed/5.5)%1
      cam.fov=focal(v)*(1.04-.08*u*u*(3-2*u))
      return
    }
    const n=route.nodes
    route.elapsed+=dt
    const time=Math.min(route.elapsed,n[n.length-1][0])
    const i=Math.max(0,n.findIndex(v=>v[0]>=time)-1)
    const a=n[Math.max(i-1,0)],b=n[i],c=n[i+1],d=n[Math.min(i+2,n.length-1)]
    const u=(time-b[0])/(c[0]-b[0])
    const curve=k=>b[k]+.5*u*(c[k]-a[k]+u*(2*a[k]-5*b[k]+4*c[k]-d[k]+u*(-a[k]+3*b[k]-3*c[k]+d[k])))
    aim([1,2,3].map(curve),[4,5,6].map(curve))
    if(time===n[n.length-1][0]) stopTour()
  }
  function requestDraw(){
    if(ready&&!frame)frame=requestAnimationFrame(draw)
  }
  function draw(now){
    frame=0
    if(!ready || document.hidden)return
    const dt=clamp((now-last)*.001,0,.08)
    last=now
    const held=key=>keys.has(key)?1:0
    const dx=held('d')-held('a')+xStick
    const dz=held('w')-held('s')+zStick
    const dy=held('e')-held('q')+altStick
    const ay=held('arrowright')-held('arrowleft')
    const ap=held('arrowup')-held('arrowdown')
    const active=!!(dx||dz||dy||ay||ap||route)
    if(route)travel(dt)
    else if(active){
      const speed=(study?2.2:clamp(cam.eye[1]*.62+3.6,4.5,55))*(held('shift')?3.25:1)
      const unit=dt*speed/Math.max(1,Math.hypot(dx,dz))
      cam.yaw+=ay*dt*1.75
      cam.pitch=clamp(cam.pitch+ap*dt*1.48,-1.52,1.52)
      cam.eye[0]+=unit*(dz*Math.sin(cam.yaw)+dx*Math.cos(cam.yaw))
      cam.eye[2]+=unit*(-dz*Math.cos(cam.yaw)+dx*Math.sin(cam.yaw))
      cam.eye[1]=clamp(cam.eye[1]+dy*speed*1.5*dt,study?-5.25:.5,345)
    }
    const bounds=cam.east?[-350,328,-304,344]:[-420,962,-771,587]
    cam.eye[0]=clamp(cam.eye[0],bounds[0],bounds[1])
    cam.eye[2]=clamp(cam.eye[2],bounds[2],bounds[3])
    if(!study && !cam.east && (Math.max(Math.abs(cam.eye[0]),Math.abs(cam.eye[2]))>58||cam.eye[1]>14))ensureOuter()
    const low=active||drag!==null
    renderer.render(cam,low?(touch ? .68 : .73):1)
    updateUI()
    clearTimeout(idleTimer)
    if(active)requestDraw()
    else if(low)idleTimer=setTimeout(requestDraw,205)
  }
  const banks=new Map()
  const tasks=new Map()
  const pending=new Map()
  // Local script tags also allow opening the tour from an extracted folder.
  window.uclTiles=(name,meta,bytes,trees)=>{
    const pair=pending.get(name)
    if(!pair)return
    pending.delete(name)
    pair.resolve({meta,bytes,trees})
  }
  function bank(name){
    if(!banks.has(name)){
      const script=document.createElement('script')
      const promise=new Promise((resolve,reject)=>{
        pending.set(name,{resolve,reject})
        script.src='data/'+name+'.js'
        script.onerror=()=>{pending.delete(name);banks.delete(name);reject(Error('Missing tile bank '+name))}
        script.onload=()=>script.remove()
        document.head.append(script)
      })
      banks.set(name,promise)
    }
    return banks.get(name)
  }
  async function unpack(name,site){
    const {meta,bytes,trees}=await bank(name)
    if(site!==loadedSite)return
    const data=Uint8Array.fromBase64?Uint8Array.fromBase64(bytes):decode(bytes)
    const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))
    const body=await new Response(stream).arrayBuffer()
    if(site!==loadedSite)return
    renderer.upload(body,meta,name,trees)
  }
  function decode(bytes){
    const s=atob(bytes)
    const data=new Uint8Array(s.length)
    for(let i=0;i<s.length;i++)data[i]=s.charCodeAt(i)
    return data
  }
  function ensure(name){
    if(!tasks.has(name)){
      const site=loadedSite
      const p=unpack(name,site).catch(e=>{
        if(site===loadedSite)tasks.delete(name)
        throw e
      })
      tasks.set(name,p)
    }
    return tasks.get(name)
  }
  function ensureOuter(){
    if(loadedOuter||cam.east)return
    loadedOuter=true
    const site=loadedSite
    notice(say('正在载入周边街区…','Loading the surrounding streets…'),0)
    ensure('london').then(()=>{
      if(loadedSite===site){$('status').hidden=true;requestDraw()}
    }).catch(()=>{
      if(loadedSite===site)notice(say('周边街区未载入，请重新载入网页。','Some streets could not load. Reload the page to retry.'),8000)
    })
  }
  function fail(err){
    ready=false
    console.warn('Campus viewer',String(err).slice(0,280))
    $('load').hidden=false
    $('load').querySelector('.line').hidden=true
    $('back').hidden=false
    text('loadMsg',say('无法载入这个场景。请检查网络和浏览器的 WebGL 2 与解压支持。','Unable to load the scene. Check your connection, WebGL 2 and browser decompression support.'))
  }
  async function selectView(n,changeHash=true){
    const serial=++viewSerial
    index=(n+views.length)%views.length
    const v=views[index]
    if(changeHash && location.hash!=='#'+v[0])location.hash=v[0]
    const east=index>=eastAt
    stopTour()
    if(!loadedSite||east!==cam.east){
      renderer.clear()
      loadedSite={east}
      loadedOuter=false
      tasks.clear()
    }
    cam.east=east
    cam.fov=focal(v)
    aim(v[2],v[3])
    updateUI()
    const outer=!study&&!east&&(Math.max(Math.abs(v[2][0]),Math.abs(v[2][2]))>97||v[2][1]>30)
    ready=false
    $('load').hidden=false
    $('load').querySelector('.line').hidden=false
    $('back').hidden=true
    text('loadMsg',say('正在载入','Opening ')+viewLabel(index)+'…')
    try {
      const jobs=study?[ensure('grove'),ensure('visit-'+studyKey)]:[ensure('grove'),ensure(east?'east':'quad')]
      if(outer)jobs.push(ensure('london'))
      await Promise.all(jobs)
      if(outer&&serial===viewSerial)loadedOuter=true
      if(serial!==viewSerial)return
      ready=true
      renderer.render(cam)
      $('load').hidden=true
      $('status').hidden=true
      requestDraw()
    }catch(e){
      if(serial===viewSerial)fail(e)
    }
  }
  function moveView(n){selectView(n).catch(fail)}
  function daylight(){
    cam.light=(cam.light+1)%times.length
    notice(times[cam.light][english?1:0],1550)
    requestDraw()
  }
  function help(){
    stopTour()
    clearMotion()
    $('how').showModal()
  }
  function clearMotion(){
    keys.clear();xStick=zStick=altStick=0;drag=stick=null
    $('dial').firstElementChild.style.transform=''
    requestDraw()
  }
  const full=()=>{
    if(document.fullscreenElement)document.exitFullscreen()
    else document.documentElement.requestFullscreen?.().catch(()=>{})
  }
  function setup(){
    const districts=study?[[0,views.length,study.title]]:[[0,eastAt,'Bloomsbury'],[eastAt,views.length,'UCL East']]
    for(const [start,end,area] of districts){
      const op=document.createElement('optgroup');op.label=area
      for(let i=start;i<end;i++)op.append(new Option(views[i][1],String(i)))
      menu.append(op)
    }
    const doorsGroup=document.createElement('optgroup')
    doorsGroup.id='buildingList'
    if(study) {
      const out=new Option('Back outside','street')
      out.id='outsideOption'
      doorsGroup.append(out)
    }
    for(const key of visits){
      if(key===studyKey)continue
      const item=new Option(rooms[key].title,'visit-'+key)
      item.id='door-'+key
      doorsGroup.append(item)
    }
    menu.append(doorsGroup)
    menu.addEventListener('change',()=>{
      const id=menu.value
      menu.blur()
      if(id==='street'||id.startsWith('visit-')){
        menu.value=String(index)
        location.assign(id==='street'?visitURL('',study.street):visitURL(id.slice(6)))
      }else moveView(Number(id))
    })
    $('share').onclick=()=>{
      clearMotion();stopTour()
      const url=new URL(location.href)
      url.hash=views[index][0]
      $('copyUrl').value=url.href
      $('copyAction').textContent=say('复制链接','Copy link')
      $('copy').showModal()
    }
    $('copyAction').onclick=async()=>{
      const field=$('copyUrl')
      try{
        await navigator.clipboard.writeText(field.value)
        text('copyAction',say('已复制','Copied'))
      }catch{
        field.focus();field.select()
        text('copyAction',say('请手动复制','Copy manually'))
      }
    }
    $('prev').onclick=()=>moveView(index-1)
    $('next').onclick=()=>moveView(index+1)
    $('restore').onclick=()=>moveView(index)
    $('route').onclick=toggleTour
    $('light').onclick=daylight
    $('screen').onclick=full
    if(!document.fullscreenEnabled)$('screen').hidden=true
    $('help').onclick=help
    $('language').onclick=()=>{
      english=!english
      info()
      if(location.protocol.startsWith('http')){
        const url=new URL(location.href)
        if(english)url.searchParams.set('lang','en')
        else url.searchParams.delete('lang')
        history.replaceState(null,'',url)
      }
    }
    addEventListener('hashchange',()=>{if(match()!==index)moveView(match())})
    addEventListener('resize',requestDraw)
    document.addEventListener('visibilitychange',clearMotion)
    addEventListener('blur',clearMotion)
    addEventListener('keydown',e=>{
      if($('how').open||$('copy').open||e.altKey||e.ctrlKey||e.metaKey||e.target===menu)return
      const k=e.key.toLowerCase()
      if(k===' '&&e.target.closest?.('button,a'))return
      if(['w','a','s','d','q','e','shift','arrowleft','arrowright','arrowup','arrowdown'].includes(k)){
        e.preventDefault();keys.add(k)
        if(k!=='shift')stopTour()
        requestDraw()
      }else if(!e.repeat){
        if(k==='r')moveView(index)
        if(k==='l')daylight()
        if(k==='f')full()
        if(k==='?')help()
        if(k===' '){e.preventDefault();toggleTour()}
        if(k==='escape')stopTour()
      }
    })
    addEventListener('keyup',e=>{keys.delete(e.key.toLowerCase());requestDraw()})
    canvas.addEventListener('pointerdown',e=>{
      stopTour()
      drag={id:e.pointerId,x:e.clientX,y:e.clientY}
      canvas.setPointerCapture(e.pointerId)
    })
    canvas.addEventListener('pointermove',e=>{
      if(!drag || drag.id!==e.pointerId)return
      const k=2.7/Math.max(440,Math.min(innerWidth,innerHeight))
      cam.yaw-=(e.clientX-drag.x)*k
      cam.pitch=clamp(cam.pitch+(e.clientY-drag.y)*k,-1.52,1.52)
      drag.x=e.clientX;drag.y=e.clientY
      requestDraw()
    })
    canvas.addEventListener('lostpointercapture',e=>{if(drag?.id===e.pointerId){drag=null;requestDraw()}})
    canvas.addEventListener('wheel',e=>{
      e.preventDefault()
      stopTour()
      cam.fov=clamp(cam.fov+e.deltaY*.0012,.43,1.38)
      requestDraw()
    },{passive:false})
    canvas.addEventListener('webglcontextlost',e=>{
      e.preventDefault();ready=false;fail('WebGL context lost')
    })
    canvas.addEventListener('webglcontextrestored',()=>location.reload())
    const dial=$('dial')
    function joystick(e){
      if(e.pointerId!==stick)return
      const b=dial.getBoundingClientRect()
      const x=e.clientX-b.x-b.width/2,y=e.clientY-b.y-b.height/2
      const v=Math.max(29,Math.hypot(x,y))
      xStick=x/v;zStick=-y/v
      dial.firstElementChild.style.transform='translate('+xStick*29+'px,'+(-zStick*29)+'px)'
      requestDraw()
    }
    dial.onpointerdown=e=>{
      stick=e.pointerId;dial.setPointerCapture(stick);stopTour();joystick(e)
    }
    dial.onpointermove=joystick
    dial.onlostpointercapture=()=>{stick=null;xStick=zStick=0;dial.firstElementChild.style.transform='';requestDraw()}
    for(const [id,s] of [['rise',1],['lower',-1]]){
      const b=$(id)
      b.onpointerdown=e=>{
        e.preventDefault();stopTour();b.setPointerCapture(e.pointerId)
        altStick=s;requestDraw()
      }
      b.onlostpointercapture=()=>{altStick=0;requestDraw()}
      b.onclick=e=>{if(!e.detail){stopTour();cam.eye[1]+=s*3;requestDraw()}}
    }
    $('map').onclick=e=>{
      stopTour()
      const b=$('map').getBoundingClientRect()
      const span=clamp(cam.eye[1]*4,220,590)
      const x=cam.eye[0]+span*((e.clientX-b.left)/b.width-.5)
      const z=cam.eye[2]+span*((e.clientY-b.top)/b.height-.5)*(2/3)
      aim([x,Math.max(67,cam.eye[1]),z+41],[x,0,z])
      requestDraw()
    }
  }
  try {
    if(!('DecompressionStream' in window))throw Error('DecompressionStream')
    renderer=window.CampusRenderer(canvas,$('map'))
    setup()
    info()
    moveView(index)
  }catch(err){fail(err)}
})()
