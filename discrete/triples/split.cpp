// Perfect recall. Split opponents by public View, then programs by identical actual commands.
#include "engine.hpp"
using Key=array<int,6>;
struct Self {
 int id; Escape a;Hand h;Align l;Hunt b;
 Self(int id,int role):id(id),h{role},l(role-13){}
};
struct Other {Self s; World w; Other(int id,int role):s(id,role){}};
struct Splitter{
 int side,n,m,last;int* A;int* B;int* tag;int* label;int* pay;
 vector<int> parent,choice,tt;
 int maxDepth=0;
 Cmd act(Self &r,int player,View v){
   if(player==1)return r.b.act(v,B+26*r.id);
   auto t=tag+3*r.id;
   if(t[0]<0)return r.a.act(v,A+26*t[1],t[2]);
   return t[0]<13?r.h.act(v):r.l.act(v);
 }
 int at(int i,int j){return side?j*m+i:i*m+j;}
 void emit(int seq,vector<Self> const &rows,vector<Other> const &cols){
   for(auto&r:rows)for(auto&c:cols){int k=at(r.id,c.s.id);assert(label[k]==-1);label[k]=seq;}
 }
 int node(int up,int t){
   int e=parent.size();parent.push_back(up);tt.push_back(t);return e;
 }
 int arc(int e){int q=choice.size();choice.push_back(e);return q;}
 void build(vector<Self> rows,vector<Other> cols,int seq){
   if(cols.empty())return;
   if(rows.size()==1){emit(seq,rows,cols);return;}
   int t=cols[0].w.t;maxDepth=max(maxDepth,t);
   map<Key,vector<Other>> byObs;
   for(auto&c:cols){
     auto &w=c.w;assert(w.t==t);w.tick();View v=w.observe(side);
     auto pos=[&](int i){auto r=w.p[i];return r.car<0?r.f:w.c[r.car].m==CLOSE?r.f:0;};
     bool loss=pos(0)&&pos(0)==pos(1);
     if(loss||(w.p[0].car<0&&(w.p[0].f==1||(w.p[1].car<0&&w.observe(0).door[0]>=OPEN&&w.observe(0).door[1]>=OPEN)))){
        for(auto&r:rows){int k=at(r.id,c.s.id);assert(pay[k]==int(!loss));assert(label[k]==-1);label[k]=seq;}
        continue;
     }
     Key k={v.h,v.disp[0],v.disp[1],v.door[0],v.door[1],v.seat};
     byObs[k].push_back(move(c));
   }
   for(auto&pr:byObs){
     auto &cc=pr.second;
     if(t>=last){
        int e=node(seq,t);
        for(auto&r:rows)emit(arc(e),{r},cc);
        continue;
     }
     View v=cc.front().w.observe(side);
     map<Key,pair<Cmd,vector<Self>>> byAct;
     for(auto r:rows){
       Cmd z=act(r,side,v);
       Key key={z.id,z.mask,z.dir,z.board,z.hold,0};
       auto &g=byAct[key];g.first=z;g.second.push_back(move(r));
     }
     int e=byAct.size()>1?node(seq,t):-1;
     for(auto&it:byAct){
       int q=e>=0?arc(e):seq;auto &rr=it.second.second;
       if(rr.size()==1){emit(q,rr,cc);continue;}
       vector<Other> nxt=cc;
       for(auto&c:nxt){
         auto &w=c.w;Cmd z=it.second.first,op=act(c.s,1-side,w.observe(1-side));
         if(!side)w.apply(z,op);else w.apply(op,z);
         w.t++;
       }
       build(move(rr),move(nxt),q);
     }
   }
 }
 void run(){
    choice.push_back(-1);vector<Self> rows;vector<Other> cols;
    for(int i=0;i<(side?m:n);i++)rows.emplace_back(i,side?-1:tag[3*i]);
    for(int i=0;i<(side?n:m);i++)cols.emplace_back(i,side?tag[3*i]:-1);
    build(move(rows),move(cols),0);
    for(int i=0;i<n*m;i++)assert(label[i]>=0);
 }
};
extern "C" void* tree(int s,int n,int m,int last,int*A,int*B,int*tag,int*label,int*pay,int*counts){
 auto*x=new Splitter{s,n,m,last,A,B,tag,label,pay};
 x->run();counts[0]=x->parent.size();counts[1]=x->choice.size();counts[2]=x->maxDepth;
 return x;
}
extern "C" void readtree(void*p,int*a,int*b,int*c){
 auto x=(Splitter*)p;
 copy(x->parent.begin(),x->parent.end(),a);copy(x->choice.begin(),x->choice.end(),b);
 copy(x->tt.begin(),x->tt.end(),c);delete x;
}
