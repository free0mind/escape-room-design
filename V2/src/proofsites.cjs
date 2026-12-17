const {chromium}=require("playwright"),{pathToFileURL}=require("url"),path=require('path'),fs=require('fs'),assert=require('assert/strict');
const check=path.resolve(__dirname,"../../.build/v2/check"),out=path.resolve(__dirname,"../deliverables");
const names={front:'index.html',play:'02_时间轴/全场联排.html',cast:'03_CAD/走位检查.html',atlas:'04_Blender/三维图鉴.html',bench:'05_机电/机电推演.html',tape:'06_素材/听排与录制.html',pair:'08_预演/两版对照.html'};
const href=(s,params='')=>pathToFileURL(path.join(out,names[s])).toString()+params;
const wait=n=>new Promise(res=>setTimeout(res,n));
const options={headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run','--enable-unsafe-swiftshader','--allow-file-access-from-files']};
options.args.pop(); // same file permissions as the desktop reader
// Let the headless browser advance its media clock without opening an
// output device. A sleeping Mac may have no active audio endpoint. Video
// playback, seeking, muting and the full audio decode are still tested.
options.args.push('--disable-audio-output');
async function checkPage(b,s,width=1440,height=910,params='',mark=s){
 let errors=[],reports=[],p=await b.newPage({viewport:{width,height},offline:true,reducedMotion:'reduce'});
 const capture=m=>{errors.push(m);console.log('ERROR',m)};
 p.setDefaultTimeout(35000);
 p.on('pageerror',e=>capture(e.stack.slice(0,420)));
 p.on('requestfailed',req=>{if(!/net::ERR_ABORTED/.test(req.failure()?.errorText||''))capture(req.failure()?.errorText+' '+decodeURI(req.url().split('/deliverables/').pop().slice(-174)))});
 p.on('console',e=>{if(e.type()==='error')console.log("BROWSER",e.text().slice(0,200));});
 await p.goto(href(s,params),{waitUntil:'load',timeout:60000});
 await p.waitForFunction(()=>window.S!==undefined);
 async function snap(label='home',sel='',offset=86,ms=550){
  if(sel)await p.locator(sel).first().evaluate((e,x)=>scrollBy(0,e.getBoundingClientRect().top-x),offset);
  await wait(ms);
  let status=await p.evaluate(()=>{
    let x=innerWidth,z=document.documentElement.scrollWidth;
    let score=Array.from(document.querySelectorAll('canvas.ready')).map(q=>q.id);
    let overflow=z>x+2?[...document.body.querySelectorAll('*')].filter(q=>q.getBoundingClientRect().right>x+3&&q.offsetWidth>0&&!q.closest('dialog')).slice(0,12).map(q=>q.tagName+':'+q.className).join(' '):'';
    let bad=[...document.images].filter(q=>q.complete&&q.src&&!q.naturalWidth).map(q=>q.src.split('/').pop()).slice(0,5);
    return [x,z,Math.round(scrollY),score.join(' '),overflow,bad.join(' ')]
  });
  console.log('VIEW',mark,label,...status);
  if(status[1]>status[0]+2||status[5])reports.push({label,status});
  const filename=path.join(check,mark+'_'+label+'.jpg');
  await p.screenshot({path:filename,type:'jpeg',quality:89,timeout:45000,animations:'disabled'});
 }
 async function press(sel){await p.locator(sel).first().click({timeout:18000})}
 async function input(sel,v){return p.locator(sel).first().evaluate((el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))},v)}
 async function finish(){
  console.log('FINISH',mark,'errors',errors.length,'layout',reports.length);
  await p.close();assert.equal(errors.length,0,JSON.stringify(errors));assert(!reports.length,JSON.stringify(reports));
 }
 return {p,errors,reports,snap,press,input,finish,wait,b}
}
async function front(b,w){
 const {p,snap,press,input,finish}=await checkPage(b,'front',w,w<710?844:925,'','home'+w);
 await snap('top');
 await snap('one','#story',w<700?100:76);
 await snap('two','#rooms',w<700?100:76);
 await input('#compare',36);
 await p.locator('[data-room=B]').first().evaluate(e=>e.click());
 assert.equal(await p.textContent('#locName'),'隔离病房');
 await snap('bed');
 await snap('three','#stage',78,2200);
 await p.waitForSelector('#table.ready');
 await press('#cams [data-view=roof]');
 await snap('roof','#houseClip');
 await snap('cast','#cast',51,1300);
 await press('#sliceStops [data-i="6"]');
 await snap('faces','.castBoard');
 await snap('four','#machine',76,1400);
 await press('#rigT2 [data-value=close]');
 await press('#rigT1 .rkPlay');
 await snap('drive','#rigT2',200,970);
 await p.evaluate(()=>House.rigs[0].pause());
 await snap('five','#library');
 await press('[data-sound="1"]');
 await wait(720);console.log('SOUND',await p.evaluate(()=>[player.paused,player.currentTime,player.duration]));
 await press('[data-sound="1"]');
 await snap('films','#materials',62,840);
 await press('[data-type=print]');
 await snap('print','#materials',62,580);
 await snap('movie','#previs',65,720);
 await snap('index','#files',80,420);
 await input('#find','Y21');await snap('query','.filterBar');
 await finish()
}
async function run(actions){
 const b=await chromium.launch(options);
 try{await actions(b)}finally{await b.close()}
}
module.exports={run,options,names,href,wait,checkPage,front,check,out,assert};
if(require.main===module)run(async b=>{for(let w of process.argv.slice(2))await front(b,+w)}).catch(e=>{console.error(e);process.exitCode=1;});
