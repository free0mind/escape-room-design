// Deterministic occlusion bake for the WebGL preview. Independent of Cycles, no
// baked-in view direction. A separate floor LUT keeps the walls grounded.
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <thread>
#include <vector>
#include <cassert>
using namespace std;
struct P{
 float x,y,z;
 float operator[](int i)const{return (&x)[i];}
 P operator*(float a)const{return{x*a,y*a,z*a};}
 P operator-(const P&v)const{return{x-v.x,y-v.y,z-v.z};}
 P operator+(const P&v)const{return{x+v.x,y+v.y,z+v.z};}
 P operator*(const P&v)const{return{x*v.x,y*v.y,z*v.z};}
};
P low(P a,P b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
P high(P a,P b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
P cross(P a,P b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float dot(P a,P b){return a.x*b.x+a.y*b.y+a.z*b.z;}
P norm(P a){return a*(1.f/sqrtf(max(dot(a,a),1e-12f)));}
struct Vert{P p,n;float group;};
struct Face{P a,b,c,ctr;};
struct Node{P bmin,bmax;int begin,end,lc,rc;};
struct Tree{
 vector<Node> ns;
 vector<Face> fs;
 int build(int b,int e){
   P lo={1e7f,1e7f,1e7f},hi=lo*-1,ct=lo,dx=hi;
   for(int k=b;k<e;k++){
    auto&t=fs[k];lo=low(lo,low(t.a,low(t.b,t.c)));hi=high(hi,high(t.a,high(t.b,t.c)));ct=low(ct,t.ctr);dx=high(dx,t.ctr);
   }
   int id=ns.size();ns.push_back({lo,hi,b,e,0,0});
   if(e-b>6){
      P v=dx-ct;int k=v.x>v.y?0:1;if(v[k]<v.z)k=2;
      int m=(b+e)/2;nth_element(fs.begin()+b,fs.begin()+m,fs.begin()+e,[k](const Face&a,const Face&b){return a.ctr[k]<b.ctr[k];});
      int x=build(b,m),y=build(m,e);ns[id].lc=x;ns[id].rc=y;
   }else{
     for(int k=b;k<e;k++){fs[k].b=fs[k].b-fs[k].a;fs[k].c=fs[k].c-fs[k].a;}
   }
   return id;
 }
 float cast(P o,P v,float lim)const{
   P inv={1.f/(v.x+1e-10f),1.f/(v.y+1e-10f),1.f/(v.z+1e-10f)};
   int stack[64],s=1;stack[0]=0;
   while(s){
     auto&n=ns[stack[--s]];
     P a=(n.bmin-o)*inv,b=(n.bmax-o)*inv,t0=low(a,b),t1=high(a,b);
     float x=max(0.f,max(t0.x,max(t0.y,t0.z))),y=min(lim,min(t1.x,min(t1.y,t1.z)));
     if(x>y+1e-6f)continue;
     if(n.lc){stack[s++]=n.lc;stack[s++]=n.rc;continue;}
     for(int k=n.begin;k<n.end;k++){
       auto&t=fs[k];P p=cross(v,t.c);float det=dot(p,t.b);
       if(abs(det)<1e-10f)continue;
       P to=o-t.a;float d=1.f/det;float u=dot(to,p)*d;
       if(u<0||u>1)continue;
       P q=cross(to,t.b);float w=dot(v,q)*d;
       if(w<0||u+w>1)continue;
       float r=dot(t.c,q)*d;
       if(r>.0006f&&r<lim)lim=r;
     }
   }
   return lim;
 }
 float exposure(P p,P n,float rad,int samples,float jitter)const{
    if(dot(n,n)<.3f)return 1;
    P tangent=norm(cross(n,abs(n.z)>.92f?P{1,0,0}:P{0,0,1})),bit=cross(n,tangent);
    p=p+n*.0023f;float value=0;
    for(int i=0;i<samples;i++){
       float t=(i+.5f)/samples,an=i*2.3999632f+jitter;
       P d=n*sqrtf(1-t)+(tangent*cosf(an)+bit*sinf(an))*sqrtf(t);
       float s=cast(p,d,rad)/rad;
       value+=1-(1-s)*(1-s);
    }
    return value/samples;
 }
};
#ifndef STATION_GEOMETRY_ONLY
int main(int argc,char**argv){
 assert(argc==5);
 int nv=atoi(argv[1]),ni=atoi(argv[2]);const int w=900,h=600;
 vector<Vert> v(nv);vector<unsigned>ix(ni);
 FILE*f=fopen(argv[3],"rb");assert(f);auto n0=fread(v.data(),sizeof(Vert),nv,f);auto n1=fread(ix.data(),4,ni,f);assert(n0==nv&&n1==ni);fclose(f);
 Tree world,man;
 for(int i=0;i<ni;i+=3){
    int x=ix[i],y=ix[i+1],z=ix[i+2];if(v[x].group==0)continue;
    P a=v[x].p,b=v[y].p,c=v[z].p;(v[x].group>1?man:world).fs.push_back({a,b,c,(a+b+c)*(1.f/3)});
 }
 world.build(0,world.fs.size());man.build(0,man.fs.size());
 atomic<int> cur{0};vector<uint8_t> result(nv+w*h,255);vector<thread> jobs;
 for(int j=0;j<4;j++)jobs.emplace_back([&](){
   while(true){
    int start=cur.fetch_add(192);if(start>=int(result.size()))return;
    for(int i=start;i<min(int(result.size()),start+192);i++){
      float val=1;
      if(i<nv){
       const auto &p=v[i];const auto &tree=p.group>1?man:world;
       val=tree.exposure(p.p,p.n,p.group>1?.17f:.298f,24,.663f);
      }else{
       int k=i-nv;
       P p={(k%w+.5f)*15/w,(k/w+.5f)*10/h,.012f};
       val=world.exposure(p,{0,0,1},1.56f,44,.254f);
       val*=.94+.06*world.cast(p,{.37f,-.21f,1.f},2.36f)/2.36f;
      }
      result[i]=uint8_t(round(max(0.f,min(1.f,val))*255));
    }
   }
 });
 for(auto&t:jobs)t.join();
 f=fopen(argv[4],"wb");assert(f);fwrite(result.data(),1,result.size(),f);fclose(f);
 printf("BAKED %d vertices and %d floor samples\n",nv,w*h);
}
#endif
