// Exact sum over test trees, visiting only subsets matching the current input.
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>
using namespace std;
namespace {
constexpr int L=16, D=6;
struct Cell {
    array<int,L> hits{};
    array<double,L> leaf{};
    array<double,D+1> gate{}; // split by bit i or stop at index D
    int seen=0;
    double logZ=0;
    Cell(){leaf.fill(1./L);}
};
struct Index {
    int d, n, states;
    int step[D]{};
    vector<vector<int>> id;
    explicit Index(int dim):d(dim),n(1<<dim),states(1),id(n,vector<int>(n)) {
        for(int j=0;j<d;++j){step[j]=states; states*=3;}
        for(int x=0;x<n;++x) for(int mask=0;mask<n;++mask)
            for(int i=0;i<d;++i) if(mask&(1<<i))
                id[x][mask]+=step[i]*(1+((x>>i)&1));
    }
};
struct Run {
    vector<Cell> v;
    double lw=0, tableLog=0, constantLog=0, simpleProb=.5;
    explicit Run(const Index& idx):v(idx.states) {}
    // Post hoc control 2 mixes a constant with the saturated table per run.
    void predict(const Index& idx,int x,double weight,double* out,int table) const {
        const auto& ids=idx.id[x];
        double flow[1<<D]{};
        int start=table?idx.n-1:0;
        if(table==2) {
            for(int j=0;j<L;++j) out[j]+=weight*simpleProb*v[0].leaf[j];
            weight*=1.-simpleProb;
        }
        flow[start]=weight;
        for(int m=start;m<idx.n;++m) {
            const Cell& c=v[ids[m]];
            if(!c.seen) {
                for(int j=0;j<L;++j) out[j]+=flow[m]/L;
                continue;
            }
            double w=flow[m]*c.gate[D];
            for(int j=0;j<L;++j) out[j]+=w*c.leaf[j];
            for(int i=0;i<idx.d;++i) if(!(m&(1<<i)))
                flow[m|(1<<i)]+=flow[m]*c.gate[i];
        }
    }
    void update(const Index& idx,int x,int y,double eta,int table) {
        const auto& ids=idx.id[x];
        int start=table?idx.n-1:0;
        double last=v[ids[start]].logZ;
        for(int m=idx.n-1;m>=start;--m) {
            Cell& c=v[ids[m]];
            ++c.seen; ++c.hits[y];
            int best=*max_element(c.hits.begin(),c.hits.end());
            double z=0;
            for(int j=0;j<L;++j) {
                c.leaf[j]=exp(eta*(c.hits[j]-best));
                z+=c.leaf[j];
            }
            for(double& p:c.leaf) p/=z;
            double stop=eta*(best-c.seen)+log(z/L);
            int free=idx.d-__builtin_popcount((unsigned)m);
            if(!free){c.logZ=stop;c.gate[D]=1.;continue;}
            double high=stop;
            for(int i=0;i<idx.d;++i) if(!(m&(1<<i))) {
                int left=ids[m]+idx.step[i];
                double sub=v[left].logZ+v[left+idx.step[i]].logZ-log(double(free));
                c.gate[i]=sub;
                high=max(high,sub);
            }
            double total=c.gate[D]=exp(stop-high);
            for(int i=0;i<idx.d;++i) if(!(m&(1<<i))) {
                c.gate[i]=exp(c.gate[i]-high);
                total+=c.gate[i];
            }
            for(double& p:c.gate) p/=total;
            c.logZ=high+log(.5*total);
        }
        // In table mode all other complete cells are unchanged.
        if(table!=2) {lw+=v[ids[start]].logZ-last;return;}
        auto both=[](double a,double b){return max(a,b)+log1p(exp(-abs(a-b)));};
        double old=both(tableLog,constantLog);
        tableLog+=v[ids[start]].logZ-last;
        Cell& c=v[0];
        ++c.seen; ++c.hits[y];
        int best=*max_element(c.hits.begin(),c.hits.end());
        double total=0;
        for(int j=0;j<L;++j) {
            c.leaf[j]=exp(eta*(c.hits[j]-best));
            total+=c.leaf[j];
        }
        for(double& p:c.leaf) p/=total;
        constantLog=eta*(best-c.seen)+log(total/L);
        double now=both(tableLog,constantLog);
        simpleProb=exp(constantLog-now);
        lw+=now-old;
    }
};
double normalize(vector<Run>& runs) {
    double top=runs.front().lw, z=0;
    for(auto& r:runs) top=max(top,r.lw);
    for(auto& r:runs) z+=exp(r.lw-top);
    double excess=top+log(z);
    for(auto& r:runs) r.lw-=excess;
    return excess;
}
}
// y[t]=-1 means no label. The observation is read only after the forecast.
extern "C" double replay(int dim,int T,int batch,int table,double eta,
                         const int* x,const int* y,double* out) {
    Index idx(dim);
    vector<Run> runs;
    runs.emplace_back(idx);
    int audits=0;
    double logZ=0;
    for(int t=0;t<T;++t) {
        for(auto& r:runs) r.predict(idx,x[t],exp(r.lw),out+t*L,table);
        if(y[t]<0) continue;
        for(auto& r:runs) r.update(idx,x[t],y[t],eta,table);
        logZ+=normalize(runs);
        ++audits;
        if(batch>0 && audits%batch==0 && t+1<T) {
            double fresh=0.;
            for(size_t j=0;j<runs.size();++j) {
                double age=double(runs.size()-j);
                double hazard=1./((age+1.)*(age+1.));
                fresh+=hazard*exp(runs[j].lw);
                runs[j].lw+=log1p(-hazard);
            }
            runs.emplace_back(idx);
            runs.back().lw=log(fresh);
        }
    }
    return logZ;
}
