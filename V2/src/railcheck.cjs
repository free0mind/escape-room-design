const {chromium}=require('playwright'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run']});
try{const p=await b.newPage({viewport:{width:1632,height:984},offline:true})
await p.goto(pathToFileURL(path.resolve('V2/deliverables/02_时间轴/70分钟流程图.svg')).href)
const ids=['Q-0000','A-1930','B-2638','F-3600','F-6934']
let info=await p.evaluate(async()=>{await document.fonts.ready;return{n:document.querySelectorAll('a').length,s:document.documentElement.getBoundingClientRect().height}})
console.log(info);if(info.n!==186)throw Error('nodes');
for(const id of ids){
const y=await p.evaluate(id=>{let t=document.getElementById(id).getBoundingClientRect().y+scrollY;window.scrollTo(0,id==='Q-0000'?0:t-300);return t},id)
console.log(id,y)
await p.screenshot({path:path.resolve('.build/v2/check/rail-'+id+'.png')})
}
}finally{await b.close()}})()
