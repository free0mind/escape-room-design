// Depth atlas for an empty set. Rays use the very same station mesh as
// the offline viewer. Face pairs are +x -x +y -y +z -z in room coordinates.
#define STATION_GEOMETRY_ONLY
#include "contactlight.cpp"
int main(int argc,char**argv){
 if(argc!=3)return 1;
 auto src=fopen(argv[1],"rb");assert(src);
 int32_t n,l,side;
 assert(fread(&n,4,1,src)==1&&fread(&l,4,1,src)==1&&fread(&side,4,1,src)==1);
 assert(n>150000&&n<2000000&&l<32&&side<1025);
 Tree tree;
 vector<P> ls(l);assert(fread(ls.data(),sizeof(P),l,src)==size_t(l));
 vector<P> q(3*n);assert(fread(q.data(),sizeof(P),3*n,src)==size_t(3*n));
 assert(fgetc(src)==EOF);fclose(src);
 tree.fs.reserve(n);
 for(int i=0;i<3*n;i+=3){
  P a=q[i],b=q[i+1],c=q[i+2];
  tree.fs.push_back({a,b,c,(a+b+c)*(1/3.f)});
 }
 tree.build(0,n);
 int area=side*side;
 vector<uint16_t> out(size_t(area)*6*l);
 atomic<int> head{0};
 auto worker=[&]{
  for(;;){
   int line=head++;
   if(line>=6*l*side)return;
   int face=(line/side)%6,unit=line/(6*side),y=line%side;
   P p=ls[unit];
   for(int x=0;x<side;x++){
    float u=2.f*(x+.5f)/side-1.f,v=2.f*(y+.5f)/side-1.f,w=face%2?-1.f:1.f;
    P d=face<2?P{w,u,v}:face<4?P{u,w,v}:P{u,v,w};
    float distance=tree.cast(p,d,12.f);
    out[line*side+x]=(uint16_t)roundf(distance*4096.f);
   }
  }
 };
 thread s(worker),t(worker);s.join();t.join();
 auto f=fopen(argv[2],"wb");assert(f&&fwrite(out.data(),2,out.size(),f)==out.size());
 fclose(f);printf("Cubes: %d / rays: %zu / occluders: %d\n",l,out.size(),n);
}
