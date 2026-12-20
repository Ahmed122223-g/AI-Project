// A miniature diagram for each lab, drawn locally.
export const themes={
 Search:['#1847ba','#589aff','#a8f5fc'],Logic:['#692ea6','#c789ff','#ffd7f1'],
 Games:['#b53527','#ff865a','#ffe090'],Learning:['#035c52','#1bba91','#cbfc84'],
 Agents:['#19334f','#378cac','#94ffdf'],Optimization:['#aa480c','#ffac38','#ffedac']
}
const many=(n,fn)=>Array.from({length:n},(_,j)=>fn(j)).join('')
export function cover({category,id}){
 const [d,b,c]=themes[category],w='#fff8ec'
 const dot=(x,y,r,f=c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}"/>`
 const rect=(x,y,l,h,f=c,r=6)=>`<rect x="${x}" y="${y}" width="${l}" height="${h}" rx="${r}" fill="${f}"/>`
 const path=(s,color=c,width=4,fill='none')=>`<path d="${s}" stroke="${color}" stroke-width="${width}" fill="${fill}" stroke-linecap="round" stroke-linejoin="round"/>`
 const icon=(x,y,t,size=44,f=w)=>`<text x="${x}" y="${y}" font-size="${size}" font-family="Segoe UI Symbol, Arial" font-weight="bold" text-anchor="middle" fill="${f}">${t}</text>`
 const tiles=(n,fn)=>many(n*n,j=>fn(180+(j%n-(n-1)/2)*34,90+(Math.floor(j/n)-(n-1)/2)*34,j))
 const graph=(pts,links)=>links.map(([i,j])=>path('M'+pts[i]+'L'+pts[j],w,3)).join('')+pts.map(([x,y],j)=>dot(x,y,12,j%2?c:w)+dot(x,y,5,d)).join('')
 const pieces={
 1:()=>graph([[91,107],[134,41],[165,130],[204,72],[252,39],[264,128]],[[0,1],[0,2],[1,3],[1,2],[2,3],[3,4],[3,5],[4,5],[2,5]]),
 2:()=>graph([[180,36],[125,89],[235,89],[96,140],[154,140],[207,140],[265,140]],[[0,1],[0,2],[1,3],[1,4],[2,5],[2,6]]),
 3:()=>dot(151,90,56,b)+dot(209,90,56,c)+path('M180 42 Q234 90 180 138 Q126 90 180 42',w,0,w)+icon(180,102,'∧',34,d),
 4:()=>many(8,j=>path(`M46 ${142+j*4} Q112 ${65+j*8} 151 ${109+j*5} T231 ${56+j*5} T320 ${115+j*5}`,j?b:w,3))+dot(222,44,10),
 5:()=>path('M110 86 180 30 250 86V147H110Z',w,4,w)+rect(167,96,27,53,d,0)+path('M95 92 180 25 265 92',c,10)+rect(124,93,27,27,b)+rect(209,93,27,27,b),
 6:()=>dot(180,97,62,d)+dot(180,87,62,w)+dot(180,87,52,b)+dot(180,70,15,d)+path('M158 114Q180 127 202 114',d,6)+icon(264,55,'✦'),
 7:()=>many(2,j=>rect(100+j*90,32+j*26,68,113-j*26,w)+rect(106+j*90,65+j*30,56,74-j*30,b)+icon(134+j*90,123,j?3:5,28)),
 8:()=>many(4,j=>path('M45 '+(121+j*13)+'q17 -12 34 0t34 0t34 0t34 0t34 0t34 0t34 0t34 0',b))+path('M96 94H264L228 124H130Z',c,2,c)+path('M170 82V22L102 82Z M185 82V32L249 82Z',w,2,w),
 9:()=>tiles(3,(x,y,j)=>rect(x-16,y-16,32,32,b)+icon(x,y+10,'XOX O  X '[j],27)),
 10:()=>many(3,i=>many(3+i*2,j=>rect(108+i*54,131-j*16,43,13,j%2?w:c))),
 11:()=>many(13,j=>{let x=84+j*16,h=46*Math.sin(j*.55);return path(`M${x} ${90-h}v${2*h}`,b,5)+dot(x,90-h,7)+dot(x,90+h,7,w)}),
 12:()=>many(8,j=>`<ellipse transform="rotate(${j*45} 180 90)" cx="180" cy="54" rx="17" ry="32" fill="${j%2?c:w}"/>`)+dot(180,90,22,'#ffac38'),
 13:()=>graph([[135,46],[225,46],[180,92],[115,136],[245,136]],[[0,1],[0,2],[1,2],[2,3],[2,4]]),
 14:()=>path('M104 147V33H255V146H145V72H217V108H180',b,16)+path('M124 157V53H236V127H163V91H194',w,5)+dot(194,91,8),
 15:()=>tiles(3,(x,y,j)=>j==7?'':rect(x-16,y-16,32,32,w)+icon(x,y+9,'1427536 8'[j],24,d)),
 16:()=>path('M112 145 142 32 190 50 238 32 264 136 201 147 152 128Z',b,3,b)+path('M141 111 Q242 137 208 62',w,5)+dot(208,60,20)+dot(208,60,8,d)+dot(141,111,9),
 17:()=>many(28,j=>dot(105+j%7*25,52+Math.floor(j/7)*25,11,[6,12,18,24].includes(j)?w:j>14?c:b)),
 18:()=>pieces[9]()+icon(262,59,'✦',40,c),
 19:()=>tiles(4,(x,y,j)=>dot(x,y,15,j%3?d:w)),
 20:()=>icon(180,134,'♛',126),
 21:()=>path('M91 48 252 31 271 118 180 149 128 92 91 48',w)+[[91,48],[252,31],[271,118],[180,149],[128,92]].map(([x,y])=>dot(x,y,11)).join(''),
 22:()=>path('M111 26 149 59H209L249 26 244 126 180 151 116 126Z',b,4,b)+dot(151,88,18)+dot(209,88,18)+dot(151,88,7,d)+dot(209,88,7,d),
 23:()=>icon(142,136,'♞',114)+icon(221,134,'?',105,c),
 24:()=>path('M53 91H123L143 56 173 148 198 28 219 91H304',w,8)+dot(304,91,9),
 25:()=>path('M110 82V123Q180 169 250 123V82',c,0,c)+path('M72 66 180 24 288 66 180 108Z',w,4,w)+path('M278 72V122',w),
 26:()=>many(4,i=>rect(111+i*41,74,16,60,w,2))+rect(91,136,178,12)+path('M90 63 180 21 270 63Z',w,2,w),
 27:()=>many(3,j=>`<g transform="translate(${119+j*44},${j==1?30:92})">${rect(0,0,58,58,c)+path('M9 9 49 49M49 9 9 49',d,6)}</g>`),
 28:()=>dot(141,89,47)+dot(141,89,24,d)+path('M180 89H264V111M231 89V108',c,18),
 29:()=>rect(106,35,148,114,w)+rect(106,35,148,28,c)+many(12,j=>rect(124+j%4*30,73+Math.floor(j/4)*24,22,16,j%4?b:d,3)),
 30:()=>rect(63,45,234,90,b,30)+many(12,j=>dot(93+j%6*35,j<6?72:109,15,d)+dot(93+j%6*35,j<6?72:109,7,c)),
 31:()=>path('M85 135H171V79H120V40H226V111',c,22)+dot(226,113,16)+dot(232,116,4,d)+dot(270,115,12,'#ff826c'),
 32:()=>dot(237,56,34,w)+path('M60 145 149 27 235 145Z',c,1,c)+path('M149 27 171 145H235Z',b,1,b)+path('M168 145 237 72 297 145Z',w,1,w),
 33:()=>rect(95,44,170,100,w)+path('M96 49 180 106 264 49',d,6)+dot(259,50,27,c)+icon(259,64,'!',40,d)
 }
 return `<svg class="cover" aria-hidden="true" viewBox="0 0 360 180" style="background:${d}"><g opacity=".22">${many(9,j=>dot(180,90,92+j*12,'none').replace('fill=',`stroke="${c}" fill=`))}</g><g class="motif">${pieces[id]()}</g></svg>`
}
