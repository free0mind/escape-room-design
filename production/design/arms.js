// Local rig math for moving eye-point review. All lengths come from the actual cast files.
const plus=(u,v)=>u.map((x,j)=>x+v[j]),minus=(u,v)=>u.map((x,j)=>x-v[j]),times=(u,k)=>u.map(x=>x*k),
 mag=(u)=>Math.hypot(...u),unit=(u)=>times(u,1/max(1.e-8,mag(u))),
 cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function align(from,to){
 let a=unit(from),b=unit(to),p=cross(a,b),k=dot(a,b);
 if(k<-.999999){
   let pivot=unit(cross(a,abs(a[2])<.83?[0,0,1]:[0,1,0]));
   return mul(align(pivot,b),align(a,pivot))
 }
 let f=q=>plus(q,plus(cross(p,q),times(cross(p,cross(p,q)),1/(1+k))));
 return [...f([1,0,0]),0,...f([0,1,0]),0,...f([0,0,1]),0,0,0,0,1]
}
function lift(t,k,x,y){
 // Keep the two grips on different quadrants during the handover.
 if(k!=='F'&&k!=='V')return;
 let basin=sample(S.basin,t,false,true);
 let v=k==='F'?interval(t,3760.2,3833.,1.12):interval(t,3832,3856.5,1.17);
 if(v>.00001)return {kind:'carry',at:basin,v,yaw:atan2(basin[1]-y,basin[0]-x)}
}
function reach(t,k,x,y){
 if(k!=='F'&&k!=='V'&&k!=='P')return;
 let best=null;
 for(let u of S.touches){
   if(u.k!==k)continue;
   let v=interval(t,u.a,u.b,.84);
   if(!v||best&&v<=best.v)continue;
   let toward=atan2(u.y-y,u.x-x);
   best={kind:'touch',at:[u.x,u.y,u.z],v,yaw:toward,mark:u.mark,hand:u.act.includes('左手')?'L':'R'}
 }
 if(best)return best
}
function rigAt(p,t){
 let [x,y]=p.p,k=p.key,arm=p.role==='臂',role=arm?'L':p.role;
 let facing=p.facing,grip=lift(t,k,x,y)||reach(t,k,x,y);
 if(grip){
   let shift=grip.kind==='touch'?.201*(grip.hand==='L'?-1:1):0;
   facing=ang(facing,grip.yaw+shift,grip.v)
 }
 let root=mul(T(x,y),Rz(facing+PI/2)),keys=S.actors[role];
 const effect={},bones={},step=sin(t*4.97)*ease(p.phase,.047,.82);
 if(arm){
   let g=keys['upperarm.R'][1];
   let m=stack(T(k==='K02'?4.30:7.057,4.624,k==='K02'?1.976:1.76),Ry(k==='K02'?1.019:.51),Rx(-.21),T(...g.map(v=>-v)));
   for(let a of ['upperarm.R','forearm.R','palm.R'])effect[a]=m;
   return {keys,effect,bones,facing}
 }
 for(let part of ['body','head','thigh.L','thigh.R']){
   let at=keys[part][1],off=.257*step*(part.endsWith('L')?-1:1);
   effect[part]=part.startsWith('thigh')?mul(root,around(at,Rx(off))):root
 }
 let fore=[cos(facing),sin(facing),0],lateral=[-sin(facing),cos(facing),0];
 for(let side of ['L','R']){
   let sgn=side==='L'?1:-1,slots=['upperarm.'+side,'forearm.'+side,'palm.'+side];
   let [shoulder,elbow,wrist]=slots.map(q=>keys[q][1]);
   let finger=keys[slots[2]][2];
   let upper=mag(minus(elbow,shoulder)),lower=mag(minus(wrist,elbow)),hand=mag(minus(finger,wrist));
   let angle=.171*step*sgn;
   if(role==='L'&&side==='R')angle-=.962*(interval(t,1767,1780,2.27)+interval(t,2589,2603,3.22)+interval(t,3747,3832,2.94));
   if(role==='M1'&&side==='R')angle-=.611*(interval(t,1586,1596,2.4)+interval(t,2592,2600,2.28));
   let rest=mul(root,around(shoulder,Rx(angle)));
   if(!grip||grip.hand&&grip.hand!==side){
     for(let part of slots)effect[part]=rest;
     continue
   }
   let a=mp(root,shoulder),target,orient,carryOrientation=null;
   if(grip.kind==='carry'){
      // The near edge is also accessible as the basin leaves its pad. Hands occupy
      // separate arcs on opposite sides of the diameter, with no wrist crossover.
      let handover=interval(t,3831.5,3833.36,1.06);
      let dxy=hypot(grip.at[0]-x,grip.at[1]-y);
      let a0=lin(.116,.564,max(handover,ease(dxy,.391,.648)));
      let normal=plus(times(fore,-sin(a0)),times(lateral,sgn*cos(a0)));
      let tangent=plus(times(fore,cos(a0)),times(lateral,sgn*sin(a0)));
      let incline=.446;
      let Y=plus(times(normal,-cos(incline)),[0,0,sin(incline)]);
      let Z=times(tangent,-1);
      carryOrientation=[...cross(Y,Z),0,...Y,0,...Z,0,0,0,0,1];
      target=plus(plus(grip.at,times(normal,.2359)),plus(times(tangent,-.092),[0,0,.093]));
      orient=unit(mp(carryOrientation,minus(finger,wrist)))
   }else{
      orient=unit(minus(grip.at,a));target=minus(grip.at,times(orient,hand))
   }
   let desired=stable(mp(rest,wrist),target,grip.v);
   let axis=unit(minus(desired,a)),length=sat(mag(minus(desired,a)),abs(upper-lower)+.0005,upper+lower-.0004);
   let wristWorld=plus(a,times(axis,length));
   let dx=(upper*upper-lower*lower+length*length)/(2*length);
   let relative=plus(times(lateral,.109*sgn),plus(times(fore,-.41),[0,0,-1]));
   let bias=stable(minus(mp(rest,elbow),a),relative,grip.v);
   let perp=minus(bias,times(axis,dot(axis,bias)));
   if(mag(perp)<.0001)perp=cross(axis,lateral);
   let elbowWorld=plus(a,plus(times(axis,dx),times(unit(perp),sqrt(max(0,upper*upper-dx*dx)))));
   let fingertip=plus(wristWorld,times(unit(stable(unit(minus(mp(rest,finger),mp(rest,wrist))),orient,grip.v)),hand));
   let obs=[a,elbowWorld,wristWorld,fingertip];
   for(let [j,part] of slots.entries()){
     let [_,o,d]=keys[part],from=minus(mp(root,d),mp(root,o)),to=minus(obs[j+1],obs[j]);
     let a0=mul(align(from,to),Rz(facing+PI/2));
     if(carryOrientation&&j===2){
       let a=unit(to),y0=mp(a0,[1,0,0]),y1=mp(carryOrientation,[1,0,0]);
       let theta=atan2(dot(a,cross(y0,y1)),dot(y0,y1))*grip.v;
       let z0=cross(a,y0),ex=plus(times(y0,cos(theta)),times(z0,sin(theta))),ey=cross(a,ex);
       let old=[...y0,0,...z0,0,...a,0,0,0,0,1];
       let inv=[old[0],old[4],old[8],0,old[1],old[5],old[9],0,old[2],old[6],old[10],0,0,0,0,1];
       a0=grip.v>=.9999999?carryOrientation:stack([...ex,0,...ey,0,...a,0,0,0,0,1],inv,a0);
     }
     effect[part]=stack(T(...obs[j]),a0,T(...o.map(v=>-v)))
   }
   bones[side]={grip,obs,reach:mag(minus(wristWorld,desired)),tip:mag(minus(fingertip,grip.at))}
 }
 return {keys,effect,bones,facing}
}
