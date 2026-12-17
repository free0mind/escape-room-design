/** Build in an isolated directory with the bundled @oai/artifact-tool packages.
 * Run at the repository root. Inputs are the published playbook, mechanical
 * windows, and three fully expanded JSON versions of the same performance.
 */
import fs from "node:fs/promises";
import path from "node:path";
import assert from "node:assert/strict";
import {Workbook,SpreadsheetFile,FileBlob} from "@oai/artifact-tool";
const root=path.resolve("V2/deliverables"), now=path.join(root,"02_时间轴");
const dir=path.resolve(".build/v2/xlsx"),out=path.join(dir,"outputs",process.env.ST12_XLSX_FOLDER||"second-edition");
await fs.mkdir(out,{recursive:true});
const load=async f=>JSON.parse(await fs.readFile(path.resolve(now,f),"utf8"));
const project=await load('show.json'),slots=(await load('../05_机电/逻辑接口.json')).windows,markers=(await load("走位/轨迹.json")).paths;
const editions={};
for(let k of ['北侧','内循环'])editions[k]=await load('走位/'+k+'_时间轴.json');
const wb=Workbook.create({defaultFont:'Helvetica Neue'}),plan=[];
const font='Helvetica Neue',ink='#163136',cloud='#F2F2F2',muted='#526965',teal='#14675F',warn='#A83628',cross='#167746';
const day=t=>t/86400;
const clock=t=>Math.floor(t/60).toString().padStart(2,'0')+':'+(t%60).toString().padStart(2,'0');
const txt=v=>v??'';
const col=n=>String.fromCharCode(66+n);
const cues=project.cues,role=project.roles,room=x=>x+' '+project.rooms[x];
const lane=q=>q.track==='ALL'?'共':q.track;
const add=(key,title,widths,heads,body,options={})=>{
  assert(widths.length===heads.length);assert(body.every(row=>row.length===heads.length));
  const sh=wb.worksheets.add(key);
  const r={key,title,widths,heads,body,sh,stop:5+body.length,last:col(heads.length-1),...options};
  plan.push(r);
  return r;
};
const recap=add('场次','十二号站第二版联排时间',[19,17,18,17,18,18,17,16,17],['路线','总时长（秒）','独立（秒）','独立占比','高于四成（秒）','台词数','台词窗（秒）','段数','提示数'],[['A',...Array(8).fill(null)],['B',...Array(8).fill(null)]],{compact:true,role:'output',limit:22});
const timed=arr=>arr.map(t=>clock(t.at)+' '+t.id+' '+(t.call??t.name??t.text)).join('\n');
let runs=add('联排','贯通版同段调度',[15,14,13,11,15,20,26,22,48,40,40,39,40,38,43,39,21,26,40,37,51],
 ['开始','结束','秒数','路线','场记号','区域','段名','身旁可对话者','玩家活动','维克托','阿妮亚','莉达','铝罐','伏行体','台词与录音','灯光','配乐','音效','设备与媒体','触点编号','场监复核'],
 cues.map(q=>[day(q.start),day(q.end),null,lane(q),q.id,room(q.zone),q.title,q.near.map(k=>role[k]).join('、')||'独立',q.player,...Array.from('VNLMU',k=>txt(q.actions[k]).replaceAll('→','\n')),timed(q.lines),q.light,q.music+' '+project.music[q.music],timed(q.sounds),timed(q.devices),q.props.join('  '),q.guard]),
 {time:'BC',numeric:'D',wrap:'HIJKLMNOPQSTUV',cols:6,lim:'J',role:'support'});
const beats=cues.flatMap(q=>q.beats.map(v=>[day(v.at),lane(q),q.id,room(q.zone),q.title,role[v.track]??v.track,v.desc])).sort((a,b)=>a[0]-b[0]);
let seq=add('逐点','贯通版逐秒提示',[15,10,14,19,24,16,85],['时间','路线','场记号','区域','段名','轨道','内容'],beats,{time:'B',wrap:'FGH',cols:4,role:'support'});
const dialogue=cues.flatMap(q=>q.lines.map(t=>[day(t.at),lane(q),q.id,t.id,t.kind,t.voice,t.seconds,t.text,t.how,room(q.zone)])).sort((a,b)=>a[0]-b[0]);
let dialog=add('台词','现场口白和预录声音',[15,10,15,14,12,25,15,44,42,19],['起点','路线','场记号','条号','声源','说话人','预留秒','正文','口气与停顿','区域'],dialogue,{time:'B',numeric:'H',wrap:'GIJK',cols:4,role:'output'});
let machines=add('机电','机关动作的画面窗口',[15,15,15,13,25,75,42],['窗口','申请','段落终点','单元','动作','前置复核','静态画面'],slots.map(q=>[q.window,day(q.start),day(q.end),q.unit,q.action,q.require.join('\n'),q.static]),{time:'CD',wrap:'FGH',cols:2,role:'output'});
let changes=[];
for (let [name,alt]of Object.entries(editions)){
  for(let q of alt.cues){
   let standard=cues.find(v=>v.id===q.id);
   let changed=['player','actions','devices','sounds','guard','light','props','lines'].filter(k=>JSON.stringify(q[k])!==JSON.stringify(standard[k]));
   if(!changed.length)continue;
   let cells={player:'玩家',actions:'人物',devices:'设备',sounds:'音效',guard:'场监',light:'灯光',props:'道具',lines:'台词'};
   for(let k of changed){
     let desc=d=>k==='actions'?Object.entries(d).map(([tag,v])=>role[tag]+'  '+v.replaceAll('→','，')).join('\n'):k==='props'?d.join(' '):Array.isArray(d)?timed(d):d;
     changes.push([day(q.start),name,q.id,lane(q),q.title,cells[k],desc(standard[k]),desc(q[k])]);
   }
  }
}
add('换场','同一段在三种后台条件下的差别',[15,14,15,11,25,13,60,65],['起点','后台','场记号','路线','段名','变化项','贯通原文','选定后台全文替换'],changes,{time:'B',wrap:'FHI',cols:4,role:'support'});
let paths=[];
for(let [name,pts]of Object.entries(markers))for(let [tm,x,y]of pts)paths.push([day(tm),name,role[name]??('学生 '+name),x,y,tm]);
add('落脚','贯通版中心点坐标',[18,13,19,19,19,20],['时间','代号','人员','东向（米）','北向（米）','时刻（秒）'],paths.sort((a,b)=>a[0]-b[0]),{precise:'B',metric:'EFG',cols:3,role:'support'});

const cell=(sh,addr)=>sh.getRange(addr);
function label(sh,addr,text){cell(sh,addr).values=[[text]];}
function formula(sh,addr,text){cell(sh,addr).formulas=[[text]];}
const chars=str=>Array.from(String(str)).reduce((s,c)=>s+(c.charCodeAt(0)>255?2.18:c===' '?0.59:c==='W'||c==='M'?1.68:1.11),0);
function header(sh,address) {
  let g=cell(sh,address);g.format.fill=cloud;g.format.font.bold=true;g.format.font.color=ink;
  g.format.horizontalAlignment='center';g.format.rowHeight=14;
}
function nav(sh,r){
 label(sh,'A'+r,'x');cell(sh,'A'+r).format.font={name:font,size:10,color:'#D6DBDA'};
}
function init(t,index){
 let {key,title,widths,heads,body,sh,stop,last,compact,limit}=t;
 let top=cell(sh,'B2:'+last+(limit??stop));sh.showGridLines=false;
 top.format.font={name:font,size:10,color:ink};top.format.verticalAlignment='center';top.format.horizontalAlignment='left';
 sh.tabColor=compact?ink:index===1?teal:'#ADAFAA';
 cell(sh,'A1').format.columnWidth=2.83203125;
 widths.forEach((v,i)=>cell(sh,col(i)+'2').format.columnWidth=v);
 let adr='B5:'+last+stop;
 label(sh,'B2',title);label(sh,'B3',key);
 let titleRow=cell(sh,'B2:'+last+'2');
 titleRow.format.font={name:font,size:14,color:ink,bold:true};titleRow.format.rowHeight=23;
 titleRow.format.borders={bottom:{style:'thin',color:'#A5BEB8'}};
 cell(sh,'B3').format.font.color=muted;cell(sh,'B3').format.rowHeight=14;
 cell(sh,'B4').format.rowHeight=7.5;nav(sh,5);
 cell(sh,adr).values=[heads,...body];
 if(!compact){
   const tab=sh.tables.add(adr,true,'St12Work'+index);
   tab.style='TableStyleLight1';tab.showBandedRows=false;tab.showFilterButton=true;
   sh.freezePanes.freezeRows(5);sh.freezePanes.freezeColumns(t.cols);
 }
 let d=cell(sh,'B6:'+last+stop);
 d.format.font={name:font,size:10,color:ink};d.format.rowHeight=14;
 for(let [k,fmt] of [['numeric','#,##0'],['time','[mm]:ss'],['precise','[mm]:ss.000'],['metric','0.000']]){
    for(let letter of t[k]??''){
      let a=cell(sh,letter+'6:'+letter+stop);a.setNumberFormat(fmt);a.format.horizontalAlignment='right';
    }
 }
 for(let letter of t.wrap??'')cell(sh,letter+'6:'+letter+stop).format.wrapText=true;
 if(t.wrap){
    let prev=0,first=0;
    const put=j=>{if(prev>1)cell(sh,'B'+(first+6)+':'+last+(j+5)).format.rowHeight=prev*15+1.75;};
    body.forEach((row,j)=>{
      const lines=Math.max(1,...row.map((v,i)=>(t.wrap.includes(col(i))&&v)?String(v).split('\n').reduce((n,h)=>n+Math.max(1,Math.ceil(chars(h)/(widths[i]*.93-2.45))),0):1));
      if(lines!==prev){put(j);prev=lines;first=j;}
    });put(body.length);
 }
 header(sh,'B5:'+last+'5');
 if(!compact){
   const k=key==='落脚'?'C':key==='机电'?'E':key==='换场'?'C':key==='联排'?'E':'C';
   const band=cell(sh,k+'6:'+k+stop);
   band.format.font.bold=true;band.format.font.color=teal;
   band.format.horizontalAlignment='center';
   if(key==='台词')cell(sh,'H6:H'+stop).setNumberFormat('#,##0"  "');
   if(!['机电','换场','落脚'].includes(key)){
     band.conditionalFormats.addCustom('=$'+k+'6="A"',{fill:'#FBEADA',font:{color:'#923D20',bold:true}});
     band.conditionalFormats.addCustom('=$'+k+'6="B"',{fill:'#DAF2E9',font:{color:'#126154',bold:true}});
   }
   d.format.borders={insideHorizontal:{color:'#E6ECEA',style:'thin'}};
 }
}
plan.forEach(init);
let R=runs.sh;
cell(R,'D6:D'+runs.stop).formulas=cues.map((q,i)=>['=ROUND((C'+(6+i)+'-B'+(6+i)+')*86400,0)']);
const X=recap.sh;
function absolute(t,col){return "'"+t.key+"'!$"+col+'$6:$'+col+'$'+t.stop;}
function pathsValue(t,route,label,c,sumfield,criteria=''){
 let a=absolute(t,route);let fn=sumfield?'SUMIFS('+absolute(t,sumfield)+',':'COUNTIFS(';
 let one=r=>fn+a+','+r+criteria+')';
 return '='+one('$B'+c)+'+'+one('"共"');
}
for(let r of [6,7]){
 formula(X,'C'+r,pathsValue(runs,'E','',r,'D'));
 formula(X,'D'+r,pathsValue(runs,'E','',r,'D',','+absolute(runs,'I')+',"独立"'));
 formula(X,'E'+r,'=IFERROR(D'+r+'/C'+r+',"n.a.")');
 formula(X,'F'+r,'=D'+r+'-C'+r+'*40%');
 formula(X,'G'+r,pathsValue(dialog,'C','',r));
 formula(X,'H'+r,pathsValue(dialog,'C','',r,'H'));
 formula(X,'I'+r,pathsValue(runs,'E','',r));
 formula(X,'J'+r,pathsValue(seq,'C','',r));
}
cell(X,'C6:J7').format.horizontalAlignment='right';
cell(X,'C6:J7').setNumberFormat('#,##0');cell(X,'E6:E7').setNumberFormat('0.00%');
cell(X,'C6:J7').format.font.color=cross;
cell(X,'E6:F7').format.font.color='#121B1D';
cell(X,'F6:F7').conditionalFormats.add('cellIs',{operator:'lessThan',formula:0,format:{fill:'#FCE1D9',font:{bold:true,color:warn}}});
cell(X,'B6:B7').format.font.bold=true;
for(const [y,t,v] of [
 [9,'独立观演','玩家身旁没有可对话的人物。隔窗演出、来电和单独行动均可计入。'],
 [10,'双线同钟','19:30 至 31:30 分开走。A 走西侧洗印室，B 走东侧病房。共用段在每条路线只计一次。'],
 [11,'台词预留','台词窗是包括录音在内的排演预留时长。最终停顿以现场气口为准。'],
 [14,'联排','按场记号横向读同段所有岗位。只看一队时同时选中路线“共”和相应的 A 或 B。'],
 [15,'逐点','按时间或轨道筛选。演员的同段动作、配乐、台词和灯光各占独立行。'],
 [16,'台词','按说话人或声源分出现场台词和录音。录音条号对应画外音录本。'],
 [17,'机电','只列动作机会。设备状态未知时停演核实，不能用段落终点代替停稳反馈。'],
 [18,'换场','选北侧或内循环时，用对应后台的整套替换，并使用匹配的走位文件。'],
 [19,'落脚','基准为西南墙芯交点。图中位置是排练标记，未扣身体尺寸和动作幅度。'],
 [21,'数据版本','十二号站第二版贯通版总谱及走位，另含两种后台调度的原文差异。']]){
 label(X,'B'+y,t);label(X,'C'+y,v);
 cell(X,'B'+y).format.font={name:font,size:10,bold:true,color:teal};
 cell(X,'B'+y).format.rowHeight=14;
}
nav(X,13);label(X,'B13','分表');label(X,'C13','排演用法');
cell(X,'B13:J13').format.fill=cloud;cell(X,'B13:J13').format.font.bold=true;
cell(X,'B13:J13').format.rowHeight=14;
for(let x of [8,12,20])cell(X,'B'+x).format.rowHeight=7;
cell(X,'C21').format.font.italic=true;cell(X,'C21').format.font.color=muted;
wb.worksheets.setActiveWorksheet('场次');
wb.recalculate();
let target=cell(X,'C6:J7');
console.log('RESULT',JSON.stringify(target.values));
const both=['A','B'].map(k=>{
 let {count,no_near,on_mic,line_count}=project.stats[k];
 let matches=beats.filter(v=>v[1]==='共'||v[1]===k);
 return [4200,no_near,no_near/4200,no_near-1680,line_count,on_mic,count,matches.length];
});
let compare=arr=>arr.forEach((rr,i)=>rr.forEach((v,j)=>assert(typeof v==='number'&&Math.abs(v-both[i][j])<1e-8,'summary '+i+','+j+' '+v)));
compare(target.values);
for(let c of [runs,seq,dialog]){
 let details=await wb.inspect({kind:'table',range:c.key+'!B5:H8',include:'values,formulas',tableMaxRows:4,tableMaxCols:7,maxChars:600});console.log(details.ndjson.slice(0,200));
}
for(let r of [6,95,191]){
 assert(cell(R,'D'+r).values[0][0]===cues[r-6].duration);
}
let errs=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30},maxChars:400});
console.log('ERRORS',errs.ndjson);
for(let t of plan){
 if(t.compact&&process.argv.includes('--recheck'))continue;
 let range='A1:'+(t.lim??t.last)+(t.compact?22:Math.min(t.stop,12));
 let preview=await wb.render({sheetName:t.key,range,scale:1,format:'png'});
 await fs.writeFile(path.join(dir,t.key+'.png'),new Uint8Array(await preview.arrayBuffer()));
}
let name='联排工作簿.xlsx';const output=await SpreadsheetFile.exportXlsx(wb);
await output.save(path.join(out,name));
await fs.writeFile(path.join(dir,'spec.json'),JSON.stringify({name,out,plan:plan.map(({key,last,role,stop,cols})=>({key,last,role,stop,cols})),both},null,2));
let copy=await SpreadsheetFile.importXlsx(await FileBlob.load(path.join(out,name)));
let c=copy.worksheets.getItem('联排'),s=copy.worksheets.getItem('场次');
let v=c.getRange('I6').values[0][0];assert.equal(v,'独立');
label(c,'I6','维克托');copy.recalculate();
let left=s.getRange('C6:J7').values;
assert.equal(left[0][1],both[0][1]-cues[0].duration);
assert.equal(left[1][1],both[1][1]-cues[0].duration);assert.equal(left[0][0],4200);
label(c,'I6',v);copy.recalculate();compare(s.getRange('C6:J7').values);
console.log('RECALC AND RESTORE OK');
