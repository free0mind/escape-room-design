/* Time-ruler and true cue bands. No DOM nodes per frame. */
(()=>{'use strict';
const {R,h,$,all,esc,pad,time,clock,cap,roles,colors,who,at,scale2D,Scrub,select,redraw,allowed,autoRange}=S;
const rows=['玩家','另一队',...roles,'台词','灯光','配乐','音效','设备','投影','取放'];
const palette={'玩家':'#95dec4','另一队':'#eca86c',...colors,'台词':'#efd8ab','灯光':'#eec57e','配乐':'#9fbee5','音效':'#bed7f0','设备':'#dcab90','投影':'#cdbfe0','取放':'#9eceb0'};
function prepareRail(prod,lane){
 let data=Object.fromEntries(rows.map(k=>[k,[]])),total=0;
 const mark=(r,t,end,short,long,id,k={})=>data[r].push({t,end,short,long,id,...k});
 for(let q of prod.cues){
   if(!allowed(q.track,lane)){
      mark('另一队',q.start,q.end,q.title,q.player,q.id,{lane:q.track});continue
   }
   total+=q.beats.length;
   for(let i=0;i<q.beats.length;i++){
     let b=q.beats[i],r=b.track,until=q.beats.slice(i+1).find(z=>z.track===r)?.at??q.end;
     if(!data[r])continue;
     if(r==='台词'){
      let line=q.lines.find(m=>m.at===b.at&&b.desc.includes(m.text));
      if(line)until=b.at+line.seconds
     }
     let simple=r==='玩家'?q.title:r==='灯光'?R.lightcue[q.id]?.join(' · ')||'过光':b.desc;
     if(r==='音效'||r==='设备')until=Math.min(until,b.at+(r==='设备'?4.5:2.25));
     mark(r,b.at,Math.max(b.at+.22,until),simple,b.desc,q.id,{near:r==='玩家'&&!q.near.length,key:q.cut>0})
   }
 }
 for(let m of R.media)if(allowed(m.track,lane)){
   for(let [i,[t,id,name]]of m.edits.entries())mark('投影',t,m.edits[i+1]?.[0]??m.end,m.id+' '+name,m.title+'  /  '+name,m.id)
 }
 for(let v of prod.contacts)if(allowed(v.track,lane))mark('取放',v.at,v.at+2.2,v.roles+' '+v.prop,v.hand+' · '+v.how,v.id);
 for(let row of rows)data[row].sort((a,b)=>a.t-b.t);
 return {data,total}
}
class Tracks{
 constructor(clock,prod){
  this.el=$('#timeline');this.c=clock;this.prod=prod;this.span=120;this.left=0;this.follow=true;this.sheets=new Map();this.stamp='';
  let e=this.el;
  this.pick=new Scrub(e,clock,(x,y,box,v)=>{
    let row=this.indexY(y);
    if(!e.classList.contains('pressed')){
      e.classList.add('pressed');
      if(row==='另一队'&&this.position(x)>=1170&&this.position(x)<1890)this.onSwap?.()
    }
    clock.seek(this.position(x));
  },()=>{e.classList.remove('pressed');this.paint(true)},(x,y)=>this.over(x,y));
  for(let b of all('#scales button'))b.onclick=()=>this.scale(+b.dataset.value);
  $('#follow').onclick=()=>this.tracking(!this.follow);
  $('#scrollTime').oninput=e=>this.scroll(+e.target.value);
  $('#slideBack').onclick=()=>this.scroll(this.left-.5*this.span);
  $('#slideForward').onclick=()=>this.scroll(this.left+.5*this.span);
  this.visible=true;
  let io=new IntersectionObserver(arr=>{this.visible=arr[0].isIntersecting;if(this.visible)this.paint(true)},{rootMargin:'150px'});
  io.observe(e);redraw(()=>this.paint(true),e);
  e.addEventListener('wheel',ev=>{
    if(!ev.ctrlKey&&!ev.metaKey)return;ev.preventDefault();
    let ix=[30,120,600,4200].indexOf(this.span);
    this.scale([30,120,600,4200][cap(ix+Math.sign(ev.deltaY),0,3)])
  },{passive:false});
  e.addEventListener('pointerleave',()=>this.over(-1,-1));
  this.scale(120)
 }
 position(x){return cap((x-this.gutter)/this.W)*this.span+this.left}
 indexY(y){return rows[Math.floor((y-this.pad)/this.H)]}
 track(){
   let key=this.prod.edition+this.c.lane;if(!this.sheets.has(key))this.sheets.set(key,prepareRail(this.prod,this.c.lane));
   return this.sheets.get(key)
 }
 over(x,y){
  if(!this.W)return;
  const info=$('#preview'),k=this.indexY(y),t=this.position(x);
  if(x<this.gutter||!k){info.hidden=true;return}
  const candidates=this.track().data[k].filter(s=>s.t<=t+this.span/this.W*1.8&&s.end>=t-this.span/this.W*1.8);
  let v=candidates.pop();info.hidden=false;
  info.innerHTML=`<time>${time(t)}</time><b>${whoR(k)}</b>${v?'<span>'+esc(v.id)+' · '+esc(v.long)+'</span>':''}`;
  info.style.left=cap(x+13,6,this.el.clientWidth-info.offsetWidth-10)+'px';
  info.style.top=Math.max(7,y-14-info.offsetHeight)+'px';
 }
 tracking(v){
   this.follow=!!v;$('#follow').classList.toggle('active',this.follow);$('#follow').setAttribute('aria-pressed',v);
   this.paint(true)
 }
 scale(s){
   this.span=s;select('#scales button',s);
   $('#scrollTime').max=4200-s;$('#scrollTime').disabled=s===4200;
   this.left=cap(this.c.t-this.span*.36,0,4200-s);
   this.tracking(true)
 }
 scroll(v){this.left=cap(v,0,4200-this.span);this.tracking(false)}
 paint(force=false){
   if(!force&&!this.visible)return;
   let {w,h:H,g}=scale2D(this.el,false),t=this.c.t,s=this.span,l=this.c.lane;
   const fixed=this.el.classList.contains('drag');
   if(this.follow&&!fixed){
     let d=(t-this.left)/s;
     if(force&&!(d>.015&&d<.992)||d<0||d>.855)this.left=cap(t-s*.295,0,4200-s)
   }
   let start=this.left,stop=start+s;
   const sig=[this.prod.edition,l,start,s,w,H].join('-'),axis=this.gutter=w<600?66:99,pad=this.pad=31,r=this.H=(H-pad)/rows.length,W=this.W=Math.max(1,w-axis);
   const X=t=>axis+W*(t-start)/s;
   let sheet=this.track();
   if(this.stamp!==sig||!this.base){
     this.stamp=sig;
     $('#preview').hidden=true;
     $('#scoreFrom').textContent=time(start);$('#scoreTo').textContent=time(stop);
     autoRange($('#scrollTime'),start);$('#scoreCount').textContent=l+' 路  /  '+sheet.total+' 个提示';
     $('#slideBack').disabled=start<=0;$('#slideForward').disabled=stop>=4200;
     let z=this.base||(this.base=document.createElement('canvas'));
     z.width=g.canvas.width;z.height=g.canvas.height;
     let c=z.getContext('2d');c.scale(z.width/w,z.height/H);
     let step=s===30?(W<560?5:2):s===120?(W<560?30:10):s===600?(W<560?120:60):W<560?1200:600;
     c.fillStyle='#131a1b';c.fillRect(0,0,w,H);c.textBaseline='middle';
     for(let j=0;j<rows.length;j++){
       const y=pad+j*r,name=rows[j];
       c.fillStyle=j%2?'#192321':'#141e1d';c.fillRect(0,y,w,r);
       c.fillStyle='#1c2726';c.fillRect(0,y,axis-1,r-.7);
       c.fillStyle=palette[name];c.font='540 '+(w<600?10.5:12.5)+'px system-ui,sans-serif';c.fillText(whoR(name),w<600?7:13,y+r/2);
     }
     c.font='11px Menlo,monospace';c.fillStyle='#9bada4';c.fillText(l+'  /  '+(s<60?s+'s':s/60+'m'),13,pad/2);
     c.save();c.beginPath();c.rect(axis,0,W,H);c.clip();
     let x0=X(1170),x1=X(1890);c.fillStyle='#af8b5b18';c.fillRect(x0,0,x1-x0,H);
     for(let u=Math.floor(start/step)*step;u<=stop+step;u+=step){
        let x=X(u);c.fillStyle='#c6d4c534';c.fillRect(x,22,1,H-20);
        for(let ii=1;ii<5;ii++){c.fillStyle='#e0e8d921';c.fillRect(X(u+ii*.2*step),23,.7,H-19)}
        c.fillStyle='#bcc6bb';let tx=cap(x+3,axis+3,w-38);
        if(x>=axis-.1&&x<=w)c.fillText(time(u),tx,14)
     }
     for(let [j,line] of rows.entries()){
       let y=pad+j*r,color=line==='玩家'?colors[l]:line==='另一队'?colors[l==='A'?'B':'A']:palette[line];
       const data=sheet.data[line];
       if(line==='另一队'&&(start>=1890||stop<=1170)){
         c.fillStyle='#83958d';c.font='12px system-ui';c.fillText('19:30 – 31:30  两路同时进行',axis+13,y+r/2)
       }
       for(let i=Math.max(0,at(data,start,v=>v.t)-3);i<data.length;i++){
          let v=data[i];if(v.t>stop)break;if(v.end<start)continue;
          let x=X(v.t),end=X(v.end),len=end-x,small=Math.max(1.5,Math.min(3,len));
          if(len<3.2){c.fillStyle=color+'a6';c.fillRect(x,y+r*.25,1.1,r*.5);continue}
          c.fillStyle=color+(v.key&&j===0?'5c':v.near?'49':'2b');c.fillRect(x,y+2,len-1,r-4);
          c.fillStyle=color+'c9';c.fillRect(x,y+2,1.5,r-4);
          let left=Math.max(axis,x),len2=Math.min(w,end)-left;
          if(len2<20)continue;
          c.fillStyle='#d9e2da';c.font=(w<700?'11':'12')+'px system-ui,sans-serif';
          c.save();c.beginPath();c.rect(left+4,y,len2-7,r);c.clip();
          c.fillText(v.short,left+6,y+r*.5);c.restore();
       }
     }
     c.restore();
   }
   g.drawImage(this.base,0,0,w,H);
   if(t>=start&&t<=stop){
     let x=cap(X(t),axis,w-1);
     g.fillStyle='#fc7854';g.fillRect(x-1,19,2,H-19);g.beginPath();g.moveTo(x-6,18);g.lineTo(x+6,18);g.lineTo(x,27);g.fill();
     g.fillStyle='#fc7854';let left=cap(x-28,axis+2,w-59);g.fillRect(left,1,58,18);
     g.fillStyle='#121a19';g.font='bold 11px Menlo,monospace';g.fillText(clock(t),left+5,14);
   }
   this.el.setAttribute('aria-valuenow',Math.floor(t));this.el.setAttribute('aria-valuetext',time(t));
 }
}
function whoR(k){return h.roles[k]||k}
S.Tracks=Tracks;S.prepareRail=prepareRail
})();
