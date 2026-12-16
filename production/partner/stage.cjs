/* In-house, offline capture of the shipped site. No profile, network or OS recording. */
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'../..'),site=path.join(root,'deliverables'),tmp=path.join(root,'.build','partner');
const pages={home:'index.html',desk:'02_时间轴/全场联排.html',script:'02_时间轴/并轨排练本.html',eye:'04_Blender/逐人跟场.html',plan:'03_CAD/全程人员调度.html',set:'04_Blender/三维图鉴.html',mech:'05_机电/机关运动剖视.html'};
for(const name of ['frames','probe','logs','graphics','media','review','doc','sound','static','shots'])fs.mkdirSync(path.join(tmp,name),{recursive:true});
const check=(a,msg)=>{if(!a)throw Error(msg)};
const until=async p=>p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
async function images(p){
 let bad=await p.evaluate(async()=>{const bad=[];await Promise.all([...document.images].map(async m=>{m.loading='eager';try{await m.decode()}catch(e){bad.push(m.src)}}));return bad});check(!bad.length,'broken '+bad.join(' '));
}
async function withChrome(work){
 let browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--no-first-run','--disable-background-networking','--disable-sync','--mute-audio','--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--enable-unsafe-swiftshader']});
 try{await work(browser)}finally{await browser.close()}
}
async function open(b,kind,fragment='',width=1440,height=732,dpr=1920/width){
 let p=await b.newPage({viewport:{width,height},deviceScaleFactor:dpr,offline:true,reducedMotion:'reduce',locale:'zh-CN',colorScheme:'dark'});
 p.setDefaultTimeout(12000);p.issues=[];
 p.on('pageerror',e=>{console.log(kind,'page error',String(e),e.stack?.slice(0,470));p.issues.push(String(e))});
 await p.goto(pathToFileURL(path.join(site,pages[kind])).href+fragment,{waitUntil:'load',timeout:26000});
 await p.addStyleTag({content:'html{scroll-behavior:auto!important}*{transition:none!important;caret-color:transparent!important}::-webkit-scrollbar{display:none!important}'});
 await p.evaluate(async()=>{await document.fonts.ready;for(let a of document.querySelectorAll('audio,video'))a.muted=true});
 if(kind==='home')await images(p);
 if(kind==='eye')await p.waitForSelector('#camera[data-ready="1"]',{timeout:24000});
 if(kind==='mech'||kind==='set'){await p.waitForSelector('[data-ready]',{timeout:24000});await p.waitForFunction(()=>typeof ready!=='undefined'&&ready&&!pending,null,{timeout:18000})}
 await until(p);
 p.capture=await p.context().newCDPSession(p);
 return p
}
async function coords(p,selectors){
 return p.evaluate(arr=>Object.fromEntries(arr.map(sel=>[sel,[...document.querySelectorAll(sel)].map(a=>{let b=a.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(x=>+x.toFixed(2))})])),selectors)
}
async function save(p,name,quality=98){
 check(!p.issues.length,p.issues.join(', '));
 const img=await p.capture.send('Page.captureScreenshot',{format:'jpeg',quality,fromSurface:true,captureBeyondViewport:false,optimizeForSpeed:false});
 fs.writeFileSync(name,Buffer.from(img.data,'base64'))
}
const probe=async(p,name)=>{await until(p);await save(p,path.join(tmp,'probe',name+'.jpg'))};
module.exports={root,site,tmp,pages,withChrome,open,images,check,coords,probe,until,save};
