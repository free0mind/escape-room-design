(() => {
'use strict';
const {h,R,here,$,all,esc,logo,icon,pad,unit,toast,playback,shref,openModal,closeModal,autoRange,playIcon}=S;
const pages={
 'index':['','概览','制作档案','DOSSIER'],
 '全场联排':['02_时间轴/','联排','全场联排','REHEARSAL'],
 '走位检查':['03_CAD/','走位','走位检查','SIGHTLINES'],
 '三维图鉴':['04_Blender/','图鉴','三维图鉴','CATALOGUE'],
 '机电推演':['05_机电/','机电','机电推演','MECHANISMS'],
 '听排与录制':['06_素材/','声音','听排与录制','AUDIO'],
 '两版对照':['08_预演/','预演','两版对照','SCREENING']
};
const current=document.body.dataset.view,addr=k=>here+pages[k][0]+k+'.html';
if($('#head')){
 let w=pages[current];
 $('#head').innerHTML=logo()+'<b class="barTitle">'+w[2]+'</b><span class="eyebrow">'+w[3]+'   /   02</span><nav>'+Object.entries(pages).map(([k,v])=>`<a href="${addr(k)}" class="${k===current?'active':''}">${v[1]}</a>`).join('')+`<a href="${addr('index')}#files">目录 ${icon('arrow')}</a></nav><select class="navSelect" aria-label="跳转页面">${Object.entries(pages).map(([k,v])=>`<option ${k===current?'selected':''} value="${addr(k)}">${v[2]}</option>`).join('')}<option value="${addr('index')}#files">文件目录</option></select>`;
 $('#head').classList.add('navrow','page');
 $('.navSelect').onchange=e=>location.href=e.target.value
}
if($('#foot'))$('#foot').innerHTML=`<div class="page"><div><span class="micro">STATION 12   ·   SECOND EDITION   /   FREE0MIND</span><p class="note">虚构故事与数字预演。图纸、机电原理和演出数据用于创意评审，施工及载人运行须另行专业设计与验收。</p></div><a class="tx" href="${addr('index')}#files">${icon('list')} 文件目录</a><button class="tx top">回到顶部 ↑</button></div>`;
$('.top')?.addEventListener('click',()=>window.scrollTo({top:0,behavior:'smooth'}));
const full='09_介绍片/十二号站_完整介绍.mp4',trailer='07_海报/十二号站_先导片.mp4',rack=id=>'05_机电/机电演示_'+id+'.mp4';
const shortcuts={tour:['04_Blender/空场摄影_60秒.mp4','布景勘看   /   十二个镜头','01:00   ·   空场工作光，风机和卷盘均由模型带动。'],full:[full,'十二号站   /   完整介绍','03:00   ·   含剧透   ·   画面以工作光为主，实景压光另看两版对照。'],trailer:[trailer,'十二号站   /   先导片','00:30   ·   竖屏，无结局剧透'],gallery:['04_Blender/展示摄影_29秒.mp4','模型摄影','掀顶总装    /    人物    /    证物桌']};
for(let k of ['T1','T2'])shortcuts[k]=[rack(k),k+'   /   机构分解','20 秒模型运动。移除罩壳仅供观看传动关系。'];
let paths=window.Vault||[],allfiles=new Map(paths);
function file(p){return here+p.split('/').map(v=>encodeURIComponent(v)).join('/')}
function play(k){
 if(!shortcuts[k])return;
 let [path,name,text]=shortcuts[k];
 if(!allfiles.has(path))return toast('此文件在制作中或不在当前资料包。');
 document.dispatchEvent(new CustomEvent('movie:open'));
 return playback(file(path),name,{text})
}
document.addEventListener('click',e=>{
 const m=e.target.closest('[data-movie]');if(m)play(m.dataset.movie);
 const f=e.target.closest('[data-src-full]');
 if(f){
   let x=document.querySelector(f.dataset.srcFull);
   if(document.fullscreenElement)document.exitFullscreen?.();else if(x.requestFullscreen)x.requestFullscreen().catch(()=>toast('浏览器不支持此全屏模式。'));else toast('请用浏览器的全屏按钮。')
 }
});
function tools(view,host,reset){
 const el=typeof host==='string'?$(host):host;
 el.innerHTML=['plus','minus','repeat'].map((v,i)=>`<button class="icon" data-use="${v}" title="${['放大','缩小','复位'][i]}" aria-label="${['放大','缩小','复位'][i]}">${icon(v)}</button>`).join('');
 el.addEventListener('click',e=>{
    let k=e.target.closest('[data-use]')?.dataset.use;if(!k)return;
    view.user?.('key');if(k==='repeat'){if(reset)reset();else view.reset()}else view.zoom(k==='plus'?1.2:1/1.2);
 })
}
function modalPic(items,k=0,opts={}){
 let d=$('#lightbox');
 if(!d){
   d=document.createElement('dialog');d.id='lightbox';document.body.append(d);
   d.innerHTML=`<div class="movieBar"><b></b><a target="_blank" rel="noopener">原图 ${icon('arrow')}</a><button aria-label="上一张" class="icon">${icon('left')}</button><button aria-label="下一张" class="icon">${icon('right')}</button><button class="icon" aria-label="关闭">${icon('close')}</button></div><img><div class="help"></div>`;
   d.onclose=()=>{if(!$('dialog[open]'))document.documentElement.style.overflow=''}
 }
 const b=all('button',d);
 const draw=()=>{
   let a=items[k];$('img',d).src=here+a.src;$('img',d).alt=a.title;$('a',d).href=here+a.src;
   $('.help',d).textContent=a.note||'';$('b',d).textContent=pad(k+1)+'   /   '+pad(items.length)+'    '+a.title;
   b[0].hidden=b[1].hidden=items.length<2;
 };
 function turn(n){k=(k+n+items.length)%items.length;draw()}
 b[0].onclick=()=>turn(-1);b[1].onclick=()=>turn(1);b[2].onclick=()=>closeModal(d);
 d.onkeydown=e=>{if(e.key==='ArrowLeft')turn(-1);if(e.key==='ArrowRight')turn(1)};
 draw();openModal(d);
}
function redraw(draw,...elements){
 let pending;const resize=()=>{if(!pending)pending=requestAnimationFrame(()=>{pending=null;draw()})};
 const ro=new ResizeObserver(resize);
 for(let e of elements)if(e)ro.observe(e);
 return ro
}
function homeCode(s){return (''+s).toLowerCase().replace(/[\s_-]+/g,'')}
function folderLink(s){return addr('index')+'#files='+encodeURIComponent(s)}
Object.assign(S,{pages,addr,paths,allfiles,file,play,shortcuts,tools,modalPic,redraw,homeCode,folderLink});
})();
S.pointers=function(el,result,pos,opts={}){
 if(!result)return;
 let p=el.parentNode,q=p.querySelector('.castPoints');
 if(!q){q=document.createElement('div');q.className='castPoints';p.appendChild(q)}
 q.hidden=!!opts.hide;if(q.hidden)return;
 const m=result.projection;
 const xy=(x,y,z)=>{
  const d=m[3]*x+m[7]*y+m[11]*z+m[15];
  return [(1+(m[0]*x+m[4]*y+m[8]*z+m[12])/d)*50,(1-(m[1]*x+m[5]*y+m[9]*z+m[13])/d)*50]
 };
 const tags=[];
 for(let [k,v] of Object.entries(pos)){
   let guest=k[0]==='P';if(opts.actors&&guest)continue;
   const [x,y]=xy(v[0],v[1],k==='M'?2.48:guest?1.52:k==='U'?.92:1.7);
   if(x<0||x>100||y<0||y>100)continue;
   let t=guest&&opts.tiny?'':guest&&opts.numbers?k.slice(1):opts.words&&!guest?S.who(k):k;
   tags.push(`<i class="${t?guest&&opts.numbers?'student':'':'spot'}" style="--c:${S.hue(k)};left:${x.toFixed(2)}%;top:${y.toFixed(2)}%">${t}</i>`)
 }
 q.innerHTML=tags.join('');
};
