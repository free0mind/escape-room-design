/* Each drag uses the site's pointer handlers. Local playback steps 1/24 s;
   the same sample drives the model, chart, numeric values and adjacent film. */
const {Take,tick,setup,trace,route,box,ramp,mix,curve}=require('./record.cjs');
const {check,images,withChrome,tmp,until}=require('./stage.cjs');
const path=require('node:path'),fs=require('node:fs');
const fit=(u,a,b)=>Math.min(b,Math.max(a,u));
async function spin(b){
 const p=await setup(b,'set'),take=new Take('orbit',72,p);
 await p.evaluate(()=>{zoom=.95;draw(true)});
 await until(p);
 let angles=[];
 for(let i=0;i<72;i++){
  const r=i/71,z=(r*.38+curve(r)*.62);
  let cursor=[1116-363*z,383+26*Math.sin(z*Math.PI*1.75)-4*z];
  await p.mouse.move(...cursor);
  if(i===0)await p.mouse.down();
  if(i===71)await p.mouse.up();
  await until(p);
  let info=await p.evaluate(()=>({status:root.dataset.view,yaw,pitch,zoom,objects:objects().length}));
  check(info.status==='all'&&info.objects>70,'full stage '+JSON.stringify(info));angles.push(info.yaw);
  await take.snap(i,{...info,cursor,down:i<71,pulse:tick(i,[0])})
 }
 check(angles.at(-1)-angles[0]>2.6,'rotation range');console.log('yaw',angles[0],angles.at(-1));take.done();await p.close()
}
async function machine(b){
 const p=await setup(b,'mech','#T1');
 const [play,detail,iso,G6,slider]=await Promise.all(['#play','#detail','#iso','[data-id="G6"]','#time'].map(k=>box(p,k)));
 const center=v=>v.slice(0,2);
 for(const unit of ['T1','G6']){
  const chair=unit==='T1',frames=chair?168:144,F=new Take(chair?'chair':'gate',frames,p),animate=chair?48:42;
  const first=chair?65:136;
  if(!chair){await p.evaluate(()=>choose('G6',true));await p.waitForFunction(()=>clip.readyState>=2&&!clip.seeking&&!pending)}
  await p.evaluate(j=>{pause();update(j)},first);await p.waitForFunction(()=>clip.readyState>=2&&!clip.seeking&&!pending);
  const input=chair?
   [[0,644,331],[4,644,331],[21,403,377],[35,585,358],[46,...center(play)],[53,...center(play)],[64,361,597],[77,427,348],[97,...center(detail)],[106,...center(detail)],[127,444,318],[138,444,318],[164,...center(G6)],[167,...center(G6)]]:
   [[0,...center(G6)],[8,592,369],[21,410,397],[31,550,341],[41,...center(play)],[45,...center(play)],[59,352,497],[66,361,283],[80,...center(detail)],[87,...center(detail)],[107,369,345],[119,...center(iso)],[123,...center(iso)],[139,349,426],[143,359,421]];
  const events=chair?[4,48,100,165]:[8,42,83,121];
  let a=[],mm=[];
  for(let i=0;i<frames;i++){
   let cursor=trace(i,input),down=i>=(chair?4:8)&&i<=(chair?35:31);
   await p.mouse.move(...cursor);
   if(i===(chair?4:8))await p.mouse.down();
   if(i===(chair?35:31))await p.mouse.up();
   if(chair&&i===100||!chair&&i===83)await p.evaluate(()=>dollar('detail').click());
   if(!chair&&i===121)await p.evaluate(()=>dollar('iso').click());
   let playFrame=first+Math.max(0,i-animate);
   if(i>=animate){
     await p.evaluate(f=>{
      dollar('play').textContent='暂停';
      update(f,true);
      const target=(f+.33)/24;clip.currentTime=target
     },playFrame);
     await p.waitForFunction(f=>clip.readyState>=2&&!clip.seeking&&Math.abs(clip.currentTime-(f+.33)/24)<.025&&!pending,playFrame);
   }
   await until(p);
   let info=await p.evaluate(()=>({yaw,pitch,part,tick,title:dollar('title').textContent,value:dollar('v1').textContent,unit,local:clip.currentTime,ok:root.dataset.view,rate:playRate,face:dollar('play').textContent,depth:objects().length}));
   check(info.unit===unit&&info.depth>0&&info.tick===playFrame,'mechanism '+unit+' '+JSON.stringify(info));
   if(down)a.push(info.yaw);
   if(i>=animate)mm.push(info.value);
   await F.snap(i,{...info,cursor,down,pulse:tick(i,events)})
  }
  console.log(unit,'angles '+[Math.min(...a),Math.max(...a)],'values',new Set(mm).size);
  check(Math.max(...a)-Math.min(...a)>.9&&new Set(mm).size>15,unit+' too static');
  F.done()
 }
 await p.close()
}
withChrome(async b=>{
 const actions=process.argv.slice(2);
 if(!actions.length||actions.includes('orbit'))await spin(b);
 if(!actions.length||actions.includes('machine'))await machine(b)
}).catch(e=>{console.error(e);process.exitCode=1})
