const $ = id => document.getElementById(id);
const icons = {
 flower:'M12 21C5 19 3 15 3 8Q10 10 12 19Q14 10 21 8C21 15 19 19 12 21M9 10Q8 6 12 2Q16 6 15 10',
 bars:'M4 20V12M11 20V4M18 20V8',curve:'M3 3V21H21M6 16L11 9L15 12L21 5',
 help:'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12M9 9a3 3 0 1 1 4 3q-1 0-1 2M12 17v.1',
 reset:'M4 5V11H10M4 11A8 8 0 1 1 6 18',shuffle:'M3 6H6C12 6 12 18 18 18H21M18 15L21 18L18 21M3 18H6Q8 18 10 15M14 9Q16 6 18 6H21M18 3L21 6L18 9',
 tune:'M3 6H7M11 6H21M3 12H14M18 12H21M3 18H6M10 18H21M7 4H11V8H7ZM14 10H18V14H14ZM6 16H10V20H6Z',
 layers:'M2 8L12 3L22 8L12 13ZM2 12L12 17L22 12M2 16L12 21L22 16',
 focus:'M3 9V4H8M16 4H21V9M21 15V20H16M8 20H3V15M15 12A3 3 0 1 1 9 12A3 3 0 1 1 15 12',
 play:'M6 4L20 12L6 20Z',expand:'M4 10V4H10M14 4H20V10M20 14V20H14M10 20H4V14',
 dots:'M4 17h.1M7 12h.1M12 16h.1M11 7h.1M15 10h.1M20 5h.1M19 15h.1',
 vote:'M4 5H20M4 12H15M4 19H10'
};
document.querySelectorAll('i').forEach(i=>i.innerHTML=`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${i.dataset.icon==='dots'?3.5:1.8}" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[i.dataset.icon]}"/></svg>`);
const colors=['#de457d','#e79516','#8053ca'], names=['Setosa','Versicolor','Virginica'];
const defaults=[5.9,3,4.8,1.8], features=['Sepal length','Sepal width','Petal length','Petal width'];
let lab, current, query, page=0, projection=2, dataset='Iris', metric='euclidean', timer, version=0;
function select(box,index){
 [...box.children].forEach((button,j)=>{
  button.classList.toggle('active',index===j);
  button.setAttribute('aria-pressed',index===j);
 });
}
function segment(box,fn){
 [...box.children].forEach((b,i)=>b.onclick=()=>{select(box,i);fn(i)});
 select(box,0);
}
function paint(i,value){
 const range=$('r'+i);
 range.value=value;
 range.style.setProperty('--fill',100*(range.value-range.min)/(range.max-range.min)+'%');
}
features.forEach((name,i)=>{
 const div=document.createElement('div');
 div.className='feature';
 div.innerHTML=`<div class="row"><label for="f${i}">${name}</label><input type="number" id="f${i}" min="0.1" max="100" step="0.1" required></div><input type="range" aria-label="${name} in cm" id="r${i}" min="0.1" max="${[9,5,8,3][i]}" step="0.1">`;
 $('features').append(div);
 $('r'+i).oninput=e=>{ $('f'+i).value=(+e.target.value).toFixed(1);paint(i,e.target.value);schedule() };
 $('f'+i).oninput=e=>{paint(i,e.target.value);schedule()};
});
function setFlower(values, animate=false){
 values.forEach((v,i)=>{ $('f'+i).value=v.toFixed(1);paint(i,v) });
 schedule(animate);
}
function error(msg=''){
 $('error').hidden=!msg;$('error').textContent=msg;
}
async function request(path,options){
 const response=await fetch('/api/'+path,options);
 if(!response.ok)throw Error('Request failed');
 return response.json();
}
function schedule(animate=false){
 stopTrial();
 const ticket=++version;
 clearTimeout(timer);
 $('trace').disabled=$('expand').disabled=true;
 if(!lab)return;
 const flower=features.map((_,i)=>$('f'+i).valueAsNumber),k=$('k').valueAsNumber;
 $('minus').disabled=k<=1;$('plus').disabled=k>=lab.points.length;
 if(!Number.isInteger(k)||k<1||k>lab.points.length||flower.some(x=>!(x>0&&x<=100))){
  error('Enter four positive measurements up to 100 cm and a whole K from 1 to 114.');
  current=null;$('species').textContent='—';$('share').textContent='Check your inputs';
  clearField();$('map').replaceChildren();$('votesK').textContent='';return;
 }
 error();
 const payload={flower,k,metric,normalize:$('norm').checked};
 timer=setTimeout(async()=>{
  try{
   const data=await request('classify',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
   if(ticket!==version)return;
   query=payload;current=data;
   if(animate===true) trial();
   else {render();walkTo([19,50,81][data.predicted_class])}
   $('trace').disabled=$('expand').disabled=false;
   $('status').className='live';$('status').textContent='Model online';
  }catch{
   if(ticket!==version)return;
   $('status').className='';$('status').textContent='Offline';
   error('Could not update the prediction. Check the server and retry.');
   current=null;$('species').textContent='—';$('share').textContent='Prediction unavailable';
   clearField();$('map').replaceChildren();
  }
 },75);
}
$('reset').onclick=()=>{
 $('k').value=5;metric='euclidean';projection=2;$('norm').checked=true;
 select($('metrics'),0);select($('axes'),0);setFlower(defaults);
};
$('sample').onclick=()=>{
 if(!lab)return;
 const samples=[[5.2,3.6,1.5,.3],[6.1,2.9,4.5,1.4],[6.7,3.1,5.7,2.2]];
 const choices=samples.filter((_,i)=>i!==current?.predicted_class);
 setFlower(choices[Math.floor(Math.random()*choices.length)].map(v=>v+(Math.floor(Math.random()*3)-1)/10),true);
};
$('k').oninput=$('norm').onchange=schedule;
$('minus').onclick=()=>{$('k').stepDown();schedule()};
$('plus').onclick=()=>{$('k').stepUp();schedule()};
segment($('metrics'),i=>{metric=i?'manhattan':'euclidean';schedule()});
segment($('axes'),i=>{projection=i?0:2;if(current)$('map').innerHTML=scatter()});
const percent=(n,k)=>Number((100*n/k).toFixed(1))+'%';
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let clock=[], flowers=[], signs=[];
function plantField(){
 const counts=[6,7,8,8,9];
 for(let c=0;c<3;c++){
  const center=19+c*31;
  const soil=document.createElement('div');
  soil.className='soil';soil.style.left=(center-14.5)+'%';
  const sign=document.createElement('span');
  sign.className='sign';sign.style.left=center+'%';
  sign.style.setProperty('--c',colors[c]);sign.textContent=names[c];
  signs.push(sign);
  $('plots').append(soil,sign);
  const ids=lab.labels.flatMap((value,i)=>value===c?[i]:[]);
  counts.forEach((count,row)=>{
   for(let col=0;col<count;col++){
    const id=ids.shift(), b=document.createElement('button');
    const x=center+((col+.5)/count-.5)*(22+row*1.8)+Math.sin(id)*.48;
    const y=46+row*6.2+Math.cos(id)*.7;
    b.className='bloom c'+c;
    b.style.cssText=`left:${x}%;top:${y}%;--size:${4.5+row*.34+Math.sin(id)*.38}%;--delay:-${id%8/2}s`;
    b.innerHTML='<b></b>';
    b.dataset.tip=names[c]+' · #'+id+' · '+lab.points[id].join(' / ')+' cm';
    b.setAttribute('aria-label','Inspect '+names[c]+' #'+id);
    b.onclick=()=>{
     const rank=current?.neighbors.indexOf(id)??-1;
     show(names[c]+' · Training flower #'+id,`<p>${rank<0?'Outside the current selection.':'Neighbor '+(rank+1)+' · Distance '+current.distances[rank].toFixed(4)}</p>
      <table>${features.map((name,i)=>'<tr><td>'+name+'</td><td>'+lab.points[id][i]+' cm</td></tr>').join('')}</table>
      <button class="primary" id="tryPlant">Use these measurements</button>`);
     $('tryPlant').onclick=()=>{$('dialog').close();setFlower(lab.points[id])};
    };
    flowers[id]=b;
    $('plots').append(b);
   }
  });
 }
}
function stopTrial(){
 clock.forEach(clearTimeout);clock=[];
 $('walker').classList.remove('walk');
 $('play').disabled=true;
}
function walkTo(x){
 const w=$('walker');
 w.classList.add('walk');
 w.style.left=x+'%';
 clock.push(setTimeout(()=>w.classList.remove('walk'),1160));
}
function clearField(){
 flowers.forEach(b=>b.classList.remove('lit'));
 signs.forEach(s=>s.classList.remove('winner'));
 $('held').style.color='#fff6da';
 $('votes').replaceChildren();$('caption').textContent='';$('votesK').textContent='';
}
function render(){
 clearField();
 const id=current.predicted_class, num=current.votes[id],k=query.k;
 $('species').textContent='Iris '+names[id].toLowerCase();
 $('share').textContent=percent(num,k);
 $('caption').textContent=names[id]+' · '+num+' of '+k+' votes';
 $('held').style.color=colors[id];signs[id].classList.add('winner');
 const tie=current.votes.filter(v=>v===num).length>1;
 $('votesK').textContent=tie?'Tie · lowest class ID wins':k+' nearest neighbor'+(k===1?'':'s');
 current.neighbors.forEach(i=>flowers[i].classList.add('lit'));
 $('votes').innerHTML=names.map((name,i)=>`<div class="vote" style="--c:${colors[i]}"><div class="row"><span><span class="sprout c${i}"></span>${name}</span><strong>${percent(current.votes[i],k)}</strong></div><div class="track"><b style="width:0"></b></div></div>`).join('');
 requestAnimationFrame(()=>[...$('votes').querySelectorAll('b')].forEach((bar,i)=>bar.style.width=100*current.votes[i]/k+'%'));
 $('play').disabled=false;
}
function trial(){
 if(!current)return;
 stopTrial();clearField();
 $('play').disabled=false;
 const after=(ms,fn)=>clock.push(setTimeout(fn,reduced.matches?0:ms));
 $('species').textContent='Measuring the flower…';$('share').textContent='';
 $('caption').textContent='Checking four measurements';
 walkTo(8);
 const tally=[0,0,0];
 $('votes').innerHTML=names.map((name,i)=>`<div class="vote" style="--c:${colors[i]}"><div class="row"><span><span class="sprout c${i}"></span>${name}</span><strong>0%</strong></div><div class="track"><b style="width:0"></b></div></div>`).join('');
 $('votesK').textContent='Votes counted out of '+query.k;
 after(1200,()=>{
  $('species').textContent='Finding neighbors…';
  $('caption').textContent='Comparing 114 flowers';
  current.neighbors.forEach((id,i)=>after(1000*i/query.k,()=>{
   flowers[id].classList.add('lit');
   const c=lab.labels[id], row=$('votes').children[c];
   tally[c]++;
   row.querySelector('strong').textContent=percent(tally[c],query.k);
   row.querySelector('b').style.width=100*tally[c]/query.k+'%';
   $('caption').textContent=(i+1)+' of '+query.k+' neighbors found';
  }));
 });
 after(2500,()=>{
  $('species').textContent='Counting the votes…';
  $('caption').textContent=current.votes.join('  /  ')+' votes';
  walkTo([19,50,81][current.predicted_class]);
 });
 after(3740,render);
}
$('play').onclick=trial;
function scatter(){
 const j=projection, all=[...lab.points,query.flower], title=j?'Petal':'Sepal';
 const limits=[j,j+1].map(c=>{
  const values=all.map(p=>p[c]);
  return [Math.max(0,Math.floor(Math.min(...values)-.1)),Math.ceil(Math.max(...values)+.1)];
 });
 const xy=p=>[43+300*(p[j]-limits[0][0])/(limits[0][1]-limits[0][0]),223-205*(p[j+1]-limits[1][0])/(limits[1][1]-limits[1][0])];
 const tick=(l,i,n)=>+(l[0]+(l[1]-l[0])*i/n).toFixed(2);
 let svg='<svg class="plot" role="img" aria-label="'+title+' measurements in cm. Neighbors selected in four dimensions." viewBox="0 0 360 273">';
 for(let i=0;i<=5;i++){
  const x=43+60*i,y=223-41*i;
  svg+=`<path d="M${x} 18V223M43 ${y}H343" stroke="#323240" stroke-dasharray="3 4"/><text x="${x}" y="241" text-anchor="middle">${tick(limits[0],i,5)}</text><text x="34" y="${y+4}" text-anchor="end">${tick(limits[1],i,5)}</text>`;
 }
 svg+=`<text x="191" y="265" text-anchor="middle">${title} length (cm)</text><text transform="translate(10 121) rotate(-90)" text-anchor="middle">Width (cm)</text>`;
 const [qx,qy]=xy(query.flower);
 lab.points.forEach((p,i)=>{
  const [x,y]=xy(p),label=lab.labels[i],near=current.neighbors.includes(i);
  svg+=`<circle cx="${x}" cy="${y}" r="3.65" fill="${colors[label]}" fill-opacity=".85" data-tip="#${i} · ${names[label]} · ${p[j]}, ${p[j+1]} cm"/>`;
  if(near)svg+=`<path d="M${qx} ${qy}L${x} ${y}" stroke="white" opacity=".35"/><circle cx="${x}" cy="${y}" r="7" stroke="#f3eaff" fill="none" pointer-events="none"/>`;
 });
 return svg+`<path d="M0 -8L7 0L0 8L-7 0Z" transform="translate(${qx} ${qy})" stroke="#18151e" stroke-width="2" fill="white" pointer-events="none"/></svg>`;
}
document.addEventListener('pointermove',e=>{
 const t=e.target.dataset?.tip;
 $('tip').hidden=!t;
 if(t){
  $('tip').textContent=t;
  $('tip').style.left=Math.min(innerWidth-230,e.clientX+10)+'px';
  $('tip').style.top=Math.max(0,e.clientY-42)+'px';
 }
});
function show(title,body){
 $('tip').hidden=true;
 if($('content').contains($('mapPanel'))){
  $('mapPanel').hidden=true;document.body.append($('mapPanel'));
 }
 $('modalTitle').textContent=title;$('content').innerHTML=body;
 $('dialog').showModal();$('dialog').scrollTop=0;
}
$('close').onclick=()=>$('dialog').close();
$('dialog').onclick=e=>{if(e.target===$('dialog')&&!e.target.matches(':hover'))$('dialog').close()};
$('expand').onclick=()=>{
 show('Neighbor map','<p>The white diamond marks the new flower. Rings mark neighbors selected using all four measurements.</p>');
 $('content').prepend($('mapPanel'));$('mapPanel').hidden=false;$('map').innerHTML=scatter();
};
$('trace').onclick=()=>{
 const {neighbors,distances,transformed,predicted_class:id,votes}=current;
 const rows=neighbors.map((n,i)=>`<tr class="traceRow" style="animation-delay:${Math.min(i*60,600)}ms"><td>${i+1}</td><td>${names[lab.labels[n]]}</td><td>${lab.points[n].join(' · ')}</td><td>${distances[i].toFixed(4)}</td></tr>`).join('');
 show('Prediction trace',`<h3>01 · ${query.normalize?'Standardize with training statistics':'Keep original measurements'}</h3><p>${features.join(' · ')}<br>${query.flower.join(' · ')} cm ${query.normalize?' → '+transformed.map(x=>x.toFixed(3)).join(' · '):''}</p>
 <h3>02 · Rank by ${query.metric==='euclidean'?'Euclidean':'Manhattan'} distance</h3><p>${query.metric==='euclidean'?'Square the differences, add them, then take the square root.':'Add the absolute differences.'} The closest ${query.k} of 114 training samples are shown below.</p>
 <div class="scroll"><table><tr><th>Rank</th><th>Species</th><th>Measurements (cm)</th><th>Distance</th></tr>${rows}</table></div>
 <h3>03 · ${names[id]} wins with ${votes[id]} of ${query.k} votes</h3><p>${votes.filter(v=>v===votes[id]).length>1?'Tie resolved by lowest class ID. ':''}Vote share measures agreement among neighbors, not calibrated probability.</p>`);
};
$('help').onclick=()=>show('How to play','<h3>Bring a flower</h3><p>Choose New flower for a simulated specimen or enter four measurements. Run field trial to watch the farmer measure it, find neighbors and walk to the winning bed.</p><h3>Explore the beds</h3><p>Each bloom is one training sample. Select it to read its measurements. Flowers are grouped by species. KNN uses measurement distances, not positions in the field. Colors identify groups.</p><h3>Read the vote</h3><p>Each selected flower casts one vote. Percentages show the share of K votes, rounded to one decimal. Ties go to the lower class ID. Map shows projections and Steps shows exact distances.</p>');
function benchmark(index=2){
 const r=lab.reports[dataset],rows=r.comparison;

 const labels=r.target_names.map(name=>name.replace('_',' '));
 $('bench').innerHTML=`<div class="report"><div class="card"><h2>Test accuracy · K = 5</h2><p>Select a method to inspect its confusion matrix.</p>
 ${rows.map((row,i)=>`<button class="method ${index===i?'selected':''}" aria-pressed="${index===i}" style="--c:${colors[Math.floor(i/2)]}"><span class="row"><span>${row.label}</span><b>${row.accuracy.toFixed(2)}%</b></span><div class="track"><b style="width:${row.accuracy}%"></b></div></button>`).join('')}
 </div><div class="card"><h2>Confusion matrix</h2><p id="matrixName"></p><table class="matrix"></table><p id="accuracy"></p>
 <div class="rule"></div><h2>Effect of Z-score scaling</h2><p>Change in test accuracy for the scratch implementation, in percentage points.</p>
 ${[0,1].map(i=>`<div class="row"><span>${i?'Manhattan':'Euclidean'}</span><strong>${(rows[i+2].accuracy-rows[i].accuracy).toFixed(2)} pp</strong></div>`).join('')}</div></div>`;
 const buttons=[...document.querySelectorAll('.method')];
 function choose(i){
  const row=rows[i],cm=row.confusion_matrix,peak=Math.max(...cm.flat());
  buttons.forEach((b,j)=>{b.classList.toggle('selected',j===i);b.setAttribute('aria-pressed',j===i)});
  $('matrixName').textContent=row.label+' · Rows are actual, columns predicted.';
  document.querySelector('.matrix').innerHTML='<tr><th></th>'+labels.map(n=>'<th>'+n+'</th>').join('')+'</tr>'+cm.map((line,y)=>'<tr><th>'+labels[y]+'</th>'+line.map((v,x)=>`<td style="background:rgba(${x===y?'144,105,233':'245,140,91'},${v?0.25+0.65*v/peak:0.065})">${v}</td>`).join('')+'</tr>').join('');
  const right=cm.reduce((sum,line,y)=>sum+line[y],0);
  $('accuracy').textContent=right+' correct · '+(r.test_size-right)+' errors across '+r.test_size+' held-out samples';
 }
 buttons.forEach((b,i)=>b.onclick=()=>choose(i));choose(index);
}
function curve(){
 const r=lab.reports[dataset],ks=r.k_values;
 const x=k=>52+(k-1)*575/(ks.at(-1)-1), y=v=>318-v*2.9;
 const series=[r.train_accs,r.test_accs,r.sklearn_accs];
 let svg='<svg class="plot" role="img" aria-label="Normalized Euclidean accuracy vs K" viewBox="0 0 660 370">';
 for(let v=0;v<=100;v+=20)svg+=`<path stroke="#393945" d="M52 ${y(v)}H627"/><text x="45" y="${y(v)+4}" text-anchor="end">${v}%</text>`;
 for(const k of [1,11,21,31,51,75,ks.at(-1)])svg+=`<text x="${x(k)}" y="340" text-anchor="middle">${k}</text>`;
 series.forEach((s,j)=>{
  if(j!==2)svg+=`<polyline fill="none" stroke="${colors[j]}" stroke-width="2.6" points="${s.map((v,i)=>x(ks[i])+','+y(v)).join(' ')}"/>`;
  svg+=s.map((v,i)=>`<circle data-tip="K = ${ks[i]} · ${['Train','Test','sklearn'][j]} ${v.toFixed(2)}%" cx="${x(ks[i])}" cy="${y(v)}" r="${j===2?6:3}" fill="${j===2?'none':colors[j]}" stroke="${colors[j]}" stroke-width="2"/>`).join('');
 });
 $('curve').innerHTML=`<div class="report wide"><div class="card"><h2>Accuracy vs K</h2><p>Euclidean distance · Z-score normalization</p>${svg}<text x="340" y="364" text-anchor="middle">Number of neighbors (K)</text></svg>
 <div class="legend">${['Scratch train','Scratch test','sklearn test'].map((l,i)=>`<span><b class="dot" style="--c:${colors[i]}"></b>${l}</span>`).join('')}</div>
 <div class="rule"></div><h2>Overfitting & underfitting</h2><p>At K = 1, each training point can vote for itself. Training accuracy is ${r.train_accs[0].toFixed(1)}%, with ${r.test_accs[0].toFixed(1)}% on the test set. ${r.test_accs[0]===100?'This split shows no generalization gap.':''}</p>
 <p>At K = ${ks.at(-1)}, every input gets the same vote. Test accuracy drops to ${r.test_accs.at(-1).toFixed(1)}%.</p></div>
 <div class="card scroll"><h2>Accuracy by neighbor count</h2><p>All scores are percentages.</p><table><tr><th>K</th><th>Train</th><th>Test</th><th>sklearn</th></tr>${ks.map((k,i)=>'<tr><td>'+k+'</td>'+series.map(s=>'<td>'+s[i].toFixed(2)+'</td>').join('')+'</tr>').join('')}</table></div></div>`;
}
function navigate(i){
 page=i;
 ['classifier','bench','curve'].forEach((id,j)=>$(id).hidden=i!==j);
 $('title').textContent=['The iris field','Model benchmarks','K explorer'][i];
 $('subtitle').textContent=['Bring a flower to the farmer and find out which bed it belongs in.','Compare distance metrics, scaling and scikit-learn on the same test set.','Explore how the number of neighbors affects generalization.'][i];
 $('actions').hidden=!!i;$('datasets').hidden=!i;
 if(!lab)return;
 $('error').hidden=!!i||!$('error').textContent;
 if(i===1)benchmark();
 if(i===2)curve();
 const r=lab.reports[i?dataset:'Iris'];
 $('foot').textContent=r.dataset+' dataset   ·   '+r.stats.n_samples+' samples   ·   '+(r.stats.n_samples-r.test_size)+' training   ·   '+r.test_size+' test   ·   '+r.stats.n_features+' features';
}
segment(document.querySelector('nav'),navigate);
segment($('datasets'),i=>{dataset=i?'Wine':'Iris';navigate(page)});
setFlower(defaults);
request('lab').then(data=>{lab=data;plantField();navigate(page);schedule()}).catch(()=>{
 $('status').textContent='Offline';error('Cannot load the lab. Start python app.py and refresh this page.');
});
