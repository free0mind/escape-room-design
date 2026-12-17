/* Compare actual framebuffers using all the original meshes, including the
   skinned cast and moving hardware. No browser extensions or online requests. */
const {run,assert,checkPage,names,check,out}=require('./proofsites.cjs'),fs=require('fs'),path=require('path');
names.duet='04_Blender/逐人跟场.html';
run(async b=>{
 const report=[['视口CSS像素','比较画面','秒和眼位或镜号和镜内秒','原三角面','保留三角面','原绘制批次','保留批次','变化通道值数','最大绝对差','图形错误码','非透明像素数']];
 for(const w of [390,1400]){
  const {p,finish}=await checkPage(b,'duet',w,w<500?866:886,'','culling'+w);
  await p.waitForFunction(()=>window.duet?.configs?.every(u=>u.cam.done),null,{timeout:55000});
  const results=await p.evaluate(async width=>{
    const {R,h,stage,plan}=S,e=duet.configs[0].cam.engine,g=e.gl,C=e.canvas;
    const prod=plan('贯通');
    C.width=width<500?256:400;C.height=Math.round(C.width*.563);
    const read=()=>{
       const a=new Uint8Array(C.width*C.height*4);
       g.readPixels(0,0,C.width,C.height,g.RGBA,g.UNSIGNED_BYTE,a);
       return a
    };
    const proof=[];
    function test(tag,opt){
     const old=e.render(C,{...opt,cull:false}),a=read();
     const now=e.render(C,{...opt,cull:true}),z=read();
     let diff=0,peak=0,alpha=0;
     for(let k=0;k<a.length;k++){
       if(a[k]!==z[k]){diff++;peak=Math.max(peak,Math.abs(a[k]-z[k]))}
       if(k%4===3)alpha+=a[k]>10
     }
     proof.push([tag,old.triangles,now.triangles,now.visible,old.visible,diff,peak,g.getError(),alpha]);
    }
    for(let t of [3.12,317,498,556,735,981,1168,1312,1598.82,1604.52,1665,1885,2067,2337,2469,3051,3078,3412,3556,3788,3814,3903]){
       let i=proof.length,p='P'+(1+i%7);
       test(t+' '+p,{...stage(prod,t,7,p),turn:[0,-88,34,122][i%4],tilt:[0,6,-12,15][i%4],zoom:1+.3*(i%3),night:i%2});
       if(t===1604.52)for(let p of ['P1','P2','P3','P4','P5','P6','P7'])test('AB '+p,stage(prod,t,7,p));
    }
    for(let i=1;i<=8;i++)for(let t of [.02,4.31,6.44,9.98])test(i+'/'+t,{player:true,cut:i,time:t,night:t<5?0:1});
    for(let t of [2076.79,2079,2081.28])for(let p of (t===2079?['P1','P2','P3','P4','P5','P6','P7']:['P4'])){
        const pose=stage(prod,t,7,p);
        if(!pose.lift?.Y02||!pose.present)throw Error('missing cloth');
        test('Y02 '+t+' '+p,pose);
    }
    return proof
  },w);
  fs.writeFileSync(path.join(check,'bounds-'+w+'.json'),JSON.stringify(results));
  const f=l=>results.reduce((s,r)=>s+r[l],0),bad=results.filter(z=>z[5]||z[7]||!z[8]);
  console.log('EQUAL',w,results.length-bad.length,results.length,'calls',f(4),f(3),'triangles',f(1),f(2),'skipped',((1-f(2)/f(1))*100).toFixed(2)+'%',bad.slice(0,4));
  assert.equal(bad.length,0);assert(f(2)<.67*f(1));
  for(let [k,b0,b1,d1,d0,...pix] of results)report.push([w,w===390?'256x144':'400x225',k,b0,b1,d0,d1,...pix]);
  await finish()
 }
 if(process.argv.includes('release')){
   assert.equal(report.length,141);
   fs.writeFileSync(path.join(out,'04_Blender','交互','视野裁剪抽检.csv'),'\uFEFF'+report.map(a=>a.join(',')).join('\r\n')+'\r\n')
 }
}).catch(e=>{console.error(e);process.exitCode=1})
