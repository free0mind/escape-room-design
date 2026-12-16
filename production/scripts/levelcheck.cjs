const path=require('path'),fs=require('fs'),{pathToFileURL}=require('url'),{chromium}=require('playwright')
const root=path.resolve(__dirname,'../..'),out=path.join(root,'deliverables'),temp=path.join(root,'.build')
const assert=(b,t)=>{if(!b)throw Error(t)}
const url=pathToFileURL(path.join(out,'08_预演/两版对照.html')).href
async function run(){
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run']})
 try{
 const context=await browser.newContext({offline:true,viewport:{width:1480,height:1000},reducedMotion:'reduce'}),p=await context.newPage(),errors=[]
 p.on('pageerror',e=>errors.push(String(e)));p.on('requestfailed',req=>{if(!req.failure()?.errorText.includes('ABORT'))errors.push(req.url()+' '+req.failure()?.errorText)})
 const page=s=>p.locator(s),click=(s,n=0)=>page(s).nth(n).click({timeout:5400})
 const final=process.argv.includes('release')
 const settle=async()=>p.waitForFunction(()=>[ref,low].every(v=>v.readyState>=2&&!v.seeking)&&Math.abs(ref.currentTime-low.currentTime)<.01,null,{timeout:10000})
 await p.goto(url+'#3')
 assert(await p.evaluate(()=>i===2&&book.length===8),'hash')
 await click('[data-at]',1)
 for(const w of [1480,1050,915,780,692,420,393,360,320]){
   await p.setViewportSize({width:w,height:w>800?1000:862})
   assert(await p.evaluate(()=>document.documentElement.scrollWidth)<=w,'overflow at '+w)
   if([1480,393].includes(w))await p.screenshot({path:path.join(temp,'dual-'+w+'.png')})
 }
 await p.setViewportSize({width:1460,height:975})
 assert(await p.evaluate(async()=>{await Promise.all([...document.images].map(img=>img.decode()));return true}),'all images')
 for(let j=0;j<8;j++){
   await click('#bank button',j)
   await click('[data-at]',j%3)
   assert(await p.evaluate(k=>k===i&&location.hash==='#'+(k+1)&&+$('divider').value===[100,50,0][k%3],j),'change '+j+' '+await p.evaluate(()=>[i,location.hash,$('divider').value])+' '+errors.join())
   let ready=await p.evaluate(()=>live)
   if(final)assert(ready,'missing clip '+j)
   if(!ready){
     assert(await p.evaluate(()=>$('run').disabled&&frame===book[i].aside),'static')
     // Developer test for the two-stream timing before a second render is available.
     if(j!==0||!(await p.evaluate(()=>book[0].main)))continue
     await p.evaluate(()=>{book[0].dim=book[0].main;change(0)})
   }
   await settle();if(await p.evaluate(()=>ref.muted))await click('#audio');await click('#go');await settle()
   assert(await p.evaluate(()=>Math.abs((frame+.5)/24-ref.currentTime)<.002&&frame===book[i].aside&&low.muted&&!ref.muted),'jump')
   await click('#prev');await settle()
   assert(await p.evaluate(()=>frame===book[i].aside-1),'frame -')
   await click('#next');await settle()
   await page('#rate').selectOption(j%2?'0.5':'1')
   await click('#run')
   try{await p.waitForFunction(()=>active&&frame>book[i].aside+4&&!low.paused&&!ref.paused,null,{timeout:8000})}
   catch(e){
      console.error(await p.evaluate(()=>({active,frame,i,live,token,hidden:document.hidden,msg:$('catch').textContent,players:[ref,low].map(z=>[z.readyState,z.currentTime,z.paused,z.ended,z.seeking,z.error?.message])})),errors);throw e
   }
   await click('#run');await settle()
   assert(await p.evaluate(()=>!active&&low.paused&&ref.paused&&Math.abs(ref.currentTime-low.currentTime)<.001),'sync')
   if(await p.evaluate(()=>ref.muted)){
       assert(await p.evaluate(()=>lastFallback&&$('audio').textContent==='开声'),'sound fallback')
       console.log('Stable muted fallback',j)
   }
   await click('#shade');assert(await p.evaluate(()=>document.body.classList.contains('focus')),'focus')
   await p.keyboard.press('Escape')
   await page('#track').focus();await p.keyboard.press('End');await settle()
   assert(await p.evaluate(()=>!document.body.classList.contains('focus')&&frame===239),'end')
 }
 assert(!errors.length,errors.join())
 console.log('Dual browser check passed',await p.evaluate(()=>book.map(o=>o.main&&o.dim&&o.main!==o.dim?o.tag:'-')))
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
