/* Offline desktop & phone playback checks. No screen recording or live profiles. */
const {root,tmp,withChrome,check,until,save}=require('./stage.cjs');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const dir=path.join(root,'合作演示'),review=path.join(tmp,'review');
const look=process.argv.includes('layout');
async function layout(b,w,h){
 const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,offline:true,locale:'zh-CN'});
 p.issues=[];p.on('pageerror',e=>p.issues.push(String(e)));p.setDefaultTimeout(18000);
 if(look){
  const cache=path.join(review,'stage-'+w+'.html');
  fs.writeFileSync(cache,fs.readFileSync(path.join(dir,'index.html'),'utf8').replace('十二号站_合作伙伴介绍_分享版.mp4','../media/pre.mp4').replace('封面.jpg',pathToFileURL(path.join(dir,'封面.jpg')).href));
  await p.goto(pathToFileURL(cache).href)
 }else await p.goto(pathToFileURL(path.join(dir,'index.html')).href);
 await p.waitForFunction(()=>document.querySelector('video').readyState>0);
 await p.evaluate(()=>document.fonts.ready);await until(p);
 const dims=await p.evaluate(()=>{
  const nav=document.querySelector('nav'),span=document.querySelector('video'),header=document.querySelector('h1');
  return [document.documentElement.scrollWidth,nav.offsetHeight,span.offsetHeight,header.scrollHeight,document.querySelectorAll('button').length,span.duration];
 });
 check(dims[0]<=w&&dims[1]>190&&dims[2]>170&&dims[4]===19,'layout '+dims);
 console.log('layout',w,h,dims.join('/'));
 p.capture=await p.context().newCDPSession(p);
 await save(p,path.join(review,'viewer'+w+'.jpg'),94);
 if(look){await p.close();return}
 check(dims[5]===360,'wrong duration');
 await p.evaluate(()=>document.querySelector('video').muted=true);
 for(const j of (w===1440?Array.from({length:19},(_,i)=>i):[10,18,0])){
  const hit=p.locator('#chapters button').nth(j),start=Number(await hit.getAttribute('data-start'));
  await hit.click();
  await p.waitForFunction(([start,j])=>{
    const vid=document.querySelector('video');
    return vid.readyState>=2&&!vid.seeking&&vid.currentTime>start+.065&&!vid.paused&&vid.currentTime<start+1.9&&
        document.querySelectorAll('#chapters button')[j].getAttribute('aria-current')==='true';
  },[start,j]);
  await p.evaluate(()=>document.querySelector('video').pause());
  if(j===9||j===16)await save(p,path.join(review,'viewer'+w+'-'+j+'.jpg'),94)
 }
 if(w===1440){
  for(const master of [false,true]){
   if(master){
    const big=path.join(dir,'十二号站_合作伙伴介绍.mp4');
    if(!fs.existsSync(big))continue;
    await p.evaluate(u=>document.querySelector('video').src=u,pathToFileURL(big).href)
    await p.waitForFunction(()=>document.querySelector('video').readyState>0);
   }
   for(const t of [23.81,203.81,354.81,358.55]){
    await p.evaluate(async t=>{let v=document.querySelector('video');v.currentTime=t;await v.play()},t);
    await p.waitForFunction(t=>{let v=document.querySelector('video');return v.currentTime>t+.77&&v.readyState>1&&!v.error},t);
    await p.evaluate(()=>document.querySelector('video').pause())
   }
   console.log('Joins OK',master?'master':'portable');
  }
 }
 check(!p.issues.length,'browser errors '+p.issues.join('/'));
 await p.close()
}
withChrome(async b=>{for(const [w,h]of [[1440,900],[1280,720],[390,844]])await layout(b,w,h)}).catch(e=>{console.error(e);process.exitCode=1})
