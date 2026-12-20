export const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
export const fmt=x=>Array.isArray(x)?x.map(fmt).join(', '):typeof x==='number'?String(+x.toFixed(4)):typeof x==='boolean'?x?'True':'False':esc(x)
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('')
const same=(a,b)=>String(a)===String(b)
const has=(a,b)=>a?.some(v=>same(v,b))
const cell=(s='',c='')=>`<div class="cell ${c}">${s}</div>`
const board=(n,s,cls='')=>`<div class="grid ${cls}" style="--n:${n}">${s}</div>`
const cap=s=>`<div class="caption">${s}</div>`
function game(id,t){
 let b=t.board
 const move=(m,label,cls='')=>{
  const j=t.legal.findIndex(x=>same(x,m))
  return `<button class="cell ${cls}" aria-label="Position ${m}" ${j<0?'disabled':'data-move="'+j+'"'}>${label}</button>`
 }
 if(id===10)return '<div class="nim">'+b.map((n,i)=>`<div>Pile ${'ABC'[i]} · ${n} left <section>${seq(n,j=>move([i,j+1],'−'+(j+1)))}</section></div>`).join('')+'</div>'+cap('Choose the amount to remove from a single pile.')
 if(id===30)return board(8,cell(b[13],'store')+seq(6,j=>cell(b[12-j]))+cell(b[6],'store right')+seq(6,j=>move(j,b[j])),'mancala')+cap('Computer above · Your pits below · Your store on the right')
 if(id===17)return board(7,b.flat().map((v,j)=>move(j%7,'',v?'disc player'+v:'disc')).join(''),'connect')
 if(id===19)return board(8,b.flat().map((v,j)=>move([j>>3,j%8],v?'':has(t.legal,[j>>3,j%8])?'·':'',v===1?'black':v?'white':'')).join(''),'flip')
 return board(3,b.flat().map((v,j)=>move(id===9?[Math.floor(j/3),j%3]:j,v==='X'||v===1?'×':v==='O'||v===-1?'○':'',v==='O'||v===-1?'pink':'')).join(''),'xo')
}

function map(id,t,k){
 let f=t.frames[k], marks={},marksAt=(points,s,c)=>points?.forEach(p=>marks[p]=[s,c])
 let note='',g=t.grid,n=g[0].length
 if(id===21){
   marksAt(t.frames.slice(0,k),'•','trail')
   t.stops.forEach((p,i)=>marks[p]=[i||'D','gold'])
   if(f)marks[f]=['🚚','active']
   note='D · Depot　 Numbers · Delivery stops'
 }
 if(f&&id===22){
   marksAt(f[1],'✓','seen')
   marksAt(t.world.pits,'◉','danger')
   if(f[4])marks[t.world.wumpus]=['👾','danger']
   if(!f[3])marks[t.world.gold]=['♦','gold']
   marks[f[0]]=['🔦','active']
   note=(Object.keys(f[2]).filter(x=>f[2][x]).join(' · ')||'No signal')+'　 ✓ Safe · ◉ Pit'
 }
 if(f&&id===27){
   f[1].forEach(([y,x])=>marks[[y,x]]=['▣',g[y][x]==='T'?'active':'gold'])
   marks[f[0]]=['●','active']
   note='● Player　 ▣ Crate　 ◎ Target'
 }
 if(f&&id===28){
   marks[t.goal]=['E','active']
   marksAt(f[2],'🔑','gold')
   marksAt(f[1],'◆','danger')
   marks[f[0]]=[has(f[1],f[0])?'✕':'●','active']
   note='◆ Guard　 ● Player　 E Exit　 '+f[2].length+' keys left'
 }
 if(f&&id===31){
   f[0].forEach((p,j)=>marks[p]=['',j===f[0].length-1?'snakeTail':'trail'])
   marks[f[0][0]]=['••','active']
   if(f[1])marks[f[1]]=['●','danger']
   const filled=f[0].length,done=k===t.frames.length-1&&!t.more
   const outcome=filled===n*n?'🏆 كسبت! كل البلاطات اتملت':'انتهت اللعبة · الرأس محاصر ومفيش حركة متاحة'
   note=`<div class="snakeStatus" dir="rtl">${done?'<strong>'+outcome+'</strong>':''} البلاطات المشغولة ${filled} من ${n*n}<meter max="${n*n}" value="${filled}"></meter></div>`
 }
 return board(n,g.map((row,y)=>[...row].map((v,x)=>{
    const z=marks[[y,x]]
    if(z&&(!['E','S','W','M'].includes(v)||z[1]==='active'))return cell(...z)
    return cell('SEMWC'.includes(v)?v:v==='T'?'◎':'',v==='#'?'wall':v==='W'?'water':v==='M'?'mud':'')
 }).join('')).join(''),'map')+cap(note)
}

function network(id,t,k){
 const names=Object.keys(t.nodes),xs=names.map(n=>t.nodes[n][0]),ys=names.map(n=>t.nodes[n][1])
 const scale=(x,v,len)=>45+(x-Math.min(...v))*len/(Math.max(...v)-Math.min(...v)||1)
 const pos=Object.fromEntries(names.map((n,j)=>[n,[scale(xs[j],xs,690),scale(ys[j],ys,330)]]))
 const current=t.frames[k],offset=t.visits?.length||0
 const path=id===2?t.path:t.frames.slice(offset,k+1)
 const visited=t.visits?.slice(0,k+1)||[]
 const newlyAdded=k<offset?t.rows[k][5]:[]
 const info=id===2?"▲ MAX　 ▼ MIN　 /　 "+fmt(t.rows[k]?.[2]):k<offset?'Expand '+esc(current)+'　 ·　 Added '+(fmt(newlyAdded)||'—'):fmt(path.join(' → ')||'No path')
 const lines=t.edges.map(([a,b,c])=>{
   const on=path.some((s,i)=>i&&((s===a&&path[i-1]===b)||(s===b&&path[i-1]===a)))
   return `<path d="M${pos[a]}L${pos[b]}" stroke="${on?'#85efbc':'#445873'}" stroke-width="${on?5:2}"><title>${esc(a)} — ${esc(b)} ${fmt(c)}</title></path>`
 }).join('')
 return `<svg viewBox="0 0 780 420">${lines}${names.map(n=>{
  const [x,y]=pos[n],on=path.includes(n),r=id===2?16:8
  const role=t.types?.[n],up=role==='MAX'
  const shape=id!==2?'circle r="8"':role==='LEAF'?'rect x="-15" y="-14" width="30" height="28" rx="4"':up?'polygon points="0,-26 -23,16 23,16"':'polygon points="0,26 -23,-16 23,-16"'
  return `<g transform="translate(${x},${y})"><title>${role||''} ${esc(n)}</title><${shape} stroke="${n===current?'white':'#12223b'}" stroke-width="3" fill="${n===current?'#ffbb5e':on?'#85efbc':newlyAdded?.includes(n)?'#e0b5ff':visited.includes(n)?'#70bdfd':'#829fc4'}"/><text y="${id===2?(up?9:role==="MIN"?0:5):-13}" text-anchor="${id===2?'middle':x<75?'start':x>700?'end':'middle'}" fill="${id===2?'#142035':'white'}" font-size="13" font-weight="600">${id===2?fmt(t.labels[n]??'–'):esc(n)}</text></g>`
 }).join('')}</svg>`+cap(info)
}

function chart(t,k){
 let data=t.series.map((x,j)=>[j,x])
 if(t.curve?.length&&t.points.length===t.series.length)data=t.curve
 if(!data.length)return ''
 let ys=data.map(p=>p[1]),min=Math.min(...ys),max=Math.max(...ys)
 const x=v=>48+604*(v-data[0][0])/(data.at(-1)[0]-data[0][0]||1),y=v=>206-174*(v-min)/(max-min||1)
 const pos=p=>x(p[0])+','+y(p[1])
 const j=Math.min(k,data.length-1)
 const p=data===t.curve?[t.points[k]?.[0]??t.stats.position[0],t.series[k]]:data[j]
 return `<svg viewBox="0 0 690 240"><defs><linearGradient id="glow" x2="0" y2="1"><stop stop-color="#64edbd" stop-opacity=".35"/><stop offset="1" stop-color="#64edbd" stop-opacity="0"/></linearGradient></defs>
 ${seq(5,j=>`<path d="M48 ${32+j*43.5}h604" stroke="#374866"/><text x="40" y="${36+j*43.5}" text-anchor="end" fill="#acc1d7" font-size="11">${+(max-j*(max-min)/4).toFixed(1)}</text>`)}
 <path d="M${data.map(pos).join('L')} L652 212H48Z" fill="url(#glow)"/><polyline fill="none" stroke="#78eab7" stroke-width="3" points="${data.map(pos).join(' ')}"/>
 <circle cx="${x(p[0])}" cy="${y(p[1])}" r="7" fill="#ffbf68" stroke="white" stroke-width="2"/></svg>`+cap((data===t.curve?'x':'Iteration')+' '+fmt(p[0])+'　 ·　 Value '+fmt(p[1]))
}

export function view(id,t,k){
 const f=t.frames?.[k]
 if(t.board)return game(id,t)
 if(t.grid)return map(id,t,k)
 if(t.nodes)return network(id,t,k)
 if(id===15)return board(3,f.map(v=>cell(v||'',v?'active':'')).join(''),'xo')+cap(fmt(t.rows[k-1]?.[1]||'Start'))
 if(id===7)return f?'<div class="jugs">'+t.caps.map((v,i)=>`<div style="height:${120+v*10}px"><i style="height:${100*f[0][i]/v}%"></i><b>${f[0][i]} / ${v}</b></div>`).join('')+'</div>'+cap(fmt(f[1])):cap('No path to this volume.')
 if(t.votes)return '<div class="votes">'+Object.entries(t.votes).map(([name,n])=>`<div>${esc(name)} <b>${n} / ${t.stats.neighbors}</b><meter min="0" max="${t.stats.neighbors}" value="${n}"></meter></div>`).join('')+'</div>'+cap('Share of nearest-neighbor votes · ties favor the closest tied class')
 if(id===29)return '<div class="schedule"><b></b>'+t.rooms.map(x=>'<b>'+esc(x)+'</b>').join('')+t.slots.map(s=>'<b>'+s+'</b>'+t.rooms.map(r=>{let a=t.rows.filter(row=>row[0]===s&&row[1]===r);return cell(a.map(row=>esc(row[2])).join(' / '),a.length>1?'danger':a.length?'active':'')}).join('')).join('')+'</div>'
 if(t.series)return (t.target?cap('Target · '+esc(t.target)):'')+chart(t,k)
 if(id===13)return cap(esc(t.title))+'<div class="chips">'+t.rows.map(r=>'<b>'+esc(r[2])+'</b>').join('')+'</div>'+cap('Open the proof in the results below.')
 if(id===3||id===23)return '<div class="chips">'+t.rows.slice(0,64).map(r=>`<b class="${id===3&&r.at(-1)?'danger':''}">${r.slice(0,id===3?-3:undefined).map((v,j)=>esc(t.columns[j])+' '+(v?'✓':'×')).join('　')}</b>`).join('')+'</div>'+cap(id===3?'Assignments · counterexamples in red · up to 64 shown':'✓ True　 × False')
 return cap(esc(t.title))+'<div class="chips">'+t.rows.filter(r=>!r[2]?.length).map(r=>'<b>'+esc(r[1])+'</b>').join('')+'</div>'
}
