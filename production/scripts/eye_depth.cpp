// ST12: pinhole depth test in screen space. Inputs are world-space Blender triangles.
// 1..2 are the focus groups. The separate coverage buffer records their projected
// silhouettes without intervening bodies. Constant image pixel centres, two-sided.
#include <cmath>
#include <cstdint>
#include <algorithm>
struct V{
    float x,y,z;
    V operator-(V b) const {return {x-b.x,y-b.y,z-b.z};}
    V operator+(V b) const {return {x+b.x,y+b.y,z+b.z};}
    V operator*(float s) const {return {x*s,y*s,z*s};}
    float dot(V b) const {return x*b.x+y*b.y+z*b.z;}
    float len() const {return std::sqrt(dot(*this));}
    V cross(V b) const {return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
static_assert(sizeof(V)==12);
extern "C" void depth(int N,int W,int H,float fl,const V* eye,const V* p,const uint8_t* group,uint8_t* id,uint8_t* mask,uint8_t* light,float* dp){
    auto view=[&](V a){V d=a-eye[0];return V{eye[1].dot(d),eye[2].dot(d),eye[3].dot(d)};};
    auto screen=[&](V a){float inv=1.f/a.z;return V{W*.5f+fl*a.x*inv-.5f,H*.5f-fl*a.y*inv-.5f,inv};};
    const V sun={-.18f,.87f,-.46f};
    constexpr float clip=.035f;
    V tmp[5];
    for(int i=0;i<N;i++){
        const V a=view(*p),b=view(p[1]),c=view(p[2]);p+=3;
        if(a.z<clip&&b.z<clip&&c.z<clip)continue;
        const V normal=(b-a).cross(c-a);
        const float len=normal.len();
        if(len<.00000001f)continue;
        const float shade=.64f+.34f*std::abs(normal.dot(sun)/len);
        const int lg=static_cast<int>(shade*255);
        const uint8_t g=group[i];
        const int bit=(g==1?1:g==2?2:0);
        int n=0;
        auto edge=[&](V l,V r){
            if(l.z>=clip)tmp[n++]=screen(l);
            if((l.z>=clip)!=(r.z>=clip))tmp[n++]=screen(l+(r-l)*((clip-l.z)/(r.z-l.z)));
        };
        edge(a,b);edge(b,c);edge(c,a);
        if(n<3)continue;
        for(int q=2;q<n;q++){
            V u=tmp[0],t=tmp[q-1],r=tmp[q],j=t-u,k=r-u;
            float det=j.x*k.y-j.y*k.x;
            if(std::abs(det)<.00001f)continue;
            float inv=1.f/det;
            int x0=std::max(0,int(std::ceil(std::min({u.x,t.x,r.x}))));
            int x1=std::min(W-1,int(std::floor(std::max({u.x,t.x,r.x}))));
            int y0=std::max(0,int(std::ceil(std::min({u.y,t.y,r.y}))));
            int y1=std::min(H-1,int(std::floor(std::max({u.y,t.y,r.y}))));
            if(x1<x0||y1<y0)continue;
            for(int y=y0;y<=y1;y++){
                float dy=float(y)-u.y;
                for(int x=x0;x<=x1;x++){
                    float dx=float(x)-u.x;
                    float v=(dx*k.y-dy*k.x)*inv;
                    if(v<-.00001f || v>1.00001f)continue;
                    float w=(dy*j.x-dx*j.y)*inv;
                    if(w<-.00001f || w+v>1.00001f)continue;
                    float z=u.z+v*j.z+w*k.z;
                    int ix=y*W+x;
                    if(bit)mask[ix]|=bit;
                    if(z>dp[ix]){
                        id[ix]=g;
                        dp[ix]=z;
                        light[ix]=lg;
                    }
                }
            }
        }
    }
}
