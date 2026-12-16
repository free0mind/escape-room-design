const {chromium}=require('playwright'),{pathToFileURL}=require('url'),assert=require('node:assert'),path=require('path');
const root=path.resolve(__dirname,'../..');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run']});
 try{
  const p=await b.newPage({offline:true,viewport:{width:1460,height:944}});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  const url=pathToFileURL(path.join(root,'deliverables/03_CAD/全程人员调度.html')).toString();
  const snap=k=>p.screenshot({path:path.join(root,'.build/walk-'+k+'.png')})
  await p.goto(url);
  assert(!errors.length,errors.join(' '));await snap('large');
  const click=s=>p.locator(s).first().click({timeout:4000})
  await click('#play');await p.waitForTimeout(680);await click('#play');assert.notEqual(await p.locator('#now').innerText(),'34:38');
  for(let n=4;n<=7;n++){
    await click('[data-n="'+n+'"]');
    const stats=await p.evaluate(()=>{
      let max=0,times=[...new Set([0,...seq.map(e=>e[0]),...data.edges,...data.passes.map(e=>e[0]),...data.cues.map(e=>e[0]),...Object.values(current().tracks).flatMap(o=>o.p.map(a=>a[0]))])];
      for(let t of times){
        s=t;update();
        let roles=[...id('live').querySelectorAll('g')].map(g=>g.dataset.key);
        if(roles.length!==new Set(roles).size)throw Error('same actor twice '+s);
        let cnt=roles.filter(r=>/^[AB]/.test(r)).length;
        if(s>=23&&s<=4127&&cnt!==n)throw Error(n+' missing guest '+t+' '+roles);
        if(/NaN|Infinity|undefined/.test(id('plan').innerHTML))throw Error('coords '+s);
        max=Math.max(cnt,max);
      }
      jump(4200);return [times.length,max,id('now').textContent]
    });
    console.log(n,stats);assert.equal(stats[1],n);assert.equal(stats[2],'70:00');
  }
  await click('[data-t="2714"]');assert((await p.locator('#pass').innerText()).includes('H1'));
  await click('[data-person="F"]');await p.locator('#look').selectOption('auto');await snap('detail');
  for(let i=0;i<56;i++){
   await p.locator('#gotoTouch').selectOption(String(i));
   assert(await p.locator('#touch path').count()>0,'missed mark '+i);
   assert(await p.locator('#handling').isVisible(),'label '+i);
   if(i===29)await snap('touch')
  }
  await click('[data-t="2010"]');await click('[data-person="A1"]');
  await p.locator('#look').selectOption('all');
  for(let w of [820,390,320]){
   await p.setViewportSize({width:w,height:920});await snap(w);
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow '+w)
  }
  assert(!errors.length,errors.join(' '));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
