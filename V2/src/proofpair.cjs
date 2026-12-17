
const {run,checkPage,wait,assert}=require('./proofsites.cjs')
run(async b=>{
for(let w of [1440,390]){
 const {p,snap,input,press,finish}=await checkPage(b,'pair',w,w<500?844:952,'#id=7','mirror'+w);
 await p.waitForFunction(()=>window.Pair&&day.readyState>=2&&night.readyState>=2);
 await press('#proof');await snap('main','#theatre');
 // Check media time rather than counting wall time spent buffering a seek.
 // Start sampling only after BOTH decoders have advanced through the cue.
 const advance=async(seconds,minimum)=>{
    await p.waitForFunction(()=>[day,night].every(x=>!x.seeking&&x.readyState>=2),null,{timeout:8000});
    await press('#play');await wait(minimum);
    await p.waitForFunction(t=>[day,night].every(x=>!x.paused&&x.currentTime>t),seconds,{timeout:5000})
 };
 await advance(7.04,570);
 const codes=()=>p.evaluate(()=>[day.currentTime,night.currentTime,day.muted,night.muted,Pair.get()]);
 let [u,z]=await codes();console.log('CLOCK',u,z);assert(Math.abs(u-z)<.19&&u>7);
 await press('#play');await press('#minus');await press('#plus');
 await press('#formats [data-value=shadow]');await snap('dark','#theatre');
 await press('#fork');await press('#ear button:last-child');await input('#slider',145);await snap('pair','#theatre');
 await advance(6.58,775);let [a,d,e,f]=await codes();
 console.log('CROSS',a,d,e,f);assert(e&&!f&&Math.abs(a-d)<.19&&a>6.12);
 await press('#play');
 await press('#strip button');await snap('note','.caption',190);
 if(process.argv.includes('final')){
 let good=[];
 for(let i=1;i<=8;i++){
    await p.evaluate(i=>Pair.load(i,'wipe',157),i);await p.waitForFunction(()=>day.readyState>=2&&night.readyState>=2&&!day.seeking&&!night.seeking&&Math.abs(day.currentTime-6.54)<.08&&Math.abs(night.currentTime-6.54)<.08);
    let [a,d,,,v]=await codes();if(Math.abs(a-d)<.052&&v.usable===2)good.push(i);
 }
 console.log('CHECKS',good);assert.equal(good.length,8)
 }
 await finish()
}
}).catch(e=>{console.error(e);process.exitCode=1})
