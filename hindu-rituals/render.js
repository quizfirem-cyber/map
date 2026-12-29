// node render.js <timeline.json> <out.mp4> [audio.wav]   |  node render.js <timeline.json> <dir> --stills
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),path=require('path');
const [,,tl,out,extra]=process.argv,FPS=30,N=4;
(async()=>{
  const v=JSON.parse(fs.readFileSync(tl)),b=await chromium.launch({args:['--allow-file-access-from-files']});
  const pages=await Promise.all([...Array(N)].map(async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+path.resolve(__dirname,'page.html'));
    await p.evaluate(async v=>{await Promise.all([document.fonts.load('60px Rama','గుడి'),document.fonts.load('60px Anek','గుడి'),document.fonts.load('60px Lat','1?')]);setVideo(v)},v);return p}));
  const shot=async(p,t)=>Buffer.from(await p.evaluate(t=>{draw(t);return cv.toDataURL('image/jpeg',.93).slice(23)},t),'base64');
  if(extra==='--stills'){fs.mkdirSync(out,{recursive:true});let i=0;for(const s of v.scenes)fs.writeFileSync(`${out}/${v.id}-${i++}.jpg`,await shot(pages[0],s.start+(s.end-s.start)*.62));return b.close()}
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',FPS,'-c:v','mjpeg','-i','-',...(extra?['-i',extra]:[]),'-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],{stdio:['pipe','inherit','inherit']});
  const done=new Promise((r,j)=>ff.on('close',c=>c?j(Error('ffmpeg '+c)):r()));
  const total=Math.round(v.scenes.at(-1).end*FPS);
  for(let f=0;f<total;f+=N){const fr=await Promise.all(pages.slice(0,Math.min(N,total-f)).map((p,k)=>shot(p,(f+k)/FPS)));for(const x of fr)if(!ff.stdin.write(x))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();await done;await b.close();console.log(out,total/FPS+'s')
})().catch(e=>{console.error(e);process.exit(1)});
