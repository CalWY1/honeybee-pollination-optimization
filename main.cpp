#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;
// New reference implementation: exact subset search for fixed contributions.
struct Solver {
 vector<int> demand, covered, chosen, best;
 vector<vector<int>> contribution, suffix;
 int limit;
 void dfs(int i) {
  if ((int)chosen.size() >= limit) return;
  bool done = true;
  for (int j=0;j<(int)demand.size();++j) {
   if (covered[j]+suffix[i][j]<demand[j]) return;
   if (covered[j]<demand[j]) done=false;
  }
  if(done){best=chosen;limit=chosen.size();return;}
  if(i==(int)contribution.size()) return;
  chosen.push_back(i);
  for(int j=0;j<(int)demand.size();++j) covered[j]+=contribution[i][j];
  dfs(i+1);
  for(int j=0;j<(int)demand.size();++j) covered[j]-=contribution[i][j];
  chosen.pop_back(); dfs(i+1);
 }
 void solve(){
  int n=contribution.size(), m=demand.size(); limit=n+1;
  covered.assign(m,0); suffix.assign(n+1,vector<int>(m));
  for(int i=n-1;i>=0;--i) for(int j=0;j<m;++j) suffix[i][j]=suffix[i+1][j]+contribution[i][j];
  dfs(0);
 }
};
int main(){
 // Synthetic example: each row is one candidate hive's fixed allocation.
 Solver s; s.demand={40000,50000,30000,20000};
 s.contribution={{40000,50000,0,0},{0,0,30000,20000},{40000,0,30000,0},{0,50000,0,20000}};
 s.solve();
 if(s.limit>(int)s.contribution.size()){cout<<"Infeasible\n";return 1;}
 cout<<"Minimum hives: "<<s.best.size()<<"\nSelected candidates:";
 for(int i:s.best) cout<<' '<<i+1;
 cout<<'\n';
}
