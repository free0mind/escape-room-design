/* Read-only validation of the local publication, no network or live profile. */
const path=require('path'),fs=require('fs'),{pathToFileURL}=require('url'),{chromium}=require('playwright')
const root=path.resolve(__dirname,'../..'),out=path.join(root,'deliverables'),temp=path.join(root,'.build')
const assert=(b,t)=>{if(!b)throw Error(t)}
const url=pathToFileURL(path.join(out,'index.html')).href
const final=process.argv.includes('release')
async function run(){
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run']})
 try{
 const context=await browser.newContext({offline:true,viewport:{width:1460,height:1000},reducedMotion:'reduce'}),p=await context.newPage(),errors=[]
 p.on('pageerror',e=>errors.push(String(e)));p.on('requestfailed',req=>{if(!req.failure()?.errorText.includes('ABORT'))errors.push(req.url()+' '+req.failure()?.errorText)})
 const page=s=>p.locator(s),click=(s,n=0)=>page(s).nth(n).click({timeout:5200}),play=async()=>{
   await p.waitForFunction(()=>document.querySelector('dialog[open] video, dialog[open] audio')?.readyState>=2,null,{timeout:8000})
   return p.evaluate(()=>{const m=document.querySelector('dialog[open] video,dialog[open] audio');return [m.duration,m.paused,m.videoWidth]})
 }
 const snap=async(id,tag='')=>{
    await p.evaluate(section=>{const el=document.getElementById(section);el.scrollIntoView({block:'start'})},id)
    await p.waitForTimeout(95)
    await p.screenshot({path:path.join(temp,'review-'+id+tag+'.png')})
 }
 const end=async()=>{await p.keyboard.press('Escape');await p.waitForFunction(()=>!document.querySelector('dialog[open],#screen *'))}
 const loadImages=async()=>await p.evaluate(async()=>{let failures=[];await Promise.all([...document.images].map(async img=>{img.loading='eager';try{await img.decode()}catch(e){failures.push(img.src)}}));return failures})
 await p.goto(url)
 assert((await loadImages()).length===0,'initial images')
 assert(await page('.stageTabs button').count()===6,'tabs')
 for(let i=0;i<6;i++){
   await click('#zones button',i);assert((await loadImages()).length===0,'zone images')
   assert(await page('[data-map].active').getAttribute('data-map')==='R'+(i+1),'map '+i)
   await page('[data-map]').nth((i+2)%6).focus();await p.keyboard.press('Enter')
   assert(await page('.stageTabs button').nth((i+2)%6).getAttribute('aria-pressed')==='true','zone '+i)
 }
 await click('#zones button',2);await click('#goEye')
 for(let i=0;i<8;i++){
    await click('.shots button',i);assert((await loadImages()).length===0,'shot '+i)
    await p.locator('#swipe').focus();await p.keyboard.press(i%2?'End':'Home')
    const sr=await p.evaluate(()=>[document.getElementById('swipe').value,document.getElementById('compare').style.getPropertyValue('--split')])
    assert(sr[0]+'%'===sr[1],'scrub')
    const src=async()=>decodeURIComponent(await page('#darkImage').getAttribute('src'))
    assert((await src()).includes('压光.jpg'),'low still')
    await click('#toggleEye');assert((await src()).includes('暗场.jpg'),'review still')
    assert((await loadImages()).length===0,'third still')
    await click('#toggleEye')
    if(final)assert((await page('#watch').innerText()).includes('压光'),'dim playable')
    if(final||await page('#watch').count()){
      await click('#watch');const [dur,paused,w]=await play()
      assert(w===1920&&dur===10&&!paused,'POV '+i+' '+dur+' '+w+' '+paused);await end()
    }
 }
 await page('#swipe').evaluate(el=>{el.value=62;el.dispatchEvent(new Event('input'))});await click('.shots button',2)
 for(let i=0;i<3;i++){await click('#look button',i);assert((await loadImages()).length===0,'overview');await click('#planZoom');await end()}
 await click('#look button',0)
 for(let i=0;i<4;i++){await click('#moment button',i);assert((await loadImages()).length===0,'blocking');await click('#blocking .showcase');await end()}
 await click('#moment button',1)
 for(let i=0;i<await p.locator('#tapes button').count();i++){await click('#tapes button',i);const [duration,paused,w]=await play();assert([720,1024].includes(w)&&duration>=16&&!paused,'plate '+i);await end()}
 for(let i=0;i<7;i++){
   await click('#music button',i)
   await p.waitForFunction(()=>{let a=document.querySelector('#amusic');return !a.paused&&a.readyState>=2&&a.currentTime>0},null,{timeout:8000})
   assert(await page('.playing').count()===1,'music active')
   await click('#music button',i)
 }
 if(final)assert(await p.locator('#tapes button').count()===9,'all nine projection films');
 if(final||await page('#teaser').isVisible()&&!(await page('#teaser').evaluate(b=>b.hidden))){
   await click('#teaser');const [duration,paused,width]=await play();
   assert(duration===30&&!paused&&width===1080&&await page('dialog video').evaluate(v=>v.videoHeight===1920),'portrait spot');
   assert(await page('#chapters').isHidden(),'no chapters in the spot');
   await end()
 }
 if(final){
   await click('#tour');assert((await play())[0]===34,'tour');await end();
   await click('#feature');assert((await play())[0]===180,'feature');
   assert(await page('#chapters option').count()===19,'chapters')
   for(const stamp of ['23','90','170']){
      await page('#chapters').selectOption(stamp);await p.waitForFunction(value=>{let m=document.querySelector('video');return m&&!m.seeking&&Math.abs(m.currentTime-value)<2},+stamp,{timeout:10000})
   }
   await end()
 }
 await click('[data-dir="03"]');assert(await page('.indexrow').count()===17,'spatial dxfs')
 await click('[data-dir="05"]');assert(await page('.indexrow').count()===5,'mechanism dxfs')
 await click('[data-query]');assert(await page('.indexrow').count()===7,'zone ambience')
 await click('#clear');await p.keyboard.press('/');await page('#query').fill('铝罐 blend')
 assert((await page('.indexrow').count())>=1,'tin found');await click('#clear')
 for(const wd of [1460,1050,915,780,692,420,393,360,320]){
   await p.setViewportSize({width:wd,height:wd>800?1000:880})
   const spills=await p.evaluate(()=>[document.documentElement.scrollWidth,
    [...document.querySelectorAll('button,div,section,a,svg,nav,header')].filter(el=>el.getBoundingClientRect().width>0&&el.scrollWidth>el.clientWidth+4&&!['hero','showcase','plate'].includes(el.className)).map(el=>[el.tagName,el.id||String(el.className),el.scrollWidth-el.clientWidth]).slice(0,8)])
   console.log('Width',wd,JSON.stringify(spills))
   assert(spills[0]<=wd,'viewport')
   if(wd===1460||wd===393)for(let id of ['top','story','experiences','space','machines','library','posters','index'])await snap(id,wd)
 }
 assert(!errors.length,'errors '+errors.join(','))
 console.log('OK six zones, eight pairs, angles, video and audio, filters and widths')
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})

