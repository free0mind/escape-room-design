const {chromium}=require('playwright'),{pathToFileURL}=require('url'),assert=require('node:assert'),path=require('path');
const root=path.resolve(__dirname,'../..');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking']});
 try{
  const p=await b.newPage({offline:true,viewport:{width:1460,height:944}});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  const local=(file,hash='')=>pathToFileURL(path.join(root,'deliverables',file)).toString()+hash;
  await p.goto(local('03_CAD/端盆与视线.html'));
  const snap=async n=>p.screenshot({path:path.join(root,'.build/basin-'+n+'.png'),fullPage:true});
  assert.equal(await p.locator('[data-u]').count(),63);
  assert.equal(await p.locator('#percent').textContent(),'U5　59%');
  await snap('large')
  const decoded=await p.evaluate(async()=>{
      let k=0;for(const m of [1,0]){
          document.querySelector('[data-h="'+m+'"]').click();
          for(const button of document.querySelectorAll('[data-u]')){
              button.click();
              const a=document.getElementById('eye');await a.decode();
              if(a.naturalWidth!==784||!a.alt.includes(button.textContent+'%'))throw Error('inconsistent projection');
              k++
          }
      }return k
  });
  assert.equal(decoded,126);
  await p.locator('[data-h="1"]').click();await p.locator('#best').click();
  assert.equal(await p.locator('#time').textContent(),'63:01');
  await p.locator('#play').click();await p.waitForTimeout(1160);
  assert.equal(await p.locator('#time').textContent(),'63:02');
  await p.setViewportSize({width:360,height:844});
  await p.locator('[data-u="5"][data-s="5"]').click();await snap('phone');
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await p.locator('#rehearse').click();
  await p.waitForSelector('[data-basin]',{state:'visible',timeout:4000});
  assert(p.url().includes('#3779/7'));
  await p.goto(local('03_CAD/全程人员调度.html','#3833/7/F'));
  await p.waitForSelector('[data-basin]',{state:'visible',timeout:4000});
  assert.equal(await p.locator('[data-basin] circle').getAttribute('r'),'23.6');
  assert((await p.locator('#pass').textContent()).includes('P26'));
  assert(!errors.length,errors.join(' '));console.log('Checked 126 projected views, screen fit, rehearsal link, handoff and 472 mm prop.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
