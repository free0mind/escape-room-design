const {run,check,assert,out,wait}=require('./proofsites.cjs');
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const user=path.resolve(out,'../合作演示'),staged=process.argv.includes('test');
const detached=process.argv.includes('archive');
const home=detached?path.resolve(check,'合作放映_第二版'):staged?path.resolve(check,'demo/合作演示'):user;
const needsShare=detached||staged||!fs.existsSync(path.join(home,'十二号站_合作伙伴介绍.mp4'));
if(staged)for(let file of ['index.html','放映封面.jpg'])fs.copyFileSync(path.join(user,file),path.join(home,file));
const starts=[0,24,204,216,235,240,252,258,264,274,280,291,307,320,324,326,328,330,332];
async function watch(b,w,h,share=false){
 const page=await b.newPage({viewport:{width:w,height:h},offline:true,reducedMotion:'reduce'});
 const issues=[];
 page.on('pageerror',e=>issues.push(e.message.slice(0,180)));
 page.on('requestfailed',r=>{let err=(r.failure()||{}).errorText||'';
    if(!err.includes('ERR_ABORTED')&&!(share&&decodeURI(r.url()).endsWith('介绍.mp4')))issues.push(err+' '+decodeURI(r.url()).split('/').pop())});
 const url=pathToFileURL(path.join(home,'index.html')).href;
 const click=s=>page.locator(s).click({timeout:8000});
 const load=()=>page.waitForFunction(solo=>document.querySelector('video').duration>=359.95&&
    (solo?!document.body.hasAttribute('data-found'):document.body.hasAttribute('data-found')),detached);
 await page.goto(url);await load();
 const snap=q=>page.screenshot({path:path.join(check,'watch'+w+'_'+q+'.jpg'),type:'jpeg',quality:90});
 await snap('first');
 const file=await page.evaluate(()=>decodeURI(document.querySelector('video').currentSrc).split('/').pop());
 assert.equal(file.includes('分享版'),share);
 assert.equal(await page.locator('.row').count(),19);
 const read=()=>page.evaluate(()=>[+document.querySelector('#num').textContent,document.querySelector('video').currentTime,document.querySelector('video').paused,innerWidth,document.documentElement.scrollWidth]);
 let init=await read();assert(init[4]<=init[3]+1);
 if(w<350){await page.close();return}
 await click('#start');await page.waitForFunction(()=>document.querySelector('video').currentTime>.08);
 await page.evaluate(()=>document.querySelector('video').pause());
 for(let j of (w===1440?starts.map((_,i)=>i):[1,3,6,12,16,18])){
    await page.locator('.row').nth(j).click();
    await page.waitForFunction(t=>{const v=document.querySelector('video');return !v.seeking&& !v.paused&&v.currentTime>=t-.01&&v.currentTime<t+1.8},starts[j],{timeout:6800});
    await page.evaluate(()=>document.querySelector('video').pause());
    const [n,s,paused,x,z]=await read();
    assert.equal(n,j+1);assert(z<=x+1);
    const target=await page.locator('#ref').getAttribute('href');
    if(detached)assert(!await page.locator('#ref').isVisible());
    else if(!staged)assert(fs.existsSync(path.resolve(user,target.split('#')[0])),target);
    if(j===6)await snap('middle')
 }
 await click('#prev');await click('#repeat');await wait(2290);
 const [n,s,paused]=await read();assert.equal(n,18);assert(s<332&&!paused);
 await click('#repeat');await click('#next');await wait(210);
 await page.evaluate(()=>document.querySelector('video').pause());
 await page.goto(url+'#s=09');await load();
 await page.waitForFunction(()=>Math.abs(document.querySelector('video').currentTime-264)<.08,null,{timeout:6000});
 assert.equal((await read())[0],9);assert.equal(issues.length,0,JSON.stringify(issues));
 console.log('Screening',w,file,issues.length,staged?'test':'actual','PASS');await page.close()
}
run(async b=>{for(let [w,h]of [[1440,916],[390,844],[320,710]])await watch(b,w,h,needsShare)}).catch(e=>{console.log(e.stack);process.exitCode=1})
