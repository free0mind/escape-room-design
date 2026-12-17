// Local acquisition. All screenshots use the same JS, assets, font sizes,
// response breakpoints, input handlers and controls as the handoff.
// Clock.capture fixes production time while a non-real-time frame renders.
const {run,href,wait,check,out,assert}=require('./proofsites.cjs');
const path=require('node:path'),fs=require('node:fs');
const edit=path.join(check,'../edit/demo');fs.mkdirSync(edit,{recursive:true});
const width=1536,height=784,dpr=1.25;
async function page(b,kind='front',u='',h=height){
 const p=await b.newPage({viewport:{width,height:h},deviceScaleFactor:dpr,offline:true,reducedMotion:'reduce'});
 p.setDefaultTimeout(40000);p.bad=[];
 p.on('pageerror',e=>{p.bad.push(e.message);console.log('SCRIPT',e.message)});
 p.on('requestfailed',r=>{let err=r.failure().errorText;if(!/ABORTED/.test(err)){p.bad.push(err);console.log(err,decodeURI(r.url().split('/deliverables/').at(-1)).slice(-102))}});
 await p.goto(href(kind,u),{waitUntil:'load'});
 await p.waitForFunction(v=>v==='front'?window.House:window.Rehearsal,kind);
 await p.addStyleTag({content:'*{transition:none!important;scroll-behavior:auto!important;animation-play-state:paused!important;caret-color:transparent!important;cursor:none!important}html{scrollbar-width:none}'});
 await p.evaluate(async()=>{
    document.querySelectorAll('img').forEach(im=>im.loading='eager');
    await document.fonts.ready;
    await Promise.all([...document.images].map(v=>v.decode().catch(()=>null)));
    if(window.Rehearsal)Rehearsal.c.capture=true;
 });
 return p;
}
async function rect(p,qs){
 return p.evaluate(qs=>Object.fromEntries(qs.split('|').map(k=>{
   let el=document.querySelector(k);if(!el)return [k,null];
   let b=el.getBoundingClientRect();
   return [k,[b.x,b.y+scrollY,b.width,b.height].map(Math.round)]})),qs)
}
const point=([x,y,w,h])=>[x+w*.5,y+h*.5];
async function inspect(b){
 for(let kind of ['play','front']){
    const p=await page(b,kind,kind==='play'?'#t=1591&lane=A&v=贯通':'');
    let keys=kind==='play'?'#rehearsal|#cueTitle|#controlRoom|#views|#arena|#progress|#start|#now|#enableSound|#speeds [data-value="60"]|#score|#timeline|#log|#favorites|#tabs':'#top|.heroPainting|.actions|.strap|#story|#chapters|#rooms|#locations|#shutter|#compare|#stage|#table|#cast|.castBoard|#machine|#mechanics|#rigT1|.machineMore|#library|#listenList|#samples|#posterA|#files|#catalogue';
    let res=await rect(p,keys);
    console.log(kind,JSON.stringify(res));
    fs.writeFileSync(path.join(edit,kind+'_boxes.json'),JSON.stringify(res));
    await p.screenshot({path:path.join(edit,kind+'_initial.jpg'),quality:92});
    if(kind==='play'){
      await p.evaluate(()=>{let d=Rehearsal;d.jump(1601);d.changeMode('player')});
      await p.waitForSelector('#camera.ready');await wait(620);
      console.log('CAM',JSON.stringify(await p.evaluate(()=>Rehearsal.read())));
      await p.screenshot({path:path.join(edit,'eye_initial.jpg'),quality:92});
      await p.evaluate(()=>{Rehearsal.changeMode('plan');Rehearsal.jump(2070);document.querySelector('[data-path="7"]').click()});
      await p.evaluate(y=>scrollTo(0,y),res['#log'][1]-80);
      await wait(280);await p.screenshot({path:path.join(edit,'notes_initial.jpg'),quality:92});
    }else{
      for(let sec of ['#story','#rooms','#stage','#cast','#machine','#library']){
        await p.evaluate(y=>scrollTo(0,y),res[sec][1]+(sec==='#cast'?-43:1));
        await wait(480);
        await p.screenshot({path:path.join(edit,sec.slice(1)+'_initial.jpg'),quality:88});
      }
      console.log('VIEW',await p.evaluate(()=>[House.main.opts,House.rigs.map(k=>k.view.opts),S.$('#catalogue').children.length]));
    }
    assert.equal(p.bad.length,0);await p.close()
 }
}
module.exports={page,rect,point,edit,width,height,dpr,run,href,check,out,assert,wait,fs,path};
if(require.main===module)run(inspect).catch(e=>{console.error(e);process.exitCode=1});
