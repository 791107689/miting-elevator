#include "split.cpp"
#include <bitset>
#include <memory>
constexpr int N=1024;
using Set=bitset<N>;
#define FOR(v,S) for(int v=(S)._Find_first();v<N;v=(S)._Find_next(v))
struct Reach {
  Set win;
  Set joint[N];
  void add(const Reach &other){
    win|=other.win;
    FOR(i,other.win)joint[i]|=other.joint[i];
  }
};
struct Scan {
  int n; vector<Set> term,third;
  vector<vector<int>> node,arc;
  Scan(int n,int l,int h):n(n),term(l),third(n*(n-1)/2),node(l),arc(h){}
  Set& G(int i,int j){return third[(j*(j-1)>>1)+i];}
  void annotate(Set s,Set z){
    if(z.none())return;
    FOR(j,s)for(int i=s._Find_first();i<j;i=s._Find_next(i))G(i,j)|=z;
  }
  void pairproduct(const Reach& a,Set z){
    if(z.none())return;
    FOR(j,a.win)for(int i=a.joint[j]._Find_first();i<j;i=a.joint[j]._Find_next(i))G(i,j)|=z;
  }
  void join(Reach &a,const Reach& b){
    assert((a.win&b.win).none());
    pairproduct(b,a.win);
    pairproduct(a,b.win);
    FOR(i,a.win)a.joint[i]|=b.win;
    FOR(i,b.win)a.joint[i]|=a.win;
    a.add(b);
  }
  void descend(Reach& base,int u){
    Set s=term[u];
    annotate(s,s);
    if(node[u].empty()){
      base.win|=s;
      FOR(i,s)base.joint[i]|=s;
      return;
    }
    auto st=make_unique<Reach>();
    st->win=s;
    FOR(i,s)st->joint[i]=s;
    for(int e:node[u]){
      auto q=make_unique<Reach>();
      for(int z:arc[e])descend(*q,z);
      join(*st,*q);
    }
    base.add(*st);
  }
};
extern "C" int scan(int n,int m,int L,int H,int *lab,int *p,int *a,int *P,int *stats,int*ids,int size,int*deg){
 assert(n<=N);
 Scan s(n,L,H);
 for(int i=0;i<m*n;i++)if(P[i])s.term[lab[i]].set(i%n);
 for(int i=0;i<H;i++)s.node[p[i]].push_back(i);
 for(int i=1;i<L;i++)s.arc[a[i]].push_back(i);
 auto root=make_unique<Reach>();s.descend(*root,0);
 int total=0, pair=0, missing=0, all=0;assert(root->win.count()==n);
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
   bool x=root->joint[i][j];
   if(!x)pair++;
   for(int k=j+1;k<n;k++){
      total++;
      if(!x||!root->joint[i][k]||!root->joint[j][k])continue;
      all++;
      if(s.G(i,j)[k]||s.G(i,k)[j]||s.G(j,k)[i])continue;
      if(missing<size){ids[3*missing]=i;ids[3*missing+1]=j;ids[3*missing+2]=k;}
      deg[i]++;deg[j]++;deg[k]++;
      missing++;
   }
 }
 stats[0]=total;stats[1]=pair;stats[2]=all;stats[3]=missing;
 return missing;
}
