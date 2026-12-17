
(()=>{
'use strict';
const {R,$,all,pad,cap,esc,dist,icon,addr,select,shref,time,param,writeHash,Rig,details,modalPic,redraw,toast,homeCode}=S;
const t=R.tech,init=param(),tr=$('#trace'),host=$('#motor');
let k=init.unit==='T2'?'T2':'T1',selected=k+'-10',identify=false,rows=[],dots,parts=[],slot,exercise,drive;
let rig=new Rig(host,k,{initial:90});
dots=document.createElement('div');dots.id='labels';$('.spin',host).append(dots);
function mul(m,p){return [0,1,2,3].map(j=>m[j]*p[0]+m[j+4]*p[1]+m[j+8]*p[2]+m[j+12])}
function pos(key,opt){
 let e=rig.view.engine,idx=e.db.rack['RK-'+key],v=+key.slice(-2),f=opt.unit;
 if(opt.guard&&[4,5,21,23].includes(v)&&f>=180&&f<421){
   if(v===21||v===23)idx=e.db.rack['RK-'+k+'-20'];else f=0
 }
 let i=idx+16*f,a=e.poses.subarray(i,i+16);
 return mul(a,t.bounds[key].center).slice(0,3)
}
function annotate(image,opt){
 dots.replaceChildren();
 if(!identify||!image)return;
 let l=rig.isolate?[rig.isolate]:parts.map(b=>b['部件']),tags=[];
 const w=dots.clientWidth,h=dots.clientHeight,active=new Set();
 for(let key of [selected,...l]){
   if(active.has(key)||opt.omit.includes(key))continue;
   active.add(key);
   let j=mul(image.projection,pos(key,opt)),x=(1+j[0]/j[3])*w/2,y=(1-j[1]/j[3])*h/2;
   if(j[3]<.001||Math.min(x,y,w-x,h-y)<7)continue;
   let cy=y;
   for(let r=0;r<11;r++){
     cy=y+(r%2?1:-1)*Math.ceil(r/2)*24;
     if(cy<41||cy>h-17)continue;
     if(!tags.some(q=>Math.abs(q.x-x)<32&&Math.abs(q.cy-cy)<23))break
   }
   if(cy<17||cy>h-17||Math.abs(cy-y)>88)continue;
   tags.push({x,y,cy,key})
 }
 dots.innerHTML=tags.map(({x,y,cy,key})=>`<i style="left:${x}px;top:${Math.min(y,cy)}px;height:${Math.abs(y-cy)}px"></i><button data-k="${key}" class="${key===selected?'active':''}" aria-label="查看 ${key}" style="left:${x}px;top:${cy}px">${key.slice(-2)}</button>`).join('');
}
rig.render=function(){
 let v=this.view;
 if(!v.engine)return;
 let o=this.config();
 if(this.isolate){
   o.center=pos(this.isolate,o);
   let a=t.bounds[this.isolate];
   o.span=Math.hypot(...a.extent)*1.14;
   o.zoom=this.view.opts.zoom||1;delete o.dist;
 }
 let img=v.drawEx(o);annotate(img,o)
};
function partsList(){
 let b=parts.find(v=>v['部件']===selected),a=t.bounds[selected];
 $('#partName').textContent=b['含义'];
 $('#spec').textContent=[selected,b['名义运动'],a.extent.map(x=>Math.round(x*1000)).join(' × ')+' mm'].join('　/　');
 $('#count').textContent=parts.length+' 组　·　'+(rig.isolate?'单独查看':rig.omit.length?'已隐去 '+rig.omit.length+' 组':'整机');
 $('#single').textContent=rig.isolate?'回到整机':'单独看';
 $('#mask').textContent=rig.omit.includes(selected)?'显示此件':'隐去此件';
 $('#mask').disabled=!!rig.isolate;
 $('#items').innerHTML=parts.map(p=>{
  let v=p['部件'];
  return `<button data-k="${v}" class="${v===selected?'active ':''}${rig.omit.includes(v)?'off':''}" aria-pressed="${v===selected}"><code>${v}</code><span>${esc(p['含义'])}</span><em>${rig.omit.includes(v)?'已隐去':p['名义运动']}</em></button>`
 }).join('');
}
function centerRow(){
 let v=$('#items .active'),list=$('#items');
 if(v.offsetTop-list.scrollTop>list.clientHeight-41||v.offsetTop<list.scrollTop)list.scrollTop=Math.max(0,v.offsetTop-list.clientHeight*.4)
}
function choose(p){
 if(!parts.some(a=>a['部件']===p))return;
 selected=p;
 if(rig.isolate)rig.isolate=p;
 identify&&rig.pause();partsList();centerRow();rig.render()
}
for(let el of [dots,$('#items')])el.onclick=e=>{let v=e.target.closest('button')?.dataset.k;if(v)choose(v)};
function separate(v){
 rig.isolate=v;rig.omit=[];rig.mode='wide';rig.angles();rig.view.opts.zoom=1;
 if(v){rig.view.opts.yaw=k==='T1'?151:213;rig.view.opts.elev=24}
 partsList();rig.render()
}
$('#recover').onclick=()=>{separate(null);if(identify)$('#identify').click()};
$('#single').onclick=()=>separate(rig.isolate?null:selected);
$('#mask').onclick=()=>{
 if(rig.isolate)return;
 if(rig.omit.includes(selected))rig.omit=rig.omit.filter(x=>x!==selected);else if(rig.omit.length<parts.length-1)rig.omit.push(selected);else return toast('至少保留一件，以便查看。');
 partsList();rig.render()
};
$('#identify').onclick=()=>{identify=!identify;$('#identify').classList.toggle('lit',identify);if(identify)rig.pause();rig.render()};
for(let el of all('.rkZoom button,.rkModes button,.rkGuard',host))el.addEventListener('click',()=>{if(rig.isolate)separate(null)},true);
const mk=key=>t.samples.filter(a=>a['机型']===key),m=t.bom;
function graph(){
 if(!tr.clientWidth||!rows.length)return;
 let ctx=tr.getContext('2d'),w=tr.width=Math.round(tr.clientWidth*1.65),height=tr.height=Math.round(tr.clientHeight*1.65);
 let z=k==='T1',phase=cap(rig.frame-180,0,240),a=rows[phase],v=+a['视觉目标'];
 let val=k==='T1'?(-v/16).toFixed(3)+' 转':(-2*v).toFixed(2)+'°';
 let p=x=>z?height*(.5-x/47):height*(.174-x/1.79);
 let edge=11,xx=i=>edge+(w-edge*2)*i/240;
 ctx.strokeStyle='#abbdb634';ctx.lineWidth=1;
 for(let i=0;i<=10;i++){let x=xx(i*24);ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,height);ctx.stroke()}
 ctx.fillStyle='#dee2bc66';ctx.fillRect(0,p(0),w,1.4);
 ctx.beginPath();rows.forEach((r,i)=>ctx.lineTo(xx(i),p(+r['视觉目标'])));ctx.strokeStyle='#7ed1be';ctx.lineWidth=3.35;ctx.stroke();
 ctx.lineTo(xx(240),p(0));ctx.lineTo(xx(0),p(0));ctx.closePath();ctx.fillStyle='#78d6c716';ctx.fill();
 let x=xx(phase);ctx.fillStyle='#fa8466';ctx.fillRect(x-1,0,2.35,height);ctx.beginPath();ctx.arc(x,p(v),7.7,0,7);ctx.fill();
 $('#values').innerHTML=[['相对秒',(phase/24).toFixed(2)+' s'],[z?'丝杠':'小轮',val],['侧隙',(+a['侧向余隙mm']).toFixed(2)+' mm'],['交叠',(+a['竖向交叠mm']).toFixed(1)+' mm']].map(([key,v])=>`<span>${key}<b>${v}</b></span>`).join('');
}
let track=false;
function move(e){if(track){rig.pause();let r=tr.getBoundingClientRect();rig.jump(180+240*cap((e.clientX-r.left-6.667)/(r.width-13.334)))}}
tr.onpointerdown=e=>{track=true;tr.setPointerCapture(e.pointerId);move(e)};
tr.onpointermove=move;tr.onlostpointercapture=tr.onpointerup=()=>track=false;
tr.onkeydown=e=>{if(['ArrowRight','ArrowLeft'].includes(e.key)){e.preventDefault();rig.pause();rig.jump(cap(rig.frame+(e.key==='ArrowRight'?1:-1),180,420))}};
function mount(key,fr=90){
 k=key;selected=key+'-10';parts=m.filter(v=>v['机型']===k);rows=mk(k);
 rig.mount(key,fr);rig.edit=graph;
 select('#units button',k);$('#movie').dataset.movie=k;$('#native').href='机电演示_'+k+'.blend';
 let a=k==='T1',q=details[k];$('#callTime').textContent=[k,q.at,q.value].join('　/　');
 $('#principle').textContent=q.title+'　 '+q.name;
 $('#principleNotes').textContent=q.note+(a?'以 16 毫米导程演示，转一圈对应推筒轴向位移 16 毫米。':'18 齿带 36 齿，同一对齿轮反向转动，通轴角度为小轮的一半。');
 $('#onstage').href=addr('两版对照')+'#id='+(a?2:7);
 $('#valueUnit').textContent=a?'位移　/　mm':'俯仰　/　°';
 partsList();centerRow();graph();setUnit(k);rig.render();
}
$('#units').onclick=e=>{let v=e.target.closest('button')?.dataset.value;if(v)mount(v)};
$('#toLogic').addEventListener('click',e=>{e.preventDefault();setUnit(k);$('#logic').scrollIntoView()});

const keys=['T1','T2','J1','J5','J6','J3','J4','J2'],showName=i=>t.drawings[i+3].slice(4).replace('的信号与顺序','').trim();
const tag=key=>'电气功能图/'+key+'.svg',plates=t.drawings.map(s=>({title:s,src:'05_机电/'+tag(s.slice(0,3))}));
const options=rows=>rows.map(([k,v])=>`<option value="${k}">${esc(v)}</option>`).join('');
const groups=keys.map((v,i)=>[v,showName(i)]);
$('#which').innerHTML=options(groups);$('#group').innerHTML=options([['ALL','全场 194 条'],['CENTRE','公共'],...groups]);
$('#diagramNum').innerHTML=options(t.drawings.map((s,i)=>[i,s]));
function figure(i){
 $('#diagramNum').value=i;
 let s=t.drawings[i],v=tag(s.slice(0,3));$('#electric').src=v;$('#electric').alt=s;$('#zoomFigure').href=v
}
$('#showPlate').onclick=()=>modalPic(plates,+$('#diagramNum').value);
$('#diagramNum').onchange=e=>{let i=+e.target.value;figure(i);signals(i>2&&i<11?keys[i-3]:'CENTRE')};
function signals(v){
 let q=$('#group');if(v){q.value=v;$('#symbol').value=''}
 let text=homeCode($('#symbol').value),arr=t.signals.filter(a=>(q.value==='ALL'||a.target===q.value)&&(!text||homeCode(Object.values(a).join(' ')).includes(text)));
 $('#qty').textContent=arr.length+' 条';
 $('#signalList').innerHTML=arr.map(z=>`<article><div class="pair"><b>${esc(z.label)}</b><small>${esc(z.edge)} / ${esc(z.layer)}</small></div><p>${esc(z.meaning)}</p><div class="note">${esc(z.lost)}</div></article>`).join('')||'<p class="note">没有对应的信号。可改选全场，或清空搜索。</p>';
 $('#signalList').scrollTop=0;
}
$('#group').onchange=e=>{let i=keys.indexOf(e.target.value);if(i!==-1)figure(i+3);else figure(0);signals()};
$('#symbol').oninput=()=>signals();
function setUnit(code,win,ix=0){
 let id=keys.indexOf(code);if(id===-1)return;
 let slots=t.windows.filter(v=>v.unit===code);$('#which').value=code;
 $('#scene').innerHTML=options(slots.map(a=>[a.window,time(a.start)+'　'+a.action]));figure(id+3);signals(code);
 let prefer=win||({T1:'T1-0912',T2:'T2-5112',J2:'J2-5912',J6:'J6-2638',J1:'J1-0107'})[code];setScene(slots.find(a=>a.window===prefer)||slots[0],ix)
}
function setScene(s,v=0){
 slot=s;$('#scene').value=s.window;$('#replay').href=shref(s.start,s.unit==='J3'?'B':'A');
 $('#slot').innerHTML=`<div class="eyebrow">${s.window}　/　${time(s.start)} — ${time(s.end)}</div><h3>${s.action}</h3>
 <ul>${s.require.map(a=>'<li>'+esc(a)+'</li>').join('')}</ul><p><span>静演</span> ${esc(s.static)}</p>`;
 exercise=t.logic.filter(a=>a['窗口']===s.window);
 $('#case').innerHTML=options(exercise.map((a,i)=>[i,pad(i+1)+'　'+a['试题']]));test(v)
}
function test(ix){
 if(!Number.isInteger(ix)||!exercise[ix])ix=0;
 $('#case').value=ix;
 let x=exercise[ix];
 let pairs=x['过程'].split('  /  ').map(r=>r.split('→'));
 $('#decisions').innerHTML=pairs.map(([a,b],i)=>`<div><code>${pad(i+1)}</code><span>${esc(a)}</span>${icon('right')}<b>${esc(b||'')}</b></div>`).join('');
 $('#result').innerHTML=`<span>本例终态　<b>${x['最后状态']}</b></span><a class="tx" href="#diagram" id="into">追查信号 ${icon('down')}</a>`;
 $('#into').onclick=e=>{e.preventDefault();signals(slot.unit);figure(keys.indexOf(slot.unit)+3);$('#diagram').scrollIntoView()};
 writeHash({unit:k,window:slot.window,case:ix})
}
$('#which').onchange=e=>setUnit(e.target.value);$('#scene').onchange=e=>setScene(t.windows.find(a=>a.window===e.target.value));$('#case').onchange=e=>test(+e.target.value);
$('#next').onclick=()=>test((+$('#case').value+1)%exercise.length);
$('#plateList').innerHTML=t.plans.map((a,i)=>`<article><a href="机械原理与分解_A2.pdf#page=${i+1}" target="_blank"><code>${a['图号']}</code>${a['名称']}</a><a class="tx" href="图纸/${a['文件']}" download>DXF ${icon('download')}</a></article>`).join('');
mount(k);if(init.window)setUnit(init.window.split('-')[0],init.window,+init.case);redraw(graph,tr);
window.Bench={rig,mount,setUnit,setScene,test,choose,separate,figure,signals,pos};
})();
