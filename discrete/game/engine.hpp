// Half-second discrete simulator. Strategies receive a View, never a World.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <cstdlib>
#include <array>
using namespace std;
constexpr int bit(int i){return 1<<i;}
constexpr int all=16382;
enum Phase{IDLE,MOVE,OPEN,FULL,CLOSE};
struct Car{
 int f=1,d=0,m=IDLE,t=0,st=0; bool again=false,just=false;
 void start(int mode,int time){m=mode;t=time;}
 void go(int now){
   assert(st && !(st&bit(f)));
   if(!d|| !(st&(d>0?(-bit(f+1)):(bit(f)-1))))d=(st&-bit(f+1))?1:-1;
   start(MOVE,now+2); again=false;just=true;
 }
 void open(int now,bool repeat=false){start(OPEN,now+4);again=repeat;}
 void tick(int now){
   just=false;if(t!=now||m==IDLE)return;
   if(m==MOVE){
     f+=d;assert(f>=1&&f<=13);
     if(st&bit(f)){st^=bit(f);open(now);}
     else {assert(st);t+=2;}
   }else if(m==OPEN){start(FULL,now+10);}
   else if(m==CLOSE){if(st)go(now);else {m=IDLE;d=0;again=false;}}
   else if(m==FULL){start(CLOSE,now+4);}
 }
};
struct Call{int f,d,id;};
struct Player{int f,car=-1;};
struct View{
 int t,h,disp[2],door[2],seat;
 int freecar(int i)const{return door[i]==FULL?i:door[1-i]==FULL?1-i:-1;}
};
struct Cmd{
 int id=-1,mask=0,dir=0;bool board=false,hold=false;
 static Cmd ride(int i,int mask,bool board=true,bool hold=false){return {i,mask,0,board,hold};}
 static Cmd call(int d){return {-1,0,d,false,false};}
 static Cmd keep(){return {-1,0,0,false,true};}
};
struct World{
 Car c[2];Player p[2]={{12},{1}};
 int t=0;Call q[28];int n=0,last[14][2];bool log=false;
 World(){for(auto&r:last)r[0]=r[1]=-1000;}
 void del(int i){for(int j=i+1;j<n;j++)q[j-1]=q[j];n--;}
 void tick(){
   for(auto&v:c)v.tick(t);
   for(int i=n-1;i>=0;i--){
      auto&z=q[i];
      for(int j=0;j<2;j++)if(c[j].m==FULL&&c[j].f==z.f&&(z.id==j||z.id==-1)){del(i);break;}
   }
   for(auto&r:p)if(r.car>=0&&c[r.car].m==FULL){r.f=c[r.car].f;r.car=-1;}
 }
 View observe(int i)const{
   auto r=p[i];View a{t,r.car<0?r.f:0,{-1,-1},{-1,-1},r.car};
   for(int j=0;j<2;j++){
     if(r.car<0||r.car==j)a.disp[j]=c[j].f;
     if(r.car<0&&c[j].f==r.f&&c[j].m>=OPEN)a.door[j]=c[j].m;
   }
   return a;
 }
 void service(int user,int d){
   int h=p[user].f;
   for(auto&z:c)if(z.f==h&&z.m==CLOSE){z.open(t,true);return;}
   for(auto&z:c)if(z.f==h&&(z.m==FULL||(z.m==OPEN&&z.again)))return;
   if((h==1&&d<0)||(h==13&&d>0)||t-last[h][d<0]<8)return;
   for(int k=0;k<n;k++)if(q[k].f==h&&q[k].d==d)return;
   last[h][d>0]=t;assert(n<26);q[n++]={h,d,-1};
 }
 void dispatch(bool before=false){
   for(int k=0;k<n;k++){
     auto&v=q[k];if(v.id!=-1)continue;
     int best=-1;array<int,3> bc={999,0,0};
     bool both=c[0].m%3==0&&c[1].m%3==0;
     for(int i=0;i<2;i++){
       auto&x=c[i];int dz=abs(x.f-v.f),dt=999;
       bool has=x.st&bit(v.f);
       if(x.m==IDLE||x.m==FULL)dt=2*dz+((!both&&dz&&x.m==FULL)?4:0);
       if(x.m==MOVE&&x.d==v.d&&(v.f-x.f)*x.d>0){
         int between=bit(max(x.f,v.f))-bit(min(x.f,v.f)+1);
         dt=(dz-1)*2+x.t-t+8*__builtin_popcount(x.st&between);
         if(dt<=2&&!has&&!(before&&x.just))continue;
       }
       array<int,3> score={dt,has?0:1,i};if(dt!=999&&score<bc){bc=score;best=i;}
     }
     if(best<0)continue;
     v.id=best;auto&x=c[best];
     if(log)printf("  %.1f hall %d%c -> %c\n",t*.5,v.f,v.d>0?'+':'-','A'+best);
     if(x.f==v.f){if(x.m==IDLE)x.open(t);else{del(k);k--;}continue;}
     x.st|=bit(v.f);
     if(x.m==IDLE)x.go(t);else if(x.m==FULL)x.start(CLOSE,t+4);
   }
 }
 void apply(Cmd a,Cmd b){
   Cmd acts[2]={a,b};
   for(int i=0;i<2;i++)if(acts[i].id>=0){
     auto z=acts[i];auto&x=c[z.id];assert(x.m==FULL&&p[i].f==x.f&&p[i].car<0);
     x.st|=(z.mask&all&~bit(x.f));
     if(z.board&&x.st)p[i].car=z.id;
   }
   for(auto&x:c)if(x.m==FULL&&x.st)x.start(CLOSE,t+4);
   if(n)dispatch(true);
   for(int i=1;i>=0;i--)if(acts[i].dir){service(i,acts[i].dir);dispatch(false);}
   for(int i=0;i<2;i++)if(acts[i].hold&&p[i].car<0)
     for(auto&x:c)if(x.f==p[i].f&&x.m==CLOSE)x.open(t,true);
 }
};

struct Escape{
 int u=-1,ret=-1,steps=0,travel=0,wait=-1,send=-1,car=1,prev=1,down=0,stuck=0,seen=0,was=-1;
 Cmd act(View v,const int*g,int prim){
   int t=v.t,h=v.h;if(!h)return {};
   if(t==0)return Cmd::call(-1);
   int d=v.disp[0];
   if(d!=prev){down=d<prev;prev=d;stuck=t;}
   if(t-stuck>=2)seen|=bit(d);
   if(u<0&&d>=g[0])u=t;
   if(t==23&&prim)return Cmd::call(1);
   if(t<26)return {};
   int i=v.freecar(car);
   if(v.door[0]>=OPEN&&v.door[1]>=OPEN)return Cmd::keep();
   if(send>=0){
     if(t-send>=5&&i<0)return Cmd::call(h==1?1:-1);
     if(i<0)return {};
     if(t-send<5)return Cmd::keep();
     send=-1;travel=1;car=i;wait=t;
   }
   if(!travel){
     if(i<0){
       if(v.door[car]==CLOSE&&was>=0&&t-was<g[2])return {};
       return Cmd::keep();
     }
     if(u<0||t<u+g[1]){
       if(g[3]==0)return Cmd::keep();
       was=t;return Cmd::ride(i,bit(g[3]),false,g[2]==0);
     }
     bool pred[12]={d>=12,d==11,down!=0,t>=40,t>=36,t>=44,
                    !!(seen&bit(9)),!!(seen&bit(10)),!!(seen&bit(11)),t-stuck>=2,t-u>=6,d<=9};
     int z=pred[g[4]],leaf=2*z+int(pred[g[5+z]]);
     int a=g[7+2*leaf],b=g[8+2*leaf];
     travel=1;car=i;wait=-1;
     int opts=bit(a)|(b?bit(b):0);
     if(g[15+leaf]&&a!=1){send=t;return Cmd::ride(i,opts,false);}
     return Cmd::ride(i,opts);
   }
   if(i<0){if(v.door[0]==CLOSE||v.door[1]==CLOSE)return Cmd::keep();return Cmd::call(-1);}
   if(wait<0||ret!=h){ret=h;wait=t;steps++;}
   int o=v.disp[1-i];
   int mode=g[h==13?19:h==2?20:(o>h?21:22)];
   if(steps>g[25])mode=0;
   int age=t-wait;
   if((mode==1&&age<g[23])||(mode==2&&o>h&&age<g[23]+20)||
      (mode==3&&o<h&&age<g[23]+16)||(mode==4&&o==1&&age<g[23]+32)||
      (mode==5&&age<1000))return Cmd::keep();
   if(mode==6&&h<13&&steps<=2){send=t;return Cmd::ride(i,all&-bit(h+1),false);}
   int dst=1;
   if(mode==7&&h>2)dst=2;
   if(mode==8&&h>3)dst=3;
   if(mode==9)dst=g[24];
   if(dst==h)dst=1;
   wait=-1;car=i;return Cmd::ride(i,bit(dst));
 }
};

struct Hunt{
 int sent=-1,land=-1,here=-1,leg=0,pressed=-1,seen=-1,prev=1,turn=-1,which=-1,jump=-1,lag=-1;
 Cmd act(View v,const int*g){
   int t=v.t,h=v.h;if(!h)return {};
   if(t==0)return Cmd::call(1);
   int f=v.disp[1],i=v.freecar(0);
   if(f!=prev){if(f<prev&&prev>=11&&turn<0)turn=t;prev=f;jump=t;}
   if(f>=12&&seen<0)seen=t;
   if(sent<0){
     if(i<0)return {};
     if(t<4+(g[2]>=100?0:g[2]))return Cmd::keep();
     sent=t;int mask=g[1]|(g[0]>1&&g[0]<=13?bit(g[0]):0);
     if(g[0]==1){land=t;here=1;return Cmd::ride(i,mask,false);}
     return Cmd::ride(i,mask);
   }
   if(land<0){
     // Extra manual Bob: take one or more interruptions at floor nine.
     if(h==9 && g[2]>=104){
       if(lag<0)lag=t+g[2]-100;
       if(t<lag){
         if(i>=0)return Cmd::ride(i,bit(12),false,lag-t==4||lag-t>=8);
         if(t==lag-4)return Cmd::keep();
         return {};
       }
     }
     if(i<0)return {};
     if(h!=g[0]){
       if(g[0]==14&&h>=12){
          land=t;here=h;leg=1;
          int target=h==g[4]?1:g[4];return Cmd::ride(i,bit(target));
       }
       return Cmd::ride(i,0);
     }
     land=t;here=h;
     int add=g[3];if(add!=0&&add!=h)return Cmd::ride(i,bit(add),false);
     return {};
   }
   if(h!=here){here=h;leg++;land=t;pressed=-1;which=-1;}
   if(which<0&&t>=land+4){
     bool pred[12]={f>=12,f==13,f<h,f==h,t-jump>=2,turn!=-1,seen>=0,f==11,f>=10,t>=44,t>=40,f<=9};
     int z=pred[g[5]];which=2*z+int(pred[g[6+z]]);
   }
   if(which<0)return {};
   int mode=g[8+3*which],offset=g[9+3*which],when=g[10+3*which];
   int at=(mode==0?land+offset:mode==1?when:mode==2?(turn<0?when:min(when,turn+offset)):
          mode==3?(f<=h+g[21]&&f>=h?0:when):mode==4?(f==13?0:when):mode==5?land+4:9999);
   if(i>=0&&t>=land+4&&(pressed>=0||leg>0||t>=at)){
      int dest=g[4];
      switch(g[22]){
       case 1:dest=(f==h?1:f);break;
       case 2:dest=(f>=h?min(13,f+1):1);break;
       case 3:dest=(f<h?1:13);break;
       case 4:dest=leg?g[4]:1;break;
       case 5:dest=leg?1:g[4];break;
       case 6:dest=leg?12:g[4];break;
      }
      if(h==dest)dest=h==1?12:1;
      if(!leg&&g[23]&&h>1&&h<13&&t<land+g[24])return {};
      if(leg&&g[25]&&t<land+g[25])return {};
      return Cmd::ride(i,bit(dest));
   }
   if(pressed<0&&t>=at)pressed=t;
   if(pressed>=0){
     int sign=h==1?1:h==13?-1:((g[20]&&t-pressed>=8&&t-pressed<16)?1:-1);
     return Cmd::call(sign);
   }
   return {};
 }
};

int game(const int *a,const int*b,int prim,int limit,bool log=0,uint64_t*obs=nullptr){
 World w;Escape ac;Hunt bc;w.log=log;uint64_t key=0;
 auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
 for(;w.t<=limit;w.t++){
   w.tick();View x=w.observe(0),y=w.observe(1);
   if(log)printf("%5.1f  A=%2d/%d B=%2d/%d alice=%2d bob=%2d  ",.5*w.t,w.c[0].f,w.c[0].m,w.c[1].f,w.c[1].m,pos(0),pos(1));
   if(obs&&w.t>=10){
     key=key*13+(x.disp[0]-1);
     if(w.t==26){*obs=key;return 0;}
   }
   if(pos(0)&&pos(0)==pos(1))return -1;
   if(x.h==1)return 1;
   if(x.h&&y.h&&x.door[0]>=OPEN&&x.door[1]>=OPEN)return 2;
   Cmd ax=ac.act(x,a,prim),by=bc.act(y,b);
   if(log)printf("pick %d:%d/%d/%d/%d. %d:%d/%d/%d/%d\n",ax.id,ax.mask,ax.board,ax.hold,ax.dir,by.id,by.mask,by.board,by.hold,by.dir);
   w.apply(ax,by);
 }
 return 0;
}
extern "C" void batch(int n,int m,int*aa,int*bb,int limit,int8_t*out){
 #pragma omp parallel for schedule(dynamic,4) num_threads(3) if(n*m>=1500)
 for(int idx=0;idx<2*n*m;idx++){
   int i=idx/m,j=idx%m;out[idx]=game(aa+26*(i%n),bb+26*j,i/n,limit);
 }
}
extern "C" void histories(int m,int*aa,int*bb,uint64_t*out){
 for(int i=0;i<2*m;i++) game(aa,bb+26*(i%m),i/m,26,false,out+i);
}
extern "C" int watch(int*a,int*b,int prim,int steps){int r=game(a,b,prim,steps,true);printf("result %d\n",r);fflush(stdout);return r;}
struct Hand{int role,did=0,last=-1,u=-1,aim=-1,prev=1;
Cmd act(View v){if(!v.h)return {};int t=v.t,a=v.disp[0],h=v.h,i=v.freecar(1);
if(!t)return Cmd::call(-1);
if(role>=9&&t==23)return Cmd::call(1);
if(t<26)return {};
if(v.door[0]>=OPEN&&v.door[1]>=OPEN)return Cmd::keep();
if(role==11&&!did){
 if(a>=11&&i>=0){did=1;return Cmd::ride(i,bit(1));}
 if(i>=0)return Cmd::ride(i,bit(1),false,t>=38);
 if(t==28||t==34)return Cmd::keep();
 return {};
}
if(role==10||(v.door[0]>=OPEN&&v.door[1]>=OPEN))return Cmd::keep();
if(!did){
if(a==7&&prev<7)aim=t+8;
prev=a;
if(u<0&&a>=(role==12?10:11))u=t;
int start=u<0?9999:u+(role==7?9:role==8?10:0);
int target=role==6?13:role==8?2:1;
if(v.door[0]>=OPEN)return Cmd::keep();
if(t<start){
if(u<0&&t<aim&&t>=36){
  if(i>=0)return Cmd::ride(i,bit(target),false,aim-t>=8||aim-t==4);
  if(t==aim-4)return Cmd::keep();
  return {};
}
if(i>=0)return Cmd::ride(i,bit(target),false,t==32||(t>=36&&(u<0||u==t)));
if(t==28||t==start-4)return Cmd::keep();
return {};}
if(i<0)return Cmd::keep();
if(role==7&&a>12)return Cmd::keep();
int mid[13]={0,11,10,8,6,4,0,0,0,0,0,0,0};
did=1;
return Cmd::ride(i,bit(target)|(mid[role]?bit(mid[role]):0));}
if(i<0)return Cmd::keep();
if(role==6&&h==13){if(a>=12)return Cmd::keep();
return Cmd::ride(i,bit(2));}
if(h==2&&(role==6||role==8)){if(last<0)last=t;
if(a!=2&&t<last+9)return Cmd::keep();
return Cmd::ride(i,bit(1));}
if(role>0&&role<6&&a>h)return Cmd::keep();
return Cmd::ride(i,bit(1));}
};
// Nine-first histories. Reassign the two staggered clocks of Relay.
struct Align{
 int role,ten=-1,base=36,u=-1,goal=-1,mode=-1; Hand old;
 explicit Align(int r):role(r),old{r}{}
 Cmd act(View v){
   if(old.did || v.t<26)return old.act(v);
   int t=v.t,a=v.disp[0],i=v.freecar(1);
   if(!v.h)return {};
   if(v.door[0]>=OPEN)return Cmd::keep();
   if(a==10&&ten<0)ten=t;
   if(a==10&&t==ten+2)base=ten+10;
   if(a>=11&&u<0)u=t;
   int target=(role==6?13:(role==8?2:1));
   auto aim=[&](int at){
     int d=at-t;
     bool hold=(d>=8||d==4);
     if(i>=0)return Cmd::ride(i,bit(target),false,hold);
     return hold?Cmd::keep():Cmd{};
   };
   if(u<0){
      int at=base+(role==7?2:0);
      if(t<at)return aim(at);
      if(role==0||role==1||role==7)return Cmd::keep();
      if(t<base+2)return {};
      return Cmd::keep();
   }
   if(mode<0){
      mode=role;
      if(u>base && role!=6 && role!=8){
        int dt=u-base;
        if(dt<=2)mode=role==7?0:role==0?7:role==1?9:10;
        else {
          bool first=(dt%4==0 || dt%4==3);
          int d=first?0:2, g=first?1:3;
          mode=role==d?0:role==g?1:role==4?7:role==5?9:10;
        }
      }
      if(mode==8||mode==9)goal=u+10;
      else if(mode==7)goal=u+9;
      else if(u>base&&mode==6)goal=u+4;
      else goal=u;
   }
   if(mode==10)return Cmd::keep();
   if(t<goal)return aim(goal);
   if(i<0)return Cmd::keep();
   if((mode==7||mode==9)&&a>12)return Cmd::keep();
   int mid[10]={0,11,10,8,6,4,0,0,0,0};
   old.did=1;old.role=mode==9?7:mode;
   return Cmd::ride(i,bit(target)|(mid[mode]?bit(mid[mode]):0));
 }
};


int manual(int role,const int*b,int prim,int limit,bool log=0,uint64_t*obs=nullptr){
 World w;Align replay(role-20);Hand ac{role};Hunt bc;w.log=log;uint64_t key=0;
 auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
 for(;w.t<=limit;w.t++){
   w.tick();View x=w.observe(0),y=w.observe(1);
   if(log)printf("%5.1f  A=%2d/%d B=%2d/%d alice=%2d bob=%2d  ",.5*w.t,w.c[0].f,w.c[0].m,w.c[1].f,w.c[1].m,pos(0),pos(1));
   if(obs&&w.t>=10){
     key=key*13+(x.disp[0]-1);
     if(w.t==26){*obs=key;return 0;}
   }
   if(pos(0)&&pos(0)==pos(1))return -1;
   if(x.h==1)return 1;
   if(x.h&&y.h&&x.door[0]>=OPEN&&x.door[1]>=OPEN)return 2;
   Cmd ax=(role>=20?replay.act(x):ac.act(x)),by=bc.act(y,b);
   if(log)printf("pick %d:%d/%d/%d/%d. %d:%d/%d/%d/%d\n",ax.id,ax.mask,ax.board,ax.hold,ax.dir,by.id,by.mask,by.board,by.hold,by.dir);
   w.apply(ax,by);
 }
 return 0;
}
extern "C" void supplement(int m,int*bb,int8_t*out){
for(int j=0;j<m;j++)out[j]=manual(11,bb+26*j,0,320);
}
extern "C" void hand(int m,int*bb,int8_t*out){
 for(int j=0;j<m;j++)for(int i=0;i<11;i++)out[j*11+i]=manual(i,bb+26*j,0,320);
}

extern "C" int handtrace(int role,int*b){int v=manual(role,b,0,220,true);printf("result %d\n",v);fflush(stdout);return v;}

extern "C" void ten(int m,int*bb,int8_t*out){for(int j=0;j<m;j++)out[j]=manual(12,bb+26*j,0,320);}

extern "C" void aligned(int m,int*bb,int8_t*out){
 for(int j=0;j<m;j++)for(int i=0;i<9;i++)out[j*9+i]=manual(i+20,bb+26*j,0,320);
}
// Cycle test for stationary nine-first histories.
#include <vector>
#include <map>
int stationary(int role,const int*b,int *pair){
 World w;Align a(role);Hunt p; map<vector<int>,int> visited;
 for(int i=0;i<26;i++)assert(i==1 || (0<=b[i]&&b[i]<=200));
 for(;w.t<4096;w.t++){
  w.tick();View x=w.observe(0),y=w.observe(1);int t=w.t;
  if(x.h!=12 || x.disp[0]>=11 || a.old.did || a.u!=-1 || w.p[1].f==12)return -1;
  if(t>=320 && p.sent>=0){
   auto age=[&](int ts){return ts<0?-999:min(t-ts,220);};
   vector<int> k;
   for(auto&z:w.c)k.insert(k.end(),{z.f,z.d,z.m,z.m==IDLE?0:z.t-t,z.st,z.again,z.just});
   for(auto&z:w.p)k.insert(k.end(),{z.f,z.car});
   for(auto&z:w.last)for(int g:z)k.push_back(age(g));
   k.push_back(w.n);
   for(int j=0;j<w.n;j++)k.insert(k.end(),{w.q[j].f,w.q[j].d,w.q[j].id});
   k.insert(k.end(),{age(a.ten),age(a.base),a.mode,a.goal,age(p.sent),age(p.land),p.here,p.leg>0,age(p.pressed),age(p.seen),p.prev,age(p.turn),p.which,age(p.jump),age(p.lag)});
   auto r=visited.emplace(k,t);
   if(!r.second){pair[0]=r.first->second;pair[1]=t;return 1;}
  }
  Cmd ax=a.act(x),by=p.act(y,b);w.apply(ax,by);
 }
 return 0;
}
extern "C" void periods(int m,int*bb,int*out){
 for(int j=0;j<m;j++)for(int i=0;i<9;i++){
  int* v=out+3*(9*j+i);v[0]=stationary(i,bb+26*j,v+1);
 }
}
// All remaining deterministic matches. Equal canonical records imply a repeated future.
// Only compare exact vectors. All absolute time tests have expired after 320 ticks.
int resolve_one(int row,const int*g,const int*b,int prim,int*extra){
 World w; Escape ac; Hunt bc; Hand man{row};Align al(row>=13?row-13:0);
 // Direct replay. Save a single reference state at geometrically spaced times.
 vector<int> ref,key;ref.reserve(105);key.reserve(105);
 int ref_t=-1,span=64,location=-1;bool still=false;
 auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
 for(;w.t<=12000;w.t++){
  int t=w.t;w.tick();View x=w.observe(0),y=w.observe(1);
  if(pos(0)&&pos(0)==pos(1))return -1;
  if(x.h==1)return 1;
  if(x.h&&y.h&&x.door[0]>=OPEN&&x.door[1]>=OPEN)return 2;
  if(t>=320){
    auto age=[&](int ts){return ts<0?-999:min(t-ts,220);};
    auto &p=bc;auto &k=key;
    k.clear();
    for(auto&z:w.c)k.insert(k.end(),{z.f,z.d,z.m,z.m==IDLE?0:z.t-t,z.st,z.again,z.just});
    for(auto&z:w.p)k.insert(k.end(),{z.f,z.car});
    for(auto&z:w.last)for(int j:z)k.push_back(age(j));
    k.push_back(w.n);
    for(int j=0;j<w.n;j++)k.insert(k.end(),{w.q[j].f,w.q[j].d,w.q[j].id});
    k.insert(k.end(),{age(p.sent),age(p.land),p.here,p.leg>0,age(p.pressed),age(p.seen),p.prev,age(p.turn),p.which,age(p.jump),age(p.lag)});
    if(row<0){
       auto &a=ac;int wt=a.wait<0?-1:min(1001,t-a.wait);
       k.insert(k.end(),{age(a.u),a.ret,min(220,a.steps),a.travel,wt,age(a.send),a.car,a.prev,a.down,age(a.stuck),a.seen,age(a.was)});
    }else{
       auto &a=row<13?man:al.old;
       k.insert(k.end(),{a.role,a.did,age(a.last),age(a.u),age(a.aim),a.prev});
       if(row>=13)k.insert(k.end(),{age(al.ten),age(al.base),age(al.u),age(al.goal),al.mode});
    }
    if(x.h!=location||!x.h)still=false;
    if(ref_t>=0 && k==ref){*extra=t-ref_t;return still?3:-2;}
    if(ref_t<0||t>=ref_t+span){
       if(ref_t>=0)span*=2;
       ref=k;ref_t=t;location=x.h;still=(location!=0);
    }
  }
  Cmd ax=row<0?ac.act(x,g,prim):row<13?man.act(x):al.act(x);
  Cmd by=bc.act(y,b);w.apply(ax,by);
 }
 return 0;
}
extern "C" void resolve_batch(int count,int*idx,int*aa,int*bb,int*ans){
 #pragma omp parallel for schedule(dynamic,32) num_threads(3)
 for(int i=0;i<count;i++){
   int*pt=idx+4*i;
   ans[2*i]=resolve_one(pt[0],aa+26*pt[1],bb+26*pt[2],pt[3],ans+2*i+1);
 }
}
