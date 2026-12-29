// All drawing is a pure function of time, so frames can be rendered in any order.
const W=1080,H=1920,CX=540,CY=800,TAU=Math.PI*2;
const cv=document.getElementById('c'),g=cv.getContext('2d');
const GOLD='#f6c453',GOLD2='#b9771c',CREAM='#fff3d6',DARK='#2a0a12';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ease=x=>{x=clamp(x);return 1-Math.pow(1-x,3)};
const rnd=i=>{const x=Math.sin(i*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const lin=(x0,y0,x1,y1,...s)=>{const q=g.createLinearGradient(x0,y0,x1,y1);s.forEach((c,i)=>q.addColorStop(i/(s.length-1),c));return q};
const at=(x,y,f,s=1,r=0)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(s,s);f();g.restore()};
const path=(d,fill,stroke,w=6)=>{const p=new Path2D(d);if(fill){g.fillStyle=fill;g.fill(p)}if(stroke){g.strokeStyle=stroke;g.lineWidth=w;g.lineJoin=g.lineCap='round';g.stroke(p)}};
const circ=(x,y,r,fill,stroke,w=6)=>{g.beginPath();g.arc(x,y,Math.max(0,r),0,TAU);if(fill){g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=w;g.stroke()}};
const glow=(x,y,r,rgb,a)=>{const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${rgb},${a})`);q.addColorStop(.4,`rgba(${rgb},${a*.35})`);q.addColorStop(1,`rgba(${rgb},0)`);g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)};
const metal=(x0,x1)=>lin(x0,0,x1,0,'#8a5212','#ffe08a','#d99a2b','#7c460d');

function flame(x,y,s,t,seed=0){
  const k=1+.05*Math.sin(t*9+seed)+.04*Math.sin(t*14.3+seed*2),b=6*Math.sin(t*5+seed);
  glow(x,y-70*s,330*s,'255,170,60',.6);
  at(x,y,()=>{g.scale(1,k);
    path(`M0 0C-62 -22 -52 -92 ${b} -190C52 -92 62 -22 0 0Z`,lin(0,0,0,-190,'#ff6a00','#ffb02e','#fff0a8'));
    path(`M0 -8C-30 -22 -26 -62 ${b*.5} -118C26 -62 30 -22 0 -8Z`,'rgba(255,252,225,.92)')},s)}
function bowl(x,y,s){at(x,y,()=>{
  path('M-230 -40C-215 95 -110 130 0 130C110 130 215 95 230 -40Z',lin(-230,0,230,0,'#7a2e10','#e08036','#b4541d','#5f200a'));
  g.beginPath();g.ellipse(0,-40,230,46,0,0,TAU);g.fillStyle='#e99a4c';g.fill();
  g.beginPath();g.ellipse(0,-36,196,33,0,0,TAU);g.fillStyle='#6b3208';g.fill();
  g.beginPath();g.ellipse(0,-32,186,26,0,0,TAU);g.fillStyle='#d79a22';g.fill();
  for(let i=-4;i<=4;i++)circ(i*42,45-Math.abs(i)*7,9,CREAM);
  path('M-80 126L-110 165L110 165L80 126Z','#8b3a14')},s)}
function diyaAt(x,y,s,t,lit=1,seed=0){bowl(x,y,s);path(`M${x} ${y-30*s}L${x} ${y-68*s}`,null,CREAM,16*s);if(lit>0)flame(x,y-58*s,s*lit,t,seed)}
function bellAt(x,y,s,a){at(x,y,()=>{
  path('M0 -900L0 20',null,'#c98a2c',12);circ(0,20,26,null,GOLD,12);
  path(`M${-Math.sin(a)*90} 330L${-Math.sin(a)*150} 452`,null,'#7c460d',16);circ(-Math.sin(a)*150,455,32,metal(-60,60));
  path('M-46 48C-120 70 -150 130 -158 240C-164 320 -190 365 -235 400L235 400C190 365 164 320 158 240C150 130 120 70 46 48Z',metal(-235,235));
  path('M-166 262L166 262M-156 215L156 215',null,'#7c460d',7);
  path('M-242 400L242 400',null,'#ffe08a',24);
  path('M-85 110C-108 160 -114 200 -116 240',null,'rgba(255,255,235,.65)',14)},s,a)}
const swing=t=>.24*Math.sin(t*3.3);
function gopuram(x,y,s,t){at(x,y,()=>{
  glow(0,-300,650,'255,170,70',.4);
  for(let i=0;i<6;i++){const w=250-i*30,y0=-170-i*78;
    path(`M${-w} ${y0}L${-w+18} ${y0-78}L${w-18} ${y0-78}L${w} ${y0}Z`,lin(-w,0,w,0,'#7d3a10','#f0ae48','#9a4c16'));
    path(`M${-w-8} ${y0}L${w+8} ${y0}`,null,'#ffe08a',9);
    const n=6-i;for(let k=0;k<n;k++){const px=(k-(n-1)/2)*62;path(`M${px-15} ${y0-14}V${y0-42}A15 15 0 0 1 ${px+15} ${y0-42}V${y0-14}Z`,'#4d1609');circ(px,y0-25,5+Math.sin(t*4+k+i),'#ffd166')}}
  path('M-100 -638C-100 -730 100 -730 100 -638Z',metal(-100,100));
  for(const k of[-55,0,55]){const y0=-712+Math.abs(k)*.3;circ(k,y0,15,GOLD);path(`M${k} ${y0}L${k} ${y0-42}`,null,GOLD,8)}
  g.fillStyle=lin(-270,0,270,0,'#6b2c0c','#d18a35','#7a3510');g.fillRect(-270,-170,540,250);
  path('M-75 80V-60A75 75 0 0 1 75 -60V80Z','#2b0a06');glow(0,10,150,'255,190,80',.9);
  for(const k of[-215,-140,140,215]){g.fillStyle='#f3bd62';g.fillRect(k-14,-155,28,235)}
  g.fillStyle='#8a4818';g.fillRect(-320,80,640,28);g.fillStyle='#6c3410';g.fillRect(-365,108,730,30)},s);
  for(const k of[-1,1])diyaAt(x+k*330*s,y+70*s,.3*s,t,1,k)}
function person(x,y,s,c){at(x,y,()=>{circ(0,-300,62,c);circ(0,-372,24,c);
  path('M-38 -235C-120 -220 -125 -120 -130 -30L-60 0L60 0L130 -30C125 -120 120 -220 38 -235Z',c);
  path('M-240 20C-240 -45 -90 -60 0 -20C90 -60 240 -45 240 20C200 65 -200 65 -240 20Z',c);
  path('M-112 -150C-190 -70 -180 -30 -165 0M112 -150C190 -70 180 -30 165 0',null,c,36)},s)}
function lotus(x,y,s){at(x,y,()=>{for(const a of[-1.15,1.15,-.8,.8,-.4,.4,0])at(0,0,()=>path('M0 0C-75 -70 -50 -170 0 -215C50 -170 75 -70 0 0Z',lin(0,0,0,-215,'#c2356b','#ffb3c8'),'#ffd9e2',3),1,a)},s)}
function lingam(x,y,s){at(x,y,()=>{
  path('M-85 0V-150A85 95 0 0 1 85 -150V0Z',lin(-85,0,85,0,'#15161d','#6c7080','#1b1c25'));
  for(const k of[-22,0,22])path(`M-52 ${-140+k}Q0 ${-128+k} 52 ${-140+k}`,null,'#f4f1e8',9);circ(0,-134,10,'#d8272f');
  path('M-170 0H170L140 45H-140Z','#4b4e5c');path('M-95 45H95L125 100H-125Z','#363945')},s)}
function plate(x,y,s,t,k=1){at(x,y,()=>{
  g.beginPath();g.ellipse(0,40,290,66,0,0,TAU);g.fillStyle=metal(-290,290);g.fill();
  g.beginPath();g.ellipse(0,28,250,48,0,0,TAU);g.fillStyle='#a8691c';g.fill();
  for(let i=0;i<12;i++){const a=i*TAU/12;circ(Math.cos(a)*215,28+Math.sin(a)*36,15,i%2?'#f58220':'#ffcf3f')}
  path('M-75 -12L-48 32H48L75 -12Z',metal(-75,75));
  for(const [dx,dy] of[[-26,0],[26,0],[0,-24]]){g.beginPath();g.roundRect(dx-23*k,-12+dy*k-34*k,46*k,34*k,6);g.fillStyle='#fff';g.fill();g.strokeStyle='#dcd6e6';g.lineWidth=3;g.stroke()}},s);
  flame(x,y-(18+38*k)*s,s*(.75+.5*k),t)}
const text=(s,x,y,size,fill,font='Rama',stroke)=>{g.font=`${size}px ${font}, Lat`;g.textAlign='center';g.textBaseline='middle';if(stroke){g.strokeStyle=stroke;g.lineWidth=size*.2;g.lineJoin='round';g.strokeText(s,x,y)}g.fillStyle=fill;g.fillText(s,x,y)};
const label=(s,x,y,p)=>{if(p<=0)return;g.save();g.globalAlpha*=ease(p);g.font='50px Anek, Lat';const w=g.measureText(s).width+60;g.beginPath();g.roundRect(x-w/2,y-46,w,92,46);g.fillStyle='rgba(30,6,14,.88)';g.fill();g.strokeStyle=GOLD;g.lineWidth=4;g.stroke();text(s,x,y+3,50,CREAM,'Anek');g.restore()};
const ring=(r,w=5,a=.8)=>{g.save();g.globalAlpha*=a;circ(CX,CY,r,null,GOLD,w);g.restore()};
function walkers(n,r,t,c=CREAM){for(let i=0;i<n;i++){const a=t*.5+i*TAU/n,x=CX+Math.cos(a)*r,y=CY+Math.sin(a)*r;glow(x,y,80,'255,210,120',.5);
  circ(x,y-26,17,c);path(`M${x-24} ${y+34}C${x-24} ${y-18} ${x+24} ${y-18} ${x+24} ${y+34}Z`,c)}}

const ART={
  templeBell(t){gopuram(CX,1080,.8,t);for(const k of[-1,1])bellAt(CX+k*365,470,.46,k*swing(t+.3*k))},
  temple(t){gopuram(CX,1080,.95,t)},
  bell(t){glow(CX,CY,560,'255,180,70',.35);bellAt(CX,560,1.1,swing(t))},
  waves(t){for(let i=0;i<5;i++){const p=(t*.3+i/5)%1;g.save();g.globalAlpha*=(1-p)*.9;circ(CX,CY,130+p*380,null,GOLD,12*(1-p)+2);g.restore()}
    for(let i=0;i<16;i++){const a=i*TAU/16+rnd(i),d=300+((t*70+rnd(i+9)*200)%240);g.save();g.globalAlpha*=clamp((540-d)/160)*.8;circ(CX+Math.cos(a)*d,CY+Math.sin(a)*d,16+rnd(i)*16,'#160610','#6b2340',3);g.restore()}
    glow(CX,CY,330,'255,190,80',.6);bellAt(CX,650,.68,swing(t))},
  om(t){for(let i=0;i<24;i++)at(CX,CY,()=>path('M-9 -285L0 -430L9 -285Z',`rgba(246,196,83,${.35+.3*Math.sin(t*2+i)})`),1,i*TAU/24+t*.08);
    circ(CX,CY,268,lin(0,CY-268,0,CY+268,'#7a1430','#3b0a1c'),GOLD,10);glow(CX,CY,400,'255,180,70',.4);text('ఓం',CX,CY+10,250*(1+.03*Math.sin(t*2.4)),lin(0,CY-140,0,CY+140,'#fff0b8','#f2a93b'))},
  meditate(t){for(let i=0;i<4;i++){const p=(t*.16+i/4)%1;g.save();g.globalAlpha*=(1-p);circ(CX,CY-60,190+p*300,null,GOLD,5);g.restore()}
    glow(CX,CY-90,470,'255,190,90',.65);lotus(CX,1120,1.15);person(CX,1010+7*Math.sin(t*1.5),1.15,lin(0,-370,0,60,'#ffdf9a','#c4681f'));circ(CX,705+7*Math.sin(t*1.5),9,'#d8272f')},
  diya(t){glow(CX,CY-60,620,'255,150,50',.45);diyaAt(CX,970,1.45,t)},
  light(t,p){const r=120+ease(p*1.6)*400;circ(CX,CY,520,'#0c0308');g.save();g.beginPath();g.arc(CX,CY,520,0,TAU);g.clip();glow(CX,CY,r*1.3,'255,185,80',1);
    for(let i=0;i<20;i++)at(CX,CY,()=>path(`M-7 -170L0 ${-r}L7 -170Z`,'rgba(255,225,140,.55)'),1,i*TAU/20+t*.06);g.restore();ring(520);diyaAt(CX,900,.9,t);label('చీకటి = అజ్ఞానం',CX,365,p*8-1);label('వెలుగు = జ్ఞానం',CX,1160,p*8-4)},
  oil(t,p){glow(CX,CY,560,'255,150,50',.35);diyaAt(CX,900,1.4,t);label('నూనె = కోరికలు',285,1145,p*9-1);label('వత్తి = అహంకారం',790,1145,p*9-3)},
  flameUp(t){const a=.42*Math.sin(t*1.3);g.save();g.translate(CX,990);g.rotate(a);bowl(0,0,1.15);path('M0 -35L0 -78',null,CREAM,18);g.restore();flame(CX+Math.sin(a)*72,990-Math.cos(a)*72,1.4,t);
    for(let i=0;i<3;i++){const q=(t*.5+i/3)%1;g.save();g.globalAlpha*=Math.sin(q*Math.PI);path(`M${CX-45} ${620-q*220}L${CX} ${575-q*220}L${CX+45} ${620-q*220}`,null,GOLD,14);g.restore()}},
  lamps(t,p){const P=[[540,560],[330,760],[750,760],[190,960],[423,960],[657,960],[890,960],[300,1140],[540,1140],[780,1140]];P.forEach(([x,y],i)=>diyaAt(x,y,i?.36:.55,t,i?ease(p*14-i*.9):1,i))},
  orbit(t){glow(CX,CY,560,'255,170,70',.35);g.save();g.setLineDash([26,20]);g.lineDashOffset=-t*60;ring(425,7);g.restore();gopuram(CX,955,.46,t);walkers(6,425,t)},
  right(t,p){glow(CX,CY,560,'255,170,70',.3);ring(400,46,.22);lingam(CX,CY+50,1.05);
    for(let i=0;i<8;i++){const a=t*.45+i*TAU/8;at(CX+Math.cos(a)*400,CY+Math.sin(a)*400,()=>path('M-14 -20L14 0L-14 20',null,GOLD,10),1,a+Math.PI/2)}
    const a=t*.45+.39;circ(CX+Math.cos(a)*400,CY+Math.sin(a)*400,38,CREAM,GOLD,8);label('సవ్య దిశలో',CX,1015,p*8-2)},
  equal(t){ring(430,7);for(let i=0;i<8;i++){const a=t*.12+i*TAU/8,x=CX+Math.cos(a)*430,y=CY+Math.sin(a)*430,q=(t*.6+i*.13)%1;path(`M${CX} ${CY}L${x} ${y}`,null,'rgba(246,196,83,.55)',5);circ(CX+(x-CX)*q,CY+(y-CY)*q,9,'#fff0b8')}
    walkers(8,430,t*.24);glow(CX,CY,300,'255,180,70',.7);circ(CX,CY,125,'#5a1026',GOLD,8);text('ఓం',CX,CY+5,115,GOLD)},
  ganesha(t){glow(CX,CY,560,'255,170,70',.45);for(let i=0;i<28;i++)at(CX,CY-20,()=>path('M-22 -375Q0 -455 22 -375Z',i%2?GOLD:'#e0702a'),1,i*TAU/28+t*.06);
    circ(CX,CY-20,378,lin(0,430,0,1160,'#7a1430','#3b0a1c'),GOLD,8);
    at(CX,CY+10,()=>{const e=8*Math.sin(t*1.6),sk=lin(0,-200,0,270,'#ffb765','#e07a2c');
      for(const k of[-1,1]){g.save();g.scale(k,1);path(`M95 -115C200 -200 ${318+e} -140 ${305+e} -10C${290+e} 95 180 120 105 65Z`,sk,'#a94c14',6);path(`M130 -75C200 -130 ${268+e} -95 ${258+e} -10C245 55 180 70 135 35Z`,'#f59a86');g.restore()}
      path('M-140 -120C-150 40 -100 120 0 130C100 120 150 40 140 -120C100 -190 -100 -190 -140 -120Z',sk,'#a94c14',6);
      path('M-88 70L-132 118L-78 104Z','#fffbe8');path('M88 70L108 92L80 98Z','#fffbe8');
      path('M-58 10C-55 120 -70 185 -15 232C40 268 118 240 112 185C106 145 58 150 62 186C40 190 28 165 34 130C42 90 55 50 58 10Z',sk,'#a94c14',6);
      for(const k of[60,95,130])path(`M-38 ${k}Q0 ${k+14} 30 ${k}`,null,'#b95a1c',5);
      for(const k of[-1,1]){path(`M${k*76-30} -18Q${k*76} -48 ${k*76+30} -18Q${k*76} 2 ${k*76-30} -18Z`,'#fff');circ(k*76,-21,11,'#26100a');path(`M${k*76-34} -56Q${k*76} -76 ${k*76+34} -56`,null,'#7a3310',6)}
      for(const k of[-20,0,20])path(`M-48 ${-95+k}Q0 ${-82+k} 48 ${-95+k}`,null,'#fff7e0',8);circ(0,-94,11,'#d8272f');
      path('M-140 -138L-165 -235L-85 -200L0 -330L85 -200L165 -235L140 -138Q0 -185 -140 -138Z',metal(-165,165),'#8a5212',5);circ(0,-215,24,'#d8272f',CREAM,5);circ(-95,-180,12,'#1f9d6b');circ(95,-180,12,'#1f9d6b')})},
  harathi(t){glow(CX,CY,560,'255,170,70',.4);const a=t*1.7,x=CX+Math.cos(a)*265,y=900+Math.sin(a)*130;
    lingam(CX,860,1.35);glow(x,y-60,430,'255,190,90',.55);plate(x,y,.62,t)},
  camphor(t,p){plate(CX,960,1.25,t,1-.55*p);
    for(let i=0;i<9;i++){const q=(t*.22+i/9)%1;g.save();g.globalAlpha*=Math.sin(q*Math.PI)*.7;circ(CX+Math.sin(q*6+i*2)*(40+q*130),700-q*330,7+rnd(i)*9,'#ffe7a8');g.restore()}},
  scent(t){for(let i=0;i<4;i++){const q=(t*.22+i/4)%1;g.save();g.globalAlpha*=(1-q)*.8;circ(CX,820,140+q*350,null,GOLD,5);g.restore()}
    plate(CX,900,.85,t,.8);
    for(let i=0;i<7;i++){const a=Math.PI*(1+(i+.5)/7),x=CX+Math.cos(a)*420,y=900+Math.sin(a)*420;glow(x,y,130,'255,200,110',.35+.3*Math.sin(t*2-i));circ(x,y-30,30,CREAM);path(`M${x-44} ${y+58}C${x-44} ${y-22} ${x+44} ${y-22} ${x+44} ${y+58}Z`,CREAM)}},
  eyes(t){const b=clamp(Math.abs(Math.sin(t*.9))*4,.08,1);glow(CX,900,520,'255,180,80',.5);
    for(const k of[-1,1])at(CX+k*225,600,()=>{const h=95*b;g.save();const e=new Path2D(`M-160 0Q0 ${-h*1.5} 160 0Q0 ${h*1.5} -160 0Z`);g.fillStyle='#fff8e8';g.fill(e);g.clip(e);circ(0,0,62,'#5b2a10');circ(0,0,32,'#150604');path('M-12 24C-32 4 -10 -18 0 -44C10 -18 32 4 12 24Z','#ffb63d');g.restore();path(`M-165 0Q0 ${-h*1.5} 165 0`,null,'#1a0608',16);path('M-160 -110Q0 -185 160 -118',null,'#1a0608',20)});
    path(`M${CX} 440C${CX-24} 500 ${CX-20} 545 ${CX} 552C${CX+20} 545 ${CX+24} 500 ${CX} 440Z`,'#d8272f');
    for(let i=0;i<14;i++){const q=(t*.4+i/14)%1,k=i%2?1:-1;g.save();g.globalAlpha*=Math.sin(q*Math.PI);circ(CX+k*225*q,890-q*250,9,'#ffe08a');g.restore()}
    plate(CX,1060,.8,t)},
  cta(t,p){const I=[['సేవ్',()=>path('M-45 -65H45V65L0 25L-45 65Z',GOLD)],['షేర్',()=>path('M-60 0L65 -58L25 65L-2 18Z',GOLD)],['కామెంట్',()=>{path('M-65 -50H65V35H-5L-40 70V35H-65Z',GOLD);for(const k of[-30,0,30])circ(k,-8,8,DARK)}]];
    diyaAt(CX,1040,.85,t);I.forEach(([n,f],i)=>{const q=ease(p*8-i*1.6),x=220+i*320;if(q<=0)return;g.save();g.globalAlpha*=q;at(x,540,()=>{circ(0,0,120,'#5a1026',GOLD,7);f()},q*(1+.04*Math.sin(t*4+i)));text(n,x,715,58,CREAM,'Anek');g.restore()})}
};
function background(t,hue){
  const B=[['#2b0716','#701a2b','#1a0410'],['#120a2e','#4a1a55','#12051c'],['#2d0d05','#7d3212','#1c0605'],['#04202a','#175052','#04141b']][hue%4];
  g.fillStyle=lin(0,0,0,H,...B);g.fillRect(0,0,W,H);glow(CX,CY,820,'255,160,70',.22);
  at(CX,CY,()=>{g.globalAlpha=.13;for(let r=0;r<3;r++)for(let i=0;i<24;i++)at(0,0,()=>path(`M0 ${-460-r*130}C-45 ${-510-r*130} -30 ${-560-r*130} 0 ${-595-r*130}C30 ${-560-r*130} 45 ${-510-r*130} 0 ${-460-r*130}Z`,null,GOLD,4),1,i*TAU/24+(r%2?-1:1)*t*.03)});
  for(let i=0;i<46;i++){const y=H-((t*(28+rnd(i)*50)+rnd(i+50)*H)%H),x=rnd(i+99)*W+22*Math.sin(t+i);g.globalAlpha=.25+.5*Math.abs(Math.sin(t*1.4+i));circ(x,y,2+rnd(i+7)*4,'#ffd37a')}g.globalAlpha=1;
  g.fillStyle=lin(0,1180,0,H,'rgba(10,2,8,0)','rgba(10,2,8,.75)');g.fillRect(0,1180,W,H-1180)}
function wrap(s,size,font,max){g.font=`${size}px ${font}, Lat`;const L=[];let l='';for(const w of s.split(' ')){const n=l?l+' '+w:w;if(l&&g.measureText(n).width>max){L.push(l);l=w}else l=n}L.push(l);return L}
let V;
function setVideo(v){V=v;v.total=v.scenes.at(-1).end}
function draw(t){
  const i=Math.max(0,V.scenes.findIndex(s=>t<s.end)),s=V.scenes[i<0?0:i],u=t-s.start,d=s.end-s.start;
  background(t,V.hue+(s.num||0));
  const a=Math.min(ease(u/.45),i==V.scenes.length-1?1:clamp((d-u)/.25));
  g.save();g.globalAlpha=a;g.translate(CX,CY);const z=.94+.06*ease(u/.6)+.03*u/d;g.scale(z,z);g.translate(-CX,-CY);ART[s.art](t,clamp(u/d));g.restore();
  g.save();g.globalAlpha=a;let size=94;while(wrap(s.head,size,'Rama',940).length>1&&size>64)size-=3;
  const hy=215-(1-ease(u/.5))*40;text(s.head,CX+(s.num?50:0),hy,s.num?size*.9:size,lin(0,hy-50,0,hy+50,'#fff3c4','#f7b23f'),'Rama','rgba(30,4,12,.9)');
  if(s.num){g.font=`${size*.9}px Rama, Lat`;const x=CX+50-g.measureText(s.head).width/2-80;circ(x,hy-4,50,'#d0312d',CREAM,6);text(String(s.num),x,hy,62,'#fff','Anek')}g.restore();
  const c=s.caps.find(c=>u>=c.a&&u<c.b);
  if(c){const L=wrap(c.text,72,'Anek',930),pop=.94+.06*ease((u-c.a)/.18);at(CX,1375,()=>L.forEach((l,k)=>text(l,0,(k-(L.length-1)/2)*104,72,'#fff','Anek','rgba(12,2,8,.95)')),pop)}
  g.fillStyle='rgba(255,255,255,.15)';g.fillRect(0,0,W,8);g.fillStyle=GOLD;g.fillRect(0,0,W*t/V.total,8);
}
