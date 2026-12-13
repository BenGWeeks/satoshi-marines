import {writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const ink='#1e1d20', ivory='#f1d6aa', orange='#ed6818', grey='#656066', white='#fff', pale='#eeeae3'
const box=(x,y,w,h,f=ink,s='none',sw=.24)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" stroke="${s}" stroke-width="${sw}"/>`
const line=(x,y,a,b,s=ink,d='none',w=.25)=>`<path d="M${x} ${y} L${a} ${b}" stroke="${s}" stroke-width="${w}" stroke-dasharray="${d}"/>`
const fold=(x,y,a,b)=>line(x,y,a,b,'#ad9e8c','2 1',.26)
const label=(x,y,v,size=3,c=ink,font='Lato',anchor='middle',ls=0)=>`<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}" font-family="${font}" font-weight="900" fill="${c}" letter-spacing="${ls}">${v}</text>`
const title=(x,y,v,size,c=ivory)=>label(x,y,v,size,c,'DejaVu Serif','middle',.32)
const group=(x,y,a,v)=>`<g transform="translate(${x} ${y}) rotate(${a})">${v}</g>`
const path=(d,f,s='none',sw=.25)=>`<path d="${d}" fill="${f}" stroke="${s}" stroke-width="${sw}"/>`
const dot=(x,y,r,f,s='none')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" stroke="${s}" stroke-width=".25"/>`
const copy=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
const page=(file,v)=>writeFileSync(file+'.svg',`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="297mm" height="210mm" viewBox="0 0 297 210">${v}</svg>`)
const stripe=copy(3,i=>group(i*7,0,0,path('M0 14L8 0H12L4 14Z',orange)))
const spine=box(0,0,192,30)+group(6,8,0,stripe)+group(160,8,0,stripe)+title(96,15.7,'SATOSHI MARINES',10.1)+label(96,23,'OPERATION GENESIS',4.35,orange,'Lato','middle',1.8)
const coin=(x,y,size)=>group(x,y,12,label(0,size*.36,'₿',size,ivory,'Noto Sans'))
const end=box(0,0,128,30)+path('M6 15L17 3H111L122 15L111 27H17Z',orange)+coin(64,15,19)+title(28,18,'XXI',7,ink)+title(100,18,'XXI',7,ink)
const tab=(w,h)=>path(`M0 0 L2 ${h} H${w-2} L${w} 0`,pale,ink)+label(w/2,h*.58,'GLUE',2.7,grey)+fold(0,0,w,0)
const lid='<image width="192" height="128" xlink:href="compact.png"/>'+group(0,128,0,spine)+group(192,0,180,spine)+group(0,0,90,end)+group(192,128,-90,end)+group(0,0,180,tab(30,24))+group(222,0,180,tab(30,24))+group(-30,128,0,tab(30,24))+group(192,128,0,tab(30,24))+fold(0,0,192,0)+fold(0,128,192,128)+fold(0,0,0,128)+fold(192,0,192,128)
page('1-lid',group(52.5,41,0,lid)+label(148.5,7.8,'01    /    LID      •      A4 AT 100%      /      CUT THE OUTLINE     +     SCORE THE DASHES     +     GLUE TABS INSIDE',3,grey))
const panel=box(0,0,188,75)+path('M9 38L13 34H175L179 38V65L175 69H13L9 65Z',ink,orange,.45)+[14,174].map(x=>dot(x,39,1,grey)+dot(x,64,1,grey)).join('')
const front=panel+title(94,51,'3 MARINES   +   1 CARRIER',7.6)+label(94,60,'XXI      /      GENESIS SQUAD      /      STARTER SET',3.5,orange,'Lato','middle',.8)
const rear=panel+title(94,51,'THE COLD WALLET',7.5)+label(94,60,'RECOVER THE GENESIS BLOCK.   BRING THE SQUAD HOME.',3.45,ivory)
const base=box(0,0,188,124,pale,ink)+box(7,7,174,110,ink)+title(94,32,'SATOSHI MARINES',10)+label(94,43,'OPERATION GENESIS',4.2,orange,'Lato','middle',1.5)+line(25,52,163,52,orange)+title(94,69,'ONE BLOCK. THREE MARINES.',5.6)+label(94,80,'Sergeant Hal leads the way. Vault carries the Genesis Block.',4,ivory)+label(94,87,'Relay has one chance to call in the Cold Wallet.',4,ivory)+label(94,108,'XXI    /    PERSONAL EDITION     •     CONCEPT ART     •     01',3,orange)+group(0,-75,0,front)+group(188,199,180,rear)+fold(0,0,188,0)+fold(0,124,188,124)
page('2-base',group(210.5,11,90,base)+group(288.5,105,-90,label(0,0,'02   /   BASE     •     CUT THE RECTANGLE     •     FOLD BOTH WALLS UP WITH THE ART OUTSIDE',3,grey)))
const side=box(0,0,124,75)+path('M0 3H124V64L115 73H9L0 64Z',orange)+coin(62,51,33)+title(22,54,'XXI',8,ink)+title(102,54,'XXI',8,ink)+group(0,75,0,tab(124,13))+group(0,0,90,tab(75,13))+group(124,75,-90,tab(75,13))
page('3-ends',group(26,13,0,side)+group(26,109,0,side)+label(224,28,'03    /    END PANELS',5.5)+line(170,34,278,34,orange,'none',.65)+[
'Print pages 1–3 on A4 card at actual size.',
'Use single-sided printing and disable scaling.',
'Check that the bar below measures 50 mm.',
'Cut around each piece, keeping all tabs.',
'Score each dashed line before folding.',
'Keep the printed artwork on the outside.',
'Glue the lid tabs inside its long walls.',
'Fold up the two long walls on the base.',
'Glue the short ends inside the base by their',
'tabs, with the open edges at the top.',
'Let the joins dry before fitting the lid.'
].map((t,i)=>label(171,47+i*9+Math.floor(i/3)*5,t,3.65,ink,'Lato','start')).join('')+line(199,176,249,176)+line(199,173,199,179)+line(249,173,249,179)+label(224,185,'50 mm',3.8))
const seat=(x,name,col)=>dot(x,0,16,white,ink)+dot(x,-4,6.5,col,ink)+label(x,8,name,3.5)
const tray=box(0,0,126,46,pale,ink)+group(0,23,0,seat(21,'VAULT',ink)+seat(63,'HAL',ivory)+seat(105,'RELAY',orange))
const vehicle=path('M0 7L7 0H97L104 7V65L97 72H7L0 65Z',pale,ink)+[1,59].map(y=>box(7,y,90,12,ink)+copy(18,i=>box(8+i*5,y+1,3.5,10,grey))).join('')+box(34,20,36,32,orange)+coin(52,36,24)+group(12,36,-90,label(0,1,'FRONT',3.6))
page('4-scale',title(148.5,20,'OPERATION GENESIS',9,ink)+label(148.5,29,'FULL-SIZE PAPER TEST     /     A4 AT 100%     /     DIMENSIONS IN MILLIMETRES',3.5,grey)+group(34,48,0,vehicle)+label(86,43,'COLD WALLET    /    104 × 72     /     47 HIGH',4)+label(86,138,'Separate 126 × 46 tray     •     32 mm bases     •     42 mm centres',3.7)+group(23,145,0,tray)+label(223,44,'HEIGHT CHECK',4.25)+box(182,73,49,47,pale,ink)+label(206,100,'47',4)+box(241,79,32,41,pale,ink)+box(241,117,32,3,ink)+label(257,100,'38 + 3',4)+label(206,128,'Carrier',3.8)+label(257,128,'Marine + base',3.8)+line(198,144,248,144)+line(198,141,198,147)+line(248,141,248,147)+label(223,152,'50 mm check',3.6)+label(223,168,'Place three figures on the circles.',3.6)+label(223,175,'Check for clearance around capes,',3.6)+label(223,182,'backpacks and outstretched arms.',3.6)+label(223,193,'Proposed sizes only. Fit untested.',3.5,grey))
const parts=[[12,12,104,46,'HULL'],[12,66,104,46,'ROOF'],[12,120,104,26,'LEFT TRACK'],[12,154,104,26,'RIGHT TRACK'],[130,12,46,126,'TRAY'],[132,162,22,18,'₿'],[165,162,22,18,'₿'],...[0,1,2].map(i=>[190,15+53*i,40,40,['VAULT','HAL','RELAY'][i]])]
let bed=box(0,0,250,210,pale,ink)+copy(24,i=>line(i*10+10,0,i*10+10,210,'#ccc'))+copy(20,i=>line(0,i*10+10,250,i*10+10,'#ccc'))
for(const [i,[x,y,w,h,name]] of parts.entries()){
 if(x<5||y<5||x+w>245||y+h>205||parts.slice(0,i).some(([a,b,c,d])=>x<a+c+3&&a<x+w+3&&y<b+d+3&&b<y+h+3))throw Error(name)
 bed+=box(x,210-y-h,w,h,i===5||i===6?orange:ink)+label(x+w/2,210-y-h/2+2,name,name==='₿'?9:5,ivory,'Noto Sans')
}
page('5-plate',title(148.5,19,'ONE PLATE    /    MK3S+',8,ink)+label(148.5,28,'250 × 210 mm     •     PROPOSED PART ENVELOPES     •     SHOWN AT 70%',3.5,grey)+'<g transform="translate(61 35) scale(.7)">'+bed+'</g>'+label(148.5,192,'Each 40 mm square reserves space for a marine and its 32 mm base. The two orange panels carry raised Bitcoin emblems.',3.5)+label(148.5,199,'Planning layout only. Check supports, brims and overhangs in the final slice.',3.5,grey))
