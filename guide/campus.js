(() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const repository = 'https://github.com/RuiAuxlius/UCL-Digital-Campus/'
  const releases = repository + 'releases/download/v1.1.0/'
  const stops = [
    ['guide/campus/index.html#quad', '开始三维漫游', 'Walk the campus',
      '从 Gower Street 走进主庭院，也可以从穹顶上方俯瞰整片街区。',
      'Walk in from Gower Street or fly over the dome to see the streets of Bloomsbury.'],
    ['20_London/sections/rooms/index.html#3001', '从平台出发', 'Walk inside',
      '从木阶中间的平台出发。沿扶手向上，或转身望向大门。',
      'Start on the landing. Follow the handrail upstairs or turn back towards the entrance.'],
    ['20_London/sections/rooms/index.html#3101', '走进大厅', 'Enter the room',
      '从讲台看向双层拱窗。换到 3109 号机位，再从露台回头看。',
      'Look towards the arched windows from the lectern. Camera 3109 brings you back to the terrace.'],
    ['20_London/sections/rooms/index.html#3209', '俯瞰乐池', 'See the pit',
      '从楼座俯瞰乐池，按 T 切换布置，看看前两排座椅怎样回到舞台前。',
      'Look down from the circle. Press T to swap the orchestra pit for the front rows.'],
    ['21_Reading_Rooms/index.html', '找一张书桌', 'Choose a desk',
      '穿过一排排书架，去五间不同的阅览室找一个靠窗的座位。',
      'Follow the shelves to five collections and study spaces across London.'],
    ['guide/campus/index.html#east', '去东校区', 'Visit UCL East',
      '从河岸上方飞向 Marshgate，沿着 Thornton Bridge 去对岸的 One Pool Street。',
      'Fly over Marshgate, then cross Thornton Bridge to One Pool Street.']
  ]
  const tracks = ['Concertino','After the Shower','Borrowed Light','College Air','Before the Call','Counterfoil','Crossing','Evening Bell','Flagstones','Intermezzo','Landings','Lanterns','Meridian','Overtones','Refrain','The Weatherglass']
  const translations = [...document.querySelectorAll('[data-en]')].map(el => [el,el.textContent])
  const buttons = [...$('places').children]
  let english = new URLSearchParams(location.search).get('lang') === 'en'
  let current = 0
  function activate(i) {
    current = i
    const tab = buttons[i]
    const [href,action,actionEN,caption,captionEN] = stops[i]
    for (const el of buttons) {
      el.tabIndex = (el === tab) ? 0 : -1
      el.setAttribute('aria-selected',el === tab ? 'true' : 'false')
    }
    $('scene').setAttribute('aria-labelledby',tab.id)
    $('place').textContent = tab.lastElementChild.textContent
    const photo = tab.firstElementChild.dataset.photo
    const base = 'guide/stills/' + photo
    const cover = $('cover')
    if (photo === 'bentham') {
      cover.removeAttribute('srcset')
      cover.src = '20_London/tests/Prints17/3101-C.png'
    } else {
      cover.srcset = base+'-sm.webp 928w, '+base+'-lg.webp 1792w, stills/'+photo+'.jpg 3840w'
      cover.src = base+'-lg.webp'
    }
    $('cover').alt = $('place').textContent
    $('blurb').textContent = english ? captionEN : caption
    $('enter').href = english && href.startsWith('guide/campus/') ? href.replace('#','?lang=en#') : href
    $('enter').querySelector('span').textContent = english ? actionEN : action
  }
  buttons.forEach((button,i) => {
    button.addEventListener('click',() => activate(i))
    button.addEventListener('keydown',event => {
      const candidate = {ArrowDown:i+1,ArrowUp:i-1,ArrowRight:i+1,ArrowLeft:i-1,Home:0,End:buttons.length-1}[event.key]
      if (candidate === undefined) return
      event.preventDefault()
      const next = (candidate + buttons.length) % buttons.length
      buttons[next].focus()
      activate(next)
    })
  })
  $('soundtrack').replaceChildren(...tracks.map(name => new Option(name,name)))
  $('soundtrack').addEventListener('change',e => {
    const player = $('player')
    const wasPlaying = !player.paused
    player.src = '20_London/score/' + encodeURIComponent(e.target.value) + '.m4a'
    if (wasPlaying) player.play().catch(() => {})
  })
  const node = (tag,text) => {
    const el = document.createElement(tag)
    if (text) el.textContent = text
    return el
  }
  function showFilms() {
    if (!window.campusFilms) return
    const query = $('filter').value.trim().toLowerCase()
    const matching = window.campusFilms.filter(f => [f.zh,f.en,f.places].join(' ').toLowerCase().includes(query))
    const list = $('films')
    list.replaceChildren()
    list.scrollTop = 0
    for (const film of matching) {
      const row = node('article')
      const title = node('div')
      title.append(node('strong',english ? film.en : film.zh),node('small',film.time))
      const links = node('div')
      for (const [format,filename] of film.files) {
        const a = node('a',format)
        a.href = filename.startsWith('https://') ? filename : releases + filename
        a.setAttribute('aria-label', (english ? film.en : film.zh) + ' ' + format)
        links.append(a)
      }
      row.append(title,links)
      list.append(row)
    }
    if (!matching.length) {
      list.append(node('p',english ? 'Try a place such as Marshgate, or clear your search.' : '试试搜索「乐池」，或清空搜索框。'))
    }
    $('count').textContent = english ? matching.length + ' cuts. Downloads require a connection.' : '共 ' + matching.length + ' 个剪辑。下载影片需要联网。'
  }
  function language() {
    document.documentElement.lang = english ? 'en' : 'zh-Hans'
    for (const [el,zh] of translations) el.textContent = english ? el.dataset.en : zh
    $('lang').textContent = english ? '中文' : 'English'
    $('lang').setAttribute('aria-label',english ? '切换为中文' : 'Switch to English')
    $('filter').placeholder = english ? 'Search films or places' : '按片名或地点查找'
    for (const a of document.querySelectorAll('#visits a')) {
      const url = new URL(a.href)
      if (english) url.searchParams.set('lang','en')
      else url.searchParams.delete('lang')
      a.href = url.href
    }
    const movie = document.querySelector('.screening video')
    if (movie) {
      for (const track of movie.textTracks) track.mode = track.language === (english ? 'en' : 'zh') ? 'showing' : 'disabled'
    }
    activate(current)
    showFilms()
  }
  const movie = document.querySelector('.screening video')
  if (movie) {
    movie.addEventListener('play',() => $('player').pause())
    $('player').addEventListener('play',() => movie.pause())
  }
  $('filter').addEventListener('input',showFilms)
  $('lang').addEventListener('click',() => { english = !english; language()
    if (location.protocol.startsWith('http')) {
      const url = new URL(location.href)
      if (english) url.searchParams.set('lang','en')
      else url.searchParams.delete('lang')
      history.replaceState(null,'',url)
    } })
  language()
})()
