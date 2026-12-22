// Exact native topological distance and removal proof on bounded macro grid.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <queue>
#include <stdexcept>
#include <string>
#include <vector>
template<class T> std::vector<T> read(std::string p,int n){
 std::ifstream f(p,std::ios::binary);std::vector<T> v(n);f.read(reinterpret_cast<char*>(v.data()),n*sizeof(T));if(!f||f.peek()!=EOF)throw std::runtime_error("bad exact input");return v;
}
int main(int argc,char**argv){
 if(argc!=7)return 2;
 int H=std::atoi(argv[1]),W=std::atoi(argv[2]),m=std::atoi(argv[3]),N=H*W,k=std::atoi(argv[4]);std::string p=argv[5],out=argv[6];
 auto height=read<int16_t>(p+".top",N);auto basin=read<uint8_t>(p+".basin",N);auto wet=read<uint8_t>(p+".wet",N);
 auto bfs=[&](bool blocked){std::vector<int> d(N,-1);if(basin[m]!=k||wet[m])throw std::runtime_error("marker");std::queue<int> q;q.push(m);d[m]=0;while(!q.empty()){int a=q.front();q.pop();int x=a%W,z=a/W;int nb[4]={x>0?a-1:-1,x+1<W?a+1:-1,z>0?a-W:-1,z+1<H?a+W:-1};for(int b:nb)if(b>=0&&d[b]<0&&basin[b]==k&&(!blocked||!wet[b])&&std::abs(height[b]-height[a])<=1){d[b]=d[a]+1;q.push(b);}}return d;};
 auto a=bfs(false),b=bfs(true);auto seed=read<uint8_t>(p+".seed",N);long reach=0,gone=0,water=0,gates=0;for(int i=0;i<N;i++){if(a[i]>=0){reach++;if(b[i]<0)gone++;if(wet[i])water++;}if(seed[i]==k){if(a[i]!=b[i]||b[i]<0)throw std::runtime_error("actual marker-to-gate route changed");gates++;}}
 if(gone!=water){throw std::runtime_error("dry reachability additional loss");}
 std::ofstream f(out);f<<reach<<" "<<gone<<" "<<gates<<"\n";return 0;
}
