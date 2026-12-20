import {terrain,crossing,chess} from './scenes.js'
import {report} from './reports.js'
import {guide} from './guide.js'
import {themes,cover} from './art.js'
import {esc,fmt,view} from './views.js'
const $=s=>document.querySelector(s)
const main=$('main'), id=Number(location.pathname.split('/')[2])
const number=i=>String(i).padStart(2,'0')
const label=x=>esc(x).replaceAll('_',' ').replace(/^./,s=>s.toUpperCase())
const saved=new Set(JSON.parse(localStorage.atlasSaved||'[]'))
const star=i=>`<button class="save" aria-label="Save project ${i}" aria-pressed="${saved.has(i)}" data-save="${i}">${saved.has(i)?'★':'☆'}</button>`
const url=i=>'/lab/'+i+'/'
const list=await fetch('/api/projects').then(r=>r.json()).catch(()=>[])
if(!list.length)main.textContent='Cannot reach the server. Reload to retry.'
else if(id)lab(list.find(p=>p.id===id))
else library()

function library(){
 const onlySaved=location.search.includes('saved=1')
 let cat='All'
 const tabs=['All',...Object.keys(themes)]
 const orbit=Array.from({length:21},(_,i)=>`<ellipse cx="210" cy="135" rx="${18+i*6}" ry="110" transform="rotate(${i*7} 210 135)" stroke="url(#ring)" fill="none" stroke-width="1.6"/>`).join('')
 main.innerHTML=`<section class="hero"><div><small>INTERACTIVE LIBRARY　 /　 01 — 33</small>
 <h1>${onlySaved?'Saved labs':'Explore AI in motion.'}</h1><p>Trace a search, train a model or take on an AI opponent.</p>
 <a href="${url(1+Math.floor(Math.random()*33))}" class="primary">Surprise me　↗</a></div>
 <svg viewBox="0 0 420 270" aria-hidden="true"><defs><linearGradient id="ring"><stop stop-color="#9dfeca"/><stop offset="1" stop-color="#9c92ff"/></linearGradient></defs>
 <g class="spin">${orbit}</g><ellipse cx="210" cy="135" rx="198" ry="53" transform="rotate(-19 210 135)" fill="none" stroke="#dddfff" stroke-width="1.5"/>
 <circle cx="376" cy="48" r="11" fill="#fabc65"/><circle cx="64" cy="219" r="7" fill="#9dffd1"/></svg></section>
 <div class="browse"><h2>Projects <span id="count"></span></h2><input type="search" id="find" placeholder="Search by name, topic or number" aria-label="Search projects"></div>
 <div class="tabs">${tabs.map(c=>`<button>${c}</button>`).join('')}</div><div class="cards"></div>`
 function show(){
  const q=$('#find').value.toLowerCase().trim()
  const matches=list.filter(p=>(!onlySaved||saved.has(p.id))&&(cat==='All'||cat===p.category)&&
    [number(p.id),p.title,p.category,p.description,...Object.values(p.inputs)].join(' ').toLowerCase().includes(q))
  $('#count').textContent=matches.length
  document.querySelectorAll('.tabs button').forEach(el=>el.setAttribute('aria-pressed',el.textContent===cat))
  $('.cards').innerHTML=matches.map(p=>`<article style="--ink:${themes[p.category][0]}"><a href="${url(p.id)}">${cover(p)}
    <div class="copy"><small>${number(p.id)}　 /　 ${p.category}</small><h3>${esc(p.title)} <span>↗</span></h3><p>${esc(p.description)}</p></div></a>${star(p.id)}</article>`).join('')||'<p>No projects here yet. Try a different search or save a project from the library.</p>'
 }
 $('.tabs').onclick=e=>{if(e.target.matches('button')){cat=e.target.textContent;show()}}
 $('.cards').onclick=e=>{
   const i=+e.target.dataset.save
   if(!i)return
   if(saved.has(i))saved.delete(i);else saved.add(i)
   localStorage.atlasSaved=JSON.stringify([...saved]);show()
 }
 $('#find').oninput=show
 show()
}

function field([key,s]){
 const name=`name="${key}"`
 let html
 if(Array.isArray(s)&&typeof s[0]==='number'){
  html=`<input type="number" required ${name} value="${s[0]}" min="${s[1]}" max="${s[2]}" step="${id===26?1:s[3]||1}">`
 }else if(Array.isArray(s)){
  return `<fieldset><legend>Symptoms</legend>${s.map(v=>`<label><input type="checkbox" ${name} value="${v}" ${['fever','cough','body_aches'].includes(v)?'checked':''}> ${label(v)}</label>`).join('')}</fieldset>`
 }else if(s.startsWith('=')){
  html=key==='message'?`<textarea required ${name} maxlength="500">${esc(s.slice(1))}</textarea>`:`<input ${name} value="${esc(s.slice(1))}" maxlength="${id===11?30:60}" ${key==='custom_tiles'?'placeholder="e.g. 1 2 3 4 5 6 7 0 8"':'required'}>`
 }else html=`<select ${name}>${s.split('|').map(v=>`<option value="${esc(v)}">${label(v)}</option>`).join('')}</select>`
 const units={budget:"Budget (EGP)",hours:"Total activity hours",study_hours:"Study hours",attendance:"Attendance (%)",assignments:"Assignments (%)",neighbors:"Nearest examples (K)",message:"Sample SMS · English"}
 return `<label>${units[key]||label(key)}${html}</label>`
}
function table(cols,rows,mark=false){
 if(!rows.length)return '<p>Nothing to display for this run.</p>'
 return `<div class="scroll"><table><thead><tr>${cols.map(c=>`<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr class="${mark&&row.at(-1)?'exception':''}">${row.map(v=>`<td>${fmt(v)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
}
function download(t){
 const lines=[t.columns,...t.rows].map(row=>row.map(v=>{
   let s=String(v??'')
   if(typeof v==='string'&&/^\s*[=+@-]/.test(s))s="'"+s
   return '"'+s.replaceAll('"','""')+'"'
 }).join(',')).join('\r\n')
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob(['\uFEFF'+lines],{type:'text/csv'}))
 link.download='atlas-'+number(id)+'.csv';link.click()
 setTimeout(()=>URL.revokeObjectURL(link.href),2000)
}

function lab(p){
 const game=p.category==='Games'
 document.title=p.title+' · Atlas'
 main.style.setProperty('--ink',themes[p.category][0])
 main.innerHTML=`<section class="crumb"><a href="/">← Library</a><span><a href="${url(id===1?33:id-1)}">‹ Prev</a>　<a href="${url(id%33+1)}">Next ›</a></span></section>
 <div class="intro">${cover(p)}<div><small>${number(id)}　 /　 ${p.category}</small><h1>${esc(p.title)}</h1><p>${esc(p.description)}</p></div></div>
 <section class="workspace"><form><div class="row"><h3>${game?'Match setup':'Parameters'}</h3><button type="reset">Reset</button></div>
 ${Object.entries(p.inputs).map(field).join('')}
 <button class="primary">${game?'New game':({25:'Estimate grade',26:'Test profile',32:'Plan itinerary',33:'Analyze SMS'}[id]||'Run experiment')}　▶</button>
 ${p.inputs.seed?'<button type="button" id="dice">Shuffle seed ⚄</button>':''}
 <div role="alert"></div>
 <details lang="ar" dir="rtl"><summary>شرح وتجربة بالعربي</summary>
 <p>${esc(guide[id][0])}</p><button type="button" id="guided">${game?'ابدأ مباراة بالإعدادات دي':'جرّب وقارن'}</button></details></form><div class="output"><div id="report"></div><div id="history"></div></div></section>`
 const form=$('form'),out=$('#report')
 let t,inputs,busy=false,undo=[],history=[],timer,k=0,speed=id===31?4:1
 function pause(){document.querySelectorAll('.voyage *').forEach(el=>el.style.animationPlayState='paused');clearTimeout(timer);timer=null;if($('#play'))$('#play').textContent='▶'}
 function render(){
   pause()
   let len=t.frames?.length||([4,11].includes(id)?t.series?.length:0)||0
   k=matchMedia('(prefers-reduced-motion: reduce)').matches&&len?len-1:0
   out.innerHTML=`<section class="panel"><div class="row"><h2>${esc([25,26,33].includes(id)?"KNN · "+t.title:t.title)}</h2>${game?'<button id="undo" '+(undo.length?'':'disabled')+'>↶ Undo</button>':'<small>RESULT</small>'}</div>
   <div class="stats">${Object.entries(t.stats).map(([name,v])=>`<div>${label(name)}<b>${fmt(v)}</b></div>`).join('')}</div>
   <div class="stage"><div id="scene"></div>
   ${len>1?`<div class="player"><button id="prev" aria-label="Previous">‹</button><button id="play" aria-label="Play or pause">▶</button><button id="next" aria-label="Next">›</button><input aria-label="Step" type="range" min="0" max="${len-1}"><output></output><select aria-label="Speed">${(id===31?[.5,1,2,4,8,16,32]:[.5,1,2,4]).map(v=>`<option value="${v}" ${v===speed?'selected':''}>${v}×</option>`).join('')}</select></div>`:''}</div>
   ${([26,33].includes(id)?[]:t.notes||[]).map(s=>`<p>${fmt(s)}</p>`).join('')}</section>
   ${t.columns.length?`<section class="panel"><div class="row"><h3>${game?'Move log':id===13?'Proofs':t.votes?'Nearest examples':'Results'} · ${t.rows.length}</h3>${t.rows.length?'<button id="csv">Export CSV ↓</button>':''}</div>${table(t.columns,t.rows,id===3)}</section>`:''}`
   if($('#csv'))$('#csv').onclick=()=>download(t)
   if(game){
     $('#undo').onclick=()=>{if(!busy&&undo.length){t=undo.pop();render()}}
     $('#scene').onclick=e=>{const j=e.target.dataset.move;if(j!==undefined)run(t.legal[+j])}
   }
   const delay=()=>({6:290,8:2900,14:k<t.visits?.length?235:540,20:480,28:330,31:100}[id]||Math.max(65,Math.min(850,8500/len)))/speed
   // Fetch once per batch while the current moves are playing.
   let pending=null, advancing=false
   function preload(){
     if(!pending&&t.more){
       pending=fetch('/api/run/31',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token:t.more})})
         .then(async res=>{
            const data=await res.json()
            if(!res.ok)throw Error(data.detail)
            return data
         }).catch(error=>({error}))
     }
     return pending
   }
   const draw=()=>{
     const scene=$('#scene')
     if(id===6||id===14)scene.innerHTML=terrain(id,t,k,delay())
     else if(id===8&&len){
       scene.style.setProperty('--duration',delay()*.94+'ms')
       scene.innerHTML=crossing(t,k)
     }else if(id===20)scene.innerHTML=chess(t.frames[k])
     else if([25,26,32,33].includes(id)){
       scene.innerHTML=report(id,t)
       if($('#simulate'))$('#simulate').onclick=()=>{
         for(const [key,v] of Object.entries(t.simulated))form.elements[key].value=v
         form.requestSubmit()
       }
     }else if(id===7&&scene.querySelector('.jugs')&&t.frames.length){
       scene.querySelectorAll('.jugs i').forEach((el,i)=>{
         el.style.height=(100*t.frames[k][0][i]/t.caps[i])+'%'
         el.nextElementSibling.textContent=t.frames[k][0][i]+' / '+t.caps[i]
       })
       scene.querySelector('.caption').textContent=t.frames[k][1]
     }else scene.innerHTML=view(id,t,k)
     if(id===31){
       if(len-k<=24)preload()
       const [s]=t.frames[k],turn=t.rows[k][0]
       $('#report h2').textContent=k===len-1&&!t.more?t.title:'Navigating'
       const values=document.querySelectorAll('#report .stats b')
       ;[s.length-2,s.length,turn].forEach((v,i)=>values[i].textContent=v)
     }
     if(len>1){
       $('.player input').value=k
       $('output').textContent=id===31?'Turn '+t.rows[k][0]:(k+1)+' / '+len
     }
   }
   draw()
   if(len>1){
     const jump=n=>{pause();k=Math.max(0,Math.min(len-1,n));draw()}
     const tick=async()=>{
       if(id===31&&k===len-1&&t.more){
         if(advancing)return
         advancing=true
         const current=t
         try{
           const part=await preload()
           advancing=false
           if(current!==t)return
           if(part.error){pending=null;throw part.error}
           if(!timer||k!==len-1)return
           pending=null
           const skip=Math.max(0,len+part.frames.length-512)
           part.frames=t.frames.slice(skip).concat(part.frames)
           part.rows=t.rows.slice(skip).concat(part.rows)
           Object.assign(t,part)
           k-=skip
           len=t.frames.length
           $('.player input').max=len-1
           $('#report .scroll').outerHTML=table(t.columns,t.rows)
           $('#report .panel:nth-child(2) h3').textContent='Recent moves · '+len
           if(!timer)return
         }catch(e){pause();form.querySelector('[role=alert]').textContent=e.message;return}
       }
       if(k>=len-1){timer=null;$('#play').textContent='▶';return}
       $('#play').textContent='Ⅱ'
       timer=setTimeout(()=>{k++;draw();tick()},delay())
     }
     $('#prev').onclick=()=>jump(k-1)
     $('#next').onclick=()=>jump(k+1)
     $('#play').onclick=()=>{if(timer)return pause();if(k===len-1&&!t.more)jump(0);document.querySelectorAll('.voyage *').forEach(el=>el.style.animationPlayState='running');timer=-1;tick()}
     $('.player input').oninput=e=>jump(+e.target.value)
     $('.player select').onchange=e=>speed=+e.target.value
     if(!k)tick()
     if(id===31)$('#next').onclick=()=>{if(k===len-1&&t.more){pause();timer=-1;tick()}else jump(k+1)}
   }
   if(!game&&history.length>1)$('#history').innerHTML='<section class="panel"><h3>Compare recent runs</h3>'+table(['Inputs',...Object.keys(history[0].stats)],history.map(h=>[h.settings,...Object.keys(history[0].stats).map(name=>h.stats[name]??'—')]))+'</section>'
 }
 async function run(move){
   if(busy)return
   busy=true;pause();out.inert=true;form.inert=true
   form.querySelector('[role=alert]').textContent=''
   const data=new FormData(form),settings=Object.fromEntries(data)
   if(id===24)settings.symptoms=data.getAll('symptoms')
   const button=form.querySelector('.primary'),text=button.textContent
   button.textContent=game&&move!==undefined?'Thinking…':'Running…'
   try{
     const body=move===undefined?{inputs:settings}:{inputs,token:t.token,move}
     const res=await fetch('/api/run/'+id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
     if(!res.ok)throw Error((await res.json()).detail||'Check inputs')
     const next=await res.json()
     if(move===undefined){undo=[];inputs=settings}else undo.push(t)
     // Replay visited nodes first, then reconstruct the returned path.
     if(id===1||id===14){
       next.visits=id===1?next.rows.map(row=>row[1]):next.explored
       next.frames=[...next.visits,...next.frames]
     }
     if(id===28&&next.title==="No escape found"){
       next.notes=["اتكرّر نفس وضع اللاعب والحراس والمفاتيح. البحث الإضافي ما لقاش طريق آمن من الوضع ده. جرّب تغيير البذرة، مثلًا 3 مع الحجم 9 ومفتاحين وAlpha-Beta."]
     }
     if(id===31){
       next.notes=[settings.strategy==='Full board'?
          (+settings.size%2?'المقاس فردي، فاللعبة بتستخدم Safe A* وممكن الثعبان يتحاصر.':'المسار الدائري بيعدّي على كل البلاطات، والاختصارات بتحافظ على طريق مفتوح للذيل.') :
          'اللعبة مستمرة لحد ما الثعبان يتحاصر أو يملا اللوحة. جرّب Full board على مقاس زوجي عشان تتجنب الحصار.']
     }
     next.settings=settings
     next.capacity=+settings.battery
     t=next
     if(!game&&id!==31){
       history.unshift({stats:{result:t.title,...t.stats},settings:Object.entries(inputs).map(([n,v])=>n+' = '+v).join(' · ')})
       history.length=Math.min(history.length,6)
     }
     render()
   }catch(e){form.querySelector('[role=alert]').textContent=e.message+'. '+(t?'Previous result retained.':'')}
   finally{button.textContent=text;busy=false;out.inert=false;form.inert=false}
 }
 function sync(){
  const v=k=>form.elements.namedItem(k)?.value
  const conditional={depth_limit:v('algorithm')==='DLS',boat_capacity:v('puzzle')?.startsWith('Missionaries'),step:v('algorithm')!=='genetic',population:['single','multi'].includes(v('algorithm')),mutation_percent:['single','multi'].includes(v('algorithm'))}
  if(id===14){conditional.seed=v('maze')==='Random';$('#dice').hidden=!conditional.seed}
  if(id===15){conditional.shuffle=!v('custom_tiles');conditional.seed=conditional.shuffle;$('#dice').hidden=!conditional.shuffle}
  if(id===18)conditional.neighbors=v('opponent')==='KNN'
  if(id===9)conditional.depth=v('opponent')!=='Random'
  for(const [name,on] of Object.entries(conditional)){
    const el=form.elements.namedItem(name)
    if(el){el.parentElement.hidden=!on;el.disabled=!on}
  }
 }
 $('#guided').onclick=()=>{
  for(const [key,value] of Object.entries(guide[id][1])){
   if(Array.isArray(value))for(const el of form.elements[key])el.checked=value.includes(el.value)
   else form.elements[key].value=value
  }
  sync();form.requestSubmit()
 }
 form.oninput=sync
 form.onchange=sync
 form.onsubmit=e=>{e.preventDefault();run()}
 form.onreset=()=>setTimeout(()=>{sync();run()})
 if($('#dice'))$('#dice').onclick=()=>{form.elements.seed.value=1+Math.floor(Math.random()*99999);form.requestSubmit()}
 sync();run()
}
