/* V7 search engine. At default settings it repeats V6's solve_v6 step for step (see test_parity.py).
   Extra settings: regression share, goal depth, auxiliary cost, goal cap, operator costs and order. */
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define NX 8
#define MAXE 60000
#define MAXG 2048
#define MC 16
#define HS (1<<18)
typedef struct { int64_t a; uint8_t n; uint8_t d[31]; } V;           /* n: length for vectors; scalars use a */
typedef struct { V v[NX]; } R;
typedef struct { int8_t type; int16_t op; int32_t a, b; int64_t cval; } E;   /* op -1 var (a=index), -2 const */
typedef struct { int32_t parent, reg, v1, v2, depth, done; } G;
enum { REV=0,SWAP,ROTL1,ROTR1,SHIFT1,UNSHIFT1,ROTL,ROTR,CAESAR,PREP,APPE,TWIST,WRAPREV,ENCSWAP,UPPER,DROPF,DROPL,DEDUP,NEGI,
  BNOT=32,BREV,BNIB,BROTL1,BROTR1,BNEG,BXOR,BADD,BSUB,BROTL,BROTR,BAFF,BSCR,BNIBADD,BAND,BOR,BSHR1,BCLAMP,KNEG,
  ZINC=64,ZDEC,ZNEG,ZDBL,ZHALF,ZSQ,ZADD,ZSUB,ZMUL,ZDIV,ZMOD,ZPOW2,ZFACT,ZISQRT,
  WNOT=96,WNEG,WINC,WDEC,WAND,WOR,WXOR,WADD,WSUB,WSHR,WASHR,WSHL,WULT,
  GSW01=109,GSW23,GINC,GDEC,GINV,GADD,GSUB,GPHASE,GEDGE,GDIFF,GZERO0,GCLAMP };
static int pm(int64_t k, int n){ int r=(int)(k%n); return r<0?r+n:r; }
static uint8_t cs(uint8_t c,int64_t k){ if(c>='a'&&c<='z')return 'a'+pm(c-'a'+k,26); if(c>='A'&&c<='Z')return 'A'+pm(c-'A'+k,26); return c; }
static uint8_t sw(uint8_t c){ if(c>='a'&&c<='z')return c-32; if(c>='A'&&c<='Z')return c+32; return c; }
static void rotl(const V*x,int64_t k,V*o){ int n=x->n; o->n=n; if(!n)return; int r=pm(k,n); for(int i=0;i<n;i++)o->d[i]=x->d[(i+r)%n]; }
static void rev(V*o){ for(int i=0,j=o->n-1;i<j;i++,j--){uint8_t t=o->d[i];o->d[i]=o->d[j];o->d[j]=t;} }
static int64_t fdiv(int64_t a,int64_t b){ int64_t q=a/b; return ((a%b)!=0&&((a<0)!=(b<0)))?q-1:q; }
#define ZL 1000000000000000LL
#define NIB(v) ((uint8_t)((((v)&15)<<4)|((v)>>4)))
int ap(int op,const V*x,const V*y,V*o){
  memset(o,0,sizeof*o); int n=x->n; int64_t a=x->a,b=y?y->a:0; __int128 w; uint32_t ua=(uint32_t)a,ub=(uint32_t)b;
#define MAP(e) { o->n=n; for(int i=0;i<n;i++){uint8_t c=x->d[i]; o->d[i]=(uint8_t)(e);} return 1; }
  switch(op){
  case REV: case BREV: *o=*x; rev(o); return 1;
  case SWAP: MAP(sw(c)) case UPPER: MAP((c>='a'&&c<='z')?c-32:c)
  case ROTL1: case BROTL1: rotl(x,1,o); return 1;
  case ROTR1: case BROTR1: rotl(x,-1,o); return 1;
  case SHIFT1: MAP(cs(c,1)) case UNSHIFT1: MAP(cs(c,-1)) case CAESAR: MAP(cs(c,b)) case ENCSWAP: MAP(sw(cs(c,b)))
  case ROTL: case BROTL: rotl(x,b,o); return 1;
  case ROTR: case BROTR: rotl(x,-b,o); return 1;
  case TWIST: rotl(x,b,o); rev(o); return 1;
  case PREP: case WRAPREV: if(n>=20)return 0; o->n=n+1; o->d[0]=(uint8_t)b; memcpy(o->d+1,x->d,n); if(op==WRAPREV)rev(o); return 1;
  case APPE: if(n>=20)return 0; *o=*x; o->d[n]=(uint8_t)b; o->n=n+1; return 1;
  case DROPF: if(n<1)return 0; o->n=n-1; memcpy(o->d,x->d+1,n-1); return 1;
  case DROPL: if(n<1)return 0; o->n=n-1; memcpy(o->d,x->d,n-1); return 1;
  case DEDUP: { int m=0; for(int i=0;i<n;i++) if(!m||o->d[m-1]!=x->d[i]) o->d[m++]=x->d[i]; o->n=m; return 1; }
  case NEGI: o->a=-a; return o->a>=-64&&o->a<=64;
  case BNOT: MAP(255-c) case BNEG: MAP(-c) case BNIB: MAP(NIB(c)) case BXOR: MAP(c^b) case BADD: MAP(c+b) case BSUB: MAP(c-b)
  case BAFF: MAP(255-((c+b)&255)) case BNIBADD: { o->n=n; for(int i=0;i<n;i++){uint8_t t=(uint8_t)(x->d[i]+b); o->d[i]=NIB(t);} return 1; }
  case BSCR: { o->n=n; for(int i=0;i<n;i++)o->d[i]=(uint8_t)(x->d[i]^b); rev(o); return 1; }
  case BAND: MAP(c&b) case BOR: MAP(c|b) case BSHR1: MAP(c>>1) case BCLAMP: MAP(c<127?c:127)
  case GSW01: *o=*x; o->d[0]=x->d[1]; o->d[1]=x->d[0]; return 1; case GSW23: *o=*x; o->d[2]=x->d[3]; o->d[3]=x->d[2]; return 1;
  case GINC: MAP((c+1)&15) case GDEC: MAP((c-1)&15) case GINV: MAP(15-c) case GADD: MAP((c+b)&15) case GSUB: MAP((c-b)&15) case GPHASE: MAP(15-((c+b)&15))
  case GEDGE: { o->n=n; for(int i=0;i<n;i++)o->d[i]=(x->d[i]+b)&15; uint8_t t=o->d[0]; o->d[0]=o->d[1]; o->d[1]=t; return 1; }
  case GDIFF: { o->n=n; for(int i=0;i<n;i++){uint8_t p=x->d[i],q=x->d[(i+1)%n]; o->d[i]=p>q?p:q;} return 1; } case GZERO0: *o=*x; o->d[0]=0; return 1; case GCLAMP: MAP(c<7?c:7)
  case KNEG: o->a=(-a)&255; return 1;
  case ZINC: w=(__int128)a+1; goto z; case ZDEC: w=(__int128)a-1; goto z; case ZNEG: w=-(__int128)a; goto z; case ZDBL: w=(__int128)a*2; goto z;
  case ZHALF: w=fdiv(a,2); goto z; case ZSQ: w=(__int128)a*a; goto z; case ZADD: w=(__int128)a+b; goto z; case ZSUB: w=(__int128)a-b; goto z; case ZMUL: w=(__int128)a*b; goto z;
  case ZDIV: if(!b)return 0; w=fdiv(a,b); goto z; case ZMOD: if(!b)return 0; w=a-(__int128)b*fdiv(a,b); goto z;
  case ZPOW2: if(a<0||a>49)return 0; w=(__int128)1<<a; goto z;
  case ZFACT: if(a<0||a>17)return 0; w=1; for(int i=2;i<=a;i++)w*=i; goto z;
  case ZISQRT: { if(a<0)return 0; int64_t r=0; for(int64_t s=1LL<<25;s;s>>=1) if((r+s)*(r+s)<=a) r+=s; w=r; goto z; }
  case WNOT: o->a=(uint32_t)~ua; return 1; case WNEG: o->a=(uint32_t)-ua; return 1; case WINC: o->a=(uint32_t)(ua+1); return 1; case WDEC: o->a=(uint32_t)(ua-1); return 1;
  case WAND: o->a=ua&ub; return 1; case WOR: o->a=ua|ub; return 1; case WXOR: o->a=ua^ub; return 1; case WADD: o->a=(uint32_t)(ua+ub); return 1; case WSUB: o->a=(uint32_t)(ua-ub); return 1;
  case WSHR: o->a=ua>>(b&31); return 1; case WASHR: o->a=(uint32_t)((int32_t)ua>>(b&31)); return 1; case WSHL: o->a=(uint32_t)(ua<<(b&31)); return 1; case WULT: o->a=ua<ub; return 1;
  }
  return 0;
z: if(w>ZL||w<-ZL)return 0; o->a=(int64_t)w; return 1;
}
/* inverse code in postfix order: 0,1 variables; 1000+i constant i; 2000+op unary; 3000+op binary */
static int run(const int16_t*c,int n,const V*s0,const V*s1,const int64_t*k,V*out){
  V st[12]; int p=0;
  for(int i=0;i<n;i++){ int t=c[i];
    if(t==0)st[p++]=*s0; else if(t==1)st[p++]=*s1; else if(t<2000){ memset(&st[p],0,sizeof(V)); st[p++].a=k[t-1000]; }
    else if(t<3000){ V o; if(!ap(t-2000,&st[p-1],0,&o))return 0; st[p-1]=o; } else { V o; if(!ap(t-3000,&st[p-2],&st[p-1],&o))return 0; p--; st[p-1]=o; } }
  *out=st[0]; return 1;
}
typedef struct { int32_t id, ar, t0, t1, ret, cost; } Op;
typedef struct { int32_t macro, h, slot, vt, sz, n, h2, vt2, sz2, n2; int16_t code[16], code2[16]; } Reg; /* macro: h/code inner, h2/code2 outer */
typedef struct { int32_t budget, max_cost, share, depth, aux, goalcap, primary, nex, nargs, nconst, nop, nreg; } Cfg;
static E *ent; static R *val; static G *gl; static R *gv; static int32_t *hs, *hg; static int ne, ng; static int32_t *pool[4][MC]; static int pn[4][MC], pc[4][MC];
static int init(void){ if(ent)return 1; ent=malloc(MAXE*sizeof(E)); val=malloc(MAXE*sizeof(R)); gl=malloc(MAXG*sizeof(G)); gv=malloc(MAXG*sizeof(R)); hs=malloc(HS*4); hg=malloc(8192*4); return 1; }
static uint64_t hv(const R*r,int t,int nx){ uint64_t h=1469598103934665603ULL^(t*7919); for(int x=0;x<nx;x++){ const uint64_t*p=(const uint64_t*)&r->v[x]; for(int i=0;i<5;i++){h^=p[i];h*=1099511628211ULL;h^=h>>29;} } return h; }
static int same(const R*a,const R*b,int nx){ return !memcmp(a,b,nx*sizeof(V)); }
static int fs(const R*r,int t,int nx,uint32_t*slot){ uint32_t i=(uint32_t)hv(r,t,nx)&(HS-1); while(hs[i]>=0){ if(ent[hs[i]].type==t&&same(&val[hs[i]],r,nx))return hs[i]; i=(i+1)&(HS-1);} *slot=i; return -1; }
static int fg(const R*r,int nx,uint32_t*slot){ uint32_t i=(uint32_t)hv(r,9,nx)&8191; while(hg[i]>=0){ if(same(&gv[hg[i]],r,nx))return hg[i]; i=(i+1)&8191;} *slot=i; return -1; }
/* returns goal index or -1 (no hit), -2 duplicate, -3 full */
static int add(int t,int cost,int op,int a,int b,int64_t cv,const R*r,const Cfg*c){
  uint32_t s; if(fs(r,t,c->nex,&s)>=0)return -2; if(ne>=MAXE)return -3;
  ent[ne]=(E){t,op,a,b,cv}; val[ne]=*r; hs[s]=ne;
  if(pn[t][cost]==pc[t][cost]){ pc[t][cost]=pc[t][cost]?pc[t][cost]*2:256; pool[t][cost]=realloc(pool[t][cost],pc[t][cost]*4); }
  pool[t][cost][pn[t][cost]++]=ne++;
  if(t==c->primary){ uint32_t q; int g=fg(r,c->nex,&q); if(g>=0)return g; } return -1;
}
static int emit(int e,int32_t*o,int p,int cap){ E*x=&ent[e]; if(p>cap-4)return p; if(x->op==-1){o[p++]=x->a;return p;} if(x->op==-2){o[p++]=1000;o[p++]=(int32_t)x->cval;return p;}
  p=emit(x->a,o,p,cap); if(x->b>=0){p=emit(x->b,o,p,cap);o[p++]=3000+x->op;} else o[p++]=2000+x->op; return p; }
/* out: 0 ops,1 pruned,2 goals,3 pool,4 via regression,5 number of used regs,6.. used regs; sol: postfix, length returned */
int solve(const Cfg*c,const V*args,const V*target,const int32_t*ct,const int64_t*cv,const Op*ops,const Reg*regs,const int64_t*rk,
          const uint8_t*lawU,const uint8_t*lawB,const uint8_t*lawC,const int8_t*lawI,int32_t*use,int32_t*out,int32_t*sol,int cap,const int32_t*at){
  init(); ne=ng=0; memset(hs,255,HS*4); memset(hg,255,8192*4); memset(pn,0,sizeof pn);
  int nx=c->nex,n=0,rops=0,pr=0,hit=-1,he=-1; uint32_t s; memset(out,0,32*4);
  R r; memset(&r,0,sizeof r); memcpy(&r,target,nx*sizeof(V)); gv[0]=r; gl[0]=(G){-1,-1,-1,-1,0,0}; fg(&r,nx,&s); hg[s]=0; ng=1;
  for(int j=0;j<c->nargs;j++){ memset(&r,0,sizeof r); memcpy(&r,args+j*nx,nx*sizeof(V)); int h=add(at[j],1,-1,j,-1,0,&r,c); if(h>=0){hit=h;he=ne-1;goto done;} }
  for(int j=0;j<c->nconst;j++){ memset(&r,0,sizeof r); for(int x=0;x<nx;x++)r.v[x].a=cv[j]; int h=add(ct[j],1,-2,j,-1,cv[j],&r,c); (void)h; }  /* as in V6, a constant alone is never returned here */
#define CAPPED (n>=c->budget||(int64_t)rops*1000>(int64_t)c->share*(n+400))
  for(int k=2;k<=c->max_cost;k++){
    if(c->nreg&&c->share>0){ int g0=ng;
      for(int gi=0;gi<g0;gi++){ if(gl[gi].depth>=c->depth)continue;
        for(int ri=0;ri<c->nreg;ri++){ const Reg*q=&regs[ri];
          if(q->macro){ if(gl[gi].depth>0||gl[gi].done>0)continue;
            int n1=q->vt<0?1:pn[q->vt][1],n2=q->vt2<0?1:pn[q->vt2][1];
            for(int i1=0;i1<n1;i1++)for(int i2=0;i2<n2;i2++){ if(CAPPED)break; int ic=q->sz+q->sz2; n+=ic;rops+=ic;use[2*ri]+=ic;
              int e1=q->vt<0?-1:pool[q->vt][1][i1],e2=q->vt2<0?-1:pool[q->vt2][1][i2],ok=1; memset(&r,0,sizeof r);
              for(int x=0;x<nx&&ok;x++){ V m; ok=run(q->code2,q->n2,&gv[gi].v[x],e2<0?0:&val[e2].v[x],rk,&m)&&run(q->code,q->n,&m,e1<0?0:&val[e1].v[x],rk,&r.v[x]); }
              if(!ok)continue; n+=2;rops+=2;
              for(int x=0;x<nx&&ok;x++){ V m,y; ok=ap(q->h,&r.v[x],e1<0?0:&val[e1].v[x],&m)&&ap(q->h2,&m,e2<0?0:&val[e2].v[x],&y)&&!memcmp(&y,&gv[gi].v[x],sizeof(V)); }
              if(!ok||fg(&r,nx,&s)>=0||ng>=c->goalcap)continue;
              gv[ng]=r; gl[ng]=(G){gi,ri,e1,e2,gl[gi].depth+1,0}; hg[s]=ng++; int f=fs(&r,c->primary,nx,&s); if(f>=0){hit=ng-1;he=f;goto done;} }
            continue; }
          if(q->vt<0&&gl[gi].done>0)continue;
          for(int vc=1;vc<(q->vt<0?2:(k<c->aux+1?k:c->aux+1));vc++){ if(q->vt>=0&&gl[gi].done>=k-1&&vc<k-1)continue;
            int m1=q->vt<0?1:pn[q->vt][vc];
            for(int i=0;i<m1;i++){ if(CAPPED)break; n+=q->sz;rops+=q->sz;use[2*ri]+=q->sz; int e=q->vt<0?-1:pool[q->vt][vc][i],ok=1; memset(&r,0,sizeof r);
              for(int x=0;x<nx&&ok;x++)ok=run(q->code,q->n,&gv[gi].v[x],e<0?0:&val[e].v[x],rk,&r.v[x]);
              if(!ok)continue; n++;rops++;
              for(int x=0;x<nx&&ok;x++){ V y; const V*v=e<0?0:&val[e].v[x]; ok=(q->slot==0?ap(q->h,&r.v[x],v,&y):ap(q->h,v,&r.v[x],&y))&&!memcmp(&y,&gv[gi].v[x],sizeof(V)); }
              if(!ok||fg(&r,nx,&s)>=0||ng>=c->goalcap)continue;
              gv[ng]=r; gl[ng]=(G){gi,ri,e,-1,gl[gi].depth+1,0}; hg[s]=ng++; int f=fs(&r,c->primary,nx,&s); if(f>=0){hit=ng-1;he=f;goto done;} } } }
        gl[gi].done=k-1; } }
    for(int oi=0;oi<c->nop;oi++){ const Op*o=&ops[oi];
      if(o->ar==1){ int cc=k-o->cost; if(cc<1)continue;
        for(int i=0;i<pn[o->t0][cc];i++){ int e=pool[o->t0][cc][i]; if(n>=c->budget)goto done;
          if(ent[e].op>=0&&lawU[o->id*128+ent[e].op]){pr++;continue;} n++; memset(&r,0,sizeof r); int ok=1; for(int x=0;x<nx&&ok;x++)ok=ap(o->id,&val[e].v[x],0,&r.v[x]);
          if(ok){ int h=add(o->ret,k,o->id,e,-1,0,&r,c); if(h==-3)goto done; if(h>=0){hit=h;he=ne-1;goto done;} } }
      } else for(int ca=1;ca<k-o->cost;ca++){ int cb=k-o->cost-ca;
        for(int i=0;i<pn[o->t0][ca];i++){ int e=pool[o->t0][ca][i]; for(int j=0;j<pn[o->t1][cb];j++){ int f=pool[o->t1][cb][j]; if(n>=c->budget)goto done;
          if((ent[f].op==-2&&lawI[o->id*32+ent[f].a])||(ent[e].op>=0&&ent[e].b>=0&&lawB[o->id*128+ent[e].op]&&ent[e].b==f)||(lawC[o->id]&&e>f)){pr++;continue;}
          n++; memset(&r,0,sizeof r); int ok=1; for(int x=0;x<nx&&ok;x++)ok=ap(o->id,&val[e].v[x],&val[f].v[x],&r.v[x]);
          if(ok){ int h=add(o->ret,k,o->id,e,f,0,&r,c); if(h==-3)goto done; if(h>=0){hit=h;he=ne-1;goto done;} } } } } }
  }
done: out[0]=n;out[1]=pr;out[2]=ng;out[3]=ne; if(hit<0)return 0; out[4]=hit>0;
  int p=emit(he,sol,0,cap);
  for(int g=hit;gl[g].parent>=0;g=gl[g].parent){ const Reg*q=&regs[gl[g].reg]; use[2*gl[g].reg+1]++; if(out[5]<20)out[6+out[5]++]=gl[g].reg;
    if(q->macro){ if(gl[g].v1>=0){p=emit(gl[g].v1,sol,p,cap);sol[p++]=3000+q->h;}else sol[p++]=2000+q->h; if(gl[g].v2>=0){p=emit(gl[g].v2,sol,p,cap);sol[p++]=3000+q->h2;}else sol[p++]=2000+q->h2; }
    else if(q->vt<0)sol[p++]=2000+q->h; else if(q->slot==0){p=emit(gl[g].v1,sol,p,cap);sol[p++]=3000+q->h;} else {p=emit(gl[g].v1,sol,p,cap);sol[p++]=4000+q->h;} if(p>cap-64)break; }
  return p;
}
