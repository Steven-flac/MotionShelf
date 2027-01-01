'use strict'
const $=q=>document.querySelector(q), $$=q=>[...document.querySelectorAll(q)]
const shapes={
 search:'<circle cx="10.6" cy="10.6" r="7.6"/><path d="m16 16 5 5"/>',
 upload:'<path d="M4 15v5h16v-5M12 16V3m-5 5 5-5 5 5"/>',
 arrow:'<path d="M3 12h17m-7-7 7 7-7 7"/>',back:'<path d="M21 12H4m7-7-7 7 7 7"/>',
 check:'<path d="m4 12 5 5L20 6"/>',down:'<path d="m6 9 6 6 6-6"/>',
 focus:'<path d="M9 3H3v6m12-6h6v6M3 15v6h6m6 0h6v-6"/><circle cx="12" cy="12" r="4"/>',
 layers:'<path d="m2 7 10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5"/>',
 bookmark:'<path d="M6 4q0-1 1-1h10q1 0 1 1v17l-6-4-6 4Z"/>',
 play:'<path fill="currentColor" d="M7 4v16l13-8Z"/>',
 x:'<path d="m5 5 14 14M5 19 19 5"/>',
 folder:'<path d="M3 5h7l2 3h9v12H3z"/>',
 instagram:'<defs><linearGradient id="ig" x1="0" y1="1" x2=".9" y2="0"><stop stop-color="#ffcd46"/><stop offset=".5" stop-color="#ff4775"/><stop offset="1" stop-color="#994cff"/></linearGradient></defs><rect x="1" y="1" width="22" height="22" rx="6" fill="url(#ig)" stroke="none"/><rect x="5" y="5" width="14" height="14" rx="4" stroke="white"/><circle cx="12" cy="12" r="3.4" stroke="white"/><circle cx="16.3" cy="7.8" r=".9" fill="white" stroke="none"/>',
 tiktok:['#28f5ee','#ff2756','#fff'].map((c,i)=>'<path fill="'+c+'" transform="translate('+[-1.2,1.2,0][i]+' '+[-.8,.8,0][i]+')" stroke="none" d="M13 2h3a6 6 0 0 0 5 5v3a9 9 0 0 1-5-1.7v7.6a6.3 6.3 0 1 1-7.4-6.2v3.5a2.9 2.9 0 1 0 3.9 2.7V2z"/>').join('')
}
const svg=name=>'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">'+shapes[name]+'</svg>'
const icon=name=>'<b data-icon="'+name+'">'+svg(name)+'</b>'
$$('[data-icon]').forEach(x=>x.innerHTML=svg(x.dataset.icon))
const calm=matchMedia('(prefers-reduced-motion: reduce)')
function animateHero(){
 const hero=$('#hero'),canvas=$('#lines'),ctx=canvas.getContext('2d')
 if(!ctx)return
 let w=0,h=0,id=0,visible=true,prev=0,x=0,y=0,dx=0,dy=0
 const pi=Math.PI
 hero.addEventListener('pointermove',e=>{
  const r=hero.getBoundingClientRect()
  dx=(e.clientX-r.left)/r.width-.5;dy=(e.clientY-r.top)/r.height-.5
 })
 hero.addEventListener('pointerleave',()=>{dx=dy=0})
 function paint(ms){
  id=0
  if(!w||!h||!visible||document.hidden||hero.hidden)return
  if(!calm.matches)id=requestAnimationFrame(paint)
  if(ms&&ms-prev<30)return
  prev=ms
  const t=calm.matches?1:ms*.00054
  x+=(dx-x)*.085;y+=(dy-y)*.085
  ctx.clearRect(0,0,w,h)
  for(let side=0;side<2;side++){
   ctx.save()
   if(side){ctx.translate(w,h);ctx.rotate(pi)}
   const phase=t+1.86*side
   const move=(side?-1:1)*y*.22
   const sway=Math.sin(phase)*.08+move
   const glow=ctx.createRadialGradient(.06*w,(.48+sway)*h,0,.06*w,(.48+sway)*h,.235*w)
   glow.addColorStop(0,side?'#26ad9321':'#b2ed361d');glow.addColorStop(1,'#86d44700')
   ctx.fillStyle=glow;ctx.fillRect(0,0,w*.32,h)
   let fade=ctx.createLinearGradient(0,0,.345*w,0)
   fade.addColorStop(0,'#caff628e');fade.addColorStop(.36,side?'#72ffd860':'#c2f57064');fade.addColorStop(1,'#a6fd7300')
   ctx.strokeStyle=fade;ctx.lineWidth=.92
   for(let k=0;k<43;k++){
    const z=k/42,a=phase+z*1.45
    const p0=[-.04*w,h*(.19+.57*z+sway)]
    const p1=[w*(.068+.048*Math.sin(a)+x*.05),h*(1.21-z+.26*Math.cos(a)+move)]
    const p2=[.184*w,h*(.14+.76*z+.21*Math.sin(a)+move)]
    const p3=[.37*w,h*(.14+.38*z+.19*Math.sin(a*.77))]
    ctx.globalAlpha=.53+.36*Math.sin(k*.116+phase)**2
    ctx.beginPath();ctx.moveTo(...p0);ctx.bezierCurveTo(...p1,...p2,...p3);ctx.stroke()
    if(k%10===0){
     const u=(.18*t+.38*k+side*.3)%1,r=1-u
     const point=j=>p0[j]*r**3+3*p1[j]*u*r*r+3*p2[j]*r*u*u+p3[j]*u**3
     ctx.globalAlpha=Math.sin(u*pi)**2
     ctx.fillStyle='#deff99';ctx.beginPath();ctx.arc(point(0),point(1),1.7,0,2*pi);ctx.fill()
    }
   }
   ctx.restore()
  }
 }
 function reset(){
  cancelAnimationFrame(id)
  w=hero.clientWidth;h=hero.clientHeight
  const d=Math.min(window.devicePixelRatio||1,1.65)
  canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0)
  paint(0)
 }
 new ResizeObserver(reset).observe(hero)
 new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;reset()}).observe(hero)
 calm.addEventListener('change',reset)
 document.addEventListener('visibilitychange',reset)
}
animateHero()
const examples=[
 ['gemini','Gemini','stepan.straufvfx','7717725885213871383',11.07,'UI and visual identity'],
 ['opal','Opal','__mcvisuals__','7688729748096290080',12,'App interactions'],
 ['apple','Apple-style Motion','beingmayy','7661728180885097749',46.47,'Minimal typography'],
 ['gojek','Gojek','geryindrajaya','7723238658224049460',27.53,'Brand animation']
].map(([key,title,user,id,end,tag])=>({
 title,src:'/examples/'+key,platform:'TikTok',start:0,end,tag,
 url:'https://www.tiktok.com/@'+user+'/video/'+id,creator:'@'+user
}))

const esc=str=>String(str??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const count=(n,noun)=>n+' '+noun+(n===1?'':'s')
const stamp=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0')
let state,view='home',current='',previous='home',timer,toastTimer,shown=[],pool=[],fav=new Set(JSON.parse(localStorage.motionShelf||'[]')),revision=0
function notify(text){
 const t=$('#toast');(document.querySelector('dialog[open]')||document.body).append(t)
 t.textContent=text;t.hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.hidden=true,4200)
}
async function api(url,body,ext){
 const r=await fetch(url,body===undefined?{}:{method:'POST',headers:{'X-Motion':state.token,...(ext?{'X-Ext':ext}:{'Content-Type':'application/json'})},body:ext?body:JSON.stringify(body)})
 if(r.status===403)throw Error('The server restarted. Refresh the page.')
 const data=await r.json()
 if(!r.ok)throw Error(data.error||'The request failed.')
 return data
}
window.addEventListener('unhandledrejection',e=>notify(e.reason.message||'Lost connection to MotionShelf.'))
function mark(src){
 fav.has(src)?fav.delete(src):fav.add(src)
 localStorage.motionShelf=JSON.stringify([...fav])
 $$('.bookmark,.save').forEach(b=>{if(b.dataset.src===src){b.classList.toggle('marked',fav.has(src));b.setAttribute('aria-pressed',fav.has(src))}})
 if(view==='favorites')cards(pool.filter(c=>fav.has(c.src)))
}
function detail(c){
 const d=$('#modal')
 $('#detail').innerHTML='<video autoplay loop muted playsinline controls src="'+c.src+'.mp4"></video><article><div class="meta">'+esc(c.creator||c.platform)+' · '+stamp(c.start)+' – '+stamp(c.end)+'</div><h2>'+esc(c.title)+'</h2><p>'+esc(c.tag)+(c.peak!=null?' · Peak match at '+c.peak.toFixed(1)+'s':'')+'</p><div class="row"><a class="primary" download="MotionShelf-'+esc(c.title)+'-'+(c.number||1)+'.mp4" href="'+c.src+'.mp4">Download clip</a><button class="outline save '+(fav.has(c.src)?'marked':'')+'" data-src="'+c.src+'" aria-label="Favorite">'+icon('bookmark')+'</button></div><div class="row"><a class="outline" download href="'+c.src+'.jpg">Save frame</a>'+(c.url?'<a class="outline" target="_blank" rel="noopener noreferrer" href="'+esc(c.url)+'">Source '+icon('arrow')+'</a>':'')+'</div></article>'
 const v=$('#detail video')
 if(c.curve?.length){
  const chart=document.createElement('div')
  chart.className='chart'
  const values=c.curve.map(pair=>pair[1]),min=Math.min(...values),max=Math.max(...values)
  const bars=c.curve.map(([t,s])=>'<i class="'+(s===max?'best':'')+'" style="height:'+Math.round(16+84*(s-min)/Math.max(.001,max-min))+'%"></i>').join('')
  chart.innerHTML='<small>Visual similarity over time</small><div class="bars">'+bars+'</div><button class="jump">'+icon('focus')+' Play best match</button>'
  $('#detail article p').after(chart)
  chart.querySelector('button').onclick=()=>{v.currentTime=Math.max(0,c.peak-c.start-1.15);v.play().catch(()=>{})}
  const saveFrame=$('#detail a[href$=".jpg"]')
  saveFrame.textContent='Save current frame'
  saveFrame.onclick=e=>{
   e.preventDefault()
   if(!v.videoWidth)return notify('Wait for the video to load.')
   const frame=document.createElement('canvas')
   frame.width=v.videoWidth;frame.height=v.videoHeight
   frame.getContext('2d').drawImage(v,0,0)
   const a=document.createElement('a')
   a.download='MotionShelf-'+(c.start+v.currentTime).toFixed(2)+'s.png'
   a.href=frame.toDataURL('image/png');a.click()
  }
 }
 $('.save').onclick=()=>mark(c.src)
 d.showModal()
}
$('#modal').onclose=()=>$('#detail').replaceChildren()
$$('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close())
$$('dialog').forEach(d=>d.onclick=e=>{if(e.target===d)d.close()})
function cards(list,empty='No clips yet. Start a search or import videos.'){
 shown=list
 const grid=$('#grid')
 const seen=new Set($$('.bookmark').map(b=>b.dataset.src))
 grid.classList.toggle('inspiration',view==='home')
 grid.innerHTML=list.map((c,i)=>'<article class="card"><button class="poster" data-i="'+i+'" aria-label="Play '+esc(c.title)+'"><img loading="lazy" alt="" src="'+c.src+'.jpg"><span class="play">'+icon('play')+'</span><span class="duration">'+stamp(Math.max(1,Math.round(c.end-c.start)))+'</span></button><button class="bookmark '+(fav.has(c.src)?'marked':'')+'" aria-label="Favorite '+esc(c.title)+'" aria-pressed="'+fav.has(c.src)+'" data-src="'+c.src+'">'+icon('bookmark')+'</button><h3>'+esc(c.title)+'</h3><div class="meta">'+(['Instagram','TikTok'].includes(c.platform)?icon(c.platform.toLowerCase()):'')+(c.number?'Scene '+c.number+' · '+stamp(c.start)+' · ':'')+esc(c.tag)+'</div></article>').join('')||'<p class="empty">'+esc(empty)+'</p>'
 $$('.poster').forEach(b=>{
  const c=list[b.dataset.i]
  const card=b.closest('.card')
  const missing=c.creator&&state.previews&&!state.previews.includes(c.src.split('/').pop())
  if(missing){
   b.dataset.preview='remote'
   b.setAttribute('aria-label','Open '+c.title+' on TikTok')
   b.innerHTML='<strong>'+esc(c.title)+'</strong><span>TikTok '+icon('arrow')+'</span>'
   b.onclick=()=>window.open(c.url,'_blank','noopener,noreferrer')
   return
  }
  if(!seen.has(c.src)){
   card.style.setProperty('--delay',Math.min(+b.dataset.i,7)*58+'ms')
   card.classList.add('appear')
  }
  b.onclick=()=>{b.onmouseleave();detail(c)}
  b.onmouseenter=()=>{
   if(calm.matches||!matchMedia('(hover:hover)').matches||b.querySelector('video'))return
   const v=document.createElement('video');v.muted=true;v.loop=true;v.playsInline=true;v.src=c.src+'.mp4';v.onplaying=()=>{v.classList.add('show');b.classList.add('playing')}
   v.ontimeupdate=()=>{if(v.duration)b.style.setProperty('--play',(v.currentTime/v.duration).toFixed(4))};b.append(v);v.play().catch(()=>{})
  }
  b.onmouseleave=()=>{const v=b.querySelector('video');if(v){v.pause();v.remove();b.classList.remove('playing');b.style.removeProperty('--play')}}
 })
 $$('.bookmark').forEach(b=>b.onclick=()=>mark(b.dataset.src))
}
function heading(title,desc,actions=''){
 $('#heading').textContent=title;$('#desc').textContent=desc;$('#actions').innerHTML=actions
}
function folder(id=''){return api('/folder',{id})}
const folderBtn='<button class="outline" id="folder">'+icon('folder')+'Open folder</button>'
function filters(job){
 const platforms=[...new Set(pool.map(c=>c.platform))]
 $('#extra').innerHTML='<div class="smallbar">'+(job?'':'<input id="localq" placeholder="Describe a scene in your library…" aria-label="Search library"><button id="rerank" class="primary">Search library</button>')+'<label class="select sort"><select id="platform" aria-label="Filter platform"><option value="">All sources</option>'+platforms.map(x=>'<option>'+esc(x)+'</option>').join('')+'</select>'+icon('down')+'</label>'+(job?'<label class="select sort"><select id="order" aria-label="Sort by"><option value="score">Most relevant</option><option value="motion">Most motion</option><option value="rise">Shape emerging</option><option value="time">Video order</option></select>'+icon('down')+'</label>':'')+'</div>'
 $('#platform').onchange=filtered
 if(job)$('#order').onchange=filtered
 else{
  $('#rerank').onclick=async()=>{
   const q=$('#localq').value.trim(),r=revision
   const btn=$('#rerank');btn.disabled=true;btn.textContent='Searching…'
   try{const results=await(q?api('/rank',{query:q}):api('/all'));if(r===revision){pool=results;filtered()}}
   finally{btn.disabled=false;btn.textContent='Search library'}
  }
  $('#localq').onkeydown=e=>{if(e.key==='Enter')$('#rerank').click()}
 }
}
function filtered(){
 const p=$('#platform')?.value,order=$('#order')?.value
 let list=pool.filter(c=>!p||p===c.platform)
 if(order&&order!=='time')list.sort((a,b)=>b[order]-a[order])
 cards(list)
}
async function refreshJob(id,rev){
 const j=await api('/job/'+id)
 if(rev!==revision)return
 const busy=j.state==='running'
 const focus=j.topic?' · Visual focus “'+j.topic+'”':''
 heading(j.query,count(j.clips.length,'clip')+' from '+count(new Set(j.clips.map(c=>c.video)).size,'video')+focus,folderBtn)
 $('#folder').onclick=()=>folder(id)
 const block=$('#progress');block.hidden=false;block.classList.toggle('busy',busy)
 block.innerHTML='<div class="info"><strong>'+esc(j.message)+'</strong>'+(busy?'<button id="stop">Stop</button>':'')+'</div><div class="track"><div style="width:'+100*j.done/j.target+'%"></div></div><p>'+count(j.attempts,'candidate')+' · '+j.downloaded+' '+(j.kind==='search'?'downloaded':'received')+' · '+j.done+' of '+j.target+' analyzed · '+(j.hidden||0)+' filtered out</p>'+(j.errors.length?'<details><summary>'+count(j.errors.length,'candidate')+' skipped</summary>'+j.errors.map(e=>'<p>'+esc(e.platform)+' · '+esc(e.message)+(e.url?' <a href="'+esc(e.url)+'" rel="noopener" target="_blank">View source</a>':'')+'</p>').join('')+'</details>':'')
 if(busy)$('#stop').onclick=async()=>{await api('/cancel',{id});$('#stop').textContent='Stopping…'}
 if(pool.length!==j.clips.length||!$('#platform')||(!busy&&!pool.length)){
  const last=$('#platform')?.value,order=$('#order')?.value
  pool=j.clips;filters(true)
  if(last)$('#platform').value=last
  if(order)$('#order').value=order
  if(pool.length)filtered();else cards([],busy?'Clips will appear here as they become available.':'No clips matched your style references. Try different keywords.')
 }
 if(busy)timer=setTimeout(()=>refreshJob(id,rev),1600)
}
async function show(name,id){
 clearTimeout(timer)
 const rev=++revision
 if(view!=='job')previous=view
 view=name;current=id;pool=[]
 $('#extra').innerHTML='';$('#grid').innerHTML='';$('#progress').hidden=true
 $('#hero').hidden=name!=='home';$('#subnav').hidden=name!=='job'
 $$('nav button').forEach(b=>b.classList.toggle('active',b.dataset.view===(name==='job'?'library':name)))
 window.scrollTo(0,0)
 state=await api('/state')
 if(rev!==revision)return
 if(!state.ready)$('#status').textContent='Models unavailable'
 if(name==='job')return refreshJob(id,rev)
 if(name==='home'){
  heading('Style references','These four videos guide your results. MotionShelf filters out tutorials and editing walkthroughs.',state.active?'<button class="accent" id="resume">View progress '+icon('arrow')+'</button>':'')
  if(state.active)$('#resume').onclick=()=>show('job',state.active)
  cards(examples);return
 }
 const list=await api('/all');if(rev!==revision)return
 pool=list
 if(name==='favorites'){
  pool=examples.concat(list)
  heading('Favorites','Clips you bookmarked in this browser.')
  cards(pool.filter(c=>fav.has(c.src)),'Select the bookmark on a clip to add it to your favorites.')
 }else{
  heading('Library',count(list.length,'saved clip')+' · '+count(state.jobs.length,'session'),folderBtn+(state.jobs.length?'<label class="select sort"><select id="history" aria-label="Session history"><option value="">Session history</option>'+state.jobs.map(j=>'<option value="'+j.id+'">'+esc(j.query)+' · '+count(j.count,'clip')+' · '+new Date(j.created*1000).toLocaleString('en-US')+'</option>').join('')+'</select>'+icon('down')+'</label>':''))
  $('#folder').onclick=()=>folder()
  if($('#history'))$('#history').onchange=e=>{if(e.target.value)show('job',e.target.value)}
  filters(false);filtered()
 }
}
async function start(kind,data={}){
 const q=$('#q').value.trim()
 const platforms=$$('.platform.selected').map(b=>b.dataset.site)
 $('#go').disabled=true
 try{
  const res=await api('/start',{kind,query:q,platforms,target:+$('#limit').value,focus:$('#focus').value,...data})
  $('#upload').close()
  await show('job',res.id)
 }finally{$('#go').disabled=false}
}
$('#search').onsubmit=e=>{e.preventDefault();start('search')}
$$('.platform').forEach(b=>b.onclick=()=>{
 if(b.classList.contains('selected')&&$$('.selected').length===1)return notify('Select at least one platform.')
 b.setAttribute('aria-pressed',b.classList.toggle('selected'))
})
$('#focusbtn').onclick=()=>{const a=$('#focusarea');a.hidden=!a.hidden;if(!a.hidden)$('#focus').focus()}
$('#focus').oninput=e=>$('#focusbtn span').textContent=e.target.value.trim()||'Auto focus'
$$('#ideas button').forEach(b=>b.onclick=()=>{$('#q').value=b.textContent;$('#q').focus()})
$('#brand').onclick=()=>show('home')
$('#status').onclick=()=>$('#about').showModal()
$('#quit').onclick=async()=>{
 await api('/shutdown',{})
 clearTimeout(timer)
 $('#about').innerHTML='<h2>MotionShelf has stopped</h2><p>You can close this tab. Use the Launch shortcut to reopen MotionShelf.</p>'
 $('#about').onkeydown=e=>e.preventDefault()
 $('#about').onclick=null
}
$$('nav button').forEach(b=>b.onclick=()=>show(b.dataset.view))
$('#back').onclick=()=>show(previous)
$('#import').onclick=()=>{$('#importquery').value=$('#q').value;$('#upload').showModal()}
$('#imports').onsubmit=async e=>{
 e.preventDefault()
 const btn=$('#importgo'),before=btn.innerHTML,items=[...$('#files').files],files=[]
 if(items.length>50)return notify('Choose up to 50 videos.')
 btn.disabled=true
 try{
  for(const f of items){
   btn.textContent='Importing '+(files.length+1)+' / '+items.length
   const {id}=await api('/upload',f,f.name.split('.').pop().toLowerCase());files.push({id,title:f.name})
  }
  await start('import',{query:$('#importquery').value,files,links:$('#links').value,focus:''})
  $('#imports').reset()
 }finally{btn.innerHTML=before;btn.disabled=false}
}
show('home')
