/* Identify quick automatic look shifts in the default walkthrough.
   Uses consecutive rendered show times; no mouse rotations or time jumps. */
const {run,checkPage,assert,check}=require('./proofsites.cjs'),fs=require('fs'),path=require('path');
run(async b=>{
 let {p,finish}=await checkPage(b,'play',1212,870,'#t=330&view=plan','turn');
 const test=async([who,profile])=>{
    const site=S.plan(profile),camera=S.camera,max=(a,b)=>a>b?a:b,issues=[];
    const norm=t=>Math.hypot(...t);
    const drop=(a,b)=>a.map((x,j)=>x-b[j]);
    const direction=f=>{
       const {eye,aim}=camera(site,f/24,who);
       let d=drop(aim,eye),h=norm(d);
       return {eye,aim,u:d.map(v=>v/h)}
    };
    let before=direction(0),peak=[0,0],n=0,fast=[];
    for(let f=1;f<24*4200;f++){
       let a=direction(f);
       let unit=norm(drop(a.u,before.u));
       let deg=2*Math.asin(Math.min(1,.5*unit))*180/Math.PI;
       if(!Number.isFinite(deg))throw Error(f+' invalid');
       if(deg>peak[1])peak=[f/24,deg];
       if(deg>7.5){
           n++;
           const prev=fast.at(-1);
           if(prev&&f-prev.end<=4){prev.end=f;if(deg>prev.deg){prev.at=f;prev.deg=deg;prev.to=a.aim}}
           else fast.push({start:f,end:f,at:f,deg,from:before.aim,to:a.aim});
       }
       before=a;
    }
    return{who,profile,peak,n,fast}
 };
 let results=[];
 for(let plan of (process.argv.includes('all')?['贯通','北侧','内循环']:['贯通']))for(let k=1;k<=7;k++){
    let d=await p.evaluate(test,['P'+k,plan]);results.push(d);console.log(plan,d.who,d.peak,d.n,d.fast.length);
 }
 fs.writeFileSync(path.join(check,'sweeps-'+(process.argv[2]||'01')+'.json'),JSON.stringify(results));await finish();
}).catch(e=>{console.error(e);process.exitCode=1})
