/* Single-file self-sufficiency, mesh integrity, route, touch and prop views. */
const {out,check,run,assert,wait}=require('./proofsites.cjs');
const path=require('path'),fs=require('fs'),os=require('os'),{pathToFileURL}=require('url');
const root=path.resolve(check,'../kit'),name='十二号站_随身看景.html';
const a=process.argv.slice(2),quick=a.includes('quick'),proof=JSON.parse(fs.readFileSync(path.join(root,'proof.json')));
const origin=a.includes('final')?path.resolve(out,'../合作演示',name):path.join(root,name);
const solo=fs.mkdtempSync(path.join(root,'solo-')),copy=path.join(solo,'ST12 offline.html');
fs.copyFileSync(origin,copy);
async function ms(b,width,height,mobile){
 const p=await b.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile,offline:true});
 const errors=[],external=[];
 const key=mobile?'mob':'web';
 p.on('pageerror',e=>{console.error(e.stack.slice(0,365));errors.push(e.message)});
 p.on('console',m=>{if(m.type()==='error'){console.error('ERR',m.text().slice(0,315));errors.push(m.text().slice(0,60))}});
 p.on('request',e=>{if(e.url()!==pathToFileURL(copy).href&&!/^(blob|data):/.test(e.url()))external.push(e.url().slice(0,95))});
 await p.goto(pathToFileURL(copy).href,{timeout:35000});
 await p.waitForFunction(()=>window.fieldKit||document.querySelector('#loadmsg')?.textContent.includes('未能打开'),null,{timeout:35000});
 const check0=await p.evaluate(async()=>{
  if(!window.fieldKit)return {alert:document.querySelector('#loadmsg').textContent};
  const q=scout.engine,h=q.db,hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',q.geometry))].map(v=>v.toString(16).padStart(2,'0')).join('');
  return {count:fieldKit.index.length,screen:h.ni,triangles:h.ni/3,hash,width:document.documentElement.scrollWidth}
 });
 console.log(key,check0);assert.equal(check0.hash,proof.raw);assert.equal(check0.count,232);
 assert(check0.width<=width+1);
 const snap=async t=>{await wait(202);await p.screenshot({path:path.join(root,key+'-'+t+'.jpg'),quality:92})};
 const click=async q=>{await p.locator(q).first().click({timeout:5500});await wait(145)};
 await snap('front');await click('.scoutTop .pack-open');await snap('M');
 assert.equal(await p.evaluate(()=>fieldKit.inspect().id),'M');
 await click('#kit-bones');await snap('bones');
 await click('[data-skin="wire"]');await snap('wire');
 await click('[data-skin="beauty"]');await p.selectOption('#kit-act','step');await wait(269);await snap('step');
 assert(await p.evaluate(()=>fieldKit.inspect().phase!==.21));
 for(let id of ['Y04','C03','Z01']){
   await click('[data-pick="'+id+'"]');await snap(id)
 }
 await p.selectOption('#section','2');await p.selectOption('#asset','B07');await snap('B07');
 const q=await p.locator('#object').boundingBox();
 if(!mobile){
   await p.mouse.move(q.x+q.width*.54,q.y+q.height*.43);
   await p.mouse.down();await p.mouse.move(q.x+q.width*.78,q.y+q.height*.6,{steps:3});await p.mouse.up()
 }else{
   const d=await p.context().newCDPSession(p),c={x:q.x+q.width*.45,y:q.y+q.height*.23,id:1};
   await d.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[c]});
   await d.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{...c,x:c.x+74}]});
   await d.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await d.detach()
 }
 await click('#kit-closer');assert(await p.evaluate(()=>fieldKit.inspect().zoom>1));
 await click('#resume');await p.evaluate(()=>scout.reset(4));await wait(230);
 const r=await p.locator('#frame').boundingBox();
 await p.mouse.click(r.x+.5*r.width,r.y+.5*r.height);await click('#objectCard');await snap('E03');
 assert.equal(await p.evaluate(()=>fieldKit.inspect().id),'E03');
 await click('#resume');await wait(220);
 assert.equal(await p.evaluate(()=>scout.read().spot),'E');
 if(!mobile&&!quick){
    const results=await p.evaluate(async()=>{
       fieldKit.show('M');const sample=[],e=scout.engine;
       const target=document.createElement('canvas');target.width=330;target.height=252;
       const ctx=target.getContext('2d',{willReadFrequently:true});
       for(const k of fieldKit.index){
          const m=e.db.objects[k];let view=e.render(target,{id:k,yaw:m.yaw+23,elev:19});
          const v=ctx.getImageData(0,0,target.width,target.height).data;
          let written=0,solid=0;
          for(let i=0;i<v.length;i+=4){if(v[i+3]>0)written++;if(v[i+3]>85)solid++}
          sample.push({k,tris:view.triangles,expected:m.tris,solid,written,error:e.gl.getError()})
       }
       return sample
    });
    fs.writeFileSync(path.join(root,'geometryread.json'),JSON.stringify(results));
    const bad=results.filter(r=>r.error||r.solid<5||r.tris<r.expected||r.expected!==proof.faces[r.k]);
    console.log('VISIBLE',results.length,'LOW',Math.min(...results.map(z=>z.solid)),'ODD',bad.slice(0,5));
    assert.equal(bad.length,0)
 }
 if(mobile){
    await p.setViewportSize({width:844,height:390});
    await p.evaluate(()=>fieldKit.show('N'));await snap('land');
    await p.setViewportSize({width:320,height:640});await snap('thin')
 }
 console.log('BROWSER',width,errors.length,'requests',external);assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 await p.close()
}
run(async b=>{
 if(!a.includes('mobile'))await ms(b,1450,865,false);
 if(!a.includes('wide'))await ms(b,390,844,true);
}).catch(e=>{console.error(e);process.exitCode=1});
