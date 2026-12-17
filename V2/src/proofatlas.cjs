const {run,checkPage,wait,assert,check}=require('./proofsites.cjs')
run(async b=>{
 for(let w of [1460,390]){
 const {p,snap,press,input,finish}=await checkPage(b,'atlas',w,w===390?844:955,'#id=M','book'+w);
 await p.waitForSelector('#asset.ready');await snap('main');await press('#skeleton');await snap('bones');
 await p.selectOption('#pose','step');await wait(200);await press('#actPlay');await snap('pose','#inspector');
 await press('[data-value=wire]');await snap('wire','#inspector');
 await press('[data-value=clay]');await snap('clay','#inspector');
 await press('[data-value=beauty]');
 for(let key of ['Y04','N','J1','T1a','G','Z01']){
  if(key==='G')continue;
  await p.evaluate(k=>Atlas.choose(k),key);await snap(key,'#inspector',88,280);
 }
 await snap('grid','#shelf');await input('#terms','Y2');await snap('search','#shelf');
 if(w>600){
 const results=await p.evaluate(()=>{
   let e=Atlas.view.engine,c=document.createElement('canvas');c.width=156;c.height=108;
   let res=[];const data={};
   let g=c.getContext('2d');
   for(let [k,v] of Object.entries(S.h.pivots)){
      const stats=e.render(c,{id:k,zoom:1.012}),mt=e.surfaces(k);
      const j=g.getImageData(0,0,156,108).data;
      let pixels=0;for(let i=3;i<j.length;i+=4)if(j[i]>10)pixels++;
      if(e.gl.getError()||!Number.isFinite(stats.triangles)||!mt.length||pixels<3)res.push([k,pixels,stats.triangles]);
      data[k]=[pixels,stats.triangles,mt.length]
   }
   return {bad:res,low:Object.entries(data).sort((a,b)=>a[1][0]-b[1][0]).slice(0,8),len:Object.keys(data).length}
 });
 console.log('TRIAL',JSON.stringify(results));assert.equal(results.bad.length,0);
 }
 await press('#exchange summary');
 await snap('exchange','#exchange',96,190);
 const links=await p.locator('#exchange a[download]').evaluateAll(x=>x.map(a=>a.href));
 const fs=require('fs'),{fileURLToPath}=require('url');
 assert.equal(links.filter(x=>x.endsWith('.glb')).length,5);for(let path of links)assert(fs.existsSync(fileURLToPath(path)));
 await finish();
 }
}).catch(e=>{console.error(e);process.exitCode=1})
