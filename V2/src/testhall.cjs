const {chromium}=require("playwright"),{pathToFileURL}=require("url"),path=require('path');
const folder=path.resolve(__dirname,"../../.build/v2/");
(async()=>{
const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run','--enable-unsafe-swiftshader']});
try{
const p=await b.newPage({viewport:{width:960,height:577},offline:true});
p.on('pageerror',e=>console.log("ERR",e.message));p.on('console',e=>console.log("JS",e.text().slice(0,400)));
await p.goto(pathToFileURL(path.join(folder,'hall.html')).toString());
await p.waitForFunction(()=>window.R!==undefined,{},{timeout:40000});

let id=51;
let views=[{id:'G',anim:['step',.34]},{id:'G',anim:['seat',1]},{t:800,yaw:0,elev:65,zoom:1.3},{t:289,p:'P2'},{t:553,p:'P2'},{t:742,p:'P2'},{t:1152,p:'P1'},{t:1604,p:'P2'},{t:1604,p:'P4',lane:'B'},{t:2069,p:'P1'},{t:2473,p:'P3'},{t:3078,p:'P4'},{t:3553,p:'P1'},{t:3888,p:'P1'},{t:1604,p:'P3',edge:true,map:true,sight:3},{t:511,p:'P1',edge:false,map:true},{t:450,p:'P4',map:false,elev:39,center:[8,1.5,1.32],zoom:3.46},{t:398,p:'P5'},{t:150,p:'P1'}, {t:2171,p:'P5'}];
for(let v of views){
let result=await p.evaluate(o=>R(o),v);console.log(id,...result);await p.screenshot({path:path.join(folder,'check','gl'+id+'.png')});id++;
}
}finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
