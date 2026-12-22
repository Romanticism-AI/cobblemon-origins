// Independent reachability over actual decoded continuous dry full-cube
// columns. No prospective basin restriction: merges are discovered/refused.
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
template<class T>vector<T> load(const string&p,size_t n){vector<T>a(n);ifstream f(p,ios::binary);if(!f.read(reinterpret_cast<char*>(a.data()),n*sizeof(T))||f.peek()!=EOF)throw runtime_error("actual grid input length mismatch");return a;}
template<class T>void save(const string&p,const vector<T>&a){ofstream f(p,ios::binary);if(!f.write(reinterpret_cast<const char*>(a.data()),a.size()*sizeof(T)))throw runtime_error("actual grid output failure");}
int main(int argc,char**argv){try{if(argc!=4)throw runtime_error("usage rows cols stem");int H=stoi(argv[1]),W=stoi(argv[2]);size_t N=size_t(H)*W;if(H<=0||W<=0||N>24000000)throw runtime_error("actual grid bounds");string s=argv[3];auto top=load<int16_t>(s+".top",N);auto seed=load<uint8_t>(s+".seed",N);auto cost=load<int32_t>(s+".cost",N);vector<int32_t>dist(N,numeric_limits<int32_t>::max());vector<uint8_t>labels(N);using Q=pair<int32_t,int>;priority_queue<Q,vector<Q>,greater<Q>>q;
for(size_t p=0;p<N;++p)if(seed[p]){if(top[p]==-999||cost[p]<0)throw runtime_error("invalid actual dry gate seed");labels[p]=seed[p];dist[p]=cost[p];q.emplace(cost[p],p);}
while(!q.empty()){auto[d,p]=q.top();q.pop();if(d!=dist[p])continue;auto step=[&](int n){if(top[n]==-999||abs(int(top[p])-int(top[n]))>1)return;if(labels[n]&&labels[n]!=labels[p])throw runtime_error("actual dry macro basin routes merge across separate old gates");if(d+1<dist[n]){labels[n]=labels[p];dist[n]=d+1;q.emplace(d+1,n);}};if(p>=W)step(p-W);if(p<W*(H-1))step(p+W);if(p%W)step(p-1);if(p%W!=W-1)step(p+1);}
save(s+".labels",labels);save(s+".dist",dist);return 0;}catch(const exception&e){cerr<<e.what()<<'\n';return 1;}}
