/* True framebuffer and route checks, no CDN or service worker. */
const {out,names,href,assert,wait,check,run}=require('./proofsites.cjs');
const path=require('path'),fs=require('fs');
const extra=process.argv.slice(2),brief=extra.includes('preview');
names.scout='04_Blender/空场踏勘.html';
const at=path.resolve(check,'../scout');
fs.mkdirSync(at,{recursive:true});
const checkHtml=async(b,w,z,mobile=false)=>{
 const p=await b.newPage({viewport:{width:w,height:z},offline:true,isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'}),failures=[];
 p.on('pageerror',e=>{failures.push(e.stack);console.log('ERROR',String(e.stack).slice(0,490))});
 p.on('requestfailed',r=>{failures.push(r.url().slice(-100));console.log('FAIL',r.url().slice(-100))});
 p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,440))});
 const id='scout-'+w;
 await p.goto(href('scout'),{waitUntil:'load'});
 await p.waitForFunction(()=>window.scout||document.querySelector('#loadmsg').textContent.includes('未能打开'),null,{timeout:65000});
 assert(await p.evaluate(()=>!!window.scout));
 await wait(650);
 await p.screenshot({path:path.join(at,id+'.jpg'),quality:96});
 const o=await p.evaluate(()=>({title:document.title,width:document.documentElement.scrollWidth,meta:scout.read()}));
 console.log(id,o.width,o.meta.rendered.triangles,o.meta.point);assert(o.width<=w+1);
 if(!mobile||extra.includes('all')){
   const photos=await p.evaluate(()=>{
     const {h,draw,reset,canvas,read,switchLight}=scout,shots={};
     for(let i=0;i<h.spots.length;i++){
       reset(i);
       for(let k of [0,1]){
          switchLight(k);draw(true);shots[h.spots[i][0]+k]=canvas.toDataURL('image/jpeg',.95).split(',')[1];
       }
     }
     switchLight(0);reset(0);draw();return shots
   });
   for(const [key,j]of Object.entries(photos))fs.writeFileSync(path.join(at,id+'-'+key+'.jpg'),Buffer.from(j,'base64'))
 }
 if(!brief)await drive(p,w,z,mobile,id);
 assert(!failures.length);await p.close()
};
const main=async b=>{
 if(!extra.includes('small'))await checkHtml(b,1440,900);
 if(!extra.includes('wide'))await checkHtml(b,390,844,true);
};
run(main).catch(e=>{console.error(e);process.exitCode=1});

async function drive(p,w,z,phone,id){
 const snap=async label=>{await wait(175);await p.screenshot({path:path.join(at,id+'-'+label+'.jpg'),quality:91})};
 const read=()=>p.evaluate(()=>scout.read());
 const validation=await p.evaluate(({phone})=>{
    const {h,read,plan,pass,reset,optics,pick,advance,draw,engine,loc}=scout;
    const log=[],names=[];
    const error=s=>{throw Error(s)};
    const aim=[];
    for(let i=0;i<h.spots.length;i++){
       const key=h.spots[i][0];
       reset(i);const a=read().point;
       if(loc(a)!==key||!read().walkable)error('spot '+i);
       const {first,forward}=optics(),g=pick(first.eye,forward);
       if(!g||g.depth<.16)error('blocked '+key);
       aim.push(g.id);
       for(let j=0;j<h.spots.length;j++)if(j!==i&&!phone){
          const [room,,,b]=h.spots[j];
          const d=b.slice(0,2),stamp=key+'-'+room;
          const list=plan(a,d);
          if(!list||!list.length)error('missing '+stamp);
          let pos=a,clear=1000,path=0;
          for(const q of list){
             if(!pass(pos,q))error('barrier '+stamp);
             const len=Math.hypot(q[0]-pos[0],q[1]-pos[1]);
             path+=len;
             const n=Math.max(1,Math.ceil(len*h.s*2));
             for(let s=0;s<=n;s++){
                let x=Math.round(h.s*(pos[0]+(q[0]-pos[0])*s/n)),y=Math.round(h.s*(pos[1]+(q[1]-pos[1])*s/n));
                let u=h.free[y*h.width+x];
                if(u===0)error('sample '+stamp+' '+x+','+y);
                clear=Math.min(u,clear)
             }
             pos=q
          }
          if(!scout.tour(j))error('launch '+stamp);
          let frame=0,p=a;
          while(read().task&&frame<2800){
             advance(1/24);frame++;
             const v=read();
             if(!v.walkable||Math.hypot(v.point[0]-p[0],v.point[1]-p[1])>.048)error('travel '+stamp+' '+frame);
             p=v.point
          }
          const final=read();
          if(final.index!==j||final.task||loc(final.point)!==room)error('arrival '+stamp+' '+frame);
          log.push([key,h.spots[i][1],room,h.spots[j][1],list.length,+path.toFixed(3),frame,+(frame/24).toFixed(3),clear]);
          reset(i);
       }
    }
    reset(0);draw();
    const frames=log.reduce((e,z)=>e+z[6],0);
    return {gl:engine.gl.getError(),log,aim,frames}
 },{phone});
 console.log('ROUTE',id,validation.log.length,validation.frames,validation.aim.join('/'));assert.equal(validation.gl,0);
 if(!phone){
    assert.equal(validation.log.length,72);
    fs.writeFileSync(path.join(at,'travel.json'),JSON.stringify(validation));
    if(extra.includes('export')){
      const labels='起点,起点名称,终点,终点名称,路径段,米,24fps步进帧,模拟秒,距离栅格边界最小值_厘米';
      const csv='\ufeff'+labels+'\r\n'+validation.log.map(row=>row.join(',')).join('\r\n')+'\r\n';
      fs.writeFileSync(path.join(out,'04_Blender/交互/空场自动行走.csv'),csv);
    }
 }
 const click=async sel=>{await p.locator(sel).click({timeout:3500});await wait(95)};
 if(phone){await click('#place');await snap('map')}
 await click('[data-spot="4"]');await wait(240);
 assert.equal((await read()).spot,'E');
 const rect=await p.locator('#frame').boundingBox();
 if(phone)await p.touchscreen.tap(rect.x+rect.width/2,rect.y+rect.height/2);
 else await p.mouse.click(rect.x+rect.width/2,rect.y+rect.height/2);
 const found=await p.locator('#found').isVisible();
 assert(found);
 console.log('TAP',id,await p.locator('#code').textContent());await snap('pick');
 assert.equal(await p.locator('#objectCard').isVisible(),true);await click('#closeCard');
 await click('[data-light="1"]');await snap('torch');
 assert.equal((await read()).light,1);await click('[data-light="2"]');await snap('clay');
 assert.equal((await read()).light,2);await click('[data-light="0"]');
 await click('#magnify');assert.equal((await read()).zoom,2);
 await click('#height');await p.waitForFunction(()=>Math.abs(scout.read().eye-1.07)<.01,null,{timeout:9000});
 await click('#centre');
 assert.equal((await read()).zoom,1);
 const previous=await read();
 if(!phone){
   await p.keyboard.down('ArrowLeft');await wait(470);await p.keyboard.up('ArrowLeft');
   assert(Math.abs((await read()).yaw-previous.yaw)>1);
   await p.keyboard.down('KeyD');await wait(650);await p.keyboard.up('KeyD');
 }else{
   const j=await p.locator('#joy').boundingBox(),cx=j.x+.5*j.width,cy=j.y+.5*j.height;
   const session=await p.context().newCDPSession(p);
   const touch=(type,pts)=>session.send('Input.dispatchTouchEvent',{type,touchPoints:pts});
   const a={x:cx,y:cy,id:11},b={x:rect.x+rect.width*.71,y:rect.y+rect.height*.55,id:17};
   await touch('touchStart',[a]);await touch('touchStart',[a,b]);
   a.y+=34;b.x-=62;
   await touch('touchMove',[a,b]);await wait(460);await touch('touchEnd',[]);
   await session.detach();
   assert(Math.abs((await read()).yaw-previous.yaw)>1);
 }
 let now=await read();console.log('MOVE',w,now.point,now.yaw);
 assert(now.walkable&&Math.hypot(...now.point.map((x,i)=>x-previous.point[i]))>.012);
 await click('#centre');
 if(phone)await click('#place');
 await click('[data-spot="0"]');
 if(phone)await click('#place');
 await click('#follow');await p.waitForFunction(()=>scout.read().task);
 await click('#pauseWalk');assert(!(await read()).task);
 await click('#full');await snap('clear');await click('#full');
 await click('#help');assert(await p.locator('#manual').isVisible());await click('#closeHelp');
 if(phone){
   await p.setViewportSize({width:844,height:390});await snap('landscape');
   await p.setViewportSize({width:320,height:610});await snap('narrow');
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=321));
 }
 assert.equal(await p.evaluate(()=>scout.engine.gl.getError()),0);
}
