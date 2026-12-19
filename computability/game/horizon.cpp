#include "engine.hpp"
extern "C" void scan(int n,int*par,int*A,int*B,int*T,int*mat){
#pragma omp parallel for num_threads(2)
 for(int j=0;j<n;j++){
   int i=par[2*j],k=par[2*j+1];int *tag=T+3*i;int role=tag[0];
   Escape ac;Hunt bc;Hand man{role};Align al(role>=13?role-13:0);
   World w;int*o=mat+j*10;
   auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
   for(;w.t<=220;w.t++){
      int t=w.t;w.tick();View x=w.observe(0),y=w.observe(1);
      if(pos(0)&&pos(0)==pos(1)){o[0]=-t;break;}
      if(x.h==1){o[0]=t;break;}
      if(x.h&&y.h&&x.door[0]>=OPEN&&x.door[1]>=OPEN&&!o[1])o[1]=t;
      if(t==50){o[2]=x.h;o[3]=y.h;o[4]=x.disp[0];o[5]=x.disp[1];o[6]=w.c[0].f;o[7]=w.c[1].f;o[8]=w.c[0].m;o[9]=w.c[1].m;}
      Cmd tx=role<0?ac.act(x,A+26*tag[1],tag[2]):role<13?man.act(x):al.act(x);
      w.apply(tx,bc.act(y,B+26*k));
   }
 }
}
