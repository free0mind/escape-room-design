
const {run,checkPage,wait,assert}=require('./proofsites.cjs')
run(async b=>{
 for(let w of [1440,390]){
 let {p,snap,input,press,finish}=await checkPage(b,'cast',w,w<500?844:945,'','eye'+w);
 await p.waitForSelector('#look.ready');
 let r=await p.evaluate(()=>{
  let bad=[],side=0,high=0,near=0;
  for(let q of S.R.cards.views){
    let z=['V7','V2'].includes(q['窗'])?1.540:1.195,a=Routes.measure(+q['片段'],q['位置'],z,7);
    side=Math.max(side,Math.abs(a.side-+q['窗边水平余量mm']));high=Math.max(high,Math.abs(a.margin-+q['窗沿竖向余量mm']));near=Math.max(near,Math.abs(a.offset-+q['至中心射线mm']));
    if(a.r<=0||a.r>=1||a.q<=0||a.q>=1)bad.push(q)
  }
  let m=0;
  for(let q of S.R.cards.stats){
    let [d,t]=Routes.closest(S.h.plot.paths[q['位置甲']],S.h.plot.paths[q['位置乙']]);
    m=Math.max(m,Math.abs(d-+q['最小中心距m']));
  }
  return {bad:bad.length,side,high,near,m}
 });console.log('SIGHT',r);
 assert(r.bad===0&&Math.max(r.side,r.high,r.near)<=1&&r.m<.001);
 await snap('top');
 await press('#sequences [data-value="8"]');await press('#target');await press('#number button');await input('#height',988);
 await snap('window','#sight');await press('#method');await press('#seats button:last-child');await press('#company');await press('#wider');await snap('far','#sight');
 await press('#xCheck summary');await snap('table','#xCheck');
 await press('#scheme button:last-child');await press('#members [data-value=M]');await press('#run');await wait(370);await press('#run');await snap('map','#transfer');
 await press('#near button');await snap('journey','#transfer');
 await snap('sheet','#drawings');
 await finish();
 }
}).catch(e=>{console.error(e);process.exitCode=1})
