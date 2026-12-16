/* Deterministic virtual camera for the offline partner reel, 24 fps.
   Each frame is painted by the original HTML/CSS/WebGL. Only the clock,
   input sequence and projection margins are controlled here. */
const {root,site,tmp,pages,withChrome,open,check,images,coords,until}=require('./stage.cjs');
const {project}=require('./layout.cjs');
const path=require('node:path'),fs=require('node:fs');
const clamp=v=>Math.min(1,Math.max(0,v)),curve=u=>{u=clamp(u);return u*u*(3-2*u)},mix=(a,b,u)=>a+(b-a)*u;
const high=f=>f<120?1775+f/24:f<180?1780+(f-120)*2.5:f<240?2860+(f-180)*2.5:f<288?355+(f-240)*2.5:f<360?1391+(f-288)*2.5:1571+(f-360)/24;
function ramp(t,a,b,c,d){return mix(c,d,curve((t-a)/(b-a)))}
function route(t,marks){
 if(t<marks[0][0])return marks[0][1];
 for(let i=1;i<marks.length;i++)if(t<=marks[i][0])return ramp(t,marks[i-1][0],marks[i][0],marks[i-1][1],marks[i][1]);
 return marks.at(-1)[1]
}
function trace(t,marks){
 const x=route(t,marks.map(q=>q.slice(0,2))),y=route(t,marks.map(([f,_,z])=>[f,z]));
 return [x,y]
}
async function setup(b,k,suffix=''){
 const p=await open(b,k,suffix);await project(p,k);
 return p
}
class Take{
 constructor(label,n,page){
  this.label=label;this.len=n;this.p=page;this.data=[];this.pics=new Map();
  this.folder=path.join(tmp,'frames',label);fs.mkdirSync(this.folder,{recursive:true});this.start=Date.now();
 }
 async snap(i,meta={},key=i){
  const p=this.p;
  check(this.data.length===i,'ordering '+this.label+' '+i);
  check(p.issues.length===0,p.issues.join('/'));
  let pix=this.pics.get(key);
  if(pix===undefined){
   pix=String(i).padStart(4,'0')+'.png';
   const file=path.join(this.folder,pix);
   const rgba=await p.screenshot({scale:'device',type:'png',omitBackground:false,timeout:25000});
   check(rgba.readUInt32BE(16)===1920&&rgba.readUInt32BE(20)===976,this.label+' extent');
   fs.writeFileSync(file,rgba);this.pics.set(key,pix);
  }
  this.data.push({pix,...meta});
  if(i%72===71)console.log(this.label,i+1,'/',this.len,Math.round((Date.now()-this.start)/1000)+' s')
 }
 done(){check(this.len===this.data.length,'incomplete '+this.label);
  fs.writeFileSync(path.join(tmp,'shots',this.label+'.json'),JSON.stringify(this.data));
  console.log('finished',this.label,this.data.length,'frames,',this.pics.size,'distinct browser frames') }
}
const tick=(f,marks)=>marks.map(n=>f-n).find(d=>d>=0&&d<11);
async function box(p,sel,index=0){
 const b=await p.locator(sel).nth(index).boundingBox();check(b,'missing '+sel);return [b.x+b.width/2,b.y+b.height/2,b.width,b.height]
}
async function desk(b){
 const p=await setup(b,'desk','#1775/7'),take=new Take('desk',456,p);
 const centers=await Promise.all(['#play','#speed','#track','#sound','#person'].map(k=>box(p,k).then(r=>r.slice(0,2))));
 const [play,speedbar,tr,speaker,person]=centers;
 const at=sec=>[34+1372*sec/4200,tr[1]];
 // Push play once and sample the very same update function on a virtual clock.
 await p.evaluate(()=>{state(true);cancelAnimationFrame(frame)});
 const press=[0,120,180,240,288,360,363];
 let pos=[[0,...play],[13,...play],[38,418,154],[71,564,233],[85,564,233],[112,...speedbar],[122,...speedbar],[142,718,155],[157,718,155],[180,...at(2860)],[187,...at(2878)],[201,978,164],[240,...at(355)],[249,...at(377)],[259,238,175],[288,...at(1391)],[301,...at(1423)],[313,477,165],[345,...speedbar],[351,...speedbar],[359,...speaker],[372,...speaker],[395,905,171],[421,854,202],[449,813,410],[455,813,412]];
 for(let i=0;i<456;i++){
  const q=high(i),r=await p.evaluate(([q,i])=>{
    if(i===120||i===360){let b=$('speed');b.selectedIndex=i===120?b.options.length-1:1;b.dispatchEvent(new Event('change'))}
    if(i===360){$('sound').value='A';$('sound').dispatchEvent(new Event('change'))}
    if(i===180||i===240||i===288)seek(q,true);
    t=q;update(true);
    const bbox=document.querySelector('.desk').getBoundingClientRect();
    let near=1e4;
    for(const s of document.querySelectorAll('.card .nextline'))near=Math.min(near,$('signal').getBoundingClientRect().top-s.getBoundingClientRect().bottom);
    return {live:playing,speed,hear:$('sound').value,disp:$('time').textContent,shown:$('strip').getBoundingClientRect().height,near,clock:t,source:source.split('/').at(-1),height:bbox.height}
  },[q,i]);
  check(r.live&&r.speed===(i>=120&&i<360?60:1)&&r.shown===0&&r.near>=0,'desk '+i+JSON.stringify(r));
  if(i>=360)check(r.hear==='A'&&r.source==='A.m4a','not A '+i+JSON.stringify(r));
  await take.snap(i,{...r,cursor:trace(i,pos),pulse:tick(i,press),level:i>=360?'A':'',fast:i>=120&&i<360},i)
 }
 take.done();
 const rail=new Take('rail',120,p);
 await p.evaluate(()=>{document.body.classList.add('takeRail');$('zoom').value='60';$('zoom').dispatchEvent(new Event('change'))});
 const path=[[0,813,412],[17,752,378],[45,754,402],[56,754,402],[83,1008,313],[112,...person],[119,...person]];
 for(let f=0;f<120;f++){
  let q=1575+f/24;
  const meta=await p.evaluate(q=>{t=q;update(true);return {source:source.split('/').at(-1),clock:t,hear:$('sound').value,speed,shown:$('strip').getBoundingClientRect().height,disp:$('time').textContent}},q);
  check(meta.source==='A.m4a'&&meta.speed===1&&meta.shown>280,'rail '+f);
  await rail.snap(f,{...meta,cursor:trace(f,path),pulse:tick(f,[116]),level:'A'})
 }
 const linked=await p.evaluate(()=>{t=1580;update(true);state(false);return decodeURIComponent($('person').href.split('#')[1])});
 check(linked==='1580/7/A1','carry '+linked);rail.done();await p.close()
}
const eyeblinks=[[0,1585],[7,1585],[20,365],[42,365],[60,2595],[84,2595],[99,3814],[123,3814],[139,2070],[167,2070]];
async function eye(b){
 const p=await setup(b,'eye','#1580/7/A1'),take=new Take('eye',288,p);
 const [x,y,w0]=await box(p,'#range');
 const at=v=>[x+(w0-16)*(v/4200-.5),y];
 const go=(await box(p,'#scheme')).slice(0,2);go[1]-=96;
 console.log('POV seek',at(1585),go);
 await p.evaluate(()=>{speech=true;state(true);cancelAnimationFrame(timer)});
 for(let i=0;i<288;i++){
  const j=i-120,active=j<0,sec=active?1580+i/24:Math.round(route(j,eyeblinks)*10)/10;
  const meta=await p.evaluate(([sec,active])=>{
    t=sec;speech=active;mode.running=active;display(true);
    return {clock:t,role:w,show:$('time').textContent,code:clock.cue[2],ready:$('camera').dataset.ready,room:clock.here,source:audioCode,error}
  },[sec,active]);
  check(!meta.error&&meta.ready==='1'&&meta.role==='A1','eye frame '+i);
  let cursor=active?trace(i,[[0,1103,377],[6,1107,337],[18,1116,307],[54,1107,341],[78,1107,341],[110,...at(1585)],[119,...at(1585)]]):j<139?at(sec):trace(j,[[139,...at(2070)],[146,...at(2070)],[164,...go],[167,...go]]);
  if(j>=139)await p.evaluate(y=>window.scrollTo(0,y),Math.round(ramp(j,139,154,0,96)));
  const down=[[7,20],[42,60],[84,99],[123,139]].some(([a,b])=>j>=a&&j<=b);
  await take.snap(i,{...meta,cursor,pulse:tick(j,[7,42,84,123,164]),down,level:active?'A':''},Number(active)+'/'+sec+(j>=139?'/'+j:''))
 }
 take.done();await p.close()
}
async function plan(b,fast=false){
 const p=await setup(b,'plan',fast?'':'#2070/7'),take=new Take(fast?'slices':'fine',fast?180:48,p);
 const [x,y,w]=await box(p,'#scrub');const track=v=>[x+(w-16)*(v/4200-.5),y];
 const go=(await box(p,'#go')).slice(0,2);
 for(let i=0;i<take.len;i++){
  const j=fast?Math.floor(i/60):0,speed=fast?10:2;
  let sec=fast?[481,2055,3811][j]+(i%60)/24*speed:2070+i/24*speed;
  let meta=await p.evaluate(([sec,speed])=>{s=sec;id('rate').value=speed;playing=true;id('play').textContent='暂停';id('play').setAttribute('aria-pressed','true');update();return {clock:s,rate:+id('rate').value,stamp:id('now').textContent,link:id('go').href.split('#')[1],shown:document.querySelectorAll('#live [data-key]').length}},[sec,speed]);
  check(meta.rate===speed,'rate '+JSON.stringify(meta));
  let path=fast?[[0,...track(481)],[13,...track(481)],[37,306,y-34],[59,...track(2055)],[70,...track(2055)],[94,655,y-23],[119,...track(3811)],[129,...track(3811)],[160,1024,480],[179,1047,462]]:[[0,911,509],[14,988,412],[32,...go],[47,...go]];
  await take.snap(i,{...meta,cursor:trace(i,path),pulse:tick(i,fast?[0,60,120]:[44])});
 }
 take.done();await p.close()
}
async function script(b){
 const p=await setup(b,'script','#Q3430A'),take=new Take('script',48,p);
 let view=await p.evaluate(()=>({count:document.querySelectorAll('#live article').length,clock:+bar.value,show:el('tm').textContent}));
 check(view.clock===2070&&view.count===2,'cue identity '+JSON.stringify(view));
 for(let i=0;i<48;i++)await take.snap(i,{...view,cursor:trace(i,[[0,620,477],[12,461,467],[32,369,423],[47,369,423]])},0)
 take.done();await p.close()
}
module.exports={Take,tick,setup,trace,route,box,ramp,mix,curve};
if(require.main===module)withChrome(async b=>{for(const name of process.argv.slice(2)){const f={desk,eye,script,fine:b=>plan(b,false),slices:b=>plan(b,true)}[name];check(f,name);await f(b)}}).catch(e=>{console.error(e);process.exitCode=1})
