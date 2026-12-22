// Deterministic bounded-grid native terrain plan helper. No Minecraft/session.
// Multi-source actual prospective basin routing and one-block grade relaxation.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <queue>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
template<class T> vector<T> read(const string& path,size_t n){vector<T> a(n);ifstream f(path,ios::binary);if(!f.read(reinterpret_cast<char*>(a.data()),sizeof(T)*n)||f.peek()!=EOF)throw runtime_error("grid input identity/length differs");return a;}
template<class T> void write(const string& path,const vector<T>& a){ofstream f(path,ios::binary);if(!f.write(reinterpret_cast<const char*>(a.data()),sizeof(T)*a.size()))throw runtime_error("grid output failed");}
struct Grid {int h,w;size_t n;Grid(int H,int W):h(H),w(W),n(size_t(H)*W){if(h<=0||w<=0||n>24000000)throw runtime_error("grid dimensions outside authored bound");}
 template<class F> void adj(int p,F f)const{if(p>=w)f(p-w);if(p<w*(h-1))f(p+w);if(p%w)f(p-1);if(p%w!=w-1)f(p+1);}
};
int main(int argc,char**argv){try{if(argc<5)throw runtime_error("usage assign|grade rows cols stem [..]");string op=argv[1],s=argv[4];Grid g(stoi(argv[2]),stoi(argv[3]));auto foot=read<uint8_t>(s+".foot",g.n);auto seed=read<uint8_t>(s+".seed",g.n);auto nat=read<int16_t>(s+".height",g.n);
 if(op=="assign"){
  auto weight=read<uint8_t>(s+".weight",g.n);vector<uint8_t> basin(g.n);vector<int32_t> dist(g.n,numeric_limits<int32_t>::max());
  using Q=pair<int32_t,int>;priority_queue<Q,vector<Q>,greater<Q>> q;
  for(size_t p=0;p<g.n;++p)if(seed[p]){if(!foot[p])throw runtime_error("seed outside actual new footprint");basin[p]=seed[p];dist[p]=0;q.emplace(0,p);}
  while(!q.empty()){auto [d,p]=q.top();q.pop();if(d!=dist[p])continue;g.adj(p,[&](int n){if(!foot[n]||seed[n])return;int step=4+min(12,abs(int(nat[p])-int(nat[n]))*2)+weight[n];int nd=d+step;if(nd<dist[n]){dist[n]=nd;basin[n]=basin[p];q.emplace(nd,n);}});}
  write(s+".basin",basin);return 0;
 }else if(op=="grade"){
  auto basin=read<uint8_t>(s+".basin",g.n);auto blocked=read<uint8_t>(s+".barrier",g.n);auto pin=read<int16_t>(s+".pin",g.n);vector<uint8_t> seen(g.n);vector<int> q;q.reserve(g.n/3);for(size_t p=0;p<g.n;++p)if(seed[p]){if(blocked[p]||!basin[p]||pin[p]<-64)throw runtime_error("blocked or unpinned gate");seen[p]=1;q.push_back(p);}
  // The working interior is exactly gate-reachable in its own basin
  // before grades, with no route across the authored watershed.
  for(size_t i=0;i<q.size();++i){int p=q[i];g.adj(p,[&](int n){if(foot[n]&&!blocked[n]&&!seen[n]&&basin[n]==basin[p]){seen[n]=1;q.push_back(n);}});}
  vector<int16_t> lower(g.n,-999);using Q=pair<int,int>;priority_queue<Q> pq;
  for(size_t p=0;p<g.n;++p)if(seed[p]){lower[p]=pin[p];pq.emplace(pin[p],p);}
  while(!pq.empty()){auto [y,p]=pq.top();pq.pop();if(y!=lower[p]||y<=-64)continue;g.adj(p,[&](int n){if(!seen[n]||basin[n]!=basin[p])return;if(y-1>lower[n]){lower[n]=y-1;pq.emplace(y-1,n);}});}
  vector<int16_t> H=nat;const int lo=-64,hi=255;vector<vector<int>> buckets(hi-lo+1);
  for(size_t p=0;p<g.n;++p)if(seen[p]){H[p]=max(H[p],lower[p]);if(seed[p]){if(lower[p]>pin[p])throw runtime_error("incompatible old gate heights");H[p]=pin[p];}if(H[p]<lo||H[p]>hi)throw runtime_error("macro interior height outside authored bound");buckets[H[p]-lo].push_back(p);}
  // L1 distance transform of the actual initial grades. Monotone
  // downward relaxation guarantees every reachable cardinal edge <=1.
  for(int y=lo;y<=hi;++y){auto& b=buckets[y-lo];for(size_t i=0;i<b.size();++i){int p=b[i];if(H[p]!=y)continue;g.adj(p,[&](int n){if(!seen[n]||basin[n]!=basin[p]||H[n]<=y+1)return;if(seed[n])throw runtime_error("slope relaxation would move old gate pin");H[n]=y+1;buckets[y+1-lo].push_back(n);});}}
  for(size_t p=0;p<g.n;++p)if(seen[p])g.adj(p,[&](int n){if(seen[n]&&basin[n]==basin[p]&&abs(int(H[p])-int(H[n]))>1)throw runtime_error("ungraded reachable edge");});
  write(s+".graded",H);write(s+".reachable",seen);return 0;
 }throw runtime_error("unknown grid operation");}catch(const exception&e){cerr<<e.what()<<'\n';return 1;}}
