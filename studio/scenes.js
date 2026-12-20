const same=(p,q)=>String(p)===String(q)
const includes=(list,p)=>list.some(q=>same(p,q))
export function terrain(id,t,k,ms){
 const room=id===6, g=t.grid,n=g[0].length,frame=t.frames[k]
 const offset=t.visits?.length||0
 const route=t.frames.slice(offset,k+1), exploring=k<offset
 const position=room?frame[0]:frame,prev=room?t.frames[k-1]?.[0]:t.frames[k-1]
 const objects=['chair','plant','desk','ottoman']
 const furniture=new Map()
 if(room)g.forEach((row,r)=>row.forEach((v,c)=>{
   if(v!=='#'||furniture.has([r,c]+'') )return
   if(row[c+1]==='#'){furniture.set([r,c]+'','sofa');furniture.set([r,c+1]+'','under')}
   else furniture.set([r,c]+'',objects[(r*7+c*3)%4])
 }))
 let cells=g.map((row,r)=>[...row].map((v,c)=>{
   const p=[r,c],passed=!room&&includes(route,p),seen=t.visits?.slice(0,k+1).some(q=>same(p,q))
   if(room){
     const item=furniture.get(p+'')
     return `<div class="floor">${item?`<i class="furn ${item}"></i>`:''}${includes(frame[1],p)?'<i class="dust"></i>':''}${!r&&!c?'<b class="dock">⚡</b>':''}</div>`
   }
   return `<div class="ground tile${v} ${passed?'walked':seen?'scanned':''}">${v==='E'?'🚩':v==='S'?'S':passed?'👣':seen?'·':''}</div>`
 }).join('')).join('')
 const move=position&&prev&&Math.abs(prev[0]-position[0])+Math.abs(prev[1]-position[1])===1&&!exploring
 const marker=position?`<div class="avatar ${room?'robo':exploring?'probe':'walker'}" style="left:${100*position[1]/n}%;top:${100*position[0]/g.length}%;--dx:${move?(prev[1]-position[1])*100:0}%;--dy:${move?(prev[0]-position[0])*100:0}%;--ms:${ms*.87}ms">${room?'':exploring?'':'🧑‍🌾'}</div>`:''
 return `<div class="land ${room?'living':'garden'}" style="--n:${n}">${cells}${marker}</div>`+
 (room?`<div class="power"><strong>⚡ ${frame[2]} / ${t.capacity}</strong><meter max="${t.capacity}" value="${frame[2]}"></meter>${frame[3]} · ${frame[1].length} left</div>`:
 `<div class="caption">${exploring?'Exploring '+(k+1)+' / '+offset:'Route · '+route.length}　 🌊 Water ×5　 🟫 Mud ×3　 👣 Visited</div>`)
}

export function crossing(t,k){
 const [state,action]=t.frames[k],prior=t.frames[k-1]?.[0]||state
 const side=s=>s[t.farmer?0:2]==='L'?0:1
 const from=side(prior),to=side(state)
 const pieces=s=>t.farmer?s.map(x=>Number(x==='R')):Array.from({length:6},(_,i)=>Number(i%3>=s[Math.floor(i/3)]))
 const before=pieces(prior),after=pieces(state),riders=after.map((v,i)=>v!==before[i]?i:-1).filter(i=>i>=0)
 const names=t.farmer?['👨‍🌾','🐺','🐐','🥬']:['🧑‍🌾','🧑‍🌾','🧑‍🌾','👹','👹','👹']
 const boat=s=>31+38*s
 const cargo=names.map((icon,i)=>{
   const slot=riders.indexOf(i),seat=(slot-(riders.length-1)/2)*5.4
   const bank=s=>6+81*s+(i%2)*7
   return `<span class="cargo ${slot>=0?'aboard':''}" style="--a:${bank(before[i])}%;--b:${bank(after[i])}%;--y:${34+Math.floor(i/2)*19}%;--c:${boat(from)+seat}%;--d:${boat(to)+seat}%">${icon}</span>`
 }).join('')
 return `<div class="voyage" style="--from:${boat(from)}%;--to:${boat(to)}%">
 <div class="shore west"></div><div class="shore east"></div>
 <div class="skiff"><svg viewBox="0 0 180 72"><path d="M3 12 Q90 42 177 12L152 52Q90 75 28 52Z" fill="#93452c" stroke="#582f23" stroke-width="4"/><path d="M8 15Q90 45 172 15" stroke="#ffd58a" stroke-width="9" fill="none"/><path d="M30 42Q90 62 150 42" stroke="#d28346" stroke-width="5" fill="none"/></svg></div>${cargo}</div><div class="caption">${t.farmer?'Farmer · Wolf · Goat · Cabbage':'🧑‍🌾 Missionaries　 👹 Cannibals'}　 /　 ${action}</div>`
}

export function chess(state){
 const n=state.length,bad=new Set()
 let pairs=0
 state.forEach((a,i)=>state.forEach((b,j)=>{
  if(j>i&&(a===b||Math.abs(a-b)===j-i)){bad.add(i);bad.add(j);pairs++}
 }))
 return `<div class="grid map queens" style="--n:${n}">${state.map((_,r)=>state.map((y,c)=>`<div class="cell ${(r+c)%2?'seen':''} ${y===r&&bad.has(c)?'danger':''}">${y===r?'♛':''}</div>`).join('')).join('')}</div><div dir="rtl" class="caption">عدد أزواج الملكات المتعارضة الآن　${pairs} <br> ${pairs?'الأحمر يوضح الملكات اللي بتهاجم بعض في صف أو قطر واحد.':'تم الحل، كل ملكة في مكان آمن.'}</div>`
}
