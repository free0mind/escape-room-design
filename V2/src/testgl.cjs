const {chromium}=require("playwright"),{pathToFileURL}=require("url"),path=require('path');
const folder=path.resolve(__dirname,"../../.build/v2/");
(async()=>{
const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run','--enable-unsafe-swiftshader']});
try{
const p=await b.newPage({viewport:{width:1024,height:683},offline:true});
p.on('pageerror',e=>console.log("ERR",e.message));p.on('console',e=>console.log("JS",e.text().slice(0,400)));
await p.goto(pathToFileURL(path.join(folder,'engine.html')).toString());
await p.waitForFunction(()=>window.R!==undefined,{},{timeout:40000});
let id=process.argv.includes('--small')?31:process.argv.includes('--unit')?21:0;
const views=[{yaw:-26,elev:56},{id:'C03',yaw:170,elev:17},{id:'M'},{scene:'B'},{id:'L'},{cut:7,time:6.6,player:true},{id:'T1a',elev:5,open:true,explode:.8,cut:2,time:3.2},{cut:1,time:7.1,player:true},{scene:'H'},{cut:3,time:5,player:true},{scene:'E'},{scene:'X'}, {id:'J2',cut:8,time:5.4}, {cut:4,time:6.7,player:true},{cut:6,time:3.4,player:true}];
for(let v of (id===31?['Y04','Y03','Y11','Y25','Y12','Y14','Y21','Y28','Z01','Z04','Z05','Z07','Z09','Z11','Z16','Z17','Z20','Z21','Z23','Z24'].map(id=>({id})):id?[
    {id:'DKT1',unit:89,yaw:163,elev:18,zoom:1.14},
    {id:'DKT2',unit:244,yaw:234,elev:14,center:[7.21,5.06,.164],dist:.862},
    {id:'DKT1',unit:255,yaw:175,elev:7,center:[7.5,5,.211],zoom:1.32},
    {id:'DKT2',unit:295,guard:true,yaw:161,elev:16,zoom:1.27,center:[7.5,5,.49]},
    {yaw:-26,elev:56}
]:views)){
let result=await p.evaluate(o=>R(o),v);console.log(id,...result);await p.screenshot({path:path.join(folder,'check','gl'+id+'.png')});id++;
}
}finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
