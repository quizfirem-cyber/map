// node captions.js <captions.txt> <outdir>  -> transparent PNG per caption + concat list for ffmpeg
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const [,,src,out]=process.argv;
(async()=>{fs.mkdirSync(out,{recursive:true});const C=[];for(const l of fs.readFileSync(src,'utf8').trim().split('\n')){const m=l.match(/^(\S+) (\S+) (.*)$/),p=m[3].split('|'),T=p.reduce((s,x)=>s+x.length+3,0);let t=+m[1];for(const x of p){const b=t+(m[2]-m[1])*(x.length+3)/T;C.push([t,b,x]);t=b}}
const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage();await p.goto('file://'+path.resolve(__dirname,'page.html'));await p.evaluate(()=>Promise.all([document.fonts.load('60px Tiro','గుడి'),document.fonts.load('60px TiroLat','1?')]));
const png=async(f,s)=>fs.writeFileSync(`${out}/${f}.png`,Buffer.from(await p.evaluate(s=>{g.clearRect(0,0,W,H);if(s){
// Reels layout on a 1080x1920 frame: keep clear of the top 250, the bottom 450 (name, description, audio) and the right 140 (buttons, lower half).
const F='Tiro, TiroLat',MAX=780,BASE=1284;let z=100;while(wrap(s,z,F,MAX).length>2&&z>80)z-=2;const L=wrap(s,z,F,MAX),lh=z*1.42,y0=BASE-(L.length-1)*lh/2;
L.forEach((l,k)=>{const y=y0+k*lh;g.font=`${z}px ${F}`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
g.save();g.shadowColor='rgba(0,0,0,.75)';g.shadowBlur=22;g.shadowOffsetY=5;g.strokeStyle='#120308';g.lineWidth=20;g.strokeText(l,540,y);g.restore();
g.strokeStyle='#fff';g.lineWidth=3.5;g.strokeText(l,540,y);g.fillStyle='#fff';g.fillText(l,540,y)})}return cv.toDataURL('image/png').slice(22)},s),'base64'));
await png('blank','');let L='ffconcat version 1.0\n',t=0,i=0;for(const [a,e,x] of C){if(a>t+.001)L+=`file blank.png\nduration ${(a-t).toFixed(3)}\n`;await png('c'+i,x);L+=`file c${i++}.png\nduration ${(e-a).toFixed(3)}\n`;t=e}fs.writeFileSync(out+'/list.txt',L+'file blank.png\nduration 1\nfile blank.png\n');await b.close()})();
