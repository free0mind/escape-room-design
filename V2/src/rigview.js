/* Same mechanism state, shown on the front page and in the bench. */
(()=>{'use strict';
const {R,here,$,all,icon,pad,View,cap,tools,autoRange,playIcon,select,observe,redraw,addr}=S;
const details={
 T1:{title:'升降井',name:'升沉三联',at:'09:12',value:'±19 mm',how:'星徽往上，身体往下。井舱不移动，两组三联座沿导柱做短行程升沉。',note:'丝杠带动防转推筒，整排座椅沿四点导向升降。',focus:[7.50,5,.148],yaw:165,elev:9,dist:.945},
 T2:{title:'放映厅',name:'俯仰三联',at:'51:12',value:'−1.30°',how:'按下快门时，椅背跟着画面缓缓前倾。姐妹的手势停住，座椅回到原位。',note:'小齿轮驱动大齿轮，两端轴承座撑住通轴，座架绕轴俯仰。',focus:[7.21,5.06,.164],yaw:233,elev:14,dist:.88}
};
class Rig {
 constructor(host,k='T1',settings={}){
 this.host=host;this.frame=1;this.guard=false;this.mode='wide';this.busy=false;this.edit=settings.change;
 this.ui=q=>$(q,host);
 const ui=this.ui;
 this.host.innerHTML=`<div class="spin gridBg">
 <canvas class="orbit" aria-label="可拖动机动座椅"></canvas><div class="loader">加载三维部件</div><div class="hud insetTL"><span class="rkUnit"></span> / <span class="rkNow"></span></div>
 <div class="insetTR"><div class="seg sm rkZoom"><button data-value="wide">整体</button><button data-value="close">传动</button></div></div>
 <div class="pins"></div><div class="insetBL hud rkValue mono"></div></div>
 <div class="rkPanel">
 <div class="rkModes"><button data-stop="1">合装</button><button data-stop="90">分解</button><button data-stop="180">动作</button><button data-stop="421">复位</button><div></div></div>
 <div class="pack"><button class="rkPlay icon primary" aria-label="播放机构演示"></button><input type="range" class="rkSeek" aria-label="机构演示帧" min="1" max="480" step="1" value="1"><span class="rkFrame mono"></span><button class="rkGuard icon" aria-label="动作时显示外罩" title="动作时显示外罩">${icon('eye')}</button></div></div>`;
 this.el=ui('canvas');this.view=new View(this.el);this.view.width=1380;this.view.minElev=-32;
 tools(this.view,ui('.pins'),()=>this.angles());
 ui('.rkSeek').oninput=e=>{this.pause();this.jump(+e.target.value)};
 ui('.rkPlay').onclick=()=>this.busy?this.pause():this.play();
 ui('.rkGuard').onclick=()=>this.setGuard(!this.guard);
 for(let b of all('[data-stop]',host))b.onclick=()=>{this.pause();this.zoom('wide');this.jump(+b.dataset.stop)};
 for(let b of all('button[data-value]',host))b.onclick=()=>this.zoom(b.dataset.value);
 this.mount(k,settings.initial??1);
 this.view.refresh=()=>this.render();redraw(()=>this.render(),this.el);
 observe(this.el,()=>this.load(),'130px');
 this.inView=new IntersectionObserver(arr=>{if(!arr[0].isIntersecting)this.pause()});this.inView.observe(this.el);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)this.pause()});
 document.addEventListener('movie:open',()=>this.pause());
 }
 mount(k,frame=1){
  this.pause();this.k=k;this.data=details[k];this.mode='wide';this.guard=false;this.omit=[];this.isolate=null;
  this.values=R.tech.samples.filter(b=>b['机型']===k).map(b=>+b['视觉目标']);
  this.ui('.rkUnit').textContent=k+'　'+this.data.name;
  this.angles();this.jump(frame)
 }
 load(){if(!this.loading)this.loading=this.view.setup().then(()=>this.render()).catch(()=>null);return this.loading}
 angles(){
  const {focus,yaw,elev,dist}=this.data;
  this.view.opts=this.mode==='close'?{center:focus,yaw,elev,dist,zoom:1}:{yaw:162,elev:17,zoom:1.225};
  select('[data-value]',this.mode,'value',this.host);this.render()
 }
 zoom(s){
   this.mode=s;
   if(s==='close'){
     this.guard=false;
     if(this.frame<180||this.frame>419)this.jump(244);
   }
   this.angles();this.refresh()
 }
 setGuard(v){
   this.guard=v;if(v&&this.mode==='close')this.zoom('wide');
   if(this.frame<180||this.frame>419)this.jump(264);
   else{this.refresh();this.render()}
 }
 config(){return {id:'DK'+this.k,unit:this.frame,guard:this.guard,...this.view.opts,omit:this.omit,isolate:this.isolate}}
 render(){
   if(this.view.engine&&this.k)this.view.drawEx(this.config())
 }
 fcode(){
  let n=this.frame;return n<39?'合装':n<112?'分解':n<180?'撤罩':n<421?'联动':n<459?'复位':'合装'
 }
 refresh(){
   let v=this.frame,ui=this.ui,step=cap(v-180,0,240);let z=this.values[step]||0;
   ui('.rkValue').textContent=this.k==='T1'?z.toFixed(2)+' mm':z.toFixed(3)+'°';
   ui('.rkNow').textContent=this.fcode();
   ui('.rkFrame').textContent=pad(v,3)+' / 480';
   ui('.rkGuard').classList.toggle('active',this.guard);
   ui('.rkGuard').setAttribute('aria-pressed',!!this.guard);
   ui('.rkGuard').title=this.guard?'动作时剖开':'动作时显示外罩';
   autoRange(ui('.rkSeek'),v);
   let j=v<44?0:v<180?1:v<421?2:3;
   for(let [i,b] of all('[data-stop]',this.host).entries())b.classList.toggle('active',i===j);
   this.edit?.(this)
 }
 jump(v){
   this.frame=cap(Math.round(v),1,480);
   if(this.mode==='close'&&(this.frame<175||this.frame>420)){
      this.mode='wide';this.angles()
   }
   this.refresh();this.render()
 }
 async play(){
  if(this.busy)return;this.busy=true;
  playIcon(this.ui('.rkPlay'),true,false);
  await this.load();
  if(!this.view.engine||!this.busy){this.pause();return}
  let t0=performance.now(),from=this.frame===480?1:this.frame;
  const draw=t=>{
    if(!this.busy)return;
    let f=cap(from+Math.max(0,Math.floor((t-t0)*.024)),1,480);
    if(f!==this.frame)this.jump(f);
    if(f>=480)this.pause();else this.timer=requestAnimationFrame(draw)
  };
  draw(t0)
 }
 pause(){
   this.busy=false;if(this.timer)cancelAnimationFrame(this.timer);
   playIcon(this.ui('.rkPlay'),false,false)
 }
}
S.Rig=Rig;S.details=details;
})();
