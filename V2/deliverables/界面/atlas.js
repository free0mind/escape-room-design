(()=>{
'use strict';
const {h,R,$,all,esc,pad,time,cap,icon,select,redraw,tick,Floor,View,plan,labelSize,tools,cover,param,writeHash,here,file,addr,assets,shref,homeCode,autoRange,playIcon,toast,modalPic}=S;
const list=assets(),byId=Object.fromEntries(list.map(it=>[it.id,it])),prod=plan(),format=new Intl.NumberFormat('zh-CN');
const hero=['M','N','L','V','U','Y04','Y19','Y21','C03','E02','E03','A02','J3','T1a','Z01'];
const lore={
 M:'高约 2.5 米。窄铝筒盔长约半米，铅灰服用接缝与护套挡住渗液。盔顶由肩架挑高，演员看向前方，不踩高跷。',
 N:'阿妮亚是先下井的姐姐。红色外套从洗印室的脏绿和病房的蓝白里跳出来。第一次见到她在井下。',
 L:'妹妹莉达保留了人的记忆。背后的布层在回风窗辨认，延长手掌和红线在枕边、闸前重复。',
 V:'维克托教授带队下井。他擦掉胶片上的灰，却始终摘不下手指上的戒指。灰巾与方戒另做了可取用的替件。',
 U:'低处的前臂比真实肢体更长。窗口外形来自角度和软替件。实际排练可改用低窗取影，演员不用趴着追人。',
};
const motionNames={idle:'等候',step:'原地步态',touch:'右手提示',left:'左手提示',beckon:'带路手势',crouch:'屈身',look:'转头',block:'展开双臂',seat:'坐下'};
const movements={J1:1,J2:8,J3:4,B04:4,J4:5,J5:2,J6:3,'DR-G3':2,'DR-G4':2,T1a:2,T1b:2,T2a:7,T2b:7};
let key='M',row=byId.M,spin=false,playing=false,skeleton=false,inspect='beauty',showGlass=true,action='idle',phase=.2,filtered=list,cam='three',slice=0;
const view=new View($('#asset')),floor=new Floor($('#map')),bones=$('#bones'),picks=$('#picks');
view.width=1820;view.minElev=-82;
const hits=v=>v.calls?.length||prod.contacts.some(m=>m.prop.split('+').includes(v.id));
const brief=v=>v.category.replace(/^\d+ /,'');
function options(node,entries){node.innerHTML=entries.map(([k,v])=>`<option value="${esc(k)}">${esc(v)}</option>`).join('')}
options($('#category'),[['','全部类型'],...Array.from(new Set(list.map(brief))).map(k=>[k,k])]);
options($('#room'),[['','全部区域'],...Array.from(new Set(list.map(it=>it.zone))).map(k=>[k,k==='O'?'O 片场':k+' '+h.rooms[k]])]);
function filter(){
 const a=homeCode($('#terms').value),group=$('#category').value,place=$('#room').value;
 filtered=list.filter(v=>(!group||group===brief(v))&&(!place||place===v.zone)&&(!a||homeCode([v.id,v.title,h.rooms[v.zone],v.notes||'',lore[v.id]||''].join(' ')).includes(a)));
 filtered.sort((x,y)=>{
   const rank=k=>hero.includes(k)?hero.indexOf(k):hero.length;
   return rank(x.id)-rank(y.id)||x.id.localeCompare(y.id,'en',{numeric:true})
 });
 $('#total').textContent=filtered.length+' / '+list.length;
 picks.innerHTML=filtered.map(v=>`<button data-id="${v.id}"><section><span>${v.id}</span><img loading="lazy" src="${cover(v.id)}" alt="${esc(v.title)}"></section><b>${esc(v.title)}</b><small>${v.shelf?brief(v):h.rooms[v.zone]} · ${format.format(v.tris)} 面</small></button>`).join('')||'<p class="empty">没有匹配的模型。</p>';
 select('#picks button',key,'id');
}
function poseOptions(){
 const seq=movements[key],act=!!lore[key];
 $('#actBar').hidden=!seq&&!act;
 $('#exploder').hidden=!/^T[12][ab]$/.test(key);
 if(act)options($('#pose'),Object.entries(motionNames).filter(([k])=>k!=='seat'));
 if(seq)options($('#pose'),[['clip',R.vid[seq-1].name+' · 10 秒']]);
 $('#pose').disabled=!!seq;
 $('#skeleton').hidden=!act;$('#skeleton').classList.toggle('active',skeleton&&act);
 action=act?'idle':seq?'clip':'';
 $('#pose').value=action;
 phase=seq?([0,.69,.53,.61,.64,.41,.31,.67,.323][seq]):.17;
 autoRange($('#actPos'),phase);autoRange($('#explode'),0);slice=0
}
function viewAngle(a,drawNow=true){
 let z=row.yaw??0,face=z;
 let angle=({face:[face,3],three:[face+23,lore[key]?8:19],back:[face+180,8],top:[face,89.8]})[a];
 if(key.startsWith('T')&&a==='three'&&/^T[12]/.test(key))angle=[z+27,14];
 if(key==='Z01'&&a==='three')angle=[z+42,12];
 cam=a;select('#angles button',a);view.opts={id:key,yaw:angle[0],elev:angle[1],zoom:lore[key]?.932:1.05};
 if(drawNow)draw()
}
function spinState(value){spin=value;$('#spin').classList.toggle('active',value);$('#spin').innerHTML=icon(value?'stop':'repeat')+(value?'停止':'自转')}
function actionState(v){playing=v;playIcon($('#actPlay'),v,false)}
function subpose(){return action==='clip'?{cut:movements[key],time:cap(phase)*10}:lore[key]?{motion:{[key]:[action,['step','idle'].includes(action)?phase:.5-.5*Math.cos(phase*Math.PI*2)]}}:{}}
function sketch(frame,pose){
 if(!frame)return;
 const lines=window.Rest?.[key];bones.hidden=!(skeleton&&lines);if(bones.hidden)return;
 const matrix=view.engine.cycle(key,pose.motion[key]),vp=frame.projection;
 let c=bones;c.width=view.c.width;c.height=view.c.height;
 const g=c.getContext('2d'),unit=c.width/c.clientWidth;
 function project(mat,p){
   const a=[...p,1],v=[0,0,0,0];
   for(let j=0;j<4;j++)for(let i=0;i<4;i++)v[j]+=mat[i*4+j]*a[i];return v.slice(0,3).map(n=>n/v[3])
 }
 for(let i=0;i<lines.length;i++){
   let seg=lines[i],m=matrix.subarray(i*16,(i+1)*16);
   const cv=p=>{let [x,y]=project(vp,project(m,p));return [(1+x)*.5*c.width,(1-y)*.5*c.height]};
   let a=cv(seg.a),b=cv(seg.b),tone=seg.name.endsWith('.R')?'#98e7ca':seg.name.endsWith('.L')?'#ffae78':'#fff2b8';
   g.beginPath();g.moveTo(...a);g.lineTo(...b);g.lineWidth=4.35*unit;g.lineCap='round';g.strokeStyle='#0a0e1184';g.stroke();
   g.lineWidth=1.91*unit;g.strokeStyle=tone;g.stroke();
   g.fillStyle=tone;g.beginPath();g.arc(...a,(i>6?.0019:.0035)*c.height+1.1*unit,0,Math.PI*2);g.fill();
 }
}
function draw(){
 if(!view.engine)return;
 let pose=subpose();
 let opts={...view.opts,inspection:inspect,glass:showGlass,...pose,explode:slice};
 if(slice){opts.zoom*=1-.24*slice;opts.center=view.engine.db.objects[key].target.slice();opts.center[2]+=.21*slice}
 let f=view.drawEx(opts);sketch(f,pose)
}
function meta(){
 if(!view.engine)return;
 let a=view.engine.surfaces(key);
 $('#swatches').innerHTML=`<div class="pair"><span>材质分布</span><small>${a.length} 种　·　按三角面数</small></div><div class="colorBar">${a.map(s=>`<i title="${esc(s.name)}　${s.n} 面" style="flex:${Math.max(.021,s.frac)};background:rgb(${s.c.map(z=>Math.round(255*Math.pow(z,.4545))).join(',')})"></i>`).join('')}</div>`;
 const glass=a.find(q=>q.alpha<.45);
 $('#detailBar').hidden=!glass;$('#cutGlass').textContent='玻璃 '+(showGlass?'开':'关');$('#cutGlass').classList.toggle('active',showGlass)
}
function point(){
 const m=$('#stagePoint');if(m.hidden)return;
 floor.draw(0,{marks:false,glow:false,labels:false,grid:false,sets:false});let z=row.anchor;
 floor.dot(z,6,'#f9734b','#fff2ce',2);
 floor.dot(z,13,'#fa82523c','#f68a67',1.15)
}
function refs(){
 let touches=prod.contacts.filter(q=>q.prop.split('+').includes(key)),rows=prod.cues.filter(q=>q.props.includes(key)||q.actions[key]||touches.some(t=>t.cue===q.id));
 $('#stagePoint').hidden=!!row.shelf;$('#origin').textContent=row.shelf?'附属工程  /  '+brief(row):'样摆 XYZ　'+row.anchor.map(x=>x.toFixed(3)).join(' / ')+' m';
 $('#entryLabel').textContent=row.shots?'摄影卷上的位置':rows.length?'关联演出  ·  '+rows.length+' 段':'相关场景';
 const wrap=$('#relatedCues');
 if(row.shots){
    let photos=row.shots.filter(k=>R.stills[k]).map(k=>({src:R.stills[k].file,title:k+'　'+R.stills[k].name}));
    wrap.innerHTML=photos.map((a,i)=>`<button data-shot="${i}">${icon('photo')} ${esc(a.title)}</button>`).join('');
    for(let b of all('button',wrap))b.onclick=()=>modalPic(photos,+b.dataset.shot)
 }else{
    if(!rows.length)rows=prod.cues.filter(q=>q.zone===row.zone).slice(0,4);
    wrap.innerHTML=rows.map(q=>{
       let pt=touches.find(t=>t.cue===q.id);
       return `<a href="${shref(q.start,q.track==='B'?'B':'A','player')}" title="${esc(pt?.how||q.player)}"><time>${q.clock}</time>${q.title}${pt?'<small>'+pt.id+'</small>':''}</a>`
    }).join('')
 }
 if(!wrap.childElementCount)wrap.innerHTML='<p class="note">没有独立场记，随这一区的布景或服装使用。</p>';
 point()
}
function choose(id,scroll=false){
 if(!byId[id])return;
 let prior=lore[key];key=id;row=byId[id];actionState(false);spinState(false);
 if(!prior||!lore[id])skeleton=false;showGlass=true;
 const base=R.locations[key]||row;
 $('#classId').textContent=key+'   /   '+brief(row);
 $('#objectLabel').textContent=(row.shelf?'单件':'总装提取')+'　/　'+key;
 $('#itemName').textContent=row.title;
 $('#itemNote').textContent=lore[key]||base.notes||'各单件保留独立原点和真实尺寸。';
 let props=[['归属',row.category==='旧卷片场'?'片场专景':row.zone+'  '+h.rooms[row.zone]],['包围尺寸',labelSize(key)],['网格',format.format(row.tris)+' 三角面'],['载体',row.category==='旧卷片场'?'旧卷摄影':row.category==='演出换件'?'演出换件台':lore[key]?'37 骨 · 分区权重':'场景总装']];
 $('#properties').innerHTML=props.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
 $('#sourceFile').href=file('04_Blender/'+row.file);$('#sourceFile').download=row.file.split('/').pop();
 $('#renderFile').href=cover(key);
 const a=$('#related');let m=movements[key];
 a.innerHTML=`${m?'<a class="tx" href="'+addr('两版对照')+'#id='+m+'">关联预演 '+icon('arrow')+'</a>':''}${/^T[12][ab]/.test(key)?'<a class="tx" href="'+addr('机电推演')+'#unit='+key.slice(0,2)+'">传动详模 '+icon('arrow')+'</a>':''}${lore[key]?'<a class="tx" href="'+shref(0,'A','world','贯通',{tab:'sides',actor:key})+'">演员分本 '+icon('arrow')+'</a>':''}`;
 a.hidden=!a.innerHTML;
 select('#picks button,#featured button',key,'id');poseOptions();viewAngle('three',false);draw();meta();refs();
 writeHash({id:key});if(scroll)$('#inspector').scrollIntoView({block:'start'})
}
function step(dir){
 const bank=filtered.some(v=>v.id===key)?filtered:list,pos=bank.findIndex(v=>v.id===key);
 choose(bank[(pos+dir+bank.length)%bank.length].id)
}
$('#featured').innerHTML=hero.map(k=>`<button data-id="${k}">${byId[k].title}</button>`).join('');
for(let hub of [picks,$('#featured')])hub.addEventListener('click',e=>{let b=e.target.closest('[data-id]');if(b)choose(b.dataset.id,true)});
for(let b of all('#angles button'))b.onclick=()=>{spinState(false);viewAngle(b.dataset.value)};
for(let b of all('#layers button'))b.onclick=()=>{inspect=b.dataset.value;select('#layers button',inspect);draw()};
$('#terms').oninput=filter;$('#category').onchange=$('#room').onchange=filter;
$('#all').onclick=()=>{$('#terms').value=$('#category').value=$('#room').value='';filter()};
$('#spin').onclick=()=>spinState(!spin);
$('#skeleton').onclick=()=>{skeleton=!skeleton;$('#skeleton').classList.toggle('active',skeleton);draw()};
$('#cutGlass').onclick=()=>{showGlass=!showGlass;meta();draw()};
$('#previous').onclick=()=>step(-1);$('#forward').onclick=()=>step(1);
$('#actPlay').onclick=()=>{if(phase>=1)phase=0;actionState(!playing)};
$('#actPos').oninput=e=>{actionState(false);phase=+e.target.value;autoRange(e.target);draw()};
$('#pose').onchange=e=>{action=e.target.value;phase=0;actionState(true);draw()};
$('#explode').oninput=e=>{slice=+e.target.value;autoRange(e.target);draw()};
view.refresh=draw;view.user=()=>spinState(false);tools(view,'.pins',()=>viewAngle(cam));
view.c.ondblclick=()=>viewAngle(cam);
let prev=0;tick(view.c,t=>{
 let dt=Math.max(0,Math.min(.11,(t-prev)*.001));if(dt<.03)return;
 prev=t;if(!playing&&!spin)return;
 if(spin)view.opts.yaw=(view.opts.yaw+dt*18)%360;
 if(playing){
   let duration={clip:10,step:1.95,idle:5.7}[action]||4;
   phase=(phase+dt/duration)%1;autoRange($('#actPos'),phase)
 }
 draw()
});
filter();select('#layers button',inspect);choose(byId[param().id]?param().id:'M');
view.setup().then(()=>{meta();draw()}).catch(()=>toast('本机无法开启实时三维，请查看静帧。'));
redraw(draw,view.c);redraw(point,$('#map'));
window.addEventListener('hashchange',()=>choose(param().id));
window.Atlas={view,draw,choose,viewAngle,get key(){return key},get pose(){return phase},get filtered(){return filtered}};
})();
