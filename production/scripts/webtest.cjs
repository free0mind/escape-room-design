const path=require('path'),fs=require('fs');
const {pathToFileURL}=require('url');
const {chromium}=require('playwright');
const ROOT=path.resolve(__dirname,'../..'),dir=path.join(ROOT,'deliverables');
function fail(x,n){if(!x)throw new Error('failed: '+n);}
async function run(){
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run']});
 try {
 const pg=await b.newPage({viewport:{width:1536,height:1050},offline:true}),err=[];
 pg.on('pageerror',e=>err.push(String(e)))
 const url=part=>pathToFileURL(path.join(dir,part)).toString()
 const click=sel=>pg.locator(sel).click({timeout:5000}),num=sel=>pg.locator(sel).count();
 const snap=nm=>pg.screenshot({path:path.join(ROOT,'.build/'+nm+'.png')});
 await pg.goto(url('02_时间轴/并轨排练本.html'));await pg.waitForSelector('tbody tr',{timeout:3000});
 fail(await num('tbody tr')===119,'rows');
 fail(await num('p[data-at]')===700,'cue tips');
 fail(await num('[data-lamp]')===171,'lighting');
 fail(await num('[data-bus]')===82,'buses');fail(await num('[data-ins]')===9,'stand-ins');
 fail(await num('[data-sfx]')===734,'foley');fail(await num('[data-leaf]')===48,'manual portals');
 fail(await pg.locator('p[data-at="2435.3"] time').textContent()==='40:35.3','decimal clock');
 await click('#split');fail(await num('#live article')===2,'two tracks');
 await snap('call-sheet');
 const topgap=await pg.evaluate(()=>document.querySelector('tr.current').getBoundingClientRect().top-document.querySelector('#view').getBoundingClientRect().top);fail(topgap>0&&topgap<90,'scroll gap '+topgap);

 await click('[data-track="B"]');fail(await num('tbody tr')===101,'branch');
 await click('#ex');
 await pg.locator('#role').selectOption('L');
 fail(await num('tr.b')>0,'L path');await click('#zero');
 await pg.locator('#q').fill('Q2930B');fail(await num('tbody tr')===1,'search');
 await click('#next');fail(await pg.locator('#tm').textContent()==='29:30','seek');
 await pg.locator('[data-at="1791"]').click();fail(await pg.locator('#tm').textContent()==='29:51','subcue');
 await click('#play');await pg.waitForTimeout(730);await click('#play');fail(await pg.locator('#tm').textContent()!=='29:51','play');
 await click('#merge');fail(await num('#live article')===1,'merge');
 await pg.setViewportSize({width:412,height:920});await snap('call-mobile');
 fail(await pg.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),'mobile width')
 await pg.setViewportSize({width:1680,height:1080});
 await pg.pdf({path:path.join(ROOT,'.build/call-check.pdf'),format:'A3',landscape:true,preferCSSPageSize:true,printBackground:true});
 await pg.goto(url('02_时间轴/70分钟流程图.svg'));await pg.evaluate(()=>document.fonts.ready)
 let spills=await pg.evaluate(()=>{
 const a=[];
 for(let g of document.querySelectorAll('g[id]')){
  const solo=!/[AB]$/.test(g.id);
  for(const t of g.querySelectorAll('text')){
   let b=t.getBBox(),limit=solo?(b.x<535?532:b.x<1125?1117:1660):(b.x<908?901:1662);
   if(b.x+b.width>limit)a.push([g.id,t.textContent,Math.round(b.x+b.width-limit)]);
  }
 }
 return a});
 console.log('SVG spills',spills);
 await pg.evaluate(()=>{let s=document.documentElement;s.setAttribute('height',1080);s.setAttribute('viewBox','0 0 1680 1080')});
 await snap('flow')
 await pg.evaluate(()=>document.documentElement.setAttribute('viewBox','0 3444 1680 1080'));
 await snap('flowbranch')
 await pg.setViewportSize({width:1440,height:900});
 await pg.goto(url('04_Blender/玩家眼位全景.html'));
 await pg.waitForSelector('canvas[data-loaded="01show"]',{timeout:5500});
 await snap('sphere1');
 await pg.mouse.move(640,331);await pg.mouse.down();await pg.mouse.move(202,330,{steps:4});await pg.mouse.up();
 const turned=await pg.evaluate(()=>spin);fail(turned>.3,'drag to look');
 await click('#lit');await pg.waitForSelector('canvas[data-loaded="01review"]',{timeout:5500});
 fail(await pg.evaluate(()=>spin)===turned,'retain orientation');await snap('sphere2');
 for(let n=2;n<=8;n++){
  await pg.keyboard.press(String(n));await pg.waitForSelector('canvas[data-loaded="0'+n+'review"]',{timeout:6000});
  await click('#dark');await pg.waitForSelector('canvas[data-loaded="0'+n+'show"]',{timeout:6000});
  if(n===4)await snap('sphere4');if(n<8)await click('#lit');
 }
 await pg.setViewportSize({width:390,height:854});await pg.waitForTimeout(310);await snap('sphere8-mobile');
 fail(await pg.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),'pano mobile size');
 await pg.keyboard.press('h');fail(await pg.evaluate(()=>document.body.classList.contains('quiet')),'hide interface');
 await pg.goto(url('02_时间轴/并轨排练本.html')+'#Q2930B');
 await pg.locator('#listen').selectOption('B');await click('#play');await pg.waitForTimeout(1200);
 const mt=await pg.evaluate(()=>{let o=document.querySelector('audio');return [o.currentTime,o.duration,o.paused,o.error?.message]});
 console.log('Sound check: ',mt);fail(mt[0]>390&&mt[0]<394&&mt[1]===750&&!mt[2],'B timeline seek');
 await click('#play');

 if(fs.existsSync(path.join(dir,'08_预演/01_被拖走.mp4'))){
  await pg.locator('#jump').selectOption('POV01');
  await pg.waitForFunction(()=>{let v=document.querySelector('video');return v&&v.readyState>=2},null,{timeout:4800})
  fail(await pg.locator('#tm').textContent()==='06:00','POV time');await click('#play');await pg.waitForTimeout(1170);
  fail(await pg.evaluate(()=>[...document.querySelectorAll('video')].every(v=>v.muted&&!v.paused&&v.currentTime>.45)),'POV play');
  await click('#play');await snap('inbook');
  for(const [key,at,f] of [['POV04',1775,140],['POV08',3814,99],['POV08G',3922,142]]){
   await pg.locator('#jump').selectOption(key);
   fail(await num('[data-key="'+key+'"] video')===1,'jump '+key);
   await pg.evaluate(t=>move(t),at);
   await pg.waitForFunction(([key,f])=>{let v=document.querySelector('[data-key="'+key+'"] video');return v?.readyState>=2&&v.muted&&!v.seeking&&Math.abs(v.currentTime-f/24)<.025},[key,f],{timeout:4900});
   fail(await pg.evaluate(()=>document.querySelector('video').paused),'master pause '+key)
  }
  for(const gap of [3802,3816,3865,3921.9,3926.1]){
    await pg.evaluate(s=>move(s),gap);fail(await num('[data-key^="POV08"] video')===0,'skip finale '+gap)
  }
  if(fs.existsSync(path.join(dir,'06_素材/放映带/P22_病区旧带.mp4'))){
    if(fs.existsSync(path.join(dir,'06_素材/放映带/G5_抵站.mp4'))){
     for(const [key,at,dur] of [['G2D',710,137],['G2S',910,16],['G5R',2290,140],['G5U',2430,27],['G5S',2620,54]]){
       await pg.locator('#jump').selectOption(key);await pg.evaluate(t=>move(t),at+4);
       await pg.waitForFunction(([key,dur])=>{let v=document.querySelector('[data-key="'+key+'"] video');return v?.readyState>=2&&!v.seeking&&v.duration===dur&&Math.abs(v.currentTime-4)<.10},[key,dur],{timeout:10000});
     }
     await pg.evaluate(()=>move(794));await pg.waitForFunction(()=>[...document.querySelectorAll('video')].every(v=>v.readyState>=2&&!v.seeking));
     const duo=await pg.evaluate(()=>[...document.querySelectorAll('video')].map(v=>v.currentTime).sort((a,b)=>a-b));
     fail(duo.length===2&&Math.abs(duo[0]-4)<.08&&Math.abs(duo[1]-84)<.08,'shaft sync '+duo);await snap('shaftduo');
    }
    if(fs.existsSync(path.join(dir,'06_素材/放映带/G6_回风替影.mp4'))){
     await pg.evaluate(()=>move(3240));fail(await num('[data-key="G6F"] video')===0,'M live is the default');
     await pg.locator('#jump').selectOption('G6F');
     fail(await pg.locator('#shadow').isChecked(),'activate the cover cut');
     fail(await pg.locator('#tm').textContent()==='53:56','G6F in point');
     await pg.evaluate(()=>move(3240));
     await pg.waitForFunction(()=>{let v=document.querySelector('[data-key="G6F"] video');return v?.readyState>=2&&!v.seeking&&v.duration===16&&Math.abs(v.currentTime-4)<.10},null,{timeout:10000});
     await snap('cover-m');await pg.locator('#shadow').uncheck();fail(await num('[data-key="G6F"] video')===0,'M back live');
     await pg.locator('#shadow').check();await pg.evaluate(()=>move(3252));fail(await num('[data-key="G6F"] video')===0,'G6F out point');
     await pg.locator('#shadow').uncheck();
    }
    await pg.locator('#jump').selectOption('P22');await click('[data-track="*"]');
    await pg.evaluate(()=>move(1505));await pg.waitForFunction(()=>{let v=document.querySelector('video');return v?.readyState>=2&&!v.seeking},null,{timeout:6000});
    fail(await pg.evaluate(()=>Math.abs(document.querySelector('video').currentTime-45)<.07),'p22 local timestamp');await snap('p22track')
    if(fs.existsSync(path.join(dir,'08_预演/03_铝罐.mp4'))){
     await pg.evaluate(()=>move(1581));await pg.waitForFunction(()=>[...document.querySelectorAll('video')].every(v=>v.readyState>=2&&!v.seeking));
     fail(await num('video')===2,'two panels');await snap('av-pair')
    }
  }
  await pg.evaluate(()=>move(4200));fail(await num('video')===0,'end cue');fail(await pg.locator('#tm').textContent()==='70:00','show end')
 }
 if(fs.existsSync(path.join(dir,'index.html'))&&process.argv.includes('all')){
  await pg.setViewportSize({width:1520,height:1010});await pg.goto(url('index.html'));
  await pg.waitForLoadState('networkidle');await snap('home');
  const broken=await pg.evaluate(()=>[...document.querySelectorAll('img')].filter(v=>v.loading!=='lazy'&&!v.naturalWidth).map(v=>v.src))
  fail(!broken.length,'images: '+broken)
  await pg.setViewportSize({width:393,height:883});await snap('mobile')
  fail(await pg.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),'home mobile width')
 }
 console.log('Errors',err);fail(!err.length,'runtime');fail(!spills.length,'SVG columns');
 }finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
