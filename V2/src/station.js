
/* Station 12 | Offline reader. All clock values are seconds of the same 70 min. */
(() => {
'use strict';
const h=window.StationBook,R=window.Records,here=document.documentElement.dataset.book==='front'?'':'../';
const $=(q,root=document)=>root.querySelector(q),all=(q,root=document)=>Array.from(root.querySelectorAll(q));
const esc=s=>String(s??'').replace(/[&<>"']/g,v=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[v]));
const stop=e=>{e.preventDefault();e.stopPropagation()};
const pad=(n,l=2)=>String(n).padStart(l,'0'),time=t=>pad(Math.floor(t/60))+':'+pad(Math.floor(t%60)),clock=t=>time(t)+'.'+Math.floor(t*10%10);
const seconds=v=>{if(v==null)return NaN;const m=String(v).trim().replace(/：/g,':').split(':');return m.length===1?Number(v):60*Number(m[0])+Number(m[1])};
const cap=(n,a=0,b=1)=>Math.min(b,Math.max(a,n)),soft=t=>cap(t)**2*(3.-2*cap(t));
const mix=(x,y,v)=>x+cap(v)*(y-x),dist=(u,v)=>Math.hypot(...u.slice(0,2).map((a,i)=>v[i]-a));
const ramp=(v,a,b)=>soft((v-a)/(b-a));
const unit=s=>s>1024**3?(s/1024**3).toFixed(2)+' GB':s>1024**2?(s/1024**2).toFixed(1)+' MB':s>1024?(s/1024).toFixed(0)+' KB':s+' B';
const lane=p=>p.match(/^P[123]$/)?'A':'B';
const roles=Object.keys(h.roles),who=k=>h.roles[k]||'学生 '+k;
const colors={V:'#f8d084',N:'#fc755f',L:'#fbf2dc',M:'#b9c3e8',U:'#d1a4df',A:'#7fdbce',B:'#eca86c',ALL:'#ece3c9'};
const hue=k=>colors[k]||colors[lane(k)];
const param=()=>Object.fromEntries(new URLSearchParams(location.hash.slice(1)));
const writeHash=x=>{const v=new URLSearchParams(x).toString();if(location.hash.slice(1)!==v){try{history.replaceState(null,'','#'+v)}catch{}}};
const round=n=>Math.round(n*1000)/1000;
const svg={
 next:'M4 12h16M14 6l6 6-6 6',prev:'M20 12H4M10 6l-6 6 6 6',arrow:'M6 18 18 6M6 6h12v12',
 play:'M7 4 20 12 7 20Z',stop:'M7 5h3v14H7zM14 5h3v14h-3z',
 plus:'M5 12h14M12 5v14',minus:'M5 12h14',down:'M4 9l8 8 8-8',
 left:'m15 5-7 7 7 7',right:'m9 5 7 7-7 7',close:'M6 6l12 12M6 18 18 6',
 cube:'m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5m-9 5v10M7.6 4.5l9 5',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM15 15l6 6',
 mute:'M3 9v6h4l5 4V5L7 9zM16 9l5 6M16 15l5-6',
 volume:'M3 9v6h4l5 4V5L7 9zM16 8q3 4 0 8M19 5q6 7 0 14',
 file:'M5 2h9l5 5v15H5zM14 2v6h5M9 12h6M9 16h4',
 list:'M3 6h3m3 0h12M3 12h3m3 0h12M3 18h3m3 0h12',
 photo:'M3 4h18v16H3zM3 16l6-5 5 4 4-3 3 3M14 9a1 1 0 1 1-2 0 1 1 0 1 1 2 0',
 download:'M12 3v12M7 10l5 5 5-5M4 16v5h16v-5',eye:'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 repeat:'M20 9a8 8 0 1 0 0 6m0-12v6h-6',
 frame:'M3 8V3h5m8 0h5v5M3 16v5h5m8 0h5v-5',
 speed:'M4 6l8 6-8 6zM12 6l8 6-8 6z',
 jump:'M5 5l10 7-10 7zM19 5v14',back:'M19 5 9 12l10 7zM5 5v14',
 link:'M10 15l4-6M9 7l2-3a5 5 0 0 1 8 6l-3 4M15 17l-2 3a5 5 0 0 1-8-6l3-4',
 walk:'M16 4a2 2 0 1 1-4 0 2 2 0 0 1 4 0M6 12l2-4 5-1 3 5h4M13 7l-3 7 5 3 1 5M10 14l-2 5-4 2',
 wave:'M2 10v4m4-7v10m4-14v18m4-15v12m4-9v6m4-5v4',
 pin:'M12 22s8-9 8-13A8 8 0 1 0 4 9c0 4 8 13 8 13ZM15 9a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
};
const icon=k=>'<svg viewBox="0 0 24 24" class="ic" fill="'+(['play','stop'].includes(k)?'currentColor':'none')+'" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+(svg[k]||svg.arrow)+'"/></svg>';
const logo=()=>'<a class="brand" href="'+here+'index.html" aria-label="十二号站 · 首页"><svg width="50" height="43" viewBox="0 0 50 43" aria-hidden="true"><path d="M2 6h9l-3 4H2zm0 8h6v4H2zm0 8h6v4H2zm0 8h6v4H2zm9 6V13H8l6-8h5v31zm11-21V9l4-4h13l4 4v9L31 29h12v7H22v-6l14-15v-4h-7v4z" fill="currentColor"/><path d="M2 40h41M47 5v31" fill="none" stroke="currentColor"/></svg><span>十二号站<small>СТАНЦИЯ 12</small></span></a>';
function hydrate(scope=document){
 all('[data-ic]',scope).forEach(o=>{o.innerHTML=icon(o.dataset.ic)});
 all('[data-logo]',scope).forEach(o=>o.innerHTML=logo())
}
function toast(text){
 let t=$('#toast');
 if(!t){t=document.createElement('div');t.id='toast';t.role='status';document.body.appendChild(t)}
 t.textContent=text;t.classList.add('show');clearTimeout(t.timer);t.timer=setTimeout(()=>t.classList.remove('show'),2700);
}
function select(selector,v,key='value',root=document){
 all(selector,root).forEach(e=>{const b=String(e.dataset[key])===String(v);e.classList.toggle('active',b);e.setAttribute('aria-pressed',b)});
}
function code(t){return String(t).replace(/[^0-9A-Z\-]/g,'')}
function at(a,t,f=x=>x[0]){
 let lo=0,hi=a.length;
 while(lo<hi){let mid=lo+hi>>1;if(f(a[mid])<=t)lo=mid+1;else hi=mid}
 return Math.max(0,lo-1);
}
function lerp(p,t){
 const i=at(p,t),a=p[i],b=p[i+1];
 if(!b||t<=a[0])return a.slice(1);
 return a.slice(1).map((v,j)=>mix(v,b[j+1],(t-a[0])/(b[0]-a[0])));
}
function shref(t,l='A',view='plan',ed='贯通',extras={}){
 return here+'02_时间轴/全场联排.html#'+new URLSearchParams({t:round(t),lane:l,view,v:ed,...extras});
}
const roomImg=(key,mode='bright')=>here+'04_Blender/场景图/'+R.rooms[key][mode];
const cover=(key)=>here+'04_Blender/预览/'+key+'.jpg';
const stations=Object.entries(h.roles);
const getTurn=p=>Math.atan2(p[0],-p[1])*180/Math.PI;
const cuts=R.vid;
const rot=n=>n*Math.PI/180;
const byPath=new Map();
function distMap(path){
 let a=byPath.get(path);if(a)return a;
 let d=0;a=path.map((p,j)=>[p[0],(d+=j?dist(p.slice(1),path[j-1].slice(1)):0)]);
 byPath.set(path,a);return a;
}
// Relative angles in the blocking data can include two successive half turns
// at one waypoint. Keep both endpoint orientations but resolve that tiny run
// on the short arc, so a turn into a chair is never an unintended revolution.
const facingScore=new WeakMap();
function continuousFace(keys){
 if(facingScore.has(keys))return facingScore.get(keys);
 let res=[keys[0]],i=0;
 while(i<keys.length-1){
   let base=keys[i],j=i+1;
   for(let t=j+1;t<keys.length&&keys[t][0]-base[0]<=1.72;t++){
      if(Math.abs(keys[t][1]-base[1])>192)j=t
   }
   let dy=keys[j][1]-base[1];
   if(Math.abs(dy)>180)dy-=360*Math.round(dy/360);
   res.push([keys[j][0],res[res.length-1][1]+dy]);i=j;
 }
 facingScore.set(keys,res);return res
}
function floorSpace(t,p,parts){
 let yaw=lerp(continuousFace(parts.yaw[p]),t)[0],xy=lerp(parts.paths[p],t);
 return [...xy,yaw,0];
}
function seated(t,k){
 let s=h.plot.sitting[k];if(!s)return 0;
 for(let a of s){
   const v=ramp(t,a[0]-1.44,a[0])*(1-ramp(t,a[1],a[1]+1.44));if(v)return v;
 }
 return 0;
}
function angle(t,p,parts,eye){
 const list=parts.look[lane(p)];
 let j=at(list,t),[sec,id]=list[j];
 const target=(v,u)=>Array.isArray(v)?v:[...lerp(parts.paths[v],u),v==='V'?1.368:1.341];
 let a=target(id,t);
 if(j&&t-sec<1.75){
    let b=target(list[j-1][1],sec);a=a.map((v,k)=>mix(b[k],v,ramp(t,sec,sec+1.75)))
 }
 return a;
}
const scripts={},ports={};
function plan(ed='贯通'){
 if(scripts[ed])return scripts[ed];
 const ver=h.editions[ed];
 const all=h.cues.map(q=>ver?.changes[q.id]||q);
 const plot={...h.plot,paths:{...h.plot.paths,...ver?.paths},yaw:{...h.plot.yaw,...ver?.yaw},stats:ver?.stats||h.plot.stats};
 const lanes=Object.fromEntries(['A','B'].map(k=>[k,all.filter(q=>q.track===k||q.track==='ALL')]));
 const loc=h.contacts[ed];
 const hold=Object.fromEntries(roles.map(k=>[k,loc.filter(r=>r.roles.includes(k))]));
 function section(t,l='A'){let list=lanes[l];return list[at(list,t,q=>q.start)]}
 function turn(t,p){return floorSpace(t,p,plot)}
 function marks(t,n=7){
   const out={};
   for(let p of [...h.plot.team[n].map(v=>'P'+v),...roles])out[p]=turn(t,p);
   return out;
 }
 return scripts[ed]={edition:ed,cues:all,plot,lanes,turn,marks,section,contacts:loc,hold};
}
function body(prod,k,t){
 const p=prod.plot.paths[k],off=k.charCodeAt(k.length-1)-43,guest=k[0]==='P',chair=seated(t,k);
 const rest=(t/(5.439+off*.013)+off*.224)%1;
 if(chair)return ['seat',chair];
 const od=distMap(p),d=lerp(od,t)[0];
 const ds=(lerp(od,t+.32)[0]-lerp(od,t-.32)[0])/.64;
 const leg=({V:.82,L:.716,M:.59,U:.43}[k]??1)*.784;
 if(ds>.026)return ['step',(d/leg+.176*off)%1,ramp(ds,.02,.32),'idle',rest];
 if(guest)return ['idle',rest];
 const marks=prod.hold[k];if(marks.length){
    let i=at(marks,t,e=>e.at),v0=marks[i],v1=marks[i+1],m=v1&&v1.at-t<t-v0.at?v1:v0;
    const dt=t-m.at;
    if(m.point&&dt>=-1.65&&dt<2.87){
      let kind=m.point[2]<.694?'crouch':m.hand.includes('左')?'left':'touch';
      return [kind,ramp(dt,-1.64,-.08)*(1-ramp(dt,.419,2.84))];
    }
 }
 for(let [j,a,b,type] of [
   ['V',120,145,'crouch'],['V',187,198,'look'],['V',320,334,'look'],['V',359,380,'beckon'],
   ['N',720,750,'crouch'],['V',891,906,'crouch'],['N',1157,1167,'beckon'],
   ['N',1235,1254,'crouch'],['N',1430,1453,'look'],['M',1587,1603,'look'],['V',1997,2026,'crouch'],
   ['L',2388,2485,'block'],['N',3049,3076,'look'],['V',3217,3232,'look'],
   ['L',3511,3551,'touch'],['N',3526,3554,'left'],['N',3657,3672,'beckon'],['N',3879,3900,'crouch']
 ])if(j===k&&a<t&&t<b)return [type,ramp(t,a,a+1.64)*(1-ramp(t,b-1.66,b))];
 return ['idle',rest]
}
function rawCamera(prod,t,student){
 const p=prod.turn(t,student),sit=seated(t,student);
 const eye=[p[0],p[1],1.578-.425*sit];const aim=angle(t,student,prod.plot,eye);
 const d=Math.max(.51,dist(eye,aim));
 const moving=dist(lerp(prod.plot.paths[student],t+.123),lerp(prod.plot.paths[student],t-.123))>.027;
 if(moving){
   let s=lerp(distMap(prod.plot.paths[student]),t)[0]*Math.PI/.392;
   eye[2]+=.012*Math.sin(2*s);
 }
 // In a seated row the stored azimuth is the chair axis. Let the
 // head follow the illuminated gesture while the torso remains seated.
 const turn=getTurn([aim[0]-eye[0],aim[1]-eye[1]]);
 let axis=p[2];
 if(sit&&sit<1){
    let seat=h.plot.sitting[student].find(([a,b])=>t>=a-1.44&&t<=b+1.44);
    if(seat)axis=prod.turn(cap(t,...seat),student)[2]
 }
 const rel=(turn-axis+5400+180)%360-180;
 const head=rot(p[2]+cap(rel,-56,56)*sit*(1-ramp(Math.abs(rel),132,180)));
 const approach=[eye[0]+d*Math.sin(head),eye[1]-d*Math.cos(head)];
 const z=moving?mix(eye[2]-.19,aim[2],.18):aim[2];
 const result={eye,aim:[...approach,z],focus:aim,lens:16.4};
 // A cue can turn the head without moving a spectator. User look offsets
 // are applied later by the view. Keep watching the path while in transit.
 const track=(target,start,inPoint,outPoint,end,max=1)=>{
    const w=ramp(t,start,inPoint)*(1-ramp(t,outPoint,end))*max;
    if(w<=0)return;
    const p=result.aim;
    let a=Math.atan2(p[1]-eye[1],p[0]-eye[0]);
    const x=target[0]-eye[0],y=target[1]-eye[1],delta=Math.atan2(y,x)-a;
    a+=w*Math.atan2(Math.sin(delta),Math.cos(delta));
    const l=Math.hypot(x,y),size=mix(Math.hypot(p[0]-eye[0],p[1]-eye[1]),l,w);
    result.aim=[eye[0]+size*Math.cos(a),eye[1]+size*Math.sin(a),mix(p[2],target[2],w)];
 };
 if(t>98&&t<119)track([.298,1.462,1.82],98.4,101.4,108.7,114.4,.91);
 if(t>780&&t<884)track([6.56,5.179,1.865],781.7,784.1,818.3,824,.65);
 if(t>1904&&t<2035)track([6.56,5.179,1.865],1905.8,1910,1980,1985,.61);
 if(t>2301&&t<2335){
    if(student!=='P6')track([8.807,4.50,1.423],2301.5,2304.83,2310.5,2313.27,.88);
    const east=student==='P6';
    track(east?[10.787,6.762,1.593]:[9.894,7.100,1.82],2311.47,2315.03,2328.7,2332.96,.92);
 }
 return result;
}
// Filter the gaze alone. Every sample is recovered from show time, never from
// playback history. Jumping to a cue and running into it give the same view.
// Use unwrapped yaw on each local interval, including when facing across north.
const tracksByPlan=new WeakMap(),SAMPLES=16,RADIUS=24,TAU=2*Math.PI;
const weights=Array.from({length:2*RADIUS+1},(_,i)=>(1+Math.cos((i-RADIUS)*Math.PI/RADIUS))/(2*RADIUS));
const shortest=x=>x-TAU*Math.floor(x/TAU+.5);
function camera(prod,t,student,show){
 const result=rawCamera(prod,t,student);
 let path=tracksByPlan.get(prod);
 if(!path)tracksByPlan.set(prod,path=new Map());
 let cache=path.get(student);
 if(!cache)path.set(student,cache={raw:new Map(),smooth:new Map()});
 function sample(i){
   if(cache.raw.has(i))return cache.raw.get(i);
   let {aim,eye}=rawCamera(prod,cap(i/SAMPLES,0,4200),student);
   const z=[Math.atan2(aim[1]-eye[1],aim[0]-eye[0]),Math.atan2(aim[2]-eye[2],dist(aim,eye))];
   if(cache.raw.size>=320)cache.raw.delete(cache.raw.keys().next().value);
   cache.raw.set(i,z);return z
 }
 function local(at){
    if(cache.smooth.has(at))return cache.smooth.get(at);
    let x=0,y=0,prev=0,dir=0;
    for(let k=-RADIUS;k<=RADIUS;k++){
       let [az,el]=sample(at+k),w=weights[k+RADIUS];
       dir=k===-RADIUS?az:dir+shortest(az-prev);
       prev=az;x+=w*dir;y+=w*el
    }
    const out=[x,y];
    if(cache.smooth.size>=128)cache.smooth.delete(cache.smooth.keys().next().value);
    cache.smooth.set(at,out);return out
 }
 const u=t*SAMPLES,i=Math.floor(u),a=local(i),b=local(i+1);
 const az=a[0]+shortest(b[0]-a[0])*(u-i),el=mix(a[1],b[1],u-i);
 const {eye,aim}=result,d=dist(eye,aim);
 if(Math.abs(shortest(az-Math.atan2(aim[1]-eye[1],aim[0]-eye[0])))>.0000001||Math.abs(el-Math.atan2(aim[2]-eye[2],d))>.0000001)
    result.aim=[eye[0]+d*Math.cos(az),eye[1]+d*Math.sin(az),eye[2]+d*Math.tan(el)];
 return result
}
function digital(t,l='A'){
 return R.media.find(m=>(m.track==='ALL'||m.track===l)&&t>=m.start&&t<m.end);
}
function active(t,l='A'){
 return cuts.find(q=>(q.id!==3&&q.id!==4||q.lane===l)&&t>=q.start&&t<q.start+10)
}
function onStage(k,t,l){
 // Black wings and closed drapes are suppressed only from the subjective view.
 // The technical view continues to show the full physical cast.
 const split=t>=1170&&t<1890;
 switch(k){
 case 'N':return (t>=720&&t<2160&&(!split||(l==='B'&&(t<1372||t>=1753))))||(t>=2689&&t<3929);
 case 'V':return t>=120&&t<2076&&(!split||(l==='A'&&(t<1328||(t>=1432&&t<1455)||(t>=1518&&t<1563)||t>=1636)))||t>=2331&&t<2398||t>=2758&&t<3558.25;
 case 'L':return t>=982&&t<1006||l==='B'&&t>=1598&&t<1619||t>=2065&&t<2077||t>=2331&&t<2503||t>=2815&&t<3558.25;
 case 'M':return t>=905&&t<1006||l==='A'&&t>=1588&&t<1627||t>=2191&&t<2274||t>=2395&&t<2499||t>=3457&&t<3468;
 case 'U':return t>=2254&&t<2303||t>=2419&&t<2495;
 default:return true;
 }
}
function stage(prod,t,n=7,p=null,opts={}){
 const party=prod.marks(t,n),positions={},motion={},tag=active(t,opts.lane??(p?lane(p):'A'));
 const mask=new Set();let blocks=opts.blocks!==false;
 let first=p&&camera(prod,t,p);
 for(const [k,v]of Object.entries(party)){
    let guest=/^P/.test(k);
    if(guest&&(!blocks||k===p))continue;
    if(v[0]<-.28||v[0]>15.31||v[1]<-.29||v[1]>10.29)continue;
    if(p&&first&&dist(v,first.eye)<.296)continue;
    if(p&&!guest&&!onStage(k,t,lane(p)))continue;
    positions[k]=v;motion[k]=body(prod,k,t);
 }
 const clips={};
 if(1598<=t&&t<1608){
   for(let [key,id] of [['L',4],['J3',4],['B04',4],['J6',3],['M',3]])clips[key]=[id,t-1598];
 }
 const anim=tag&&opts.clips!==false;
 if(t>3197)for(let code of ['C02','C07','C08'])mask.add(code);
 if(t>=3178&&t<3885)mask.add('C03');
 let mats={};
 if(t>=3885){let from=h.pivots.C03.anchor;mats.C03=ST12.shift(.349-from[0],1.793-from[1],.448-from[2])}
 if(!anim&&((t>458&&t<636)||(t>3762&&t<3830))){
    clips['DR-G3']=[2,5.22];clips['DR-G4']=[2,5.22];
 }
 if(t>=1611&&t<1660)clips['J6']=[3,9.93];
 if(!anim)clips.J5=[2,t>=3794&&t<3818?9.99-9.989*ramp(t,3794,3818):t<552||t>=3818?0:9.96];
 let white=ramp(t,2571,2583)*(1-ramp(t,2817,2829)),gate;
 if(t>=3560)gate=1;else if(t<3550)gate=.007;
 const opt={positions,motion,white,gate,hide:mask,clips,mats,cast:true};
 if(first){opt.first=first;opt.focus=first.focus}
 if(anim){
   opt.cut=tag.id;opt.time=t-tag.start;
   // In full-field view both plays happen at the same time. Selected seat
   // retains its own coordinates; stock camera is an explicit separate mode.
   opt.dual=t>=1598&&t<1608;
 }
 // Extend the previous silhouette with a cloth in N's left hand.
 // Preserve the original foot marks and the camera's distance. The gaze settles
 // on the raised seam; dragging the view still has priority.
 if(window.ST12_PASS&&t>2076&&t<2082&&positions.N){
   const b=ST12_PASS,i=Math.min(b.length-1,(t-2076)*24),at=Math.floor(i),r=i-at;
   const a=b[at],z=b[Math.min(at+1,b.length-1)];
   const take=k=>new Float32Array(a[k].map((v,j)=>mix(v,z[k][j],r)));
   const weight=ramp(t,2076,2076.45)*(1-ramp(t,2081.58,2082));
   opt.present={weight,target:take('bones')};
   if(t>2076.45&&t<2081.58){
      let y=take('cloth');
      const f=ramp(t,2076.45,2076.95)*(1-ramp(t,2081.05,2081.58));
      const grip=take('hand');
      for(let off of [0,4,8])for(let j=0;j<3;j++)y[off+j]*=f;
      for(let j=0;j<3;j++)y[12+j]=mix(grip[j],y[12+j],f);
      opt.lift={Y02:y}
   }
   if(first){
      let g=ramp(t,2077.25,2078.83)*(1-ramp(t,2079.96,2081.63));
      let target=take('cloth').slice(12,15);target[2]+=.012;
      first.aim=first.aim.map((w,j)=>mix(w,target[j],.95*g));
      opt.focus=first.focus.map((w,j)=>mix(w,target[j],g))
   }
 }
 return opt;
}

function fitCanvas(el,limit=1610,quality=1.52){
 const w=Math.max(1,el.clientWidth),h=Math.max(1,el.clientHeight);
 const k=Math.min(limit/w,quality,devicePixelRatio||1);
 let W=Math.round(w*k),H=Math.round(h*k);
 if(el.width!==W||el.height!==H){el.width=W;el.height=H}
 return k
}
class Floor{
 constructor(canvas,click){
  this.c=canvas;this.g=canvas.getContext('2d');this.cache=document.createElement('canvas');this.cachekey='';
  this.click=click;this.marks=[];
  if(click){
    this.pick=e=>{let box=this.c.getBoundingClientRect(),n=this.c.width/box.width;let xy=[(e.clientX-box.x)*n,(e.clientY-box.y)*n];return this.marks.reduce((r,m)=>{let dd=dist(m,xy);return dd<(r?.d??m[3])?{key:m[2],d:dd}:r},null)};
    this.c.addEventListener('click',e=>{const m=this.pick(e);if(m)click(m.key)});
    this.c.addEventListener('pointermove',e=>{const m=this.pick(e);this.c.style.cursor=m?'pointer':'default';this.c.title=m?who(m.key)+' · 点击跟随':''})
  }
 }
 line(crd,color,w,dotted=[],fill=''){
  const g=this.g;g.save();g.strokeStyle=color;g.lineWidth=w;g.setLineDash(dotted);g.beginPath();crd.forEach(([x,y],j)=>{let v=this.xy(x,y);g[j?'lineTo':'moveTo'](...v)});if(fill){g.closePath();g.fillStyle=fill;g.fill()}if(w)g.stroke();g.restore()
 }
 dot(loc,r,bg,border='',w=0){
   const g=this.g;g.beginPath();g.arc(...this.xy(...loc),r,0,Math.PI*2);g.fillStyle=bg;g.fill();if(border&&w){g.strokeStyle=border;g.lineWidth=w;g.stroke()}
 }
 text(pt,name,col,size,weight=500,family='system-ui'){
   const g=this.g;g.font=weight+' '+size+'px '+family+', sans-serif';g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';
   let xy=this.xy(...pt);g.fillText(name,xy[0],xy[1]+.021*size)
 }
 background(opts){
   const {W,H,scale:r,dpi}=this;
   let stamp=JSON.stringify([W,H,opts.edge,opts.labels,opts.sets,opts.seats,opts.paths,opts.machine,opts.neutral,opts.lane,opts.plan,opts.zoom,opts.pan,opts.grid]);
   if(this.cachekey===stamp)return;
   const c=this.cache,g=this.g=c.getContext('2d');
   c.width=W;c.height=H;this.cachekey=stamp;
   g.clearRect(0,0,W,H);
   if(opts.grid!==false){
    g.lineWidth=.573*dpi;g.strokeStyle='#d1c5ab13';g.beginPath();
    for(let i=-8;i<26;i++){
       let [x,y]=this.xy(i,i);g.moveTo(x,0);g.lineTo(x,H);g.moveTo(0,y);g.lineTo(W,y)
    }g.stroke();
   }
   if(opts.edge){
     this.line([[-.22,10.08],[-.22,11.88],[15.2,11.88],[15.2,10.08]],'#8f8f7359',1*dpi,[4*dpi,3*dpi],'#eed2ae04');
     if(opts.plan==='贯通')this.line([[15.12,11.89],[17.02,11.89],[17.02,-.2],[15.12,-.2]],'#8f8f735e',dpi,[4*dpi,3*dpi]);
     this.text([7.5,11.604],opts.plan==='内循环'?'场外接口  /  不使用贯通外廊':'后台工作带   ·   另计','#948c78',Math.max(8.8*dpi,.201*r),480)
   }
   for(let [z,[name,corners]]of Object.entries(h.polys)){
     let tech='PTKL'.includes(z),hue=tech?'#152024':z==='A'?'#263938':z==='B'?'#3b312a':'#232d2f';
     this.line(corners,'#394240',.68*dpi,[],hue)
   }
   if(opts.sets!==false){
     for(let [k,v]of Object.entries(h.pivots)){
       if(!v.low?.length||v.category==='演员'||v.category==='96 上空')continue;
       const [a,b]=v.bbox;
       if(b[2]<.09||a[2]>2.3)continue;
       let mech=/^T[12]/.test(k);
       this.line(v.low,mech?'#cb9964b5':'#96b0a652',.6*dpi,[],mech?'#a97b483f':'#6b888228')
     }
   }
   if(opts.seats!==false){
     for(let [k,seats]of Object.entries(h.seats))for(let [x,y]of seats){
       let w=k==='C'?.226:.215;
       this.line([[x-w,y-.201],[x+w,y-.201],[x+w,y+.201],[x-w,y+.201]],'#b6c9b886',1.06*dpi,[],'#182326')
     }
   }
   for(let o of h.barriers)this.line([o.a,o.b],'#b7b8a7',Math.max(r*o.t*.764,1.48*dpi));
   for(let [id,v]of Object.entries(h.portals)){
     let col={w:'#8ab9c8',g:'#ece3bb',e:'#dabb7d',s:'#725a4a',b:'#8f8370'}[v.kind]||'#57584e';
     this.line([v.a,v.b],col,Math.max(v.kind==='w'?.046*r:.025*r,dpi),v.kind==='w'?[]:[3*dpi,2*dpi])
   }
   if(opts.labels!==false)for(let [z,p]of Object.entries(h.cx)){
     let dark='KLTP'.includes(z);let col=dark?'#93a19e':'#dddec9';
     let id=h.rooms[z],x=p[0],y=p[1];if(z==='C')x-=.34;if(z==='X')y+=.13;if(z==='W')x-=1.25;
     if(z==='R')x+=.997;if(z==='K')y+=.116;
     const tight='FT'.includes(z);const tag=(tight||dark?'':z+'   ')+id;
     const f=Math.max((tight?8.57:9.68)*dpi,Math.min(14.1*dpi,r*(tight?.165:.21)));
     let ctx=this.g;ctx.save();ctx.shadowColor='#0e1b19';ctx.shadowBlur=4*dpi;
     this.text([x,y],r<29*dpi&&dark?z:tag,col,f,550);ctx.restore();
   }
   if(opts.machine){
    for(const [key,v]of Object.entries(R.physical)){
      let ok=opts.machine==='all'||(opts.machine==='speaker'?key.startsWith('SP-'):opts.machine==='media'?key.startsWith('Q'):opts.machine==='guide'&&!key.startsWith('SP-'));
      if(!ok)continue;
      this.dot(v.pos,Math.max(.079*r,dpi*1.61),key.startsWith('SP-')?'#7fbed1':key.startsWith('Q')?'#f8da95':'#d76f5b','#091a19',1.11*dpi)
    }
   }
   this.g=this.c.getContext('2d');
 }
 path(series,a,b,color,w,flags=[]){
  if(b<=a)return;
  let v=[lerp(series,a),...series.filter(e=>e[0]>a&&e[0]<b).map(e=>e.slice(1)),lerp(series,b)];
  this.line(v,color,w,flags);
 }
 draw(t,p={}){
   const prod=p.prod||plan(),lane0=p.lane||'A',n=p.n||7,opts={...p,plan:prod.edition};
   const dpi=this.dpi=fitCanvas(this.c,2400,1.91),g=this.g=this.c.getContext('2d');
   const W=this.W=this.c.width,H=this.H=this.c.height,edge=!!opts.edge;
   const r=this.scale=Math.min(W/(edge?19.37:16.),H/(edge?14.68:10.98))*(opts.zoom||1);
   const center=opts.pan||(edge?[8.06,5.018]:[7.5,5.]);
   this.xy=(x,y)=>[W/2+(x-center[0])*r,H/2-(y-center[1])*r];
   this.background(opts);g.clearRect(0,0,W,H);g.drawImage(this.cache,0,0);
   const party=prod.marks(t,n);
   const active=prod.section(t,lane0);let focus=opts.focus;
   if(opts.glow!==false){
     const poly=h.polys[active.zone]?.[1];if(poly)this.line(poly,'#b9d0a24d',.8*dpi,[],'#b9d0a20f')
   }
   if(opts.traces){
     for(const k of opts.traces){
       if(!party[k])continue;
       const col=hue(k),line=prod.plot.paths[k];
       if(opts.trail==='all'){
         this.path(line,0,t,col+'c9',2.126*dpi);
         this.path(line,t,4200,col+'87',1.529*dpi,[3*dpi,4*dpi])
       }else{
         this.path(line,Math.max(0,t-(opts.trail||36)),t,col+'ca',1.88*dpi);
         this.path(line,t,Math.min(4200,t+(opts.future||38)),col+'93',1.177*dpi,[3*dpi,3*dpi])
       }
     }
   }
   if(opts.spot){
     const o=R.physical[opts.spot];
     if(o){this.dot(o.pos,r*.252,'#f0c17642','#eab35b',1.4*dpi);this.dot(o.pos,r*.094,'#fff9db')}
   }
   if(opts.light)for(let key of R.lightcue[active.id]||[]){
     let v=R.light[key];if(v){
        this.line([v.pos,v.aim],'#f6da91ba',dpi,[3*dpi,3*dpi]);
        this.dot(v.aim,.161*r,'#d9af7240','#f7d78c',.95*dpi);this.dot(v.pos,.069*r,'#f7d78c')
     }
   }
   const f=party[focus];
   if(opts.sight){
     let tgt=h.plot.view[opts.sight-1][2];for(let [k,v]of Object.entries(party)){
       if(!k.startsWith('P')||([3,4].includes(opts.sight)&&lane(k)!==cuts[opts.sight-1].lane))continue;
       this.line([v,tgt],k===focus?'#fff1b8':hue(k)+'70',dpi*(k===focus?2:1));
     }this.dot(tgt,r*.079,'#fff2bb','#fdf4b4',1.22*dpi)
   }else if(f&&opts.fov){
     let a=rot(f[2]),width=.565;
     const pts=[f];for(let i=-6;i<=6;i++)pts.push([f[0]+2.35*Math.sin(a+width*i/6),f[1]-2.35*Math.cos(a+width*i/6)]);
     this.line(pts,hue(focus)+'69',.84*dpi,[],hue(focus)+'1a')
   }
   this.marks=[];
   if(p.marks!==false){
     for(let [k,v]of Object.entries(party).sort(([k],[l])=>(k===focus)-(l===focus))){
        if(opts.solo&&opts.solo!==k)continue;
        const isActor=h.roles[k],isFocus=k===focus,dir=rot(v[2]);
        if(!edge&&!(v[0]>=-.09&&v[0]<=15.1&&v[1]>=-.1&&v[1]<=10.09))continue;
        const size=(isActor?.242:.202)*r,rad=Math.max(4.1*dpi,size),bg=hue(k),xy=this.xy(...v);
        this.marks.push([...xy,k,rad*1.82]);
        if(isFocus){this.dot(v,rad+3.09*dpi,'#182220bb','#fff8df',1.62*dpi)}
        this.dot(v,rad,bg,'#101c1e',1.17*dpi);
        const tri=[[-.40,.735],[0,1.35],[.4,.735]].map(([x,y])=>[v[0]+(x*Math.cos(dir)+y*Math.sin(dir))*rad/r,v[1]+(x*Math.sin(dir)-y*Math.cos(dir))*rad/r]);
        this.line(tri,bg,1,[],bg);
        if(r>28*dpi||isFocus||isActor)this.text(v,r>44*dpi||isActor?k:k[1],'#17201e',rad*(isActor?1.06:.927),790,'Menlo')
     }
   }
   return party;
 }
}

class View {
 constructor(c,opts={},cb){
  this.c=c;this.opts=opts;this.cb=cb;this.width=1430;this.dpi=1.5;this.engine=null;this.pending=null;this.focus=null;this.changed=false;
  this.attach()
 }
 setup(){
   return this.pending??=ST12.load().then(e=>{this.engine=e;return e}).catch(e=>{
    this.problem=e;let ui=this.c.closest('.vista, .showStage, .spin, .screen, .model');
    if(ui){ui.classList.add('noGL');ui.querySelectorAll('.pending,.loader').forEach(n=>n.textContent='实时视图暂不可用，可打开原图或预演片。')}
    console.warn('实时视图未启用',String(e));throw e;
   })
 }
 drawEx(p){
   if(!this.engine||!this.c.clientWidth||this.c.hidden||this.problem)return;
   const el=this.c;
   const n=performance.now();
   if(this.engine.gl.isContextLost()){
     this.problem='context';return toast('显卡中断，请刷新页面。已保存当前时间点。')
   }
   fitCanvas(el,this.width,this.dpi);
   const status=this.engine.render(el,p||this.opts);
   this.lastMS=performance.now()-n;
   if(!this.done){this.done=true;el.classList.add('ready');el.parentElement.classList.add('loaded')}
   this.last=status;
   return status
 }
 async set(p,init=false){this.opts=p;if(init)this.reset(false);if(!this.engine)await this.setup();return this.drawEx()}
 async draw(){if(!this.engine)await this.setup();return this.drawEx()}
 request(){
   if(this.scheduled)return;
   this.scheduled=requestAnimationFrame(()=>{this.scheduled=null;
     if(this.refresh)this.refresh();else this.drawEx();this.cb?.(this.opts)})
 }
 reset(now=true){
   for(let k of ['turn','tilt','zoom','yaw','elev'])if(this.init?.[k]!==undefined)this.opts[k]=this.init[k];else delete this.opts[k];
   if(now)this.request()
 }
 zoom(f){const o=this.opts;o.zoom=cap((o.zoom||1)*f,.46,4.83);this.request()}
 attach(){
    const el=this.c,tracks=new Map();let prev=0;
    el.style.touchAction='none';el.tabIndex=0;
    el.addEventListener('pointerdown',e=>{
      if(!this.engine)return;
      tracks.set(e.pointerId,[e.clientX,e.clientY]);prev=0;
      el.setPointerCapture(e.pointerId);el.classList.add('moving');this.user?.('down')
    });
    const shift=(dx,dy)=>{
      const o=this.opts;
      if(o.scene||o.first||o.player||this.immersive){
        o.turn=(o.turn||0)-dx*.244;o.tilt=cap((o.tilt||0)+dy*.227,-54,54);
      }else{
        let solo=this.engine?.db.objects[o.id];
        o.yaw=(o.yaw??(solo?solo.yaw+19:-23))-dx*.358;
        o.elev=cap((o.elev??(solo?solo.elev??17:53))+dy*.291,this.minElev??(solo?-54:5.5),89.9);
      }
      this.request()
    };
    el.addEventListener('pointermove',e=>{
      if(!tracks.has(e.pointerId))return;
      let [x,y]=tracks.get(e.pointerId);tracks.set(e.pointerId,[e.clientX,e.clientY]);
      if(tracks.size===1)shift(e.clientX-x,e.clientY-y);
      else{let [a,b]=Array.from(tracks.values()),d=dist(a,b);if(prev&&d)this.zoom(d/prev);prev=d}
    });
    for(let k of ['pointerup','pointercancel','lostpointercapture'])el.addEventListener(k,e=>{
      tracks.delete(e.pointerId);prev=0;if(!tracks.size){el.classList.remove('moving');this.user?.('up')}
    });
    el.addEventListener('keydown',e=>{if(e.altKey||e.ctrlKey||e.metaKey)return;
      const v={ArrowLeft:[-34,0],ArrowRight:[34,0],ArrowUp:[0,24],ArrowDown:[0,-24]}[e.key];
      if(v){stop(e);this.user?.('key');shift(...v)}
      if(e.key==='+'||e.key==='-'){stop(e);this.zoom(e.key==='+'?1.14:.87)}
    });
    el.addEventListener('wheel',e=>{if(e.ctrlKey||e.metaKey||this.wheel||document.activeElement===el&&e.shiftKey){e.preventDefault();this.zoom(Math.exp(-.001*e.deltaY))}},{passive:false});
 }
}
function observe(el,go,margin='160px'){
 const obs=new IntersectionObserver(rows=>rows.forEach(x=>{if(x.isIntersecting){obs.disconnect();go()}}),{rootMargin:margin});obs.observe(el);return obs;
}
function assets(filter){
 return Object.entries(h.pivots).filter(([k,v])=>filter==null||filter(k,v)).map(([id,v])=>({id,...v}))
}
function openModal(id){
 let modal=typeof id==='string'?$(id):id;
 if(!modal.open)modal.showModal();document.documentElement.style.overflow='hidden';return modal;
}
function closeModal(x){if(x.open)x.close();if(!$('dialog[open]'))document.documentElement.style.overflow=''}
function setupModals(){
 for(let d of all('dialog')){
    d.addEventListener('close',()=>{for(let v of all('audio,video',d))v.pause();if(!$('dialog[open]'))document.documentElement.style.overflow=''});
    d.addEventListener('click',e=>{if(e.target===d){let b=d.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)closeModal(d)}})
 }
 for(let i of all('[data-close]'))i.addEventListener('click',()=>closeModal(i.closest('dialog')))
}
function playback(file,name,opts={}){
 let modal=$('#streamDialog');
 if(!modal){
    modal=document.createElement('dialog');modal.id='streamDialog';modal.className='movie';
    modal.innerHTML='<div class="movieBar"><b></b><a target="_blank" rel="noopener">原片 '+icon('arrow')+'</a><button class="icon" aria-label="关闭">'+icon('close')+'</button></div><video playsinline controls preload="metadata"></video><div class="help"></div>';
    document.body.append(modal);$('.icon',modal).addEventListener('click',()=>closeModal(modal));
    modal.addEventListener('close',()=>{$('video',modal).pause();if(!$('dialog[open]'))document.documentElement.style.overflow=''})
 }
 for(let a of all('audio,video'))if(!a.paused)a.pause();
 const v=$('video',modal);v.src=file;v.title=name;
 v.volume=opts.level??.66;v.currentTime=opts.at||0;v.muted=opts.muted||false;v.loop=!!opts.loop;
 $('.movieBar b',modal).textContent=name;$('.movieBar a',modal).href=file;
 $('.help',modal).textContent=opts.text||'';
 openModal(modal);v.play().catch(()=>{});return v
}
function labelSize(k){
 let v=h.pivots[k];if(!v)return '';
 return v.bbox[1].map((b,i)=>Math.round((b-v.bbox[0][i])*1000)).join(' × ')+' mm'
}
function themeCanvas(c){
 let W=c.width,H=c.height,g=c.getContext('2d');let x=g.createLinearGradient(0,0,W*.5,H);
 x.addColorStop(0,'#34453f');x.addColorStop(1,'#121e1d');g.fillStyle=x;g.fillRect(0,0,W,H)
}
function autoRange(el,v){
 if(v!=null)el.value=v;
 const q=100*(+el.value-(+el.min||0))/Math.max(.001,(+el.max||100)-(+el.min||0));el.style.setProperty('--fill',q.toFixed(3)+'%');
}
function playIcon(b,playing,words=true){
 let s=playing?'暂停':'播放';
 b.innerHTML=icon(playing?'stop':'play')+(words?s:'');b.setAttribute('aria-label',s);b.setAttribute('aria-pressed',String(playing))
}
function adjustInputs(){
 for(const el of all('input[type=range]')){autoRange(el);el.addEventListener('input',()=>autoRange(el))}
}
function tick(el,work){if(!window.requestAnimationFrame)return;let active=false;let timer;
 const draw=now=>{if(!active)return;work(now);timer=requestAnimationFrame(draw)};
 const io=new IntersectionObserver(ro=>{for(let o of ro){active=o.isIntersecting;if(active)timer=requestAnimationFrame(draw);else cancelAnimationFrame(timer)}});io.observe(el);return io;
}
window.S={h,R,here,$,all,esc,stop,time,clock,pad,seconds,cap,soft,dist,mix,ramp,lane,roles,who,colors,hue,param,writeHash,round,unit,icon,logo,hydrate,toast,select,at,lerp,shref,roomImg,cover,stations,cuts,rot,plan,angle,seated,camera,digital,active,stage,Floor,View,observe,assets,openModal,closeModal,setupModals,playback,labelSize,autoRange,playIcon,adjustInputs,tick};
hydrate();
})();
