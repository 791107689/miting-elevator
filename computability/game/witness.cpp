#include "engine.hpp"
struct Alice {
 Escape start; int branch=-1, stage=0,t0=-1;
 Cmd step(View x,int*g){
    int t=x.t;if(t<50)return start.act(x,g,0);
    if(!x.h)return {};
    if(t==68)branch=x.disp[0];
    if(x.door[0]>=OPEN&&x.door[1]>=OPEN)return Cmd::keep();
    int i=x.freecar(1);
    if(i<0){if(x.door[0]==CLOSE||x.door[1]==CLOSE)return Cmd::keep();return t0>=0||t>=51?Cmd::call(-1):Cmd{};}
    if(t0<0)t0=t;
    int delay=branch==7||branch==13?14:branch==8?9:branch==11?10:1000;
    int f=branch==13||branch==11?2:10,hold=branch==13?2:branch==8?0:13;
    bool empty=branch==7||branch==11;
    if((!stage&&t-t0<delay)||(stage==1&&t-t0<hold))return Cmd::keep();
    int dest=stage==0&&f!=x.h?f:1;
    bool board=stage||!empty;
    stage++;t0=-1;
    return Cmd::ride(i,bit(dest),board);
 }
};
extern "C" int replay(int*g,int*b,int verbose,int*tr){
 World w;Hunt bc;Alice a;
 auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
 for(;w.t<=500;w.t++){
    w.tick();View x=w.observe(0),y=w.observe(1);
    if(pos(0)&&pos(0)==pos(1))return -w.t;
    if(x.h==1)return w.t;
    Cmd z=a.step(x,g),v=bc.act(y,b);
    if(verbose&&(w.t==68||z.id>=0||z.dir||w.t==56))printf("%4.1f Alice %d sees %d,%d doors %d,%d choice %d,%d,%d,%d,%d\n",w.t*.5,x.h,x.disp[0],x.disp[1],x.door[0],x.door[1],z.id,z.mask,z.board,z.dir,z.hold);
    int f[11]={x.h,x.disp[0],x.disp[1],x.door[0],x.door[1],x.seat,z.id,z.mask,z.board,z.dir,z.hold};
    copy(f,f+11,tr+11*w.t);
    if(verbose)fflush(stdout);
    w.apply(z,v);
 }
 return 0;
}
