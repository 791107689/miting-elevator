#include "engine.hpp"
extern "C" int run(int *g,int *b,int *out) {
 World w;Hunt bob;Escape a;
 auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
 for(;w.t<240;w.t++){
   w.tick();View x=w.observe(0),y=w.observe(1);
   if(pos(0)&&pos(0)==pos(1))return -w.t;
   if(x.h==1)return w.t;
   auto z=a.act(x,g,0);auto h=bob.act(y,b);
   int v[10]={x.h,x.disp[0],x.disp[1],x.door[0],x.door[1],z.id,z.mask,z.dir,z.board,z.hold};
   copy(v,v+10,out+10*w.t);
   w.apply(z,h);
 }
 return 0;
}
