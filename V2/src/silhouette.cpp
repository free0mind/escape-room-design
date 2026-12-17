// Orthographic hidden-line pass over the actual Blender preview buffers.
// The projection is in metres. Never trace photos, never include UV seams.
// Reader: ntriangles, bounds, pixels/m, material crease threshold, triangles.
// Writer: visible segments followed by weight and object number.
#include <cstdio>
#include <cmath>
#include <cstdint>
#include <vector>
#include <map>
#include <set>
#include <array>
#include <algorithm>
#include <cassert>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(float x0)const{return{x*x0,y*x0,z*x0};}
};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V norm(V a){return a*(1/sqrtf(max(dot(a,a),1.e-19f)));}
using Key=array<int,3>;
Key key(V a){return {int(round(a.x*1.e5f)),int(round(a.y*1.e5f)),int(round(a.z*1.e5f))};}
struct Facet{V a,b,c;float mat,id;};
struct Edge{V a,b,n;int mat,id,w;};
int main(){
 int n=0;if(fread(&n,4,1,stdin)!=1)return 1;
 float a[6];assert(fread(a,4,6,stdin)==6);
 int W=8+int(ceil((a[2]-a[0])*a[4])),H=8+int(ceil((a[3]-a[1])*a[4]));float sc=a[4];
 assert(W>=8&&H>=8&&W*H<60000000);
 vector<float>z(W*H,-1.e8f);
 auto px=[&](V p){return V{(p.x-a[0])*sc+3,(p.y-a[1])*sc+3,p.z};};
 map<pair<Key,Key>,Edge> edges;
 vector<Facet>mesh(n);
 if(fread(mesh.data(),sizeof(Facet),n,stdin)!=size_t(n))return 2;
 for(auto&t:mesh){
  V e1=t.b-t.a,e2=t.c-t.a,normal=norm(cross(e1,e2));
  if(dot(normal,normal)<.8f)continue;
  auto edge=[&](V a0,V b0){
    Key a=key(a0),b=key(b0);if(a>b){swap(a,b);swap(a0,b0);}
    auto pr=make_pair(a,b);
    auto f=edges.find(pr);
    if(f==edges.end())edges[pr]=Edge{a0,b0,normal,int(t.mat),int(t.id),2};
    else{
        auto&s=f->second;
        int wt=0;
        if((s.n.z>1e-4)!=(normal.z>1.e-4))wt=2;
        else if(s.mat!=int(t.mat)||dot(s.n,normal)<.89f)wt=1;
        s.w=wt;
    }
  };
  edge(t.a,t.b);edge(t.b,t.c);edge(t.c,t.a);
  if(fabsf(normal.z)<1.e-6)continue;
  V u=px(t.a),v=px(t.b),w=px(t.c);
  int left=max(0,int(ceilf(min({u.x,v.x,w.x})))),right=min(W-1,int(floorf(max({u.x,v.x,w.x}))));
  int low=max(0,int(ceilf(min({u.y,v.y,w.y})))),high=min(H-1,int(floorf(max({u.y,v.y,w.y}))));
  V p=v-u,q=w-u;float det=p.x*q.y-p.y*q.x;
  if(fabsf(det)<1.e-9)continue;
  for(int j=low;j<=high;j++)for(int i=left;i<=right;i++){
    float s=(q.y*(i-u.x)-q.x*(j-u.y))/det;
    float r=(p.x*(j-u.y)-p.y*(i-u.x))/det;
    if(min({s,r,1-s-r})>=-1.e-5f){float h=u.z+s*p.z+r*q.z;
        z[j*W+i]=max(z[j*W+i],h);}
  }
 }
 struct Out{float x,y,u,v,k,id;};
 vector<Out>out;
 for(auto&t:edges){
  auto&e=t.second;if(!e.w)continue;
  V u=px(e.a),v=px(e.b);float len=hypot(v.x-u.x,v.y-u.y);
  if(len<a[5])continue;
  int m=max(2,int(ceilf(len*1.56f)));int start=-1,prev=-1;
  auto yield=[&](){
    if(start<0)return;
    float x1=max(0.f,(start-.51f)/m),x2=min(1.f,(prev+.51f)/m);
    V a0=e.a+(e.b-e.a)*x1,b0=e.a+(e.b-e.a)*x2;
    if((x2-x1)*len>=a[5])out.push_back({a0.x,a0.y,b0.x,b0.y,float(e.w),float(e.id)});
    start=-1;
  };
  for(int i=0;i<=m;i++){
   V h=u+(v-u)*(i/float(m));
   int x=int(floor(h.x)),y=int(floor(h.y));
   if(x<2||y<2||x>=W-3||y>=H-3)continue;
   float zmin=min({z[x+y*W],z[x+1+y*W],z[x+y*W+W],z[x+1+y*W+W]});
   bool show=h.z+.00025f>=zmin;
   if(!show){if(i-prev>2)yield();}
   else{if(start<0)start=i;prev=i;}
  }
  yield();
 }
 fwrite(out.data(),sizeof(Out),out.size(),stdout);
 return 0;
}
