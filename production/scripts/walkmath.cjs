/* Pure math tests on the exact packed scenery and clocks, run before browser review. */
const path=require('node:path'),fs=require('node:fs'),zlib=require('node:zlib');
const root=path.resolve(__dirname,'../..');
const html=fs.readFileSync(path.join(root,'deliverables/04_Blender/逐人跟场.html'),'utf-8');
const S=JSON.parse(html.slice(html.indexOf('const S=')+8,html.indexOf(",stream='")));
const read=id=>fs.readFileSync(path.join(root,'production/design/',id+'.js'),'utf-8');
const code=read('walkgl')+'\n'+read('arms');
if(!html.includes(code))throw Error('stale packed code');
const run=new Function('S',code+';return {mp,mag,minus,rigAt,atClock,sample,doorFrac,short,focusPos,timelines,viewpoint,bearings};')(S);
const pack=zlib.gunzipSync(Buffer.from(html.match(/stream='([^']+)'/)[1],'base64'));
function check(b,what){if(!b)throw Error(what)}
const meshes={};
function verts(k){
 if(!meshes[k]){
  const q=S.parts[k],arr=[],seen=new Set();
  for(let j=0;j<q.total;j++){
   let a=(q.first+j)*16,id=pack.toString('hex',a,a+6);
   if(seen.has(id))continue;
   seen.add(id);
   let v=q.c.map((c,i)=>c+q.r*pack.readInt16LE(a+2*i)/32767);
   arr.push(v)
  }
  meshes[k]=arr
 }
 return meshes[k]
}
function nearest(part,transform,at){
 let best=1,depth;
 for(let v of verts(part)){
   let [x,y,z]=run.minus(run.mp(transform,v),at);
   if(z<0||z>.169)continue;
   let r=z<.021?.142+.013*z/.021:z<.151?.155+.075*(z-.021)/.13:.227+Math.sqrt(.009**2-(z-.16)**2);
   let dd=Math.hypot(x,y)-r;
   if(dd<best){best=dd;depth=z}
 }
 return [best,depth]
}
function audit(){
 let maxima={},steps=0,kidsTotal=0,outlier=[],eyeStops={},cameraPoints=0;
 const quick=process.argv.includes('try');
 let yawRate=0,pitchRate=0,touching=0,grip=0,maxReach=0,elbow=0,wrist=0,len=0,work=[];
 for(let i=3760*24;i<=3858*24;i++){
   const time=i/24;
   if(quick&&i%12)continue;
   let z=run.atClock(7,'B1',time);
   for(let p of z.people){
     if(!['F','V'].includes(p.key))continue;
     let r=run.rigAt(p,time),role=p.key;
     for(let [s,b] of Object.entries(r.bones)){
       if(b.grip.kind!=='carry'||b.grip.v<.9999)continue;
       const a=['upperarm','forearm','palm'].map(k=>k+'.'+s),distances=[];
       for(let j=0;j<a.length;j++){
         let key=a[j],m=r.effect[key],[part,h,q]=r.keys[key],v=run.mp(m,h),u=run.mp(m,q);
         let base=run.mag(run.minus(v,b.obs[j])),end=run.mag(run.minus(u,b.obs[j+1]));
         len=Math.max(len,Math.abs(run.mag(run.minus(u,v))-run.mag(run.minus(q,h))));
         if(j===1)elbow=Math.max(elbow,base,end);
         if(j===2)wrist=Math.max(wrist,base,end);
         if(j===0)continue;
         let [nearestD,depth]=nearest(part,m,b.grip.at);distances.push(nearestD);
         let id=role+' '+a[j];
         if(!(id in maxima))maxima[id]={min:1,minAt:-1,max:-1,maxAt:-1};
         if(nearestD<maxima[id].min){maxima[id].min=nearestD;maxima[id].minAt=time;maxima[id].z=depth}
         if(nearestD>maxima[id].max){maxima[id].max=nearestD;maxima[id].maxAt=time}
         maxReach=Math.max(maxReach,b.reach)
       }
       grip++;
       if(distances[1]<-.005||distances[0]<-.005||distances[1]>.008)work.push([time,role,s,...distances.map(c=>+(c*1000).toFixed(2)),b.reach.toFixed(5)]);
     }
   }
 }
 console.log('loaded arms',grip,len,elbow,wrist,maxReach);
 for(let [k,g]of Object.entries(maxima))console.log(k,(g.min*1000).toFixed(2),g.minAt.toFixed(2),(g.max*1000).toFixed(2),g.maxAt.toFixed(2));
 console.log('outliers',work.length,work.slice(0,3),work.slice(-3));
 if(quick)return;
 for(let event of S.touches){
    let z=run.atClock(7,'A1',event.a),p=z.people.find(p=>p.key===event.k);
    if(p){
      let skeleton=run.rigAt(p,event.a);
      let hands=Object.values(skeleton.bones);
      let result=hands.find(h=>h.grip.kind==='touch'&&h.grip.mark===event.mark||h.grip.kind==='carry'&&event.mark==='P26');
      if(result)touching++;
      if(!result||result.reach>.001)outlier.push([event.a,event.k,event.mark,result?.reach,result?.tip])
    }
 }
 console.log('touch timing',touching,'outliers',outlier);
 for(let n of [4,5,6,7])for(let w of Object.keys(S.runs[n].mapping)){
    let zones=new Set(),t0=-1;let seats=new Set(),through=false;
    for(let i=0;i<=4200;i++){
      let z=run.atClock(n,w,i);steps++;
      check(z.cue[0]<=i&&z.cue[1]>=i&&z.look.every(Number.isFinite)&&z.pos.every(Number.isFinite),'position');
      if(!z.present)continue;
      if(z.seat===1)seats.add(z.here);if(z.here==='K')through=true;
      if(z.here!==t0){zones.add(z.here);t0=z.here}
    }
    let arr=Array.from(zones);eyeStops[n+'/'+w]=arr;
    check(through&&seats.size===2&&seats.has('R2')&&seats.has('R5'),'seats for '+n+w);
    check(arr.join('/')===(w[0]==='A'?'R1/R2/R3/K/R5/R6':'R1/R2/R3/K/R4/R5/R6'),arr.join('/'));
    for(let id of [365,794,1586,1775,2435,2595,2955,3779,3924]){
      for(let low of [false,true]){
        let z=run.atClock(n,w,id,low),cam=run.viewpoint(z.pos,z.look[0],z.look[1],16/9,88);
        check(cam.m.every(Number.isFinite),'nonfinite camera');cameraPoints++
      }
    }
    for(let low of [0,1]){
       const a=run.bearings.get([n,w,low,0].join('/'));
       for(let j=2;j<a.length;j+=2){
          yawRate=Math.max(yawRate,Math.abs(a[j]-a[j-2])*5*180/Math.PI);
          pitchRate=Math.max(pitchRate,Math.abs(a[j+1]-a[j-1])*5*180/Math.PI)
       }
    }
    kidsTotal++
 }
 console.log('eyes',kidsTotal,steps,cameraPoints);
 check(kidsTotal===22&&steps===92422&&cameraPoints===396&&touching===56,'count');
 check(grip===4674&&work.length===0&&maxReach<.0001,'hold');
 check(outlier.length===0&&wrist<1e-6&&elbow<1e-6&&len<1e-6,'dimensions');
 check(Object.values(maxima).every(row=>row.min>0),'penetration');
 check(yawRate<76.01&&pitchRate<36.01,'turn rate');
 console.log('yaw and pitch',yawRate,pitchRate);
 const summary={kidsTotal,steps,cameraPoints,grip,maxReach,wrist,elbow,touching,maxima,eyeStops,yawRate,pitchRate};
 fs.writeFileSync(path.join(root,'.build/walk-check.json'),JSON.stringify(summary,null,1))
}
audit();
