#include "engine.hpp"
struct Brain {
 int mode, stage=0, wait=-1;
 Cmd act(View x){
   int t=x.t,h=x.h,i=x.freecar(1),a=x.disp[0];
   if(!t)return Cmd::call(-1);
   if(t<26||!h)return {};
   bool together=x.door[0]>=OPEN&&x.door[1]>=OPEN;
   if(mode==9){
     if(i>=0&&t==45)return Cmd::ride(i,bit(13));
     if(i>=0&&t==56&&a==13)return Cmd::ride(i,bit(1));
     return Cmd::keep();
   }
   if(mode==8){
     if(t==34&&x.door[1]==FULL)return Cmd::ride(1,bit(1),false,true);
     if(i>=0&&t==38&&a==12)return Cmd::ride(i,bit(1));
     if(i>=0&&h==12&&t>=46&&a<=10&&!together)return Cmd::ride(i,bit(2));
     return Cmd::keep();
   }
   if(mode==7&&t==41&&x.door[1]==OPEN)stage=9;
   if(mode==7&&stage==9)return Cmd::keep();
   if(mode>=5){
      if(together||i<0)return Cmd::keep();
      if(!stage){
         if(t<(mode==7?44:45))return Cmd::keep();
         stage=1;
         return Cmd::ride(i,mode==5?bit(13)|bit(1):mode==6?bit(9):bit(13));
      }
      if(stage==1){
         if(wait<0)wait=t;
         int delay=mode==5?0:mode==6?13:1;
         if(t<wait+delay)return Cmd::keep();
         stage=2;
      }
      return Cmd::ride(i,bit(1));
   }
   if(mode>=2){
      int dst=mode==2?11:9, recall=mode==2?33:30, stop=mode==2?1:mode==3?13:2;
      if(!stage&&i>=0){stage=1;return Cmd::ride(i,bit(dst),false);}
      if(stage==1){
         if(t<30&&x.disp[1]==12)return {};
         if(i<0){
            if(x.door[1]>=OPEN||x.door[0]>=OPEN)return Cmd::keep();
            return t>=recall?Cmd::call(-1):Cmd{};
         }
         if(t<recall)return Cmd::keep();
         stage=2;return Cmd::ride(i,bit(stop));
      }
      if(i<0||together)return Cmd::keep();
      return Cmd::ride(i,bit(1));
   }
   if(t==34&&x.door[1]==FULL)return Cmd::ride(1,bit(1),false,true);
   if(mode&&t==38&&a==10){stage=1;return {};}
   if(together&&t!=38)return Cmd::keep();
   if(i<0)return Cmd::keep();
   if(stage==1){
      if(t<43)return Cmd::keep();
      stage=2;return Cmd::ride(i,bit(11));
   }
   if(stage==2){
      if(wait<0)wait=t;
      if(t<wait+9)return Cmd::keep();
      stage=3;return Cmd::ride(i,bit(1));
   }
   if(h==12){
      if(t==38&&a==12)return Cmd::ride(i,bit(1));
      if(t>=48&&a==13)return Cmd::ride(i,bit(1));
      return Cmd::keep();
   }
   return Cmd::ride(i,bit(1));
 }
};
// No early credit for double doors. Return type 1 (floor 1), -1 (caught),
// 2 (safe stationary cycle), -2 (nonstationary cycle), 0 (unresolved).
extern "C" int replay(const int*b,int mode,int verbose,int*rec){
 World w; Brain ac{mode}; Hunt p; map<vector<int>,int> visited;
 auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
 int lastchange=0,old=-1,guard=-1;
 for(int j=0;j<26;j++)assert(j==1||(b[j]>=0&&b[j]<200));
 for(;w.t<12000;w.t++){
   int t=w.t;w.tick();View x=w.observe(0),y=w.observe(1);
   rec[0]=t;rec[1]=-1;rec[2]=-1;
   if(pos(0)&&pos(0)==pos(1))return -1;
   if(x.h==1)return 1;
   if(x.h&&y.h&&x.door[0]>=OPEN&&x.door[1]>=OPEN&&guard<0)guard=t;
   if(!x.h||x.h!=old){lastchange=t;old=x.h;}
   if(t>=320){
      auto age=[&](int ts){return ts<0?-999:min(t-ts,220);};
      vector<int>k;
      for(auto&z:w.c)k.insert(k.end(),{z.f,z.d,z.m,z.m==IDLE?0:z.t-t,z.st,z.again,z.just});
      for(auto&z:w.p)k.insert(k.end(),{z.f,z.car});
      for(auto&z:w.last)for(int g:z)k.push_back(age(g));
      k.push_back(w.n);
      for(int j=0;j<w.n;j++)k.insert(k.end(),{w.q[j].f,w.q[j].d,w.q[j].id});
      k.insert(k.end(),{age(p.sent),age(p.land),p.here,p.leg>0,age(p.pressed),age(p.seen),p.prev,age(p.turn),p.which,age(p.jump),age(p.lag),ac.stage,age(ac.wait)});
      auto r=visited.emplace(k,t);
      if(!r.second){rec[1]=r.first->second;rec[2]=guard;return x.h&&rec[1]>=lastchange?2:-2;}
   }
   Cmd a=ac.act(x),z=p.act(y,b);
   if(verbose&&t>=26&&t<=180&&(a.id>=0||z.id>=0||a.dir||t==38||guard==t))
      printf("t=%4.1f A=%2d B=%2d Alice=%2d Bob=%2d act=[%d,%d,%d,%d,%d]\n",.5*t,w.c[0].f,w.c[1].f,pos(0),pos(1),a.id,a.mask,a.dir,a.board,a.hold);
   w.apply(a,z);
 }
 return 0;
}
