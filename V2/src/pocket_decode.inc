// Restore the original 16-byte attributes and triangle stream for each mesh.
function unpackKit(h,array){
 const raw=new Uint8Array(array),n=h.nv,m=h.ni;
 if(raw.length!==16*n+4*m)throw Error('模型包长度异常');
 const o=new Uint8Array(raw.length);
 const s=new Uint16Array(o.buffer,0,n*8),r=new Uint32Array(o.buffer,16*n,m);
 for(let i=0;i<16;i++){
   for(let j=0,a=i*n;j<n;j++)o[(j<<4)+i]=raw[a+j];
 }
 for(let k=0;k<5;k++){
   let old=0;for(let j=k;j<n*8;j+=8)old=s[j]=(s[j]+old)&65535;
 }
 for(let j=0,q=n*16,last=0;j<m;j++){
   const t=raw[j+q]|raw[j+q+m]<<8|raw[j+q+m*2]<<16|raw[j+q+m*3]<<24;
   last+=(t>>>1)^-(t&1);
   if(last<0||last>=n)throw Error('三角面索引异常');
   r[j]=last;
 }
 return o.buffer;
}
