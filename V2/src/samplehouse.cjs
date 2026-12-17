/* Chapter 3, chapters 8–13, and directory lead-in. Same site and turntable as
 * the visitor. Shot order follows the signed-off six-minute demonstration. */
const {page,rect,point,edit,width,height,dpr,run,href,check,out,assert,wait,fs,path,limit,ease,lerp,along,trace,dispatch,loc,go,takes,proof,bins,Roll}=require('./acquire.cjs');
async function inspect(p,sel){
 const q=await p.locator(sel).first().evaluate(el=>el instanceof HTMLCanvasElement?[el.width,el.height,el.className]:el.getBoundingClientRect().width);
 if(Array.isArray(q)){assert(q[0]>200&&q[1]>180&&q[2].includes('ready'),[sel,q].join(' '))}
}
const set=async(p,el)=>p.evaluate(k=>{let el=document.querySelector(k);if(el instanceof HTMLImageElement)return el.decode()},el);
async function still(r,f0,f1,points,meta){
  if(proof)r.steps.add(f0);
  for(let f=f0;f<f1;f++)await r.shot(f,points&&trace(f,points),meta,f-f0)
}
async function motion(r,curve,marks,begin,end,meta={}){
  let p=r.p,lastY=-1,hold=0;if(proof){r.steps.add(begin);r.steps.add(end-1)}
  for(let f=begin;f<end;f++)if(r.want(f)){
    let y=Math.round(along(f,curve));hold=y===lastY?hold+1:0;
    if(hold===0)await go(p,y);
    await r.shot(f,marks&&trace(f,marks),{y,...meta},hold);lastY=y;
  }
}
async function front(b,keys){
 let p=await page(b),me=await rect(p,'#story|#rooms|#locations|#shutter|#stage|#table|#cast|.castBoard|#machine|#mechanics|#rigT1|#library|#listenList|#posterB|#files|#catalogue');
 const top=k=>me[k][1];
 const homeA=0,homeB=54,roomtop=top('#rooms')+30,modeltop=top('#table')-103,casttop=top('.castBoard')-150,machinetop=top('#rigT1')-229,librarytop=top('#library')+5;
 const y0={open:0,story:0,rooms:top('#story')+679,orbit:roomtop,cast:modeltop,machine:casttop,library:machinetop,tree:top('#files')};
 async function jump(sec){
    await go(p,sec);await wait(96);
 }
 if(keys.includes('open')){
    let r=new Roll(p,'open',[78,103,146,191],[29,59,96,123,169]);
    const nav=await loc(p,'nav a[href="#library"]');
    const l1=[[0,1088,557],[23,871,505],[49,723,551],[73,...nav],[78,...nav]];
    await motion(r,[[0,homeA],[28,homeA],[52,homeB]],l1,0,78);
    // Direct shot/reverse shot: land at the poster section without a travel delay.
    await jump(top('#posterB')-118);
    const button=await loc(p,'#posterB');
    await still(r,78,103,[[78,...nav],[101,...button]],{page:'海报'});
    await dispatch(p,'#posterB');await set(p,'#lightbox img');
    const close=await loc(p,'#lightbox button[aria-label="关闭"]');
    await still(r,103,146,[[103,...button],[113,1213,484],[132,1208,338],[145,...close]],{page:'海报 B'});
    await dispatch(p,'#lightbox button[aria-label="关闭"]');
    await go(p,homeB);await wait(100);
    const enter=await loc(p,'.actions a[href*="联排"]');
    await still(r,146,192,[[146,...close],[153,1085,329],[184,...enter],[191,...enter]],{page:'返回首页'});
    await r.close()
 }
 if(keys.includes('story')){
    let r=new Roll(p,'story',[],[23,48,101,138]);
    let y=top('#story');
    await motion(r,[[0,0],[9,0],[34,y+3],[92,y+3],[125,y+679]],[[0,318,188],[48,843,365],[81,956,501],[129,784,330]],0,r.n);await r.close()
 }
 if(keys.includes('rooms')||keys.includes('orbit')){
   await jump(roomtop);
   await p.evaluate(()=>{House.look(6);House.light(58)});
   await Promise.all(['#day','#night'].map(k=>set(p,k)));
 }
 if(keys.includes('rooms')){
   const r=new Roll(p,'rooms',[49,127,154],[25,39,67,95,115,129,171,198,222]);
   const [x,y,w,h]=me['#shutter'];
   let slot=await loc(p,'button[data-room]',9);
   const begin=await p.evaluate(()=>S.$('#locations').scrollTop);
   const target=begin+slot[1]-486;slot[1]=486;
   let drag=z=>[x+w*z*.01,y-roomtop+h*.51];
   await motion(r,[[0,y0.rooms],[25,roomtop]],[[0,784,330],[24,885,373],[45,...drag(58)]],0,47);
   let value=58;
   for(let f=47;f<r.n;f++){
     if(f>=107&&f<=125)await p.evaluate(v=>S.$('#locations').scrollTop=v,Math.round(lerp(begin,target,ease((f-107)/18))));
     if(f===127){
       let pos=await loc(p,'button[data-room]',9);assert(Math.abs(slot[1]-pos[1])<2,JSON.stringify({slot,pos}));
       await p.locator('button[data-room]').nth(9).evaluate(e=>e.click());
       await Promise.all(['#day','#night'].map(k=>set(p,k)))
     }
     if(!r.want(f))continue;
     value=Math.round(along(f,[[49,58],[72,96],[83,96],[109,9],[150,9],[179,96],[191,96],[226,34],[239,34]]));
     const info=await p.evaluate(v=>{
       let el=S.$('#compare');el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));
       return {value:+el.value,id:S.$('#locNo').textContent,scene:S.$('#locName').textContent}
     },value);
     assert.equal(info.value,value);
     if(f===49||f===127)console.log('ROOM',f,info.scene,info.id);
     let pt=drag(value);
     if(f>=109&&f<154)pt=trace(f,[[109,...drag(9)],[126,...slot],[132,...slot],[153,...drag(9)]]);
     await r.shot(f,pt,info)
   }
   await r.close()
 }
 if(keys.includes('orbit')||keys.includes('cast')){
   await jump(modeltop);await p.waitForSelector('#table.ready');await p.evaluate(()=>{House.turn(false);House.table('iso')});await inspect(p,'#table')
 }
 if(keys.includes('orbit')){
   let r=new Roll(p,'orbit',[72],[10,21,38,52,91,125]);
   await jump(roomtop);await p.evaluate(()=>{House.look(9);House.light(34);let v=S.all('#locations [data-room]')[9].getBoundingClientRect();S.$('#locations').scrollTop+=v.top+v.height/2-486});await Promise.all(['#day','#night'].map(k=>set(p,k)));
   let pos=[[0,437,438],[38,494,517],[62,311,458],[72,311,458],[114,724,379],[143,882,457]];
   await motion(r,[[0,roomtop],[27,top('#stage')],[49,top('#stage')],[66,modeltop]],pos,0,72);
   for(let f=72;f<r.n;f++)if(r.want(f)){
     let z=(f-72)/71,u=.54*ease(z)+.46*z;
     const a=await p.evaluate(u=>{
        let view=House.main;view.opts.yaw=-29+195*u;
        view.opts.elev=54+7*Math.sin(u*Math.PI);
        House.redraw();return [view.opts.yaw,view.opts.elev]
     },u);
     await r.shot(f,trace(f,pos),{yaw:a[0],elev:a[1]})
   }
   await r.close();
 }
 if(keys.includes('cast')||keys.includes('machine')){
   await jump(casttop);await p.waitForSelector('#slice.ready');await inspect(p,'#slice');
   await p.evaluate(()=>House.cutShow(2))
 }
 if(keys.includes('cast')){
   let r=new Roll(p,'cast',[91,133,174,216],[20,36,71,94,149,205,247]);
   let indices=[0,2,4,6];
   const pts=await Promise.all(indices.map(i=>loc(p,'#sliceStops button',i)));
   const meander=[[0,882,457],[37,810,252],[59,1057,282],[91,...pts[0]],[113,...pts[0]],[133,...pts[1]],[157,...pts[1]],[174,...pts[2]],[198,...pts[2]],[216,...pts[3]],[230,...pts[3]],[261,678,415]];
   await jump(modeltop);await p.evaluate(()=>{House.main.opts.yaw=166;House.redraw()});
   await motion(r,[[0,modeltop],[27,top('#cast')-83],[57,top('#cast')-83],[79,casttop]],meander,0,91);
   for(let j=0;j<4;j++){
     await dispatch(p,`#sliceStops [data-i="${indices[j]}"]`);await inspect(p,'#slice');
     await still(r,[91,133,174,216][j],[133,174,216,264][j],meander,{slice:indices[j]})
   }
   await r.close()
 }
 if(keys.includes('machine')||keys.includes('library')){
    await jump(machinetop);
    await p.evaluate(async()=>{await Promise.all(House.rigs.map(z=>z.load()));House.rigs.forEach((z,i)=>z.jump(i?262:90))});
    await p.waitForSelector('#rigT1 canvas.ready');await p.waitForSelector('#rigT2 canvas.ready');
    await Promise.all(['#rigT1','#rigT2'].map(v=>inspect(p,v+' canvas')))
 }

 if(keys.includes('machine')){
   await jump(casttop);await p.evaluate(()=>House.cutShow(6));
   let r=new Roll(p,'machine',[57,105,154,220,271,313],[16,37,51,81,91,112,128,152,187,211,246,276,310,342,370]);
   const actions=[[0,683,411],[38,446,434],[57,294,395],[87,636,436],[105,119,666],[119,149,606],[137,621,506],[154,660,224],[182,384,501],[199,517,520],[220,1261,409],[252,954,339],[271,838,663],[289,1326,501],[313,1366,223],[343,1047,440],[383,1172,491]];
   await motion(r,[[0,casttop],[24,top('#machine')],[32,top('#machine')],[49,machinetop]],actions,0,51);
   const [play1,play2,z1,z2]=await Promise.all(['#rigT1 .rkPlay','#rigT2 .rkPlay','#rigT1 [data-value="close"]','#rigT2 [data-value="close"]'].map(s=>loc(p,s)));
   console.log('CONTROLS',play1,play2,z1,z2);for(let [f,[x,y]]of [[105,play1],[271,play2],[154,z1],[313,z2]]){let a=actions.find(v=>v[0]===f);a[1]=x;a[2]=y}
   for(let f=51;f<r.n;f++)if(r.want(f)||f===205||f===219){
     let i=f<220?0:1;
     const u=limit((f-(i?220:57))/32),g=ease(u);
     let yaw=i?162-105*g:162+91*g,elev=i?17+15*g:17+9*g;
     let start=i?271:105,close=i?313:154;
     let frame=f<start?i?262:90:Math.round(along(f,[[start,i?262:90],[close-1,i?354:202],[close,i?258:206],[i?383:205,i?394:360]],t=>t));
     let moving=f>=start&&(i||f<205),view=f<close?'wide':'close';
     let info=await p.evaluate(({i,yaw,elev,frame,view,moving})=>{
       let z=House.rigs[i];if(z.mode!==view)z.zoom(view);
       if(view==='wide'){Object.assign(z.view.opts,{yaw,elev})}
       z.jump(frame);S.playIcon(z.ui('.rkPlay'),!!moving,false);
       if(z.view.problem)throw Error(z.view.problem);
       return {unit:z.k,phase:z.mode,frame:z.frame,yaw:z.view.opts.yaw,elev:z.view.opts.elev}
     },{i,yaw,elev,frame,view,moving:!!moving});
     await r.shot(f,trace(f,actions),info)
   }
   await r.close()
 }
 if(keys.includes('library')){
   await jump(machinetop);
   await p.evaluate(()=>{
    for(let [i,z]of House.rigs.entries()){z.zoom('close');z.jump(i?394:360);S.playIcon(z.ui('.rkPlay'),!!i,false)}
   });
   let r=new Roll(p,'library',[52,173],[16,45,71,113,136,171,193,219,266,302]);
   const pts=[[0,1172,491],[21,1249,393],[45,926,476]];
   await motion(r,[[0,machinetop],[26,librarytop]],pts,0,32);
   const first=await loc(p,'#listenList [data-sound="4"]'),second=await loc(p,'#listenList [data-sound="5"]');
   pts[2]=[51,...first];pts.push([60,...first],[116,586,514],[129,613,507],[172,...second],[185,...second],[260,636,591],[305,643,480]);
   // Audio is muxed from the exact PCM masters, not a recording of system sound.
   for(let f=32;f<r.n;f++)if(r.want(f)){
     let num=f<52?-1:f<173?4:5,at=num<0?0:(f-(num===4?52:173))/24;
     const z=await p.evaluate(({num,at})=>{
       const $=S.$,k=num===4?'M03':'M06';
       if(num>=0){
        let audio=$('#player');
        if($('#audioNo').textContent!==k){
           House.play(num,false);audio.onpause=audio.ontimeupdate=null;audio.onplay()
        }
        $('#audioPos').textContent=S.time(at);S.autoRange($('#audioSeek'),at);
        let disc=$('.disc');disc.style.animation='none';disc.style.transform='rotate('+(at*360/7)+'deg)';
       }
       return {sound:$('#audioNo').textContent,at:+at.toFixed(5),playing:$('.listening').classList.contains('on')}
     },{num,at});
     if(f===52||f===173)console.log('SOUND',f,pts[3],pts[5],z.sound);
     if(num>=0)assert(z.playing&&z.sound===(num===4?'M03':'M06'));
     await r.shot(f,trace(f,pts),z)
   }
   await r.close()
 }
 if(keys.includes('tree')){
    let k='tree';await jump(top('#files')+21);
    let r=new Roll(p,k,[28],[13,33,46,61]),fold=await loc(p,'#fold'),n=await p.locator('#catalogue details').count();
    const target=[[0,706,488],[27,...fold],[35,...fold],[65,901,353]];
    await still(r,0,28,target,{open:false});
    await dispatch(p,'#fold');
    assert.equal(await p.locator('#catalogue details[open]').count(),n);
    const info=await p.evaluate(()=>({visible:document.querySelectorAll('#catalogue .fItem').length,total:S.paths.length,last:S.paths.at(-1)[0]}));
    assert.equal(info.total,info.visible);
    await motion(r,[[28,top('#files')+21],[39,top('#files')+21],[67,top('#catalogue')+343]],target,28,68,info);await r.close()
 }
 assert.equal(p.bad.length,0);await p.close();
}
if(require.main===module)run(b=>front(b,takes)).catch(e=>{console.error(e);process.exitCode=1});
