/* Board review: shoot true eye-line renders under the same offline switches. */
const {run,checkPage,wait,assert,check}=require('./proofsites.cjs'),path=require('path');
run(async b=>{
 let {p,finish}=await checkPage(b,'play',1440,900,'#t=0&lane=A&view=player','board');
 await p.waitForSelector('#camera.ready');
 await p.evaluate(()=>{
  const e=Rehearsal.view.engine,prod=S.plan();
  let small=document.createElement('canvas');small.width=380;small.height=217;
  let strip=document.createElement('canvas');strip.width=1520;strip.height=4*234;
  document.body.append(strip);document.body.style="padding:0;margin:0;overflow:auto";strip.style='width:1520px;max-width:1520px;position:fixed;top:0;left:0;z-index:999';
  let g=strip.getContext('2d');g.font='13px Menlo';g.textBaseline='top';
  let outputs=[];
  window.board=(seq)=>{
    g.fillStyle='#141a1c';g.fillRect(0,0,strip.width,strip.height);
    seq.forEach(([t,k,night],i)=>{
     let x=i%4*380,y=Math.floor(i/4)*234;
     let opt=S.stage(prod,t,7,k,{lane:S.lane(k)});opt.night=night||0;
     e.render(small,opt);g.drawImage(small,x,y);
     g.fillStyle='#f1e7d8';g.fillText(k+'   '+S.time(t)+'   '+prod.section(t,S.lane(k)).title,x+6,y+219);
     outputs.push([t,k,S.time(t),e.gl.getError()])
    });
    return outputs.at(-1)
  };
 });
 const sequences=await p.evaluate(()=>{
   let shots=S.cuts.map(q=>[q.start+[5,5,6,6,4,3,7,3][q.id-1],q.id===4?'P4':q.id===3?'P2':'P3',1]);
   let groups=[shots.concat([1,155,816,1309,1746,2224,2788,3856].map(i=>[i,'P1',1]))];
   for(let k of ['P1','P4']){
    let moments=S.plan().lanes[S.lane(k)].filter(q=>q.start<3930).map(q=>[Math.round(q.start+.54*q.duration),k,0]);
    for(let j=0;j<moments.length;j+=16)groups.push(moments.slice(j,j+16))
   }
   return groups
 });
 await p.setViewportSize({width:1520,height:936});
 for(let i=0;i<sequences.length;i++){
   const res=await p.evaluate(list=>board(list),sequences[i]);assert.equal(res[3],0);
   console.log('CAPTURE',i,res);await p.screenshot({path:path.join(check,'coverage_'+i+'.jpg'),type:'jpeg',quality:92,clip:{x:0,y:0,width:1520,height:936}})
 }
 await p.close()
}).catch(e=>{console.error(e);process.exitCode=1});
