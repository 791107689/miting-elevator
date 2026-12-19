#include <vector>
#include <cassert>
using namespace std;
extern "C" void closure(int n,int k,int*p,int*a,bool*mask){
 vector<int>first(k,-1);vector<bool>used(k);
 for(int i=n-1;i>0;i--){int h=a[i];first[h]=i;if(mask[i]){mask[p[h]]=1;used[h]=true;}}
 mask[0]=true;
 for(int h=0;h<k;h++)if(mask[p[h]]&&!used[h])mask[first[h]]=true;
}
// Simultaneous deviations at all early Bob choices.
#include <cstdint>
extern "C" void parallelCut(int n,int k,int*p,int*a,int*h,int64_t*v,int*out,int lim,int64_t threshold){
 vector<int>best(k,-1);vector<int64_t>z(k,0);
 for(int i=n-1;i>0;i--){
  int x=a[i]; if(best[x]<0||v[i]<z[x]){v[p[x]]+=v[i]-z[x];best[x]=i;z[x]=v[i];}
 }
 out[0]=1;
 for(int i=1;i<n;i++){
    int x=a[i];out[i]=out[p[x]]&&((h[x]<lim && v[i]<=threshold)||best[x]==i);
 }
}
