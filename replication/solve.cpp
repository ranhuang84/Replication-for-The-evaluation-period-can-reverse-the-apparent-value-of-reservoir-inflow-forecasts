#include <algorithm>
#include <cmath>
#include <utility>
#include <vector>
using namespace std;
struct piece {double x,a,b;};
// rows of normalized affine forms sorted by release slope.
// Returns first-action optimizer interval, optimum and value at a specified action.
extern "C" void hull(int n,int m,int N,const double* table,const double* q,double R,double b,double h,double d,double past,double ref,double *out){
 const double L=max(0.,R-h),U=min(b,R+h);
 vector<pair<double,double>> atoms;
 double s=0,v=0,fixed=0;int good=0;
 for(int i=0;i<m;i++){
    double z[10];for(int j=0;j<n;j++)z[j]=q[i*n+j]-R;z[0]+=d;
    z[n]=R;z[n+1]=b-R;z[n+2]=h;
    piece line[300];int k=0;
    for(int j=0;j<N;){
        double a=table[j*(n+4)+n+3],c=a==0.?past:-1e250;
        do{
            const double *w=table+j*(n+4);
            double r=0.;for(int t=0;t<n+3;t++)r+=w[t]*z[t];
            c=max(c,r);j++;
        }while(j<N&&table[j*(n+4)+n+3]==a);
        c-=a*R;
        double x=L;
        while(k>0){
            auto &p=line[k-1];x=(p.b-c)/(a-p.a);
            if(x>p.x)break;
            k--;
        }
        if(!k)x=L;
        line[k++]={x,a,c};
    }
    double cost=-1e250;
    for(int j=0;j<k;j++){
        auto &p=line[j];cost=max(cost,p.a*ref+p.b);
        if(!j){s+=p.a;v+=p.a*L+p.b;}
        else if(p.x<U)atoms.push_back({p.x,p.a-line[j-1].a});
    }
    fixed+=cost;
    if(cost<=2*abs(q[i*n]+d-ref)+1.e-8)good++;
 }
 sort(atoms.begin(),atoms.end());
 double left=L,right=U,last=L;
 if(s>1.e-8)right=L;
 else {
   bool found=s>=-1.e-8;
   for(auto &p:atoms){
       v+=s*(p.first-last);last=p.first;s+=p.second;
       if(!found&&s>=-1.e-8){left=last;found=true;}
       if(s>1.e-8){right=last;break;}
   }
   if(!found){v+=s*(U-last);left=U;}
 }
 out[0]=left;out[1]=right;out[2]=v/m;out[3]=fixed/m;out[4]=good;
}
