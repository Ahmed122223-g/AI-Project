import {esc,fmt} from './views.js'
export function report(id,t){
 const input=t.settings
 const strip=(title,body)=>`<div class="brief"><small>${title}</small>${body}</div>`
 const line=(name,value,limit)=>`<div class="quota"><span>${name}</span><strong>${fmt(value)} / ${limit}</strong><meter min="0" max="${limit}" value="${value}"></meter></div>`
 const vote=()=>strip('KNN · NEIGHBOR VOTES',`<div class="ballot">${Object.entries(t.votes).map(([key,n])=>`<span style="flex:${n}">${esc(key)} × ${n}</span>`).join('')}</div><p dir="rtl">النسبة هي حصة الفئة الفائزة من أصوات أقرب ${t.stats.neighbors} أمثلة، ومش ضمان إن التوقع صح.</p>`)
 let body
 if(id===25){
   const avg=j=>t.rows.reduce((a,r)=>a+r[j],0)/t.rows.length
   body=strip('STUDENT REPORT　 /　 SIMULATED COHORT',`<div class="grade" style="--grade:${t.stats.grade}%"><b>${t.stats.grade.toFixed(1)}<small> / 100</small></b></div>
   <p dir="rtl">الدرجة المتوقعة هي متوسط درجات الطلبة الأقرب ليك. حد النجاح في البيانات ٦٠، وتصنيف النجاح بيتحسب بتصويت منفصل.</p>`)+
   strip('YOUR PROFILE　 /　 NEIGHBOR AVERAGE',Object.keys(input).filter(x=>x!=='neighbors').map((key,j)=>`<div class="compare"><span>${key.replaceAll('_',' ')}</span><b>${esc(input[key])}</b><span>${avg(j+1).toFixed(1)}</span></div>`).join(''))+vote()
 }else if(id===26){
   const a=input
   const checks=[['Income ≥ 3,500',+a.income>=3500],['Debt ≤ 45% of income',a.debt<=.45*a.income],['Age ≥ 21',+a.age>=21],['Credit ≥ 620 or collateral ≥ 5,000',a.credit_score>=620||a.collateral>=5000]]
   const changes=Object.entries(t.simulated).filter(([k,v])=>v!=a[k])
   body=strip('FICTIONAL POLICY　 /　 '+t.stats.policy,checks.map(([s,ok])=>`<div class="check"><b class="${ok?'ok':'fail'}">${ok?'✓':'×'}</b> ${s}</div>`).join(''))+
   strip('DEBT SHARE　 /　 WHAT IF',line('Debt as % of income',+(100*a.debt/a.income).toFixed(1),100)+
   `<p dir="rtl">القواعد بتختبر كل شرط لوحده. النموذج التاني بيصوّت حسب حالات مشابهة. دي محاكاة تعليمية ببيانات وهمية.</p>${changes.map(([k,v])=>`<div class="check">${k}　${esc(a[k])} → <strong>${fmt(v)}</strong></div>`).join('')}${changes.length?'<button id="simulate">Try simulated profile →</button>':''}`)+vote()
 }else if(id===32){
   body=strip('NILE JOURNEY　 /　 TRIP PLANNER',line('Budget',t.stats.cost,t.limits[0])+line('Activity hours',t.stats.hours,t.limits[1])+`<p dir="rtl">اختار ميزانية وساعات للرحلة كلها وعدد الأيام. الخوارزمية بتحاول تجمع أعلى تقييم في حدودك، وبعدها بترتب الأماكن حسب القرب. الأسعار والمواقع افتراضية، والساعات للأنشطة فقط.</p>`)
   body+=Array.from({length:+input.days},(_,i)=>{
    const stops=t.rows.filter(r=>r[0]===i+1)
    const total=j=>stops.reduce((a,r)=>a+r[j],0)
    return strip(`DAY 0${i+1}　 /　 ${total(3)} h　 ·　 ${total(2)} EGP`,stops.map(r=>`<div class="stop"><strong>${esc(r[1])}</strong><br>${r[2]} EGP　 ·　 ${r[3]} h　 ·　 ★ ${r[4]}</div>`).join('')||'Free day')
   }).join('')
 }else{
   const words=t.words.filter((w,j)=>t.features[j])
   body=strip('SMS　 /　 INCOMING MESSAGE',`<blockquote dir="auto">${esc(input.message)}</blockquote><div class="signals">${words.map(w=>`<b>${w}</b>`).join('')||'No keyword hits'}</div><div class="check">${t.features.at(-3)?'Link detected':'No link'}　 ·　 ${input.message.length} characters</div>`+line('Uppercase share',+(100*t.features.at(-2)).toFixed(1),100))+
   strip('RULE ENGINE　 /　 '+esc(t.stats.rules),`<p>${esc(t.notes[0])}</p><p dir="rtl">اكتب رسالة تجريبية بالإنجليزي. القواعد بتدور على كلمات وروابط، ولو مفيش قاعدة حاسمة بتقول uncertain. نموذج KNN بيقارن خصائص الرسالة بأمثلة متعلّم منها. Spam يعني مزعجة وHam يعني عادية.</p>`)+vote()
 }
 return `<div class="reports report${id}">${body}</div>`
}
