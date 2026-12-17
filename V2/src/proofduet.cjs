const {run,checkPage,assert,names}=require('./proofsites.cjs');
names.duet='04_Blender/逐人跟场.html';
run(async b=>{
for(let w of [1440,390]){
 const {p,wait,press,snap,input,finish}=await checkPage(b,'duet',w,w<500?880:900,'','duet'+w);
 const read=()=>p.evaluate(()=>duet.read());
 const alter=(i,v)=>p.locator('.walker select').nth(i).selectOption(v);
 const optok=()=>p.evaluate(()=>duet.configs.map(s=>[!s.optical.error,s.cam.engine.gl.getError(),s.optical.visible?s.optical.v.readyState:5]));
 const aim=()=>p.evaluate(()=>duet.configs.map(s=>s.cam.opts.turn||0));
 const agree=()=>p.waitForFunction(()=>duet.configs.every(s=>s.cam.done));
 await agree();await snap('first');
 let r=await read();
 assert.deepEqual(r.where,['A-2638','B-2638']);
 assert.deepEqual(r.roles,['P1','P4']);assert.equal(r.t,1604.52);
 await press('#crowd');await snap('clear');
 assert(!(await read()).blocks);
 await press('.lamp');
 await p.locator('.camera').first().press('ArrowRight');
 await wait(300);assert(Math.abs((await aim())[0])>5);
 await press('#swap');
 assert.deepEqual((await read()).roles,['P4','P1']);assert.deepEqual((await read()).lights,[false,true]);
 let a=await aim();assert(Math.abs(a[1])>5);
 await p.reload({waitUntil:'load'});await agree();
 assert.deepEqual((await read()).roles,['P4','P1']);assert.deepEqual((await read()).lights,[false,true]);assert(Math.abs((await aim())[1]-a[1])<.002);
 await p.locator('.camera').nth(1).dblclick();await wait(240);assert.equal((await aim())[1],0);
 await alter(0,'P7');await alter(1,'P6');
 await p.locator('.soloBtn').last().click();assert.equal((await read()).solo,1);
 await input('#castSize','4');await input('#path','内循环');r=await read();
 assert.deepEqual(r.roles,['P4','P6']);assert.equal(r.paths,'内循环');assert.equal(r.n,4);
 await snap('side');
 await press('[aria-label="恢复双画面"]');
 await press('[data-go="1598"]');r=await read();assert.equal(r.t,1598);assert.equal(r.solo,-1);assert.deepEqual(r.roles,['P1','P4']);
 await press('#after');let le=(await read()).t;assert(le>1598);
 await press('#prev');assert.equal((await read()).t,1598);
 await press('#repeat');assert.deepEqual((await read()).looping,[1598,le]);
 await press('#run');await input('#whole',1720);assert(!(await read()).looping);
 await p.locator('#num').fill('26:44.4');await p.locator('#num').press('Enter');await wait(120);assert.equal((await read()).t,1604.4);
 await press('[data-value="A"]');await p.waitForFunction(()=>duet.c.live&&duet.c.source.readyState>1);
 await press('[data-value="B"]');await p.waitForFunction(()=>duet.c.live&&duet.c.lane==='B'&&duet.c.source.readyState>1);
 await input('#rate',60);await wait(400);
 r=await read();assert(!r.live&&r.run&&r.t>1615);
 await press('#run');await input('#rate',1);
 await press('[data-value="off"]');await input('#whole',1670);await wait(1350);
 await snap('archive');
 const st=await optok();
 console.log('PROJECTION',w,JSON.stringify(st),JSON.stringify((await read()).optics));assert(st.every(([good,eflag])=>good&&eflag===0));
 if(!process.argv.includes('preview')){
 assert(st.every(([good,e,r])=>good&&e===0&&r>=2));
 await press('[data-go="3930"]');
 await p.waitForFunction(()=>duet.configs.every(s=>!s.live.hidden&&s.live.readyState>=2));
 await input('#whole',3940);await snap('coda');}
 await press('[data-go="3072"]');await input('#fine',3074);
 assert.equal((await read()).t,3074);await snap('recognize');
 await finish()
}
}).catch(e=>{console.error(e);process.exitCode=1})
