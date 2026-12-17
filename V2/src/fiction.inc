<!doctype html>
<html lang="zh-CN" data-mode="ab"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#202a29">
<title>十二号站　　玩家故事　/　第二版</title>
<style>
:root{--night:#172220;--bg:#f5f0e3;--ink:#222820;--mute:#6c6b5d;--line:#c8c5b4;--accent:#933420;--blue:#296558;--sun:#ffa788;--side:clamp(292px,27.6vw,472px);--height:66px;--type:19px;--mono:"SFMono-Regular",Consolas,"Liberation Mono",monospace;--novel:"Songti SC","Noto Serif CJK SC","Source Han Serif SC",STSong,"SimSun",Georgia,serif}
:root.dark{--bg:#202622;--line:#454f44;--ink:#e5e1d1;--mute:#b1b3a3;--accent:#ff9979;--blue:#7bcebf;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
button{font:inherit;background:none;border:0;color:inherit;cursor:pointer;padding:0}
:focus-visible{outline:2px solid currentColor;outline-offset:3px}
a,button,select{touch-action:manipulation}
svg{vertical-align:middle;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
:root.dark .nightkey{background:var(--line);color:var(--ink)}
aside{position:fixed;inset:0 auto 0 0;width:var(--side);overflow-y:auto;display:flex;flex-direction:column;justify-content:flex-start;background:var(--night);scrollbar-width:thin;color:#e8e5d5;z-index:3}
aside .head{height:var(--height);padding:0 10%;display:flex;align-items:center;justify-content:space-between;flex:none}
.head b{font-family:var(--novel);letter-spacing:.15em;font-size:18px}
.head small{font:11px var(--mono);color:#bdd1c3;letter-spacing:.1em}
.stills{display:grid;position:relative;overflow:hidden;isolation:isolate;margin:0;flex:none;aspect-ratio:16/9;background:#060d0b}
.stills img{grid-area:1/1;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .42s ease}
.stills img.active{opacity:1}
.stills.halves img[data-still="4a"]{clip-path:inset(0 50.5% 0 0)}
.stills.halves img[data-still="4b"]{clip-path:inset(0 0 0 50.5%)}
figcaption{position:absolute;inset:auto 0 0;display:flex;justify-content:space-between;background:linear-gradient(transparent,#080f0fd1);color:#f1ece1;padding:2.5rem 10% 12px;font:11px var(--mono);letter-spacing:.15em}
figcaption i{align-self:center;display:block;width:38%;height:4px;background:repeating-linear-gradient(90deg,#f4edda8c 0,#f4edda8c 3px,transparent 3px,transparent 9px)}
ol,nav{margin:0;padding:0}
nav{flex:1;padding:clamp(15px,3vh,44px) 9% 0}
nav a{position:relative;display:flex;gap:min(6%,24px);align-items:center;border-bottom:1px solid #ffffff11;min-height:42px;height:clamp(42px,5.5vh,74px);color:#c5d0c4;font-size:14px}
nav a time{color:#98aba1;font:12px var(--mono);margin-left:4px}
nav a i{margin-left:auto;width:6px;height:6px;border:1px solid #61756b;transform:rotate(45deg);margin-right:4px}
nav a:hover,nav a[aria-current],nav a[aria-current] time{color:var(--sun)}
nav a[aria-current] i{background:var(--sun);border-color:transparent}
aside .end{padding:24px 10%;font:11px var(--mono);letter-spacing:.11em;color:#9ab4a5;display:flex;gap:6px;justify-content:space-between}
article{margin-left:var(--side);min-height:100vh}
.bar{background:var(--bg);position:sticky;top:0;z-index:4;display:flex;align-items:center;gap:10px;height:var(--height);padding:0 clamp(24px,4.7vw,120px);border-bottom:1px solid var(--line)}
.bar:after{content:"";position:absolute;bottom:-1px;height:2px;inset-inline:0;background:var(--accent);transform:scaleX(var(--progress,0));transform-origin:left}
.bar .reader{font-size:13px;color:var(--mute);font-weight:500}
.bar .fit{display:flex;align-items:center;margin-left:auto;gap:12px;white-space:nowrap}
.fit button{padding:5px;min-width:34px;height:36px;border:1px solid transparent;border-radius:2px;font-family:var(--novel);font-weight:600;font-size:17px}
.fit button:disabled{opacity:.32;cursor:default}
.fit button:not(:disabled):hover,.fit button[aria-pressed="true"]{border-color:var(--line);color:var(--accent)}
.fit .split{display:block;width:1px;background:var(--line);height:15px;margin:0 4px}
.fit .sign{font-weight:400;display:inline-block;font-size:12px;margin-left:1px}
.fit a{font-size:13px;color:var(--accent);padding-block:8px}
.bar .pages{display:none}
.tome{padding:0 clamp(30px,6.8vw,164px);width:min(1510px,100%);margin:auto}
.title{padding-top:clamp(47px,7vh,120px);margin:0 auto 32px;max-width:40.5em;font-size:var(--type);position:relative}
.title .meta{font:12px var(--mono);letter-spacing:.09em;color:var(--accent)}
h1,h2,h3{font-family:var(--novel);margin:0;font-weight:600;letter-spacing:.065em;text-wrap:balance}
h1{font-size:clamp(42px,5.3vw,84px);line-height:1.4;margin:.11em 0 .16em}
.title .dek{display:flex;gap:12px;font-size:14px;color:var(--mute)}
.title .dek span+span{border-left:1px solid var(--line);padding-left:12px}
.folio{position:absolute;bottom:14px;right:6px;display:flex;gap:5px;align-items:flex-end}
.folio i{background:var(--line);display:block;height:13px;width:4px}
.folio i:nth-child(1){height:28px}
.folio i:nth-child(2){height:21px}
.folio i:nth-child(3){height:25px;background:var(--accent)}
.folio i:nth-child(5){height:16px}
.chapter,footer{margin:0 auto;max-width:40.5em;font-size:var(--type);padding:33px 0 clamp(37px,6.4vh,92px);border-top:1px solid var(--line);scroll-margin-top:calc(var(--height) + 18px);outline:0}
.chapter .period{display:flex;align-items:center;gap:16px;font:13px var(--mono);color:var(--mute)}
.period span{color:var(--accent);font-weight:650;letter-spacing:.03em}
.period span:after{content:"";display:inline-block;width:12px;height:1px;margin-left:14px;background:currentColor;transform:translateY(-.3em)}
h2{font-size:clamp(27px,1.52em,43px);margin:.42em 0 .86em}
.chapter p{font:400 1em/2.02 var(--novel);letter-spacing:.018em;margin:0 0 1.04em;overflow-wrap:anywhere;line-break:strict;orphans:2;widows:2}
.chapter p:last-child{margin-bottom:0}
.chooser{display:inline-flex;border:1px solid var(--line);border-radius:3px;color:var(--mute);margin-bottom:2em}
.chooser button{font-size:14px;min-height:42px;padding:8px 18px}
.chooser [aria-pressed=true]{background:var(--ink);color:var(--bg)}
.chooser button:hover{box-shadow:inset 0 -2px var(--accent)}
.route{--track:var(--accent)}
.route[data-lane=b]{--track:var(--blue)}
.route h3{color:var(--track);display:flex;align-items:center;gap:.8em;font-size:1.16em;letter-spacing:.015em;margin:0 0 1.1em}
.route b{font:600 15px/29px var(--mono);display:inline-block;width:28px;text-align:center;border-radius:1px;color:var(--bg);background:var(--track)}
.pairpoint~.pairpoint{margin-top:1.15em}
[data-mode="a"] [data-lane="b"],[data-mode="b"] [data-lane="a"],[data-mode="ab"] #other{display:none}
[data-mode="ab"] .tracks .route+.route{border-top:1px dashed var(--line);margin-top:2.1em;padding-top:2em}
[data-mode="ab"] .switch{justify-content:flex-end}
.switch,footer{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:15px;font-size:14px;color:var(--accent)}
.switch{margin-top:2.3em}
footer{padding:48px 0 21vh;max-width:calc(var(--type)*40.5);gap:22px}
footer .seal{width:100%;font:12px var(--mono);color:var(--mute);letter-spacing:.18em;display:flex;justify-content:space-between}
footer button{padding-block:8px}
.raw{color:var(--mute);font:12px var(--mono)}
@media(min-width:1320px){
 [data-mode="ab"] .fork{max-width:none}
 [data-mode="ab"] .tracks{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:clamp(52px,4.2vw,93px)}
 [data-mode="ab"] .tracks .route+.route{margin-top:0;padding-top:0;border:0}
 [data-mode="ab"] .route{display:grid;grid-row:span 4;grid-template-rows:subgrid}
 [data-mode="ab"] .pairpoint{font-size:.953em}
 [data-mode="ab"] .pairpoint~.pairpoint{margin-top:1.52em;padding-top:1.3em;border-top:1px dotted var(--line)}
}
@media(max-height:765px) and (min-width:901px){
 aside nav{padding-top:9px}nav a{min-height:33px;height:5.3vh;font-size:13px}
 .stills{aspect-ratio:2.2}aside .end{padding-block:14px}
}
@media(max-width:900px){
 :root{--side:0px;--height:58px;--type:17.5px}
 body{padding-top:var(--height)}
 aside{width:100%;position:relative;display:block;overflow:visible}
 aside .head,nav,aside .end{display:none}
 .bar{position:fixed;inset:0 0 auto;padding:0 5.4vw;gap:0}
 .bar .reader,.bar .fit a,.bar .fit .split{display:none}
 .bar .fit{gap:4px}
 .bar .pages{display:flex;position:relative;max-width:59%;gap:10px;align-items:center;color:var(--ink);font-size:14px;white-space:nowrap}
 .bar .pages span{overflow:hidden;text-overflow:ellipsis}
 select{appearance:none;position:absolute;opacity:.001;inset:0;height:100%;width:100%;font-size:16px}
 .stills{aspect-ratio:2.85}
 figcaption{padding-inline:6vw}
 .tome{padding-inline:6.1vw}
 .title{padding-top:35px;margin-bottom:26px}
 .title .dek{gap:9px;font-size:13px}
 .title .dek span+span{padding-left:9px}
 .folio{right:0}.folio i{width:3px}
 .chapter{padding:29px 0 36px}
 .chooser{width:100%;margin-bottom:1.7em}
 .chooser button{font-size:14px;min-height:42px;flex:1;padding-inline:4px}
 .chapter p{letter-spacing:.002em;line-height:1.95}
 footer{padding:35px 0 15vh}
}
@media(max-width:362px){
 .bar .pages{font-size:13px;gap:4px}
 .bar .fit{gap:0}.fit button{min-width:30px}
 .folio{display:none}
}
@media(prefers-reduced-motion:reduce){.stills img{transition:none}}
@media print{
 aside,.bar,.chooser,.switch,footer{display:none}
 :root,:root.dark{--bg:white;--ink:black;--line:#777;--type:12pt}
 .tome,body,.title,article{padding:0;margin:0}
 .chapter{max-width:none;padding:1.4em 0 1.2em}
 .chapter header,.chapter h3{break-after:avoid}
 .chapter p{line-height:1.65}
 .chapter .tracks{display:block!important}
}
</style></head>
<body>
<aside>
<div class="head"><b>十二号站</b><small>СТАНЦИЯ　12</small></div>
<figure class="stills">@@PICTURES@@<figcaption><span>2000.04.18</span><i></i></figcaption></figure>
<nav aria-label="故事章节">@@MENU@@</nav>
<div class="end"><span>КАДР　<span id="page">01</span></span><span>09　/　70 MIN</span></div>
</aside>
<article>
<div class="bar"><span class="reader">十二号站　 /　 玩家故事</span>
<label class="pages"><span id="headTitle">章节</span><svg viewBox="0 0 20 20" width="17" height="17" aria-hidden="true"><path d="m5 8 5 5 5-5"/></svg>
<select id="pageTo" aria-label="故事章节">@@SELECT@@</select></label>
<div class="fit">
<a href="#p04" data-page="4">两条线　↘</a><span class="split"></span>
<button title="缩小正文" aria-label="缩小正文" id="sm">字<span class="sign">−</span></button>
<button title="放大正文" aria-label="放大正文" id="lg">字<span class="sign">+</span></button>
<button title="切换夜读" aria-label="夜读" class="nightkey" aria-pressed="false"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14a9 9 0 0 1-10.6-11 9.1 9.1 0 1 0 10.6 11Z"/></svg></button>
</div></div>
<div class="tome"><div class="title"><div class="meta">18 APR 2000　/　02</div><h1>十二号站</h1>
<div class="dek"><span>咸海东岸</span><span>大学生视角</span><span>完整故事</span></div>
<span class="folio" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span></div>
@@CHAPTERS@@
<footer><div class="seal"><span>70:00</span><span>十二号站　 /　 终</span></div>
<button id="rewatch">再读一次两条线</button><a href="#p01" data-page="1">回到开头　↑</a></footer>
</div></article>
<script>
(()=>{
 'use strict';
 const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
 const body=document.documentElement,chapters=all('.chapter'),links=all('nav a'),select=$('#pageTo'),imgs=all('[data-still]');
 const initial=location.hash.match(/^#p0([1-9])(?:-(a|b|ab))?$/);
 let route=initial?.[2]||'ab',page=0,job=0;
 let scale=parseFloat(getComputedStyle($('.chapter')).fontSize);
 const index=k=>String(k).padStart(2,'0');
 function show(k){
    let changed=page!==k;
    page=k;let key=index(k);
    let label=k===4?'4'+route:String(k);
    $('.stills').classList.toggle('halves',label==='4ab');
    for(let img of imgs){
      let s=img.dataset.still,shown=label===s||label==='4ab'&&s.startsWith('4');
      img.classList.toggle('active',shown);img.setAttribute('aria-hidden',!shown)
    }
    for(const a of links)if(+a.dataset.page===k)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');
    $('#page').textContent=key;select.value=k;$('#headTitle').textContent=select.selectedOptions[0].textContent;
    const val='#p'+key+'-'+route;
    if((changed||page===4)&&location.hash!==val)try{history.replaceState(null,'',val)}catch{}
    const current=links[k-1],side=$('aside');
    if(changed&&innerWidth>900&&side.scrollHeight>innerHeight){
       let y=current.getBoundingClientRect();
       if(y.bottom>=innerHeight-6||y.top<12)side.scrollTop+=y.top-innerHeight*.52
    }
 }
 function adjust(){
   job=0;
   let total=Math.max(1,document.body.scrollHeight-innerHeight);
   body.style.setProperty('--progress',Math.min(1,Math.max(0,scrollY/total)));
   let k=1;
   for(let j=0;j<chapters.length;j++)if(chapters[j].getBoundingClientRect().top<=Math.max(98,innerHeight*.34))k=j+1;
   if(total-scrollY<5)k=9;if(k!==page)show(k)
 }
 function defer(){job??=0;if(!job)job=requestAnimationFrame(adjust)}
 function open(k,focus=true){
    if(k===1)scrollTo(0,0);else chapters[k-1].scrollIntoView({block:'start'});
    if(focus)chapters[k-1].focus({preventScroll:true});
    show(k);defer()
 }
 function setRoute(r,land){
    route=r;body.dataset.mode=r;
    for(const a of all('[data-go]'))a.setAttribute('aria-pressed',a.dataset.go===r);
    $('#other').textContent=r==='a'?'去读 B 路  ↗':'去读 A 路  ↗';
    if(land)open(4);
 }
 function resize(x){
    const focus=all('p').find(p=>p.offsetHeight>0&&p.getBoundingClientRect().bottom>95);
    let y=focus?.getBoundingClientRect().top;
    scale=Math.min(26,Math.max(15,scale+x));body.style.setProperty('--type',scale+'px');
    $('#lg').disabled=scale>=26;$('#sm').disabled=scale<=15;
    if(focus&&scrollY>30)scrollBy(0,focus.getBoundingClientRect().top-y);
    defer()
 }
 $('#sm').onclick=()=>resize(-1.5);$('#lg').onclick=()=>resize(1.5);
 $('.nightkey').onclick=e=>e.currentTarget.setAttribute('aria-pressed',body.classList.toggle('dark'));
 for(const a of all('[data-page]'))a.onclick=e=>{e.preventDefault();open(+a.dataset.page)};
 for(const a of all('[data-go]'))a.onclick=()=>setRoute(a.dataset.go,true);
 $('#other').onclick=()=>setRoute(route==='a'?'b':'a',true);
 $('#rewatch').onclick=()=>setRoute('ab',true);
 select.onchange=()=>open(+select.value,false);
 window.addEventListener('scroll',defer,{passive:true});window.addEventListener('resize',defer);
 setRoute(route,false);show(initial?+initial[1]:1);
 if(initial)open(+initial[1],false);
 defer()
})();
</script>
</body></html>
