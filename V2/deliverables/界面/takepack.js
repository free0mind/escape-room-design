
/* Small, uncompressed ZIPs of the local session. Only PCM and numeric
   cut ranges are written. Do not persist external names or recording tags. */
(()=>{
'use strict';
const {points,prim}=S;
const codec=new TextEncoder(),ascii=s=>codec.encode(s),u32=(size)=>new Uint8Array(size),io=a=>new DataView(a.buffer,a.byteOffset,a.byteLength);
const crc=Uint32Array.from({length:256},(_,v)=>{
 for(let bit=0;bit<8;bit++)v=v&1?0xedb88320^(v>>>1):v>>>1;return v>>>0
});
function zip(entries){
 let n=0,h=0,header=[],directory=[];
 for(let [label,data]of entries){
   let name=ascii(label),size=data.length,c=0xffffffff;
   for(let x of data)c=(c>>>8)^crc[(c^x)&255];
   c=(c^0xffffffff)>>>0;
   let a=u32(30),p=io(a);
   p.setUint32(0,0x04034b50,true);p.setUint16(4,20,true);p.setUint16(6,2048,true);
   p.setUint16(12,33,true);
   p.setUint32(14,c,true);p.setUint32(18,size,true);p.setUint32(22,size,true);p.setUint16(26,name.length,true);
   let b=u32(46),q=io(b);q.setUint32(0,0x02014b50,true);q.setUint16(4,20,true);
   b.set(a.subarray(4),6);q.setUint32(42,n,true);
   header.push(a,name,data);directory.push(b,name);n+=a.length+name.length+size;h+=b.length+name.length
 }
 let z=u32(22),q=io(z);q.setUint32(0,0x06054b50,true);
 q.setUint16(8,entries.length,true);q.setUint16(10,entries.length,true);q.setUint32(12,h,true);q.setUint32(16,n,true);
 return new Blob([...header,...directory,z],{type:'application/zip'})
}
function pcm(v,take){
 let {buf,lo}=take,rate=buf.sampleRate,first=Math.max(0,Math.round(lo*rate));
 let n=Math.min(buf.length-first,Math.floor(v.seconds*rate)),channels=buf.numberOfChannels;
 if(n<.06*rate)throw Error(v.id+' 原条过短');
 let a=u32(44+n*2),p=io(a);
 a.set(ascii('RIFF'),0);p.setUint32(4,36+n*2,true);
 a.set(ascii('WAVEfmt '),8);p.setUint32(16,16,true);p.setUint16(20,1,true);
 p.setUint16(22,1,true);p.setUint32(24,rate,true);p.setUint32(28,rate*2,true);
 p.setUint16(32,2,true);p.setUint16(34,16,true);a.set(ascii('data'),36);
 p.setUint32(40,n*2,true);
 let signals=Array.from({length:channels},(_,i)=>buf.getChannelData(i));
 for(let i=0;i<n;i++){
    let x=0;for(let j=0;j<channels;j++)x+=signals[j][i+first];
    p.setInt16(44+2*i,Math.round(Math.max(-1,Math.min(1,x/channels))*32767),true)
 }
 return a
}
function spans(vo){
 let out={};for(let v of points)out[v.id]=vo.span(v);
 return ascii(JSON.stringify(out,null,2)+'\n')
}
function packageTakes(vo){
 let files=[['cuts.json',spans(vo)]];
 for(let t of prim){
  let item=vo.items[t.id];
  if(!item)continue;
  for(let r of points.filter(p=>p.source===t.id)){
    let q=vo.get(r);
    if(q.b-q.a<.05)throw Error(t.id+' 没有覆盖 '+r.id+' 的入点，请调整剪点。')
  }
  files.push([t.id+'.wav',pcm(t,item)])
 }
 if(files.length<2)throw Error('先载入一条主录音。');
 return zip(files)
}
function save(data,title,mime='application/json'){
 const a=document.createElement('a'),src=URL.createObjectURL(data instanceof Blob?data:new Blob([data],{type:mime}));
 a.href=src;a.download=title;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(src),18000)
}
S.packTakes={save,spans,packageTakes};
})();
