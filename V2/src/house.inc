
<!doctype html><html data-book="front"><meta charset="utf-8"><style>body{margin:0;background:#18242A;overflow:hidden}canvas{width:100vw;height:100vh;display:block;background:radial-gradient(#51646588,transparent)}</style><canvas id="output" width=940 height=565></canvas><script src="../../V2/deliverables/02_时间轴/production.js"></script><script src="../../V2/deliverables/界面/media.js"></script><script src="../../V2/deliverables/04_Blender/交互/volume.js"></script><script src="../../V2/deliverables/界面/station.js"></script><script>
ST12.load().then(e=>{
 const p=S.plan();window.E=e;let floor=new S.Floor(output);
 window.R=o=>{
  let start=performance.now(),opts={...S.stage(p,o.t??0,7,o.p||null,{blocks:o.blocks,lane:o.lane||'A'}),...o};
  if(o.map){floor.draw(o.t,{prod:p,edge:o.edge,traces:['P1','P4','V'],sight:o.sight,focus:o.p});return ['2D',Math.round(performance.now()-start)]}
  if(o.id==='G')opts={id:'G',motion:{G:o.anim}};
  let r=e.render(output,opts);return [Math.round(performance.now()-start),e.gl.getError(),r.triangles]
 }
})
</script></html>
