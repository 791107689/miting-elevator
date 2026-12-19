#include <algorithm>
#include <vector>
#include <cmath>
#include <cstdint>
#include <cassert>
using namespace std;
// Optimize over a perfect recall strategy tree, off-path ties go to the last child.
template<class T> T pick(int n,int k,const int*p,const int*a,T*v,int*out){
 vector<int> at(k,-1);vector<T> best(k,0);
 for(int i=n-1;i>0;--i){
  int h=a[i];
  if(at[h]<0||v[i]>best[h]){
   v[p[h]]+=v[i]-best[h];best[h]=v[i];at[h]=i;
  }
 }
 out[0]=1;
 for(int i=1;i<n;i++)out[i]=out[p[a[i]]]&&(at[a[i]]==i);
 return v[0];
}
extern "C" double improve(int n,int k,int*p,int*a,double*v,int*out){return pick(n,k,p,a,v,out);}
extern "C" int64_t verify(int n,int k,int*p,int*a,int64_t*v,int*out){return pick(n,k,p,a,v,out);}
