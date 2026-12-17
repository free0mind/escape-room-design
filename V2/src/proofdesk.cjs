const {run,checkPage,wait,assert}=require('./proofsites.cjs')
async function desk(b,w){
 let {snap,press,p,input,finish}=await checkPage(b,'play',w,w<700?844:960,'#t=1598&lane=B&v=贯通','desk'+w);
 const state=()=>p.evaluate(()=>{let a=Rehearsal,c=a.c;return [a.read(),c.t,c.lane,c.run,c.speed,c.live,c.source?.currentTime,c.source?.duration,a.prod.section(c.t,c.lane).id]});
 console.log('FIRST',await state());
 assert.equal((await state()).at(-1),'B-2638');
 await snap('split');await press('#start');await wait(1100);await press('#speeds [data-value="60"]');await wait(1200);
 await press('#speeds [data-value="1"]');await press('#lanes [data-value=A]');await press('#enableSound');await wait(1330);console.log('LIVE',await state());
 assert((await state())[5]);await press('#start');
 await p.evaluate(()=>Rehearsal.jump(1598));await snap('plan');
 await press('#views [data-value=world]');
 await p.waitForSelector('#camera.ready');await snap('world');
 await press('#views [data-value=player]');await p.evaluate(()=>Rehearsal.jump(1604));await snap('pov');
 await p.selectOption('#seat','P4');await snap('pov2');
 await press('#night');await snap('night');await press('#night');
 await p.evaluate(()=>{Rehearsal.changeMode('screen');Rehearsal.jump(18)});await snap('screen','',86,1111);
 await p.evaluate(()=>{Rehearsal.jump(835);Rehearsal.changeMode('plan')});await snap('tape');
 await snap('timeline','#score');
 await press('#scales [data-value="30"]');
 await snap('zoom','#score');
 await p.evaluate(()=>Rehearsal.jump(1604,'A'));await snap('paths','#log');
 await press('#tabs [data-value=scene]');await snap('notes','#log');
 await press('#tabs [data-value=sides]');await press('#sideRole [data-value=N]');await snap('sides','#log');
 await press('#tabs [data-value=order]');await input('#filterText','铝罐');await snap('find','#log');
 await press('#tabs [data-value=vocals]');await snap('vo','#log');
 await p.selectOption('#edition','内循环');await p.selectOption('#party','4');
 await p.evaluate(()=>Rehearsal.jump(2070));await snap('inside','#rehearsal');
 await p.evaluate(()=>Rehearsal.jump(4199.4));await press('#start');await wait(1500);assert.equal((await state())[1],4200);
 await press('#start');await wait(1098);assert((await state())[1]<10);
 await press('#start');
 await finish()
}
run(async b=>{for(let w of process.argv.slice(2))await desk(b,+w)}).catch(e=>{console.error(e);process.exitCode=1});
