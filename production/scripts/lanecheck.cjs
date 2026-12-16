const {chromium}=require('playwright'),{pathToFileURL}=require('url'),assert=require('node:assert'),path=require('path');
const root=path.resolve(__dirname,'../..');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run']});
 try{
  const p=await b.newPage({offline:true,viewport:{width:1460,height:920}});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  const url=pathToFileURL(path.join(root,'deliverables/02_时间轴/检修廊调度.html')).toString();
  const snap=k=>p.screenshot({path:path.join(root,'.build/lane-'+k+'.png')})
  await p.goto(url);
  assert(!errors.length,errors.join(' '));await snap('large');
  assert.equal(await p.locator('.actor').count(),2);
  const click=s=>p.locator(s).first().click({timeout:4000})
  await click('#play');await p.waitForTimeout(600);await click('#play');assert.notEqual(await p.locator('#time').innerText(),'43:14');
  for(let n=4;n<=7;n++){
    await p.locator('#n').selectOption(String(n));
    await click('[data-at="2028"]');
    const cnt=await p.locator('.actor').count();assert.equal(cnt,2+Math.floor(n/2));
    const stats=await p.evaluate(()=>{
      let worst={},mx=0;
      for(let i=0;i<=4200;i+=.5){
        t=i;const f=active(Q.cast.concat(Q.groups[+el('n').value]));
        const set=new Set(f.map(r=>r.r.actor));
        if(f.length!==set.size)throw Error('booking collision '+t);
        if(f.some(r=>r.tr)&&f.some(r=>!r.tr))throw Error('passage mixing '+t);
        if(f.length>mx)mx=f.length;
        for(let {r,x,y} of f)if(!isFinite(x)||!isFinite(y))throw Error('bad coords '+t)
      }
      jump(4200);return [mx,el('time').textContent]
    });
    console.log(n,stats);assert.equal(stats[1],'70:00');
  }
  await p.setViewportSize({width:390,height:920});await click('[data-at="1389"]');await snap('B');
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390)
  await click('[data-at="3050"]');await snap('switch');assert(await p.locator('#cost').innerText().then(x=>x.includes('机动 19s')));
  await p.evaluate(()=>jump(3240));
  assert((await p.locator('#locs').innerText()).includes('伏行体'));
  await p.locator('#variant').selectOption('shadow');
  assert(!(await p.locator('#locs').innerText()).includes('伏行体'));
  assert((await p.locator('#cost').innerText()).includes('东端休息'));
  assert((await p.locator('#cost').innerText()).includes('机动 90s'));
  assert((await p.locator('#action').innerText()).includes('G6F'));
  await p.evaluate(()=>jump(3610));assert((await p.locator('#cost').innerText()).includes('装具复核'));
  await p.reload();assert.equal(await p.locator('#variant').inputValue(),'shadow');
  await p.locator('#variant').selectOption('live');await p.evaluate(()=>jump(3240));
  assert((await p.locator('#locs').innerText()).includes('伏行体'));
  await p.goto(pathToFileURL(path.join(root,'deliverables/02_时间轴/并轨排练本.html')).toString()+'#Q4910');
  assert((await p.locator('#lane').getAttribute('href')).includes('2950'));
  assert(!errors.length,errors.join(' '));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
