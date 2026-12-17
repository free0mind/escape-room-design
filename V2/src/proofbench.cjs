
const {run,checkPage,wait,assert}=require('./proofsites.cjs')
run(async b=>{
for(let w of [1512,390]){
 let {p,snap,input,press,finish}=await checkPage(b,'bench',w,w<500?844:970,'','mech'+w);
 await p.waitForSelector('#motor .ready');await snap('main');
 await press('#identify');await snap('number','#mainBench');await press('#single');await snap('rod','#mainBench');
 await press('#single');await press('#recover');await press('.rkZoom button:last-child');await input('.rkSeek','313');await snap('power','#mainBench');await press('.rkGuard');
 await press('#units button:last-child');await press('#items [data-k="T2-09"]');await press('#mask');await press('#recover');
 await press('.rkZoom button:last-child');await press('.rkPlay');await wait(520);await press('.rkPlay');
 await snap('power2','#mainBench');await press('#single');await snap('gear','#mainBench');
 await p.selectOption('#case','12');await snap('failure','#logic');
 await p.selectOption('#which','J2');await snap('soft','#logic');
 await snap('diag','#diagram');await input('#symbol','T1');await p.selectOption('#group','ALL');await snap('match','#diagram');
 if(w>700){
 let q=await p.evaluate(()=>{
  const {rig}=Bench;
  let hits=[],fail=[],n=0;
  for(let row of S.R.tech.windows){
    Bench.setUnit(row.unit,row.window);
    for(let i=0;i<document.querySelectorAll('#case option').length;i++){
      Bench.test(i);n++;
      if(document.querySelector('#decisions').textContent.includes('undefined'))fail.push([row.window,i])
    }
  }
  rig.view.width=190;rig.view.dpi=.22;
  for(let a of ['T1','T2']){
   Bench.mount(a,260);Bench.separate(a+'-10');
   for(let r of S.R.tech.bom.filter(b=>b['机型']===a)){
    let k=r['部件'];Bench.choose(k);rig.render();
    let el=rig.el,g=el.getContext('2d'),d=g.getImageData(0,0,el.width,el.height).data,area=0;
    for(let i=3;i<d.length;i+=4)if(d[i]>8)area+=1;
    if(area<10||rig.view.last.triangles!==S.R.tech.bounds[k].triangles)fail.push([k,area]);
    hits.push([k,area]);
   }
  }
  return {n,fail,hits:hits.length,low:hits.sort((a,b)=>a[1]-b[1]).slice(0,3)}
 });
 console.log('PROOF',JSON.stringify(q));assert.equal(q.n,344);assert(!q.fail.length)
 }
 await finish();
}
}).catch(e=>{console.error(e);process.exitCode=1})
