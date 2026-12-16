/** Read canonical UTF-8 cue lists and build an editable rehearsal workbook.
 * Run from project root in a JS workspace containing @oai/artifact-tool.
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {FileBlob, SpreadsheetFile, Workbook} from '@oai/artifact-tool';
const d=path.resolve('.build/st12-book/outputs/st12'),file=path.join(d,'ST12_排演工作簿.xlsx');
await fs.mkdir(d,{recursive:true});
const font='Helvetica Neue', ink='#1B3335',muted='#485F60',teal='#15615E',rust='#963920',light='#E7F2EF',sand='#FFF0CD',faint='#DAE6E3',red='#FCE4DC',white='#FFFFFF';
const col=i=>String.fromCharCode(65+i);
const meta=[
 {name:'全轨',tag:'SceneList',source:'全轨表',title:'十二号站全场排演',n:119,pin:3,
 info:'全轨表　｜　单线跟排时同时选 ALL 和 A 或 B。两线并行。实起填开场后秒数，正差为晚。',
 fields:'事件,起,止,秒,线,房间,段落,玩家行动,马拉特,阿妮娅,莉达,异变者,维克托,设备请求,起点许可,音乐,效果声与画外人声,灯光,实起秒,偏差秒,现场记录',
 pick:Array.from({length:18},(_,i)=>i), clocks:[1,2],nums:[3],input:[18,20],result:[19],
 widths:[106,83,83,66,60,106,150,227,254,244,199,208,246,185,222,176,270,205,102,102,290],
 sample:'A1:J12',other:'J7:Q12'},
 {name:'逐拍',tag:'BeatList',source:'分秒提示',title:'按秒找表演与开口',n:700,pin:3,
 info:'分秒提示　｜　精确时码可含十分之一秒。找演员时筛“开口”，再看原话和同拍动作。',
 fields:'时码,绝对秒,线,事件,段内秒,地点,分秒动作,开口,原话,录音,关联声景,设备,许可',
 clocks:[0],prec:[0],nums:[1,4],dec:[1,4],widths:[106,88,61,104,88,103,302,112,236,80,291,96,253],sample:'A1:I13',other:'E266:K272'},
 {name:'人声',tag:'VoiceList',source:'分线听排',title:'现场台词与录音',n:175,pin:3,
 info:'分线听排　｜　“—”表示这侧听不到该句。〔N〕按当场人数念。气声也单列一行。',
 fields:'开口,事件,所属段,类别,声源,台词或气声,A 听到,B 听到,处理,起秒,停秒上限,窗口秒,底名,原话路',
 pick:[2,13,7,5,6,10,8,9,11,0,1,3,4,12], clocks:[0],nums:[9,10,11],dec2:[9,10,11],
 widths:[103,105,83,80,119,283,97,97,292,106,119,101,190,102],sample:'A1:J12',other:'B75:J82'},
 {name:'试光',tag:'LightList',source:'演出光表',title:'暗场试光与遮挡',n:171,pin:4,
 info:'演出光表　｜　按组号筛选。参考秒用于排练灯光过渡，现场从队尾反看露光和动作。',
 fields:'时码,绝对秒,事件,线,区,组号,变化,参考秒,跟随节拍,玩家此刻要看见,遮挡与约束',
 clocks:[0],prec:[0],nums:[1,7],dec:[1,7],
 widths:[104,94,109,62,106,108,88,99,290,269,210],sample:'A1:J12',other:'H7:L13'},
 {name:'机关',tag:'EffectList',source:'设备点表',title:'机关请求与现场许可',n:36,pin:3,
 info:'设备点表　｜　MASTER 只提一次请求。FOLLOW_A 跟随 A 侧。时码只作排练提示，实际动作需另行确认。',
 fields:'事件,窗口起,给行时刻,线,设备,X 米,Y 米,动作,主从,许可',clocks:[1,2],nums:[5,6],dec2:[5,6],
 widths:[105,96,110,63,82,82,82,226,133,290],sample:'A1:K13'},
 {name:'换装',tag:'CostumeList',source:'换装时间预算',title:'装具与场外时间实测',n:10,pin:4,
 info:'换装时间预算　｜　实测五项均填秒。未发生的步骤填 0。采用 G6F 时跳过 M 的 50:20 和 54:40 两行。',
 fields:'演员,出廊,再入廊,窗口秒,卸装秒,步行秒,穿装秒,核验秒,休息秒,机动秒,动作与方向,实卸秒,实走秒,实穿秒,实核秒,实休秒,余秒,休息差秒,复排提醒,记录',
 clocks:[1,2],nums:[3,4,5,6,7,8,9],input:[11,12,13,14,15,19],result:[16,17,18],
 widths:[86,96,98,90,82,82,82,82,82,82,215,94,94,94,94,94,98,121,145,290],sample:'A1:L17',other:'L7:U17'}
];
const ranges={};
const is=(q,i)=>q?.includes(i);
function parse(z,k,i){
 if(z===null||z===undefined||z==='')return null;
 if(is(k.clocks,i)){
  const parts=String(z).split(':');assert.equal(parts.length,2);
  const t=Number(parts[0])*60+Number(parts[1]);assert.ok(t>=0&&t<=4200);return t/86400;
 }
 if(is(k.nums,i)){assert.ok(Number.isFinite(+z));return +z}
 return String(z).normalize('NFC');
}
function estimate(s){
 return [...s].reduce((n,c)=>n+(c.charCodeAt(0)>254?13.6:'.,:; /Iilt1'.includes(c)?4.5:8.4),0)
}
function linebreak(v,width){
 if(typeof v!=='string'||estimate(v)<=width-20)return v;
 // Break narrative at a phrase or a speaker change, keeping punctuation with its line.
 const max=width-20,n=Math.ceil(estimate(v)/max);
 let best=-1e8,cut=-1;
 for(let j=1;j<v.length;j++){
  const a=v.slice(0,j),b=v.slice(j),left=estimate(a),right=estimate(b);
  if(left>max||right>max*(n-1)||/^[，。？！、」〕：；…）]/.test(b)||/[「（〔]$/.test(a))continue;
  if(/[A-Za-z0-9:]/.test(a.at(-1))&&/[A-Za-z0-9:]/.test(b[0]))continue;
  let score=(b.startsWith('「')?122:/[，。！？、]$/.test(a)?66:0)-Math.abs(left-(left+right)/n);
  if(score>best){best=score;cut=j}
 }
 return cut<0?v:v.slice(0,cut)+'\n'+linebreak(v.slice(cut),width)
}
function textLines(v,width){
 if(typeof v!=='string')return 1;
 return v.split('\n').reduce((n,line)=>n+Math.max(1,Math.ceil(estimate(line)/(width-17))),0)
}
async function load(k){
 const dept=k.name==='换装'?'01_剧本':'02_时间轴';
 const input=await fs.readFile(path.join('deliverables',dept,k.source+'.csv'),'utf8');
 const book=await Workbook.fromCSV(input.replace(/^\ufeff/,''),{sheetName:'Input'});
 const [header,...data]=book.worksheets.getItemAt(0).getUsedRange().values;
 k.pick??=header.map((_,i)=>i);
 assert.equal(k.fields.split(',').length,k.widths.length,k.name);assert.equal(data.length,k.n,k.name);
 return data.map(r=>k.widths.map((width,i)=>linebreak(parse(i<k.pick.length?r[k.pick[i]]:null,k,i),width)))
}
function styles(sh,k,rows){
 const end=col(k.widths.length),last=k.n+7;
 const rg=v=>sh.getRange(v),r=(a,b,c,e)=>sh.getRangeByIndexes(a,b,c,e);
 const n=k.widths.length;
 sh.showGridLines=false;
 sh.tabColor=k.name==='全轨'?teal:k.name==='换装'?rust:'#86A5A2';
 const area=rg('A2:'+end+last);
 area.format.font={name:font,size:10,color:ink};
 area.format.verticalAlignment='center';
 rg('A2:A'+last).format.columnWidth=2.83203125;
 for(let i=0;i<n;i++)r(1,i+1,last-1,1).format.columnWidthPx=k.widths[i];
 rg('B2').values=[[k.title]];rg('B3').values=[[k.name]];
 rg('B2:'+end+'2').format.borders={bottom:{style:'thin',color:'#9ABAB7'}};
 rg('B2').format.font={name:font,size:14,bold:true,color:ink};rg('B2').format.rowHeight=21;
 rg('B3').format.font={name:font,size:10,bold:true,color:teal};rg('B3').format.rowHeight=14;
 rg('B5').values=[[k.info.replace('　｜　','　')]];rg('B5').format.font={name:font,size:10,color:muted,italic:true};
 rg('B5').format.rowHeight=14;rg('B6').format.rowHeight=6;
 rg('A7').values=[['x']];rg('A7').format.font={name:font,size:10,color:'#C2D1D0'};
 const head=rg('B7:'+end+'7'),body=rg('B8:'+end+last);
 head.values=[k.fields.split(',')];body.values=rows;
 const tb=sh.tables.add('B7:'+end+last,true,k.tag);
 tb.style='TableStyleLight1';tb.showFilterButton=true;tb.showBandedRows=false;
 head.format.fill='#F2F2F2';head.format.font={name:font,size:10,color:ink,bold:true};head.format.rowHeight=14;
 head.format.horizontalAlignment='center';head.format.verticalAlignment='center';
 head.format.borders={bottom:{style:'thin',color:'#91B3AF'}};
 body.format.verticalAlignment='center';body.format.rowHeight=14;body.format.wrapText=true;
 body.format.font={name:font,size:10,color:ink};
 body.format.horizontalAlignment='left';
 const singles=[];let block=-1;
 for(let j=0;j<k.n;j++){
  const row=r(j+7,1,1,n);
  const lines=Math.max(...rows[j].map((v,i)=>textLines(v,k.widths[i])));
  if(lines>1){
    row.format.rowHeight=lines*14+1;
    if(block>=0){singles.push(k.name+'!B'+(8+block)+':'+end+(7+j));block=-1}
  }else if(block<0)block=j;
  if(j%2===1)row.format.fill='#F4F8F7';
 }
 if(block>=0)singles.push(k.name+'!B'+(8+block)+':'+end+last);
 for(let i=0;i<n;i++){
  const vertical=r(7,i+1,k.n,1),entry=is(k.input,i),numeric=is(k.nums,i)||is(k.clocks,i)||entry&&i<n-1||is(k.result,i);
  if(numeric){
    vertical.format.horizontalAlignment='right';vertical.format.wrapText=false;
    const fmt=is(k.clocks,i)?(is(k.prec,i)?'[mm]:ss.0':'[mm]:ss'):is(k.dec2,i)?'0.00':is(k.dec,i)||entry||is(k.result,i)?'0.0':'0';
    vertical.setNumberFormat(fmt+'"  "');
  }
  if(!numeric&&i>0&&['线','房间','所属段','地点','事件','组号','区','类别','设备','主从','录音'].includes(k.fields.split(',')[i]))vertical.format.horizontalAlignment='center';
  if(i===0){vertical.format.font.color=teal;vertical.format.font.bold=true}
  if(entry){
   vertical.format.fill=sand;
   if(numeric)vertical.dataValidation={rule:{type:'decimal',operator:'greaterThanOrEqual',formula1:0}};
  }
 }
 const warn={fill:red,font:{color:rust,bold:true}};
 if(k.name==='全轨'){
  rg('U8:U'+last).formulas=rows.map((_,j)=>['=IF(COUNT(T'+(8+j)+')=1,ROUND(T'+(8+j)+'-C'+(8+j)+'*86400,1),"")']);
  rg('F8:F'+last).conditionalFormats.addCustom('=F8="A"',{fill:light,font:{bold:true,color:teal}});
  rg('F8:F'+last).conditionalFormats.addCustom('=F8="B"',{fill:'#FBEAE2',font:{bold:true,color:rust}});
  rg('T8:T'+last).conditionalFormats.addCustom('=AND(COUNT(T8)=1,T8<0)',warn);
 }
 if(k.name==='换装'){
  rg('R8:T'+last).formulas=rows.map((_,j)=>{
   const z=8+j;
   return ['=IF(COUNT(M'+z+':Q'+z+')=5,E'+z+'-SUM(M'+z+':Q'+z+'),"")',
           '=IF(COUNT(Q'+z+')=1,Q'+z+'-J'+z+',"")',
           '=IF(COUNT(M'+z+':Q'+z+')=0,"待计时",IF(COUNT(M'+z+':Q'+z+')<5,"缺实测",IF(MIN(M'+z+':Q'+z+')<0,"核对负数",IF(AND(R'+z+'<0,S'+z+'<0),"超时且少休",IF(R'+z+'<0,"超时",IF(S'+z+'<0,"休息不足","交舞监复核"))))))'];
  });
  rg('T8:T'+last).setNumberFormat('General');
  rg('R8:T'+last).conditionalFormats.addCustom('=AND(COUNT($M8:$Q8)=5,OR(MIN($M8:$Q8)<0,$R8<0,$S8<0))',warn);
  rg('T8:T'+last).conditionalFormats.addCustom('=T8="缺实测"',{fill:sand,font:{color:rust}});
 }
 sh.freezePanes.freezeRows(7);sh.freezePanes.freezeColumns(k.pin);
 ranges[k.name]={end,last,pin:k.pin,singles};
}
const q=(w,s,addr)=>w.worksheets.getItem(s).getRange(addr);
async function audit(w,render=true){
 const errors=await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!', options:{useRegex:true,maxResults:3}});
 if(/#(REF!|DIV\/0!|VALUE!|NAME\?|N\/A|NUM!|NULL!|SPILL!|CALC!)/.test(errors.ndjson))throw Error(errors.ndjson.slice(0,330));
 for(const k of meta){
  const info=await w.inspect({kind:'region',sheetId:k.name,range:'B7:F10',tableMaxRows:4,tableMaxCols:5,maxChars:850});
  console.log(k.name,k.n,info.ndjson.length);
  if(render)for(const [j,range]of [k.sample,k.other].filter(Boolean).entries()){
   const pic=await w.render({sheetName:k.name,range,scale:1,format:'png'});
   await fs.writeFile(path.join(d,k.tag+j+'.png'),new Uint8Array(await pic.arrayBuffer()))
  }
 }
}
const test=async b=>{
 const at=(s,id)=>q(b,s,id).values[0][0];
 const val=(a,v)=>q(b,'换装',a).values=[v];
 assert.equal(at('换装','T10'),'待计时');
 assert.equal(at('全轨','B8'),'Q0000');
 for(const [vals,expect]of [
    [[38,0,null,22,53],'缺实测'],[[38,0,32,22,53],'交舞监复核'],
    [[38,0,32,22,3],'休息不足'],[[38,90,32,22,53],'超时'],[[38,180,32,22,3],'超时且少休'],
    [[38,-10,32,22,53],'核对负数'],[[null,null,null,null,null],'待计时']]){
  val('M10:Q10',vals);b.recalculate();assert.equal(at('换装','T10'),expect);
  if(expect==='交舞监复核'){assert.equal(at('换装','R10'),35);assert.equal(at('换装','S10'),0)}
  assert.equal(at('换装','E10'),180);assert.equal(at('全轨','B8'),'Q0000');
 }
 for(const [a,e] of [[48.3,8.3],[0,-40],[null,'']]){
  q(b,'全轨','T9').values=[[a]];b.recalculate();
  assert.equal(at('全轨','U9')??'',e)
 }
 console.log('tested reopen, nonzero, missing, zero, negative, rest and time overrun');
};
if(process.argv.includes('--readback')){
 const copy=await SpreadsheetFile.importXlsx(await FileBlob.load(file));
 copy.recalculate();await test(copy);await audit(copy,false);
}else{
 const w=Workbook.create({defaultFont:font});
 w.calculationSettings={...w.calculationSettings,mode:'autoNoTable'};
 for(const k of meta)w.worksheets.add(k.name);
 for(const k of meta)styles(w.worksheets.getItem(k.name),k,await load(k));
 await fs.writeFile(path.join(d,'ranges.json'),JSON.stringify(ranges));
 w.recalculate();await audit(w,!process.argv.includes('--skip-preview'));
 const output=await SpreadsheetFile.exportXlsx(w);await output.save(file);console.log('saved ST12 workbook');
}
