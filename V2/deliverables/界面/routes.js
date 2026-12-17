
/* Compare nominal rays against actual occlusion in each viewer position. */
(()=>{
'use strict';
const {h,R,here,$,all,esc,dist,who,hue,shref,View,Floor,stage,plan,param,seconds,pad,time,clock,autoRange,playIcon,cap,icon,tools,lane,lerp,redraw,writeHash,addr,select,toast}=S;
let s=param(),clip=+s.id||3,n=[4,5,6,7].includes(+s.n)?+s.n:7,seat=s.p||'P1',mark=false,wide=false,company=true;
const a=$('#height'),view=new View($('#look')),floor=new Floor($('#detail'),k=>{if(seats().includes(k))choose(clip,k)}),series=h.plot.view;
let stamp=0,request,focus,first,guide,edition=['贯通','北侧','内循环'].includes(s.v)?s.v:'贯通',prod=plan(edition);
let walker=s.actor||'N',stamp2=Number.isFinite(+s.t)?cap(+s.t,0,4200):1598,playing=false,cycle;
const work=new Floor($('#work'),k=>change(edition,k));
const vals=list=>list.map(k=>`<button data-value="${k}">${k}</button>`).join(''),people=()=>h.plot.team[n].map(k=>'P'+k);
function seats(c=clip){return people().filter(k=>c!==3&&c!==4||lane(k)===(c===3?'A':'B'))}
function rev(){writeHash({id:clip,n,p:seat,v:edition,t:Math.round(stamp2*10)/10,actor:walker})}
function steps(sel,fn){$(sel).onclick=e=>{let k=e.target.closest('button')?.dataset.value;if(k)fn(k)}}
$('#sequences').innerHTML=R.vid.map(({id,name},i)=>`<button data-value="${id}"><i>${pad(id)}</i><span>${name}<small>${series[i][0]} ${i===2?'· A':i===3?'· B':''}</small></span></button>`).join('');
$('#number').innerHTML=[4,5,6,7].map(k=>`<button data-value="${k}">${k} 人</button>`).join('');
steps('#sequences',v=>choose(+v));steps('#seats',v=>choose(clip,v));steps('#number',v=>{n=+v;choose(clip,seat);change()});
const cross=(u,v)=>u[0]*v[1]-u[1]*v[0],sub=(u,v)=>[u[0]-v[0],u[1]-v[1]];
function measure(c,k,z,n0=n){
 let [ts,key,end]=series[c-1],t=seconds(ts),{a,b,sill,head}=h.portals[key],pa=plan().turn(t,k);
 let d=sub(end,pa),e=sub(b,a),m=sub(a,pa);
 let r=cross(m,e)/cross(d,e),q=cross(m,d)/cross(d,e),h1=z*(1-r)+end[2]*r;
 let side=dist(a,b)*Math.min(q,1-q),margin=Math.min(h1-sill,head-h1);
 let close=h.plot.team[n0].map(v=>'P'+v).filter(v=>v!==k).map(p=>{
   let pos=plan().turn(t,p),f=sub(pos,pa),v=cap((d[0]*f[0]+d[1]*f[1])/(d[0]**2+d[1]**2));
   return [Math.hypot(f[0]-d[0]*v,f[1]-d[1]*v),p]
 }).sort((x,y)=>x[0]-y[0]||x[1].localeCompare(y[1]));
 return {side:Math.round(side*1e3),margin:Math.round(margin*1e3),offset:Math.round(close[0][0]*1e3),next:close[0][1],r,q};
}
function drawFloor(){
 let center=guide.center.slice(),local=seats().map(k=>prod.turn(stamp,k));
 local.push(focus);
 let x=local.map(p=>p[0]),y=local.map(p=>p[1]);
 let width=Math.max(...x)-Math.min(...x),height=Math.max(...y)-Math.min(...y);
 let aspect=$('#detail').clientWidth/Math.max(1,$('#detail').clientHeight);
 let pan=[(Math.max(...x)+Math.min(...x))/2,(Math.max(...y)+Math.min(...y))/2];
 let zoom=cap(Math.max(16,10.98*aspect)/Math.max(width+1.31,(height+1.25)*aspect),1,3.92);
 floor.draw(stamp,{prod,n,focus:seat,lane:lane(seat),sight:clip,pan:wide?null:pan,zoom:wide?1:zoom,labels:wide,glow:false});
}
function redot(g){
 let el=$('#point');el.hidden=true;if(!g||!mark)return;
 let m=g.projection,p=[...focus,1],v=j=>p.reduce((w,x,i)=>w+x*m[i*4+j],0);
 let x=(1+v(0)/v(3))*50,y=(1-v(1)/v(3))*50;
 if(v(3)>0&&Math.min(x,y,100-x,100-y)>0){
    el.hidden=false;el.style.left=x+'%';el.style.top=y+'%';
 }
}
function draw(){
 let opts=stage(prod,stamp,n,seat,{lane:lane(seat),blocks:company});
 opts.first.eye[2]=a.value/1000;
 Object.assign(view.opts,opts);
 if(!view.engine){view.setup().then(()=>view.request()).catch(()=>{});return}
 redot(view.drawEx())
}
function metrics(){
 let z=a.value/1000;autoRange(a);$('#readout').textContent=a.value+' mm';
 let {side,margin,offset,next}=measure(clip,seat,z);
 $('.metrics').innerHTML=[[side,'窗边水平'],[margin,'窗沿竖向'],[offset,'到 '+next+' 中心']].map(([r,s])=>`<div><b>${r}</b><small>${s} · mm</small></div>`).join('');
 $('#rows').innerHTML=R.cards.views.filter(q=>+q['片段']===clip).map(q=>{
  let p=q['位置'],r=measure(clip,p,z,7);
  return `<tr class="${p===seat?'lit':''}"><td>${p}</td><td>${q['窗边水平余量mm']}</td><td>${q['窗沿竖向余量mm']}</td><td>${q['最近同伴']}</td><td>${q['至中心射线mm']}</td><td>${r.margin}</td></tr>`
 }).join('');
}
function choose(c,k=seat){
 clip=cap(Math.floor(c)||1,1,8);seat=seats().includes(k)?k:seats()[0];
 let [label,key,point,title]=series[clip-1],shot=R.vid[clip-1];stamp=seconds(label);guide=h.portals[key];focus=point;
 $('#seats').innerHTML=vals(seats());select('#seats button',seat);select('#number button',n);select('#sequences button',clip);
 $('#window').textContent=key+'  /  '+guide.label;$('#shot').textContent=seat+'　'+label+'　'+title;
 let [txt,priority,action,more]=R.cards.notes[clip-1];
 $('.prompt').innerHTML=`<div><div class="eyebrow">${shot.machine}　/　${shot.zone}　${h.rooms[shot.zone]}</div><h2>${txt}</h2></div><div><h4>复查　${priority}</h4><p>${action}</p></div><div><h4>再试一次</h4><p>${more}</p></div>`;
 $('#hint').textContent='图中白线通向“'+title+'”。'+(clip===8?'P1 容易被肩背挡住，按边座复排第 10 页检查。':clip===4&&edition==='内循环'?'内循环用短框取影或预录替镜。三维页按实景演员示意构图。':'窗边读数仅表示中心线，仍需现场试坐。');
 $('#toRel').href=shref(stamp,lane(seat),'player',edition,{p:seat,n});
 $('#duet').href=here+'04_Blender/逐人跟场.html#'+new URLSearchParams({t:stamp,n,a:seat,b:lane(seat)==='A'?'P4':'P1',v:edition,blocks:company?1:0});
 $('#twin').href=addr('两版对照')+'#id='+clip;
 first=Math.round(1000*stage(prod,stamp,n,seat).first.eye[2]);a.value=first;
 view.reset(false);view.opts={};metrics();drawFloor();view.request();rev()
}
view.refresh=draw;tools(view,'.pins');$('#look').ondblclick=()=>view.reset();
a.oninput=()=>{metrics();view.request()};
$('#zero').onclick=()=>{view.reset();a.value=first;a.oninput()};
$('#method').onclick=()=>{a.value=['V7','V2'].includes(guide.id)?1540:1195;a.oninput()};
$('#wider').onclick=()=>{wide=!wide;$('#wider').textContent=wide?'放大看窗':'看全站';drawFloor()};
$('#company').onclick=e=>{company=!company;e.currentTarget.classList.toggle('active',!company);e.currentTarget.textContent=company?'隐去同伴':'显示同伴';view.request()};
$('#target').onclick=e=>{mark=!mark;e.currentTarget.classList.toggle('active',mark);e.currentTarget.setAttribute('aria-pressed',mark);redot(view.last);if(mark)toast('圆圈为焦点的投影位置，穿过遮挡物显示。')};

const spaces={
 '贯通':'北、东两侧连通。主场地以外另计约 58 ㎡ 的共享工作带。隔墙、借道与撤场按 A07 复核。',
 '北侧':'只有北侧可借用。共享带约 35 ㎡ 另计。东侧不走人，换场与窗口用本版调度，见 A08。',
 '内循环':'演员调度收回 15 × 10 m。局部使用短框取影、替镜和道具肩。外场更衣、机房与疏散仍须另计，见 A25、A26。'
};
$('#scheme').innerHTML=vals(Object.keys(spaces));steps('#scheme',v=>{change(v);choose(clip)});
function closest(a,b){
 const times=[...new Set([...a,...b].map(q=>q[0]))].sort((x,y)=>x-y);
 let min=Infinity,t=0,last;
 for(let j=0;j<times.length;j++){
    let u=times[j],pt=sub(lerp(a,u),lerp(b,u));
    if(j){
       let v=sub(pt,last),s=cap(-(last[0]*v[0]+last[1]*v[1])/Math.max(1e-10,v[0]**2+v[1]**2));
       let d=Math.hypot(last[0]+v[0]*s,last[1]+v[1]*s);
       if(d<min-1e-9){min=d;t=times[j-1]+(u-times[j-1])*s}
    }last=pt
 }
 return [min,t]
}
function drawWork(){
 let e=$('#length').value,near=e==='1';
 let m=work.draw(stamp2,{edge:true,prod,n,focus:walker,solo:e==='2'?walker:null,traces:[walker],trail:near?60:'all',future:60,glow:false,lane:walker[0]==='P'?lane(walker):'A'});
 $('#min').textContent=clock(stamp2);autoRange($('#scroll'),stamp2);
 let r=m[walker];
 $('#walkhead small').textContent=clock(stamp2)+'  /  X '+r[0].toFixed(2)+'   Y '+r[1].toFixed(2)+' m';
 $('#walkRel').href=shref(stamp2,walker[0]==='P'?lane(walker):'A','plan',edition,walker[0]==='P'?{n,p:walker}:{n,actor:walker})
}
function change(v=edition,k=walker){
 edition=v;prod=plan(v);let live=[...Object.keys(h.roles),...people()];walker=live.includes(k)?k:'N';
 $('#members').innerHTML=live.map(k=>`<button data-value="${k}" style="--d:${hue(k)}" title="${who(k)}">${k}</button>`).join('');
 select('#members button',walker);select('#scheme button',v);
 let x=prod.plot.stats.find(q=>q[0]===walker);
 $('#walkhead').innerHTML=`<div class="eyebrow">${v}　 /　 ${walker}</div><h2>${who(walker)}</h2><p>全程 ${x[3].toFixed(1)} 米　·　移动 ${x[5]}　·　${x[6]} 个标点</p><small class="micro"></small>`;
 let p=prod.plot.paths;
 let events=live.filter(k=>k!==walker).map(k=>[k,...closest(p[walker],p[k])]).sort((a,b)=>a[1]-b[1]);
 $('#near').innerHTML=events.slice(0,3).map(([k,d,t])=>`<button data-time="${t}"><span style="color:${hue(k)}">${who(k)}</span><b>${Math.round(1000*d)} mm</b><time>${clock(t)}</time>${icon('right')}</button>`).join('');
 $('#backstage').textContent=spaces[edition];drawWork();rev();
}
function stop(){playing=false;cancelAnimationFrame(cycle);playIcon($('#run'),false,false);rev()}
function run(){
 if(playing){stop();return}
 if(stamp2>4199.98)stamp2=0;
 playing=true;playIcon($('#run'),true,false);
 let start=performance.now();
 function step(t){
   if(!playing)return;
   stamp2=cap(stamp2+(t-start)*parseFloat($('#rate').value)*.001,0,4200);start=t;drawWork();
   if(stamp2<4200)cycle=requestAnimationFrame(step);else stop()
 }cycle=requestAnimationFrame(step)
}
steps('#members',v=>change(edition,v));
$('#walk').addEventListener('click',e=>{let t=e.target.closest('[data-time]')?.dataset.time;if(!t)return;stop();stamp2=+t;$('#length').value='1';drawWork();rev()});
$('#length').onchange=drawWork;$('#run').onclick=run;
$('#scroll').oninput=e=>{stamp2=+e.target.value;stop();drawWork()};
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
$('#drawings').innerHTML=R.cards.plans.map(d=>`<article><a target="_blank" href="十二号站_空间图册_A2.pdf#page=${d['页']}"><b>${d['图号']}</b>${d['名称']}</a><a href="${d['文件']}" class="tx" download>DXF ${icon('download')}</a></article>`).join('');
choose(clip);change();stop();S.adjustInputs();redraw(()=>{view.request();drawFloor();drawWork()},$('#look'),$('#detail'),$('#work'));
window.Routes={choose,change,measure,closest,draw,view,drawWork};
})();
