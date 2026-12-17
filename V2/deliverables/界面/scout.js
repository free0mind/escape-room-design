/* Field camera. Distances are metres in the Blender XY frame. Occupancy is
   rasterised from the distributed mesh, never from the player's timed path. */
(()=>{
'use strict';
const h=StationScout,$=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s));
const W=h.width,H=h.height,S=h.s,D=Math.PI/180,C=ST12.clamp;
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),mix=(a,b,u)=>a+(b-a)*u;
const ax=(a,b)=>Math.atan2(b[1]-a[1],b[0]-a[0])/D;
const angle=(a,b)=>((b-a)%360+540)%360-180;
const height=(a,b)=>Math.atan2(b[2]-a[2],dist(a,b))/D;
const coord=i=>[(i%W)/S,Math.floor(i/W)/S],node=([x,y])=>Math.round(x*S)+Math.round(y*S)*W;
const valid=([x,y],r=1)=>x>=0&&y>=0&&x<15&&y<10&&h.free[node([x,y])]>=r;
const pass=(a,b,r=1)=>{
 const n=Math.ceil(dist(a,b)*S*1.8);
 for(let i=0;i<n;i++)if(!valid([mix(a[0],b[0],i/n),mix(a[1],b[1],i/n)],r))return false;
 return valid(b,r);
};
function closest(p,reach=.62){
 if(valid(p))return p;
 let d=reach*S,best=null;const x=p[0]*S,y=p[1]*S;
 for(let j=Math.max(0,Math.round(y-d));j<=Math.min(H-1,Math.ceil(y+d));j++)
  for(let i=Math.max(0,Math.floor(x-d));i<=Math.min(W-1,Math.ceil(x+d));i++){
   if(!h.free[j*W+i])continue;
   let u=Math.hypot(x-i,y-j);
   if(u<d){d=u;best=[i/S,j/S]}
  }
 return best;
}
// 8-connected A* with a cost for passing too close to a prop. Test every
// shortcut on the full 2 cm grid when string-pulling around the corners.
function plan(a,b){
 if(!valid(a)||!valid(b))return null;
 if(pass(a,b,28)||dist(a,b)<.13&&pass(a,b))return [b];
 const N=W*H,start=node(a),end=node(b),g=new Float32Array(N).fill(Infinity);
 const parent=new Int32Array(N).fill(-1),closed=new Uint8Array(N),queue=[null];
 const push=(id,cost)=>{
   let q=queue.length;
   while(q>1&&queue[q>>1][1]>cost){queue[q]=queue[q>>1];q>>=1}
   queue[q]=[id,cost]
 };
 const pop=()=>{
   const p=queue[1][0],v=queue.pop();let i=1,j;
   while((j=i*2)<queue.length){
     if(j+1<queue.length&&queue[j+1][1]<queue[j][1])j++;
     if(v[1]<=queue[j][1])break;
     queue[i]=queue[j];i=j
   }
   if(queue.length>1)queue[i]=v;
   return p;
 };
 const dirs=[-1,1,-W,W,-W-1,-W+1,W-1,W+1];
 const u=end%W,v=Math.floor(end/W);
 g[start]=0;push(start,0);
 while(queue.length>1){
    const j=pop();
    if(closed[j])continue;
    if(j===end)break;
    closed[j]=1;
    for(let t=0;t<8;t++){
       let p=j+dirs[t];if(closed[p]||!h.free[p])continue;
       if(t>=4&&(!h.free[j+dirs[t&1]]||!h.free[j+dirs[t<6?2:3]]))continue;
       const fee=(t>3?1.414213562:1)*(1+Math.max(0,39-h.free[p])**2*.0026);
       let w=g[j]+fee;if(w>=g[p])continue;
       parent[p]=j;g[p]=w;
       const dx=Math.abs(p%W-u),dy=Math.abs(Math.floor(p/W)-v);
       push(p,w+Math.max(dx,dy)+.41421*Math.min(dx,dy))
    }
 }
 if(start!==end&&parent[end]===-1)return null;
 let raw=[b],k=end;
 while(k!==start){
   if(k<0||raw.length>N)return null;
   raw.push(coord(k));k=parent[k]
 }
 raw.push(coord(start),a);raw.reverse();
 const path=[];
 let i=0;
 while(i<raw.length-1){
   const r=Math.max(1,Math.min(29,h.free[node(raw[i])]-1));
   let j=i+1;
   while(j+1<raw.length&&pass(raw[i],raw[j+1],r))j++;
   if(!pass(raw[i],raw[j]))return null;
   if(dist(raw[i],raw[j])>1e-6)path.push(raw[j]);i=j
 }
 return path.length?path:[b];
}
function loc(p){
 for(let [k,poly]of Object.entries(h.zones)){
   let [x,y]=p,inRoom=false;
   for(let i=0,j=poly.length-1;i<poly.length;j=i++){
     const [a,b]=poly[i],[c,d]=poly[j];
     if((b>y)!=(d>y)&&x<(c-a)*(y-b)/(d-b)+a)inRoom=!inRoom;
   }
   if(inRoom)return k;
 }
}
// Ray cast on a tap only. Use the same positions, plate leaves and gathered
// cloth as in the light pass. Glass panes do not intercept a selection.
let engine,geometry,faces,available,parts={},canvas,bins=[];
function ranges(){
 geometry=new Int16Array(engine.geometry,0,engine.db.nv*8);faces=new Uint32Array(engine.geometry,engine.db.nv*16,engine.db.ni);
 available=new Set(h.objects);
 for(const [key,[x,s]]of Object.entries(h.doors))parts[key]=ST12.around([x,0,0],ST12.scale(s,1,1));
 bins=engine.batches.filter(i=>available.has(i.id)&&!i.glass&&!engine.db.sheet[i.ch])
}
function pick(e,d){
 let id=null,depth=35;
 const [ox,oy,oz]=e,[dx,dy,dz]=d;
 for(const batch of bins){
    const {box,start,count,scale,id:key}=batch;
    let near=.035,far=depth;
    for(let i=0;i<3;i++){
       let a=(box[i]-box[i+3]-e[i])/(d[i]||1e-9),b=(box[i]+box[i+3]-e[i])/(d[i]||1e-9);
       near=Math.max(near,Math.min(a,b));far=Math.min(far,Math.max(a,b))
    }
    if(near>far)continue;
    const b=parts[batch.name],X=b?b[0]/scale:1/scale,Y=1/scale;
    let R=7.5*(b?b[0]:1)+(b?b[12]:0);
    for(let k=start;k<start+count;k+=3){
       const r=faces[k]*8,t=faces[k+1]*8,u=faces[k+2]*8;
       const x=geometry[r]*X+R,y=geometry[r+1]*Y+5,z=geometry[r+2]*Y+1.5;
       let ax=(geometry[t]-geometry[r])*X,ay=(geometry[t+1]-geometry[r+1])*Y,az=(geometry[t+2]-geometry[r+2])*Y;
       let bx=(geometry[u]-geometry[r])*X,by=(geometry[u+1]-geometry[r+1])*Y,bz=(geometry[u+2]-geometry[r+2])*Y;
       let px=dy*bz-dz*by,py=dz*bx-dx*bz,pz=dx*by-dy*bx;
       let det=ax*px+ay*py+az*pz;
       if(Math.abs(det)<1e-11)continue;
       let tx=ox-x,ty=oy-y,tz=oz-z,mu=(tx*px+ty*py+tz*pz)/det;
       if(mu<0||mu>1)continue;
       let qx=ty*az-tz*ay,qy=tz*ax-tx*az,qz=tx*ay-ty*ax;
       let nu=(dx*qx+dy*qy+dz*qz)/det;
       if(nu<0||nu+mu>1)continue;
       let r0=(bx*qx+by*qy+bz*qz)/det;
       if(r0<.035||r0>=depth)continue;
       depth=r0;id=key;
    }
 }
 return id?{id,depth,at:e.map((x,i)=>x+depth*d[i])}:null;
}
const room=$('#hall'),mount=$('#frame'),spot=$('#spots'),sheet=$('#side'),cover=$('#curtain');
const joy=$('#joy'),knob=joy.querySelector('b'),found=$('#found'),hint=$('#tip'),map=$('#map');
const small=()=>matchMedia('(max-width:900px)').matches;
const keys=new Set(),turns=new Map(),buttons=all('[data-light]');
const param=new URLSearchParams(location.hash.slice(1));
const count=h.spots.length;let index=Math.max(0,h.spots.findIndex(v=>v[0]===param.get('room')));
let ready=false,error=false,point,yaw,pitch,baseEye,eye,zoom=1,low=false,light=0,moving=false;
let from=0,last=0,need=true,task=null,stick=null,drag=[0,0],rendered=null,lastLoc='',timeout,lastPlace=-1;
let minimap,raf=0,sizeRest=0;
const active=()=>!!(keys.size||stick!==null||turns.size||task);
function toast(msg){
 clearTimeout(timeout);hint.hidden=false;hint.textContent=msg;
 timeout=setTimeout(()=>hint.hidden=true,2150)
}
function closeMap(){
 room.classList.remove('sheet');cover.hidden=true;
}
function openMap(){
 if(small()){stop();room.classList.add('sheet');cover.hidden=false;drawMap()}
 else{
  if(room.classList.contains('clear'))expand();
  else{$('#spots button[aria-pressed=true]')?.focus();toast('点地图上的地面行走，点地名直接换位。')}
 }
}
function expand(){closeMap();room.classList.toggle('clear');schedule()}
function switchLight(i){
 light=(i+3)%3;
 buttons.forEach(el=>el.setAttribute('aria-pressed',String(+el.dataset.light===light)));
 schedule()
}
function lens(x=zoom>=1.9?1:2){
 zoom=C(x,1,2.7);$('#magnify').textContent=Math.round(zoom*10)/10+'×';$('#magnify').setAttribute('aria-pressed',String(zoom>1.01));schedule()
}
function lower(force){
 low=force??!low;
 $('#height').textContent=low?'站起':'俯身';$('#height').setAttribute('aria-pressed',String(low));schedule()
}
function reset(i,fromMap=true){
 if(task)stop();
 index=(i+count)%count;
 const [k,,,p,t]=h.spots[index];
 point=p.slice(0,2);baseEye=p[2];eye=baseEye;
 yaw=ax(p,t);pitch=height(p,t);
 lastLoc='';lower(false);lens(1);
 found.hidden=true;hint.hidden=true;
 if(fromMap)closeMap();
 history.replaceState(null,'','#room='+k);
 schedule();
}
function nearest(){
 let best=Infinity,n=-1;
 for(let i=0;i<count;i++){
  const v=dist(point,h.spots[i][3]);if(v<best){n=i;best=v}
 }
 return n
}
function startMap(){
 minimap=document.createElement('canvas');minimap.width=W;minimap.height=H;
 const ctx=minimap.getContext('2d');
 let im=ctx.createImageData(W,H);
 for(let i=0;i<W*H;i++){
    const a=(H-1-Math.floor(i/W))*W+i%W;
    let p=h.free[a]?[41,61,56]:h.shell[a>>3]&(128>>(a&7))?[121,134,123]:[20,30,29];
    im.data.set([...p,255],4*i)
 }
 ctx.putImageData(im,0,0);
 for(let i=0;i<W;i+=S){ctx.fillStyle='#ced9c509';ctx.fillRect(i,0,2,H)}
 for(let i=0;i<H;i+=S){ctx.fillStyle='#ced9c509';ctx.fillRect(0,i,W,2)}
}
function drawMap(){
 if(!minimap||!sheet.clientWidth||!ready)return;
 const ctx=map.getContext('2d');
 ctx.drawImage(minimap,0,0);
 ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='bold 32px Menlo,monospace';
 for(const [k,,,p] of h.spots){
    const x=p[0]*S,y=H-1-p[1]*S;
    ctx.fillStyle='#102422e0';ctx.beginPath();ctx.arc(x,y,24,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#e2e3cb';ctx.fillText(k,x,y+1)
 }
 if(task){
    ctx.beginPath();ctx.strokeStyle='#f0c688';ctx.lineWidth=5;ctx.setLineDash([9,7]);
    ctx.moveTo(point[0]*S,H-1-point[1]*S);
    for(const p of task.path)ctx.lineTo(p[0]*S,H-1-p[1]*S);
    ctx.stroke();ctx.setLineDash([])
 }
 const x=point[0]*S,y=H-1-point[1]*S;
 ctx.save();ctx.translate(x,y);ctx.rotate(-yaw*D);
 ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,110,-.64,.64);ctx.closePath();
 let grad=ctx.createRadialGradient(0,0,0,0,0,110);grad.addColorStop(0,'#ffa075a0');grad.addColorStop(1,'#ffa07500');
 ctx.fillStyle=grad;ctx.fill();
 ctx.beginPath();ctx.fillStyle='#f88861';ctx.strokeStyle='#130f0e';ctx.lineWidth=3;
 ctx.moveTo(23,0);ctx.lineTo(-13,-15);ctx.lineTo(-7,0);ctx.lineTo(-13,15);ctx.closePath();ctx.fill();ctx.stroke();ctx.restore()
}
function status(){
 const k=loc(point),j=h.spots.findIndex(u=>u[0]===k);
 if(j>=0&&lastLoc!==k){
   lastLoc=k;
   $('#wing').textContent=k;$('#placeName').textContent=h.spots[j][1];
   spot.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(j===i)));
   if(!task)index=j
 }
 $('#coord').textContent='X '+point[0].toFixed(2)+'   Y '+point[1].toFixed(2);
 $('#bearing').textContent='方位 '+Math.round(((90-yaw)%360+360)%360)%360+'°';
 $('#eye').textContent='眼高 '+eye.toFixed(2)+' m';
 drawMap()
}
function optics(){
 const w=mount.clientWidth,z=mount.clientHeight,r=Math.max(w,1)/Math.max(1,z);
 const fov=C(95-21*r,48,79)/zoom,ang=yaw*D,p=pitch*D;
 const forward=[Math.cos(ang)*Math.cos(p),Math.sin(ang)*Math.cos(p),Math.sin(p)];
 const up=[-Math.cos(ang)*Math.sin(p),-Math.sin(ang)*Math.sin(p),Math.cos(p)],right=[Math.sin(ang),-Math.cos(ang),0];
 const pos=[...point,eye],aim=ST12.add(pos,forward);
 return{first:{eye:pos,aim,fov},forward,right,up}
}
function draw(walking=false){
 if(!ready||error||!mount.clientWidth||!mount.clientHeight)return;
 const w=mount.clientWidth,z=mount.clientHeight,r=Math.min(1.75,devicePixelRatio||1,Math.sqrt((walking?460000:1910000)/(w*z)),2304/Math.max(w,z));
 let x=Math.max(2,Math.round(w*r)),y=Math.max(2,Math.round(z*r));
 if(x!==canvas.width||y!==canvas.height){canvas.width=x;canvas.height=y}
 const first=optics().first;
 rendered=engine.render(canvas,{cast:false,include:available,parts,first,scout:light===1?1:0,exposure:light===1?.775:.92,
      moving:walking,inspection:light===2?'clay':null,bg:[.027,.042,.043,1]});
 status()
}
function tap(u,v){
 const {first,forward,right,up}=optics();
 const ratio=mount.clientWidth/mount.clientHeight,z=Math.tan(first.fov*.5*D);
 const dir=ST12.unit(forward.map((a,i)=>a+right[i]*(2*u-1)*z*ratio+up[i]*(1-2*v)*z));
 const pickHit=pick(first.eye,dir);
 if(!pickHit)return;
 const {at,id,depth}=pickHit,t=engine.db.objects[id];
 if(id.startsWith('FL-')||at[2]<.06&&valid(at)){
    go(at.slice(0,2));return
 }
 if(!t)return;
 stop();found.hidden=false;hint.hidden=true;
 $('#code').textContent=id+'   /   '+depth.toFixed(2)+' m';
 $('#identity').textContent=t.title||id;
 const more=$('#objectCard');more.hidden=!t.file;more.href='三维图鉴.html#id='+encodeURIComponent(id);
}

// Movement is integrated in sub-grid steps, including when rendering is slow.
// A dragged view can interrupt a planned route without retaining its velocity.
function walk(dx,dy){
 let n=Math.max(1,Math.ceil(Math.hypot(dx,dy)*S*1.9));
 for(let j=0;j<n;j++){
   const x=point[0],y=point[1],a=x+dx/n,b=y+dy/n;
   if(valid([a,b]))point=[a,b];
   else if(Math.abs(dx)>Math.abs(dy)&&valid([a,y]))point=[a,y];
   else if(valid([x,b]))point=[x,b];
   else if(valid([a,y]))point=[a,y]
 }
}
function stop(){
 if(task&&point){
   const j=h.spots.findIndex(row=>row[0]===loc(point));
   if(j>=0)index=j;
 }
 task=null;$('#pauseWalk').hidden=true;$('#follow').textContent='沿路走到下一处';
 if(point)schedule()
}
function go(goal,i=-1){
 if(!ready)return;
 const b=closest(goal),p=b?plan(point,b):null;
 if(!p||!p.length){toast('那里站不下，试试旁边的空地。');return false}
 const title=i<0?'停下':'前往'+h.spots[i][1]+' · 停下';
 task={path:p,index:i,auto:i>=0,travel:0,finish:-1};
 $('#pauseWalk').textContent=title;$('#pauseWalk').hidden=false;$('#follow').textContent='停下';
 found.hidden=true;hint.hidden=true;closeMap();lens(1);schedule();return true;
}
function tour(i){
 i=(i+count)%count;return go(h.spots[i][3].slice(0,2),i)
}
function drift(dt){
 if(!task)return;
 let {path,index:n,auto}=task;
 const ahead=d=>{
   let a=point;
   for(const b of path){
     const size=dist(a,b);
     if(d<size)return [mix(a[0],b[0],d/size),mix(a[1],b[1],d/size)];
     d-=size;a=b
   }
   return a
 };
 if(path.length){
   let allowance=dt*(auto?1.0:1.24);
   if(auto){
      const target=ahead(.58),dx=angle(yaw,ax(point,target));
      yaw+=C(dx*(1-Math.exp(-dt*8)),-115*dt,115*dt);
      pitch+=(-6-pitch)*(1-Math.exp(-dt*3));
      allowance*=C((101-Math.abs(dx))/50,0,1)
   }
   while(allowance>1e-6&&path.length){
     let b=path[0],s=dist(point,b);
     if(allowance+1e-6>=s){point=b.slice();path.shift();allowance-=s}
     else{const target=ahead(allowance);
       if(!valid(target)){
          walk(target[0]-point[0],target[1]-point[1]);
          if(dist(point,target)>.033){stop();toast('前面有遮挡，换一个落脚点。');return}
       }else point=target;
       allowance=0
     }
   }
 }
 if(!path.length){
    if(n<0){stop();return}
    const [,name,,p,t]=h.spots[n];
    if(task.finish<0){
       task.finish=0;task.init=[yaw,pitch,eye];
       task.time=Math.max(.6,Math.abs(angle(yaw,ax(p,t)))/85);
    }
    task.finish+=dt;
    let v=C(task.finish/task.time,0,1);v=v*v*(3-2*v);
    yaw=task.init[0]+v*angle(task.init[0],ax(p,t));
    pitch=mix(task.init[1],height(p,t),v);eye=mix(task.init[2],p[2],v);
    if(v>=1){stop();reset(n,false)}
 }
}
function advance(dt){
 const factor=k=>Number(keys.has(k)),dx=factor('KeyD')-factor('KeyA')+drag[0],dy=factor('KeyW')-factor('KeyS')+drag[1];
 const a=factor('ArrowLeft')-factor('ArrowRight'),b=factor('ArrowUp')-factor('ArrowDown');
 if(task)drift(dt);
 else{
    yaw+=a*dt*78/zoom;pitch=C(pitch+b*dt*62/zoom,-83,83);
    if(dx||dy){
       let step=dt*(low?.7:1.07)/Math.max(1,Math.hypot(dx,dy));
       let u=Math.cos(D*yaw),v=Math.sin(D*yaw);
       walk(step*(u*dy+v*dx),step*(v*dy-u*dx));
    }
 }
 if(!task||task.finish<0){
   const target=low?1.07:baseEye;
   if(Math.abs(target-eye)<.002)eye=target;
   else{eye=mix(eye,target,1-Math.exp(-dt*18));need=true}
 }
}
function tick(t){
 raf=0;
 if(!ready||error||document.hidden)return;
 const dt=last?C((t-last)/1000,0,.092):1/60;last=t;
 const live=active(),redraw=need||live;need=false;
 if(redraw){
   advance(dt);
   draw(live||need);
   if(live||need){
     clearTimeout(sizeRest);sizeRest=setTimeout(()=>{if(!active()){last=0;draw()}},142)
   }else last=0;
 }
 if((active()||need)&&!raf)raf=requestAnimationFrame(tick);
}
function schedule(){need=true;if(!raf&&ready)raf=requestAnimationFrame(tick)}
function fail(e){
 error=true;$('#status').hidden=false;
 $('#loadmsg').textContent='空场三维未能打开。'+String(e?.message||e).slice(0,150);
 console.error(e)
}
function hold(e){
 if(!ready||e.button!==0)return;
 stop();const {clientX:x,clientY:y}=e;
 mount.setPointerCapture(e.pointerId);turns.set(e.pointerId,{x,y,start:[x,y],moved:false});
 if(turns.size>1){for(const row of turns.values())row.moved=true}
}
function dragView(e){
 let row=turns.get(e.pointerId);if(!row)return;
 const {clientX:x,clientY:y}=e,dx=x-row.x,dy=y-row.y;
 if(turns.size===1){
    const sense=(e.pointerType==='touch'?.27:.185)/zoom;
    yaw-=dx*sense;pitch=C(pitch-dy*sense,-83,83);
    if(dist(row.start,[x,y])>6){row.moved=true;found.hidden=true}
 }else{
    const b=[...turns.values()].find(p=>p!==row);
    const r=Math.hypot(b.x-x,b.y-y),v=Math.hypot(b.x-row.x,b.y-row.y);
    if(v>10)lens(zoom*r/v);
    row.moved=true
 }
 row.x=x;row.y=y;schedule()
}
function endTouch(e){
 const state=turns.get(e.pointerId);if(!state)return;
 turns.delete(e.pointerId);
 if(e.type==='pointerup'&&!state.moved){
    const rect=mount.getBoundingClientRect();
    tap((e.clientX-rect.left)/rect.width,(e.clientY-rect.top)/rect.height)
 }
 schedule()
}
function stickDrag(e){
 if(stick!==e.pointerId)return;
 const t=joy.getBoundingClientRect(),r=t.width*.34;
 let x=(e.clientX-t.x-.5*t.width)/r,y=(e.clientY-t.y-.5*t.height)/r,s=Math.max(1,Math.hypot(x,y));
 x/=s;y/=s;drag=Math.hypot(x,y)>.095?[x,-y]:[0,0];
 knob.style.transform='translate('+x*r+'px,'+y*r+'px)';schedule()
}
function release(){
 drag=[0,0];stick=null;knob.style.transform='';joy.classList.remove('drag');schedule()
}
function halt(){stop();turns.clear();keys.clear();release()}
function input(){
 spot.innerHTML=h.spots.map(([k,name,visual],i)=>`<button data-spot="${i}" title="${visual}"><span class="num">${k}　${String(i+1).padStart(2,'0')}</span>${name}</button>`).join('');
 all('[data-spot]').forEach((b,i)=>b.onclick=()=>reset(i));
 for(const b of buttons)b.onclick=()=>switchLight(+b.dataset.light);
 $('#full').onclick=expand;$('#place').onclick=openMap;
 $('.closeMap').onclick=cover.onclick=closeMap;
 $('#pauseWalk').onclick=stop;
 $('#closeCard').onclick=()=>{found.hidden=true};
 $('#magnify').onclick=()=>lens();$('#height').onclick=()=>lower();
 $('#back').onclick=()=>reset(index-1);$('#next').onclick=()=>reset(index+1);
 $('#centre').onclick=()=>reset(nearest());
 $('#help').onclick=()=>{halt();$('#manual').showModal()};
 $('#closeHelp').onclick=()=>$('#manual').close();
 $('#follow').onclick=()=>task?stop():tour(index+1);
 map.onclick=e=>{
   let b=map.getBoundingClientRect(),u=[(e.clientX-b.left)/b.width*15,(1-(e.clientY-b.top)/b.height)*10];
   let i=h.spots.findIndex(row=>dist(row[3],u)<.52);
   if(i>=0)tour(i);
   else{closeMap();if(go(u))task.auto=true}
 };
 mount.addEventListener('pointerdown',hold);
 mount.addEventListener('pointermove',dragView);
 joy.addEventListener('pointerdown',e=>{
   if(!ready||stick!==null)return;
   stop();found.hidden=true;stick=e.pointerId;joy.setPointerCapture(stick);
   joy.classList.add('drag');stickDrag(e)
 });
 joy.addEventListener('pointermove',stickDrag);
 for(const k of ['pointerup','pointercancel','lostpointercapture']){
   mount.addEventListener(k,endTouch);
   joy.addEventListener(k,e=>{if(e.pointerId===stick)release()})
 }
 mount.addEventListener('wheel',e=>{
   if(e.ctrlKey||e.metaKey)return;e.preventDefault();lens(zoom*Math.exp(-.0018*e.deltaY))},{passive:false});
 window.addEventListener('keydown',e=>{
   if(!ready||e.ctrlKey||e.altKey||e.metaKey||$('#manual').open)return;
   if(e.code==='Escape'){
      if(room.classList.contains('sheet'))closeMap();
      else if(task)stop();
      else if(!found.hidden)found.hidden=true;
      else if(room.classList.contains('clear'))expand();
      return
   }
   if(room.classList.contains('sheet'))return;
   if(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)){
      e.preventDefault();stop();found.hidden=true;keys.add(e.code);schedule();return;
   }
   if(e.repeat)return;
   const fn={KeyR:()=>reset(nearest()),KeyF:expand,KeyC:()=>lower(),KeyM:openMap,KeyZ:()=>lens(),KeyL:()=>switchLight(light+1)}[e.code];
   if(fn){e.preventDefault();fn()}
 });
 window.addEventListener('keyup',e=>{keys.delete(e.code);schedule()});
 window.addEventListener('blur',halt);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)halt();else schedule()});
 new ResizeObserver(()=>{if(!small())closeMap();schedule()}).observe(mount)
}
async function init(){
 engine=await ST12.load();canvas=engine.canvas;
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail('图形设备中断，请重新打开页面。')});
 mount.append(canvas);ranges();startMap();input();reset(index);
 switchLight(param.get('lamp')==='torch'?1:param.get('lamp')==='clay'?2:0);
 ready=true;draw();
 if(engine.gl.getError()!==0)throw Error('图形设备不支持当前灯光，请看空场摄影。');
 $('#status').hidden=true;
 window.scout={engine,canvas,h,reset,plan,pass,pick,go,tour,stop,tap,advance,draw,optics,loc,switchLight,
   read:()=>({point:point.slice(),spot:lastLoc,index,yaw,pitch,eye,zoom,task:!!task,light,rendered,parts:Object.keys(parts).length,walkable:valid(point)})}
}
init().catch(fail);
})();
