const {chromium}=require("playwright"),{pathToFileURL}=require("url"),path=require('path');
const folder=path.resolve(__dirname,"../../.build/v2/");
const fs=require('fs');
fs.mkdirSync(path.join(folder,'check'),{recursive:true});
fs.copyFileSync(path.join(__dirname,'house.inc'),path.join(folder,'hall.html'));
(async()=>{
const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run','--enable-unsafe-swiftshader']});
try{
const p=await b.newPage({viewport:{width:960,height:577},offline:true});
p.on('pageerror',e=>console.log("ERR",e.message));p.on('console',e=>console.log("JS",e.text().slice(0,400)));
await p.goto(pathToFileURL(path.join(folder,'hall.html')).toString());
await p.waitForFunction(()=>window.R!==undefined,{},{timeout:40000});


let id=+process.argv[2]||150;
let views=await p.evaluate(()=>S.h.plot.view.flatMap(([ts],i)=>S.h.plot.team[7].filter(j=>(i!==2||j<=3)&&(i!==3||j>3)).map(j=>({p:'P'+j,t:S.seconds(ts),lane:j<=3?'A':'B'}))));
if(process.argv.includes('last'))views=views.slice(-14);
for(let v of views){
let result=await p.evaluate(o=>R(o),v);console.log(id,...result);await p.screenshot({type:'jpeg',quality:91,path:path.join(folder,'check','gl'+id+'.jpg')});id++;
}
}finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
