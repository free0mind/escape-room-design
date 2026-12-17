const {run,checkPage,wait,assert,check}=require('./proofsites.cjs')
run(async b=>{
 const {p,snap,press,finish}=await checkPage(b,'play',1370,898,'#t=24&lane=A&view=player','optic');
 await p.waitForSelector('#camera.ready');
 let list=await p.evaluate(()=>S.R.media.filter(m=>S.allfiles.has('04_Blender/交互/放映/'+m.id+'.js')).map(m=>[m.id,m.track==='B'?'B':'A',m.start+({'Q3a':67,'Q3b':16,'Q1b':60,'Q2b':72,'Q1a':149}[m.id]||17)]));
 assert.equal(list.length,14);
 for(let [id,l,t]of list){
   const upcoming=await p.evaluate(([l,t])=>{Rehearsal.jump(t,l);const m=S.digital(t,l);return [m?.id,m?.edits[S.at(m.edits,t)]?.[1]]},[l,t]);
   assert.equal(upcoming[0],id);assert.notEqual(upcoming[1],'off');
   await p.waitForFunction(id=>Rehearsal.optical.ready&&Rehearsal.optical.key===id&&Rehearsal.optical.v.readyState>=2&&Math.abs(Rehearsal.optical.v.currentTime-Rehearsal.optical.timer)<.2,id,{timeout:9000});
   let r=await p.evaluate(()=>{let z=Rehearsal;z.pose(true);return [z.optical.error,z.optical.last,z.view.engine.gl.getError(),z.optical.v.videoWidth,z.optical.v.readyState]});
   console.log('FILM',id,r);assert(!r[0]&&r[2]===0&&r[3]===480);
   await p.locator('#arena').screenshot({path:require('path').join(check,'optic_'+id+'.jpg'),type:'jpeg',quality:90});
 }
 const dark=await p.evaluate(()=>{
  let n=0;
  for(let roll of S.R.media.filter(k=>k.id!=='Q4a'))for(let [t,code]of roll.edits)if(code==='off'){
     const lane=roll.track==='B'?'B':'A';
     if(S.digital(t+.1,lane)?.id!==roll.id)throw Error(roll.id+' missing blackout');
     Rehearsal.jump(t+.1,lane);Rehearsal.pose(true);
     if(Rehearsal.optical.visible)throw Error(roll.id+' still visible');
     n++;
  }
  return n
 });
 assert.equal(dark,23);console.log('BLACK',dark);
 await p.evaluate(()=>Rehearsal.jump(1670,'A'));await wait(670);await press('#start');await wait(800);await press('#start');
 console.log(await p.evaluate(()=>[Rehearsal.c.t,Rehearsal.optical.v.currentTime]));
 await press('#night');await snap('view');
 await p.evaluate(()=>Rehearsal.jump(1604,'B'));await snap('night');await finish();
 const e=await checkPage(b,'front',1520,972,'','home2');await e.snap('room','#rooms',84,690);await e.snap('cast','#cast',81,2050);await e.finish();
}).catch(e=>{console.error(e);process.exitCode=1})
