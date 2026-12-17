/* One clock. Multipliers change the inspection playhead; samples stay at wall speed. */
(()=>{
'use strict';
const {R,h,$,all,here,esc,pad,cap,time,clock,seconds,toast,at,select,autoRange,playIcon}=S;
const points=R.sound.voices,prim=points.filter(v=>v.id===v.source);
const bus=k=>here+'06_素材/声场/七十分钟_'+k+'.m4a';
const allowed=(s,k)=>s==='ALL'||k===s;
const pickLine=(q,t)=>q.lines.find(v=>v.at<=t&&v.at+v.seconds>t);
const asTime=t=>cap(Number.isFinite(t)?t:0,0,h.duration);
function playhead(list,t,k=x=>x[0]){
 if(!list?.length)return null;
 let n=at(list,t,k);return k(list[n])>t?null:list[n]
}
function relevant(t,prod,l,secs=8){
 let rows=prod.lanes[l],current=prod.section(t,l);
 let i=at(rows,t,x=>x.start);
 return rows.slice(Math.max(0,i-1),i+3).flatMap(q=>q.beats.map(b=>({...b,q:q.id}))).filter(v=>v.at>=t-secs)
}
class Voices{
 constructor(update){
   this.items={};this.spans={};this.audio=null;this.fire=null;this.update=update;
   this.gain=.93;this.errors=[];this.skip=false
 }
 create(){
  if(!this.audio){
    let ctx=this.audio=new AudioContext();
    this.level=ctx.createGain();this.level.gain.value=this.gain;this.level.connect(ctx.destination);
  }
  if(this.audio.state==='suspended')this.audio.resume().catch(()=>{});
 }
 stop(){
   if(!this.fire)return;let a=this.fire;this.fire=null;try{a.node.stop();a.node.disconnect()}catch{}
 }
 span(v){return this.spans[v.id]||[v.cutin,v.cutout]}
 setSpan(v,start,end){
   let m=prim.find(r=>r.id===v.source).seconds;
   if(!Number.isFinite(start)||!Number.isFinite(end)||start<0||end-start<.05||end>m||end-start>v.seconds+1e-7)return false;
   this.spans[v.id]=[start,end];return true
 }
 async import(files,id){
  let list=Array.from(files);if(!list.length)return;
  try{this.create()}catch(e){toast('本机未启用 Web Audio。');return}
  let done=0,edits=0;this.stop();this.errors=[];
  for(let f of list){
    if(!id&&/\.json$/i.test(f.name)){
      try{
        if(f.size>51200)throw Error();
        let all=JSON.parse(await f.text()),n=0;
        for(let v of points){
          let a=all[v.id];
          if(Array.isArray(a)&&a.length===2&&this.setSpan(v,...a)){n++;edits++}
        }
        if(!n)throw Error()
      }catch{this.errors.push(f.name+' · 没有可用的取段设置')}
      continue
    }
    const name=id||(f.name.match(/^R\d{2}(?!\d)/i)||[])[0]?.toUpperCase();
    const p=prim.find(v=>v.id===name);
    if(!p){this.errors.push(f.name+' · 需以 R01 等主条编号开头');continue}
    if(!/\.(wav|aif|aiff|flac|mp3|m4a)$/i.test(f.name)||f.size>65e6){this.errors.push(f.name+' · 请选择短音频文件');continue}
    try{
      let x=await this.audio.decodeAudioData(await f.arrayBuffer());
      this.items[name]={buf:x,name:f.name,lo:0,gain:1,total:x.duration};done++
    }catch{this.errors.push(f.name+' · 解码失败')}
  }
  this.update?.(this);toast('已载入 '+done+' 条录音'+(edits?'、'+edits+' 段剪点':'')+(this.errors.length?'，'+this.errors.length+' 条未采用':'')+'。刷新即清空。')
 }
 get(v){
  let take=this.items[v.source];
  if(!take)return null;
  const [x,y]=this.span(v),a=x+take.lo;
  return {take,a,b:Math.min(y+take.lo,take.total,a+v.seconds),gain:take.gain}
 }
 drop(k){this.stop();if(k)delete this.items[k];else {this.items={};this.spans={};this.errors=[]}this.update?.(this)}
 play(v,extra=0,volume=1){
  this.stop();
  const item=this.get(v);if(!item||item.b-item.a<=extra+.002)return null;
  this.create();let {take,a,b,gain}=item;
  const len=b-a-extra,ctx=this.audio,node=ctx.createBufferSource(),g=ctx.createGain(),t=ctx.currentTime;
  node.buffer=take.buf;
  let level=cap(gain*volume,0,1.3);
  g.gain.value=0;
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(level,t+Math.min(.015,len/4));
  g.gain.setValueAtTime(level,t+len-Math.min(.02,len/4));g.gain.linearRampToValueAtTime(0,t+len);
  node.connect(g);g.connect(this.level);node.start(t,a+extra,len);
  node.onended=()=>{if(this.fire?.node===node)this.fire=null;node.disconnect();g.disconnect()};
  this.fire={node,id:v.id,t:t-extra,len};return this.fire
 }
 follow(t,lane,v,force=false){
  if(!this.audio||this.skip){this.stop();return}
  let current=points.find(s=>allowed(s.track,lane)&&s.at<=t&&s.at+s.seconds>t);
  if(!current){this.stop();return}
  let u=t-current.at;
  if(this.fire&&!force&&this.fire.id===current.id&&Math.abs(this.audio.currentTime-this.fire.t-u)<.23)return;
  this.play(current,u,v)
 }
}
class Clock {
 constructor(settings={}){
  this.t=asTime(settings.t);this.lane=settings.lane==='B'?'B':'A';this.run=false;
  this.speed=1;this.audible=false;this.level=.55;this.played=0;this.pulse=0;this.capture=false;
  this.source=null;this.promise=null;this.update=settings.update;this.voices=settings.voices||null;
  this.draw=now=>this.step(now);
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&!this.capture)this.pause()});
  document.addEventListener('movie:open',()=>this.pause());
  window.addEventListener('pagehide',()=>this.pause());
 }
 get live(){return this.run&&this.audible&&this.speed===1&&!this.capture}
 sample(now=performance.now()){
  if(!this.run||this.capture)return this.t;
  return asTime(this.from+Math.max(0,now-this.zero)*this.speed*.001)
 }
 announce(detail=''){
  this.sync(detail!=='frame');this.update?.(this,detail);
 }
 step(now){
   if(!this.run||this.capture)return;
   this.t=this.sample(now);
   if(this.t>=4200||this.until&&this.t>=this.until){
     if(this.loop&&this.until){this.t=this.loopStart;this.seek(this.loopStart);this.job=requestAnimationFrame(this.draw);return}
     if(this.until)this.t=this.until;
     this.pause(true);return
   }
   this.announce('frame');this.job=requestAnimationFrame(this.draw)
 }
 touch(){this.from=this.t;this.zero=performance.now()}
 seek(v,flag='seek'){
  this.t=asTime(+v);if(this.until&&(this.t>=this.until||this.t<this.loopStart))this.clear();
  this.touch();this.announce(flag)
 }
 segment(a,b,loop=false){this.loopStart=a;this.until=b;this.loop=loop;this.seek(a);this.play()}
 clear(){this.loop=false;this.until=null;this.loopStart=null}
 play(){
  if(this.run)return;if(this.t>=4200)this.t=0;
  this.touch();this.run=true;
  if(this.voices?.audio)this.voices.create();
  this.announce('play');if(!this.capture)this.job=requestAnimationFrame(this.draw)
 }
 pause(hold=false){
  if(!this.run)return;
  if(!hold)this.t=this.sample();
  this.run=false;cancelAnimationFrame(this.job);this.announce('pause')
 }
 toggle(){this.run?this.pause():this.play()}
 rate(v){this.t=this.sample();this.speed=cap(v,.25,120);this.touch();this.announce('rate')}
 route(v){
   if(!['A','B'].includes(v))return;
   if(this.lane!==v&&this.source){this.source.pause();this.source.removeAttribute('src');this.source.load();this.source=null;this.promise=null}
   this.lane=v;this.announce('route')
 }
 mute(a){this.audible=!!a;this.announce('sound')}
 volume(x){this.level=cap(x);if(this.source)this.source.volume=this.level;if(this.voices?.level)this.voices.level.gain.value=this.level}
 sync(force){
   if(!this.live){
     if(this.source&&!this.source.paused)this.source.pause();
     this.voices?.stop();return
   }
   if(!this.source){
     let s=this.source=new Audio();s.volume=this.level;s.src=bus(this.lane);
     s.addEventListener('loadedmetadata',()=>{if(s===this.source)s.currentTime=this.t});
     s.addEventListener('error',()=>{if(s===this.source)toast('找不到这一路的声音，请核对声场目录。')});
   }
   let s=this.source;
   if((force||this.t-this.played>.4||this.t<this.played)&&s.readyState>0){
     if(Math.abs(s.currentTime-this.t)>(force?.055:.26)&&!s.seeking)s.currentTime=this.t;
     this.played=this.t
   }
   if(s.paused&&!this.promise){
     let task=s.play();this.promise=task;
     task.catch(e=>{if(s===this.source&&e.name!=='AbortError'){
       toast('声音暂不可用，请点声音键重试。');this.audible=false
     }}).finally(()=>{if(this.promise===task)this.promise=null})
   }
   this.voices?.follow(this.t,this.lane,this.voices.level?1:this.level,force)
 }
}
class Projector{
 constructor(video){this.v=video;this.v.muted=true;this.v.playsInline=true;this.last=-99;this.want=0;this.src='';this.run=false;
  this.v.addEventListener('loadedmetadata',()=>{this.v.currentTime=cap(this.want,0,this.v.duration-.045)});
  this.v.addEventListener('seeked',()=>{
    if(!this.run&&Math.abs(this.v.currentTime-this.want)>.21&&this.want<this.v.duration-.1)this.v.currentTime=this.want
  });
 }
 sync(path,time,run,force=false){
  const v=this.v;this.run=run;
  if(!path){if(!v.paused)v.pause();this.want=0;return}
  time=Math.max(0,time);this.want=time;
  if(path!==this.src){
    v.pause();v.src=this.src=path;this.last=-1;
    if(!v.getAttribute('src'))return
  }
  if(v.readyState&&Math.abs(v.currentTime-time)>(run?.22:.045)&&(!v.seeking||force)&&
    (force||run||performance.now()-this.last>86)){
    v.currentTime=cap(time,0,v.duration-.045);this.last=performance.now()
  }
  if(run&&v.paused&&!v.ended)v.play().catch(()=>{});if(!run&&!v.paused)v.pause()
 }
}
class Scrub {
 constructor(canvas,clock,seek,repaint,tip){
   this.el=canvas;this.clock=clock;this.seek=seek;this.repaint=repaint;this.tip=tip;canvas.style.touchAction='none';
   let active=null,run=false;
   const x=e=>{let b=canvas.getBoundingClientRect();return [e.clientX-b.x,e.clientY-b.y,b]};
   const move=e=>{
     if(active!==null&&active===e.pointerId)this.seek(...x(e),e);
     else if(this.tip)this.tip(...x(e),e);
   };
   canvas.addEventListener('pointerdown',e=>{
     if(e.button!==0||active!==null)return;
     run=clock.run;clock.pause();active=e.pointerId;canvas.setPointerCapture(active);this.el.classList.add('drag');
     seek(...x(e),e)
   });
   canvas.addEventListener('pointermove',move);
   for(let ev of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(ev,e=>{
     if(e.pointerId!==active)return;active=null;this.el.classList.remove('drag');
     this.repaint?.();if(run&&clock.t<4200)clock.play()
   });
   canvas.tabIndex=0;canvas.role='slider';canvas.setAttribute('aria-valuemax','4200');canvas.setAttribute('aria-valuemin','0');
   canvas.addEventListener('keydown',e=>{
     if(e.key==='Home'||e.key==='End'){e.preventDefault();clock.seek(e.key==='Home'?0:4200);return}
     if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
     e.preventDefault();e.stopPropagation();clock.seek(clock.t+(e.shiftKey?10:1)*(e.key==='ArrowLeft'?-1:1))
   })
 }
}
function scale2D(c,clear=true){
 const b=c.getBoundingClientRect(),w=Math.max(1,Math.round(b.width)),h=Math.max(1,Math.round(b.height)),d=Math.min(2,devicePixelRatio||1);
 if(c.width!==Math.round(w*d)||c.height!==Math.round(h*d)){c.width=Math.round(w*d);c.height=Math.round(h*d)}
 let g=c.getContext('2d');g.setTransform(d,0,0,d,0,0);if(clear)g.clearRect(0,0,w,h);
 return {g,w,h,d}
}
class Tape {
 constructor(el,clock,opt={}){
  this.el=el;this.clock=clock;this.options=opt;this.cache=document.createElement('canvas');this.key='';
  this.pick=new Scrub(el,clock,(x,y,b,e)=>clock.seek(4200*cap((x-this.inset)/(b.width-this.inset*2))),null,(x,y,b)=>el.title=time(4200*cap((x-this.inset)/(b.width-this.inset*2))));
 }
 paint(){
   if(!this.el.clientWidth)return;
   let c=this.clock,{g,w,h,d}=scale2D(this.el),l=c.lane,pts=R.sound.profile[l].wave;
   let off=this.inset=w<450?12:21,W=w-2*off,key=[l,w,h,d].join(':');
   if(key!==this.key){
     this.key=key;this.cache.width=g.canvas.width;this.cache.height=g.canvas.height;
     let z=this.cache.getContext('2d');z.scale(d,d);
     z.font='11px Menlo,monospace';z.lineCap='butt';z.textAlign='center';
     const lines=w>925?14:w>472?7:2;
     for(let k=0;k<=lines;k++){
       let x=off+k/lines*W;z.fillStyle='#acb7aa';z.fillText(w<470?k/lines*70:time(k*4200/lines),x,12);
       z.fillStyle='#e2ebd52e';z.fillRect(x,17,1,h-20)
     }
     z.fillStyle='#96805840';z.fillRect(off+W*1170/4200,17,720/4200*W,h-20);
     let or=(h-17)/2;
     for(let i=0;i<W;i+=2){
       let mx=-67;for(let j=Math.floor(i/W*pts.length);j<Math.ceil((i+2)/W*pts.length);j++)if(pts[j]>mx)mx=pts[j];
       let H=Math.max(1,cap((mx+50)/51)*or*.937);
       z.fillStyle=l==='A'?'#80b7a7':'#d59b70';z.fillRect(off+i,17+or-H,1.23,2*H)
     }
     z.fillStyle='#ecdfbf';for(let m of R.vid.filter(q=>![3,4].includes(q.id)||q.lane===l)){
        let x=off+W*m.start/4200;z.fillRect(x,17,2,h-18)
     }
   }
   g.drawImage(this.cache,0,0,w,h);
   let x=off+W*c.t/4200;g.fillStyle='#0b141147';g.fillRect(x,16,w-x,h-16);g.fillStyle='#ff7854';g.fillRect(x-1,11,2,h-11);
   g.beginPath();g.moveTo(x-5,12);g.lineTo(x+5,12);g.lineTo(x,21);g.fill();
   this.el.setAttribute('aria-valuenow',Math.floor(c.t));this.el.setAttribute('aria-valuetext',time(c.t));
 }
}
function chooseDrop(node,v,input,changed){
 const a=typeof node==='string'?$(node):node,i=typeof input==='string'?$(input):input;
 i.onchange=async()=>{await v.import(i.files);i.value='';changed?.()};
 for(let event of ['dragenter','dragover'])a.addEventListener(event,e=>{e.preventDefault();a.classList.add('dropping')});
 a.addEventListener('dragleave',()=>a.classList.remove('dropping'));
 a.addEventListener('drop',async e=>{e.preventDefault();a.classList.remove('dropping');await v.import(e.dataTransfer.files);changed?.()})
}
Object.assign(S,{Clock,Voices,Projector,Scrub,Tape,scale2D,bus,points,prim,pickLine,playhead,allowed,relevant,chooseDrop});
})();
