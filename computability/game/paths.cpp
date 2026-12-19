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
 int play(int*b,int*g,int*o){
 int delay=g[0],f=g[1],hold=g[2],mode=g[3],stage=0,t0=-1;
 for(;w.t<=220;w.t++){
   w.tick();int r=caught();if(r){o[2*(w.t-50)]=-2;return r;}
   auto x=w.observe(0),y=w.observe(1);
   int*t=o+2*(w.t-50);
   t[0]=(((((x.h*16+x.disp[0]+1)*16+x.disp[1]+1)*8+x.door[0]+1)*8+x.door[1]+1)*4+x.seat+1);
   Cmd z;
   if(x.h){
     int i=x.freecar(1);
     if(x.door[0]>=OPEN&&x.door[1]>=OPEN){
       if(y.h){t[0]=-2;return 10000+w.t;}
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
   t[1]=(((((z.id+1)*16384+z.mask)*3+z.dir+1)*2+z.board)*2+z.hold);w.apply(z,h.act(y,b));
 }
 return 0;
 }
};

extern "C" void traces(int n,int*rows,int*tag,int*A,int*b,int m,int*G,int*out){
 for(int i=0;i<n;i++){
   int *r=rows+i*3,*p=tag+r[0]*3,*y=b+r[1]*26;
   State v;
   int s=v.setup(A+p[1]*26,p[2],y);
   for(int j=0;j<m;j++){
     State z=v; int* u=out+(i*m+j)*344;
     if(s)u[0]=-2; else z.play(y,G+4*j,u);
   }
 }
}
