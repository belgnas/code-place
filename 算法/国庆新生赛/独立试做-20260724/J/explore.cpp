#include <bits/stdc++.h>
using namespace std;
int main(){
 for(int n=1;n<=9;++n) for(int k=0;k<=(n-1)/2;++k){
  unordered_set<uint64_t> cur{1ULL<<(4*k)};
  int m=0;
  for(;;){
   int best=0;
   for(auto s:cur){int z=0;for(int i=0;i<n;++i)z+=((s>>(4*i))&15)!=0;best=max(best,z);}
   if(best==n){cout<<"L="<<k<<" R="<<n-1-k<<" min="<<m<<" states="<<cur.size()<<endl;break;}
   unordered_set<uint64_t> nxt;
   for(auto s:cur){
    nxt.insert(s+(1ULL<<(4*k)));
    for(int i=0;i<n;++i){int c=(s>>(4*i))&15;
     for(int j:{i-1,i+1}) if(j>=0&&j<n) for(int q=1;q<=c;++q)
      nxt.insert(s-q*(1ULL<<(4*i))+q*(1ULL<<(4*j))+(1ULL<<(4*k)));
    }
   }
   cur.swap(nxt);++m;
   if(m>=15){cout<<"L="<<k<<" R="<<n-1-k<<" OVERFLOW AT "<<m<<endl;break;}
  }
 }
}
