const {chromium}=require('playwright'),{pathToFileURL}=require('url'),assert=require('node:assert'),path=require('path'),fs=require('fs');
const root=path.resolve(__dirname,'../..');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run']});
 try{
  const p=await b.newPage({offline:true,viewport:{width:1360,height:885},acceptDownloads:true});
  const errors=[];p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
  const url=pathToFileURL(path.join(root,'deliverables/02_时间轴/全场联排.html')).toString();
  const snap=k=>p.screenshot({path:path.join(root,'.build/desk-'+k+'.png')});
  const go=async q=>await p.evaluate(a=>seek(a),q);
  await p.goto(url+'#1775/7');
  await snap('split');
  assert.equal(await p.locator('.card').count(),2);
  assert.equal(await p.locator('#feet [data-person=L]').count(),1);
  await go(2955.5);await snap('window');
  const align=async w=>{await p.setViewportSize({width:w,height:820});let d=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);assert(d<2,'overflow at '+w+' / '+d)};
  for(let w of [1190,1030,980,890,770,510,391,360,320]){await align(w)}
  await align(390);await go(1779.5);await snap('mobile');
  await align(1280);
  if(process.argv.includes('layout'))return;
  const click=k=>p.locator('#'+k).click({timeout:4000});
  const get=async()=>p.evaluate(()=>[t,playing,mark?.[0],n,document.getElementById('bed').currentTime]);
  p.setDefaultTimeout(6000);
  await go(1774.85);await click('holds');await click('play');
  await p.waitForFunction(()=>mark?.[0]===1775&&!playing);
  assert.equal((await get())[0],1775);
  assert.equal(await p.locator('#cards .card').count(),2);
  await p.locator('#size').selectOption('4');
  assert.equal(await p.locator('#feet [data-person=B2]').count(),1);
  assert.equal(await p.locator('#feet [data-person=A3]').count(),0);
  await p.locator('#sound').selectOption('B');
  await click('play');
  await p.waitForFunction(()=>!bed.paused&&bed.readyState>=2&&bed.currentTime>395.08);
  let [t0,playing0,,,position]=await get();
  assert(playing0&&Math.abs(t0-1380-position)<.48);
  await p.locator('#sound').selectOption('A');
  await p.waitForFunction(()=>!bed.paused&&bed.readyState>=2&&bed.currentSrc.endsWith('/A.m4a'));
  await click('play');await p.locator('#sound').selectOption('');
  await go(2955.5);
  await click('pin');
  await p.locator('#memo').fill('=1, "测试" <2>');
  await p.locator('#side').selectOption({label:'后台'});
  await p.locator('#kind').selectOption({label:'走位'});
  await go(3870);await click('record');
  assert.equal(await p.locator('#notes tr').count(),1);
  assert.equal(await p.locator('#notes td').nth(3).textContent(),'=1, "测试" <2>');
  const [download]=await Promise.all([p.waitForEvent('download'),click('out')]);
  const csv=fs.readFileSync(await download.path(),'utf-8');assert(csv.includes('49:15.5')&&csv.includes('后台')&&csv.includes('Q4910')&&csv.includes("'=1")&&csv.includes('""测试""'),csv);
  await p.locator('.when').click();assert.equal((await get())[0],2955.5);
  await p.locator('#clock').fill('65:22');await p.locator('#clock').press('Enter');assert.equal((await get())[0],3922);
  assert((await p.locator('#signal').textContent()).includes('G6'));
  await p.locator('#jump').selectOption('790');
  assert.equal((await get())[0],790);
  const inventory=await p.evaluate(()=>{
    const errors=[];
    for(let q of cues){
       seek(q.from_s);if(!document.querySelector('[data-cue="'+q.id+'"]'))errors.push(q.id);
       if(document.querySelectorAll('.card').length!==(q.track==='ALL'?1:2))errors.push(q.id+' sides');
    }
    for(let m of points){seek(m[0]);if($('markTitle')?.textContent.indexOf(m[2])<0)errors.push(m[2])}
    for(let j of [4,5,6,7]){
       n=j;
       for(let q of [5,160,540,1160,1392,1490,1587,1810,2028,2070,2594,2957,3700,3833,3940,4090,4200]){
          seek(q);if($('feet').innerHTML.includes('NaN'))errors.push(j+' / '+q)
       }
    }
    return errors
  });
  assert.deepStrictEqual(inventory,[]);
  await click('holds');await go(4199.86);await click('play');
  await p.waitForFunction(()=>t===4200&&!playing&&bed.paused);
  await click('play');assert((await get())[0]<2);await click('play');
  assert.deepStrictEqual(errors,[]);
  console.log('Desk 119 cues, 22 marks, two audio streams, clock snapping, team sizes and CSV passed')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
