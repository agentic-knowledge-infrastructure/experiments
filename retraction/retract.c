/* Selective retraction on synthetic support graphs.
 * usage: ./retract N R TRIALS SEED HOT
 *   N items in total, R alternative support sets per knowledge item and insight.
 *   HOT = 0 withdraws a random data item, HOT = h one of the h most popular.
 * Levels: 60% data, 25% information, 12% knowledge, 1% insights, 2% actions.
 * Evidence is chosen with a skewed distribution, so some items are popular.
 * Each trial withdraws one data item that is in use, then restores the graph.
 * Methods:
 *   support : selective retraction, an item falls when all its support sets are broken
 *   lineage : an item falls when anything it was derived from falls
 *   scan    : recompute the live items of the whole layer
 * Output: one CSV line with means and percentiles over the trials. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
typedef int32_t i32;
static uint64_t s[2];
static uint64_t rnd(void){uint64_t a=s[0],b=s[1];s[0]=b;a^=a<<23;s[1]=a^b^(a>>17)^(b>>26);return s[1]+b;}
static double u01(void){return (rnd()>>11)*(1.0/9007199254740992.0);}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e6+t.tv_nsec/1e3;}
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return (x>y)-(x<y);}
static i32 *owner,*sptr,*mem,nS=0,*alt,*alt0; static int64_t nM=0;
static i32 pick(i32 lo,i32 hi){double u=u01();return lo+(i32)((hi-lo)*u*u);}
static void set_begin(i32 y){owner[nS]=y;sptr[nS]=(i32)nM;alt[y]++;}
static void add(i32 x){for(int64_t j=sptr[nS];j<nM;j++)if(mem[j]==x)return;mem[nM++]=x;}
static void set_end(void){nS++;sptr[nS]=(i32)nM;}
int main(int c,char**v){
  i32 n=atoi(v[1]);int R=atoi(v[2]),T=atoi(v[3]),hot;hot=atoi(v[5]);s[0]=atoll(v[4])*0x9E3779B97F4A7C15ULL+1;s[1]=88172645463325252ULL;
  for(int i=0;i<20;i++)rnd();
  i32 d=n*0.60,f=d+n*0.25,k=f+n*0.12,g=k+n*0.01;
  owner=malloc(sizeof(i32)*(size_t)n*2);sptr=malloc(sizeof(i32)*((size_t)n*2+1));mem=malloc(sizeof(i32)*(size_t)n*4);
  alt=calloc(n,sizeof(i32));alt0=malloc(sizeof(i32)*(size_t)n);
  for(i32 y=d;y<f;y++){set_begin(y);int m=1+rnd()%3;while(m--)add(pick(0,d));set_end();}
  for(i32 y=f;y<k;y++)for(int r=0;r<R;r++){set_begin(y);int m=1+rnd()%2;while(m--)add(pick(d,f));set_end();}
  for(i32 y=k;y<g;y++)for(int r=0;r<R;r++){set_begin(y);for(int m=0;m<3;m++)add(pick(f,k));set_end();}
  for(i32 y=g;y<n;y++){set_begin(y);add(pick(k,g));add(pick(f,k));add(pick(f,k));set_end();}
  memcpy(alt0,alt,sizeof(i32)*(size_t)n);
  /* occurrence lists: item -> support sets that contain it */
  int64_t*op=calloc((size_t)n+2,sizeof(int64_t));for(int64_t j=0;j<nM;j++)op[mem[j]+2]++;
  for(i32 i=1;i<n+2;i++)op[i]+=op[i-1];
  i32*oc=malloc(sizeof(i32)*(size_t)nM);for(i32 q=0;q<nS;q++)for(i32 j=sptr[q];j<sptr[q+1];j++)oc[op[mem[j]+1]++]=q;
  char*brk=calloc(nS,1),*seen=calloc(n,1),*dead=calloc(n,1);
  i32*W=malloc(sizeof(i32)*(size_t)n),*L=malloc(sizeof(i32)*(size_t)n),*B=malloc(sizeof(i32)*(size_t)nS);
  double*tm=malloc(sizeof(double)*T),sw=0,sl=0,sa=0,la=0,st=0;long mism=0;int scans=0;
  for(int t=0;t<T;t++){
    i32 x;do x=rnd()%(hot?hot:d);while(op[x]==op[x+1]);
    double t0=now();i32 nw=0,nb=0;W[nw++]=x;
    for(i32 h=0;h<nw;h++)for(int64_t j=op[W[h]];j<op[W[h]+1];j++){i32 q=oc[j];if(brk[q])continue;brk[q]=1;B[nb++]=q;if(--alt[owner[q]]==0)W[nw++]=owner[q];}
    tm[t]=now()-t0;
    i32 nl=0;L[nl++]=x;seen[x]=1;
    for(i32 h=0;h<nl;h++)for(int64_t j=op[L[h]];j<op[L[h]+1];j++){i32 y=owner[oc[j]];if(!seen[y]){seen[y]=1;L[nl++]=y;}}
    if(t<20){ /* full scan, also the oracle for the support method */
      double a=now();i32 q=0,nd=1;memset(dead,0,n);dead[x]=1;
      for(i32 y=d;y<n;y++){int live=0;for(;q<nS&&owner[q]==y;q++){int ok=1;for(i32 j=sptr[q];j<sptr[q+1];j++)if(dead[mem[j]]){ok=0;break;}live|=ok;}if(!live){dead[y]=1;nd++;}}
      st+=now()-a;scans++;if(nd!=nw)mism++;for(i32 h=0;h<nw;h++)if(!dead[W[h]])mism++;}
    sw+=nw-1;sl+=nl-1;for(i32 h=0;h<nw;h++)sa+=W[h]>=g;for(i32 h=0;h<nl;h++)la+=L[h]>=g;
    for(i32 h=0;h<nb;h++){brk[B[h]]=0;alt[owner[B[h]]]++;}for(i32 h=0;h<nl;h++)seen[L[h]]=0;
  }
  if(memcmp(alt,alt0,sizeof(i32)*(size_t)n))mism++;
  qsort(tm,T,sizeof(double),cmp);double mt=0;for(int t=0;t<T;t++)mt+=tm[t];
  printf("%d,%d,%d,%s,%lld,%.2f,%.2f,%.3f,%.3f,%.2f,%.2f,%.2f,%.1f,%ld\n",n,R,hot,v[4],(long long)nM,sw/T,sl/T,sa/T,la/T,mt/T,tm[T/2],tm[(int)(T*0.99)],st/scans,mism);
  return 0;}
