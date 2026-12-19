#include "engine.hpp"
struct State {
 World w; Hunt h; Escape a;
 int caught(){
 auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
 if(pos(0)&&pos(0)==pos(1))return -w.t-1;
 View x=w.observe(0);if(x.h==1)return w.t+1;
 return 0;
 }
 int setup(int*g,int p,int*b){
 for(;w.t<50;w.t++){
    w.tick(); int r=caught();if(r)return r;
    View x=w.observe(0),y=w.observe(1);
    if(x.h&&y.h&&x.door[0]>=OPEN&&x.door[1]>=OPEN)return 10000+w.t;
    w.apply(a.act(x,g,p),h.act(y,b));
 }
 return 0;
 }
 int play(int*b,int*g){
 int delay=g[0],f=g[1],hold=g[2],mode=g[3],stage=0,t0=-1;
 for(;w.t<=220;w.t++){
   w.tick();int r=caught();if(r)return r;
   auto x=w.observe(0),y=w.observe(1);
   Cmd z;
   if(x.h){
     int i=x.freecar(1);
     if(x.door[0]>=OPEN&&x.door[1]>=OPEN){
       if(y.h)return 10000+w.t;
       z=Cmd::keep();
     }else if(i<0){
       if(x.door[0]==CLOSE||x.door[1]==CLOSE)z=Cmd::keep();
       else if(t0>=0||w.t>=51)z=Cmd::call(-1);
     }else{
       if(t0<0)t0=w.t;
       int dt=w.t-t0;
       if((!stage&&dt<delay)||(stage==1&&dt<hold)){z=Cmd::keep();}
       else {
         int dest=stage==0?f:1;
         if(dest==x.h)dest=1;
         bool empty=stage==0&&mode;
         int mask=bit(dest);
         if(!stage&&mode==2){mask|=bit(1);empty=false;}
         z=Cmd::ride(i,mask,!empty);stage++;t0=-1;
       }
     }
   }
   w.apply(z,h.act(y,b));
 }
 return 0;
 }
};
extern "C" void sweepall(int n,int*rows,int*tag,int*A,int*b,int m,int*G,int*out){
 #pragma omp parallel for num_threads(3) schedule(dynamic,8)
 for(int i=0;i<n;i++){
   int *r=rows+i*3,*p=tag+r[0]*3,*y=b+r[1]*26;
   State v;
   int s=v.setup(A+p[1]*26,p[2],y);
   for(int j=0;j<m;j++){
     State z=v;
     out[i*m+j]=s?s:z.play(y,G+4*j);
   }
 }
}
