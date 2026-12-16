"""Small self-contained chapter navigator for an offline partner meeting."""
from reelplan import *
import subprocess as sp
from html import escape
def issue():
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-ss','4.16','-i',str(WORK/'media/pre.mp4'),'-frames:v','1','-q:v','2',str(DEST/'封面.jpg')],check=True)
    items=[]
    for i,(at,title,line)in enumerate(CHAPTERS):
        items.append(f'<button type="button" data-start="{at}" data-note="{escape(line,quote=True)}" aria-current="{"true" if not i else "false"}"><time>{mm(at)}</time><span>{escape(title)}</span><i></i></button>')
    html='''<!doctype html>
<html lang="zh-Hans">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>十二号站　｜　合作伙伴介绍</title>
<style>
*{box-sizing:border-box}html{background:#081112;color-scheme:dark}
body{margin:0;background:radial-gradient(71% 70% at 75% 14%,#14272873,transparent),#081112;color:#f4efdf;font:16px/1.55 "PingFang SC","Microsoft YaHei",sans-serif;min-height:100vh}
body{--orange:#ff7449;--mint:#a9d9c9;--grey:#9eafad;--line:#2a3b39;--mono:ui-monospace,"SFMono-Regular",Consolas,monospace}
main,header{width:min(94vw,1840px);margin:auto}
header{height:clamp(70px,11vh,120px);display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line)}
h1{margin:0;font-size:clamp(18px,1.5vw,26px);font-weight:600;letter-spacing:.08em;display:flex;align-items:center;gap:18px}
h1 b{color:var(--orange);font:900 38px/.9 Arial,sans-serif;letter-spacing:-.1em;transform:skew(-8deg);margin-right:4px;clip-path:polygon(0 0,100% 0,100% 56%,0 56%,0 61%,100% 61%,100% 100%,0 100%)}
h1 em{color:var(--grey);font:500 14px var(--mono);letter-spacing:.11em}
.kind{letter-spacing:.1em;color:#c5d1ca;font-size:14px}.kind span{padding-left:22px;color:#ee986f}
main{padding-top:3.8vh;display:grid;grid-template-columns:minmax(0,1fr) clamp(300px,23vw,420px);gap:2.5vw;align-items:start;padding-bottom:30px}
video{display:block;width:100%;aspect-ratio:16/9;background:#000;outline:1px solid #263b38;max-height:67vh;object-fit:contain}
nav{display:flex;flex-direction:column;min-height:0;height:calc(min((94vw - clamp(300px,23vw,420px) - 2.5vw)*.5625,67vh) + 116px);border-top:2px solid #a4c2b6;border-bottom:1px solid var(--line)}
nav h2{font-weight:500;font-size:19px;letter-spacing:.08em;display:flex;justify-content:space-between;align-items:center;margin:0;padding:16px 13px}
nav h2 span{font:14px var(--mono);color:var(--mint)}
#chapters{overflow-y:auto;scrollbar-width:thin;scrollbar-color:#3a5250 #0a1414;overscroll-behavior:contain}
button{color:#e5e8dc;width:100%;display:flex;align-items:center;gap:1.1em;font:inherit;font-size:clamp(15px,1.05vw,19px);background:none;border:0;cursor:pointer;text-align:left;border-top:1px solid var(--line);padding:13px 16px;position:relative}
button time{font:14px var(--mono);color:var(--grey);font-variant-numeric:tabular-nums}
button:hover{background:#182929}
button[aria-current=true]{background:#213c3a;color:#fff9ec;box-shadow:inset 3px 0 var(--orange)}
button[aria-current=true] time{color:#ff986c}button[aria-current=true] i{margin-left:auto;border-left:8px solid var(--orange);border-block:5px solid transparent}
button:focus-visible{outline:2px solid var(--mint);outline-offset:-3px}
.info{display:flex;gap:24px;align-items:baseline;margin-top:26px}
.info small{font:600 17px var(--mono);color:var(--orange);white-space:nowrap}
h2{margin:0;font-weight:550;font-size:clamp(20px,1.6vw,30px);letter-spacing:.05em}
p{margin:6px 0 0;color:#adc2bb;font-size:clamp(15px,1.04vw,19px)}
a{color:var(--mint)}
@media(max-width:965px),(orientation:portrait){header,main{width:94vw} header{height:70px}h1{gap:12px}h1 em{display:none}h1 b{font-size:31px}.kind{font-size:12px}.kind span{padding-left:9px}main{display:block;padding-top:16px}.info{margin:17px 3px 22px;gap:14px}.info small{font-size:14px}section{position:sticky;top:0;background:#081112;z-index:2;padding-bottom:1px}nav{height:auto}nav h2{font-size:17px}#chapters{max-height:49vh}button{padding:14px 10px}}
@media(max-width:540px){.kind{font-size:0}.kind span{font-size:13px}h1{font-size:17px}.info{margin-bottom:16px}p{font-size:13px}#chapters{max-height:44vh}}
</style></head>
<body>
<header><h1><b>12</b>十二号站 <em>СТАНЦИЯ 12</em></h1><div class="kind">合作伙伴介绍<span>含完整剧透</span></div></header>
<main>
<section aria-label="影片播放">
<video controls preload="metadata" playsinline poster="封面.jpg" src="@SEND@">请直接打开同目录中的 MP4。</video>
<div class="info"><small id="page">01 / 19</small><div><h2 id="title">主题与交付概览</h2><p id="hint"></p></div></div>
</section>
<nav aria-label="选择章节"><h2>选择章节<span id="timer">00:00 / 06:00</span></h2><div id="chapters">
@ROWS@
</div></nav>
</main>
<script>
const by=s=>document.querySelector(s),film=by('video'),list=by('#chapters'),items=Array.from(list.children);
const pad=s=>String(Math.floor(s)).padStart(2,'0'),fmt=t=>pad(t/60)+':'+pad(t%60);
let last=-1;
function display(){
 const t=film.currentTime;
 by('#timer').textContent=fmt(t)+' / 06:00';
 let i=items.reduce((a,b,k)=>t+.003>=Number(b.dataset.start)?k:a,0);
 if(i===last)return;
 const el=items[i];last=i;
 items.forEach((b,j)=>b.setAttribute('aria-current',String(i===j)));
 by('#page').textContent=pad(i+1)+' / 19';by('#title').textContent=el.querySelector('span').textContent;by('#hint').textContent=el.dataset.note;
 const c=list.getBoundingClientRect(),d=el.getBoundingClientRect();
 if(d.top<c.top||d.bottom>c.bottom)list.scrollTop+=d.top-c.top-(c.height-d.height)/2;
}
for(const row of items)row.addEventListener('click',()=>{film.currentTime=Number(row.dataset.start);display();film.play().catch(()=>{})});
for(const e of ['timeupdate','seeking','loadedmetadata','ended'])film.addEventListener(e,display);
film.addEventListener('error',()=>{by('#hint').textContent='请把分享版 MP4 和放映页保存在同一目录，或直接用播放器打开视频。'});
display()
</script></body></html>
'''
    (DEST/'index.html').write_text(html.replace('@SEND@',SEND.name).replace('@ROWS@','\n'.join(items)))
if __name__=='__main__':issue()
