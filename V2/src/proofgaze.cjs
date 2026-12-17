const {assert,check,out,run,wait}=require('./proofsites.cjs'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url');
const proof=process.argv.includes('test');
const url=pathToFileURL(proof?path.join(check,'sphere.html'):path.join(out,'04_Blender','玩家眼位全景.html')).href;
async function runCase(b,w,h,fallback=false){
 const p=await b.newPage({viewport:{width:w,height:h},offline:true,reducedMotion:'reduce'});
 let failures=[];
 p.on('pageerror',e=>{console.log(e.message.slice(0,160));failures.push(e.message)});p.on('requestfailed',e=>failures.push(e.failure().errorText));
 p.setDefaultTimeout(12500);
 if(fallback)await p.addInitScript(()=>{const proto=HTMLCanvasElement.prototype,get=proto.getContext;proto.getContext=function(key,...a){if(key==='webgl')return null;return get.call(this,key,...a)}});
 const snap=name=>p.screenshot({path:path.join(check,'spin'+w+'_'+name+'.jpg'),type:'jpeg',quality:92,animations:'disabled'});
 const ready=async k=>{await p.waitForSelector('#eye[data-ready="'+k+'"]');await wait(120)};
 const press=async q=>{await p.locator(q).first().click();await wait(110)};
 await p.goto(url+'#id=3&view=D');await ready(3);
 const checkBounds=async()=>{
   const [vw,sw,i]=await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth,document.querySelector('#eye').dataset.ready]);
   assert(sw<=vw+2,[vw,sw,i])
 };
 await checkBounds();await snap('dark');
 await press('button[data-view=B]');await snap('bright');
 await press('button[data-view=X]');await snap('wipe');
 const box=await p.locator('#eye').boundingBox();
 async function drag(from,to){
   await p.mouse.move(box.x+box.width*from,box.y+.5*box.height);await p.mouse.down();
   await p.mouse.move(box.x+box.width*to,box.y+.53*box.height,{steps:5});await p.mouse.up();await wait(105)
 }
 await drag(.5,.762);assert(Math.abs(await p.evaluate(()=>cut)-.762)<.035);
 await drag(.43,.12);assert(Math.abs(await p.evaluate(()=>yaw))>8);
 await press('#reverse');await snap('turn');await press('#home');
 await p.evaluate(()=>{const el=document.querySelector('#angle');el.value=109;el.dispatchEvent(new Event('input',{bubbles:true}))});
 await wait(90);assert.equal(await p.evaluate(()=>field),109);
 await press('#frame');await press('#focus');await press('#guide');
 if(w>=1000){
  for(let i=1;i<=8;i++){
   await press('#tape button:nth-child('+i+')');await ready(i);
   await press('button[data-view=B]');
   const data=await p.evaluate(()=>[shot.id,shot.px,shot.at,shot.origin,gl.getError(),document.querySelector('#clip').getAttribute('href')]);
   assert.equal(data[0],i);assert(!data[4]);assert.equal(data[1][0],proof?1072:4096);assert(data[5].endsWith('#id='+i));
   if([1,5,7,8].includes(i))await snap('scene'+i)
  }
 }
 await press('#next');await wait(295);await checkBounds();
 assert(!failures.length,JSON.stringify(failures).slice(0,222));
 console.log('Panorama',w,h,fallback?'CPU':'WebGL','ok');await p.close()
}
run(async b=>{for(let m of [[1440,900],[390,844],[736,400],[340,760,true]])await runCase(b,...m)}).catch(e=>{console.error(e.stack.slice(0,480));process.exitCode=1})
