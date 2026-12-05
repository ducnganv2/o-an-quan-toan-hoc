// Engine C cho O an quan, cung luat voi oanquan_sim.py.
// Bien dich:  gcc -O2 -o oaq oaq.c
// Dem so chuoi nuoc di toi nuoc 11:            ./oaq perft 11   (khoang 1 phut)
// Diem chenh cua 10 nuoc mo man, nhin truoc 1..17 nuoc:  ./oaq open 17   (khoang 9 phut)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct { int8_t dan[12]; int8_t q3, q9; int16_t sc[2]; int8_t turn; } S;
static const int OWN[2][5] = {{8,7,6,5,4},{10,11,0,1,2}};

static void init(S*s){ for(int i=0;i<12;i++) s->dan[i]=5; s->dan[3]=0; s->dan[9]=0; s->q3=1; s->q9=1; s->sc[0]=s->sc[1]=0; s->turn=0; }
static inline int has(const S*s,int i){ if(i==3) return s->dan[3]>0||s->q3; if(i==9) return s->dan[9]>0||s->q9; return s->dan[i]>0; }
static inline int over(const S*s){ return !s->q3 && !s->q9 && s->dan[3]==0 && s->dan[9]==0; }
static void prepare(S*s){
  if(over(s)) return;
  int t=s->turn; for(int k=0;k<5;k++) if(s->dan[OWN[t][k]]>0) return;
  if(s->sc[t]<5){ int lack=5-s->sc[t]; s->sc[t]+=lack; s->sc[1-t]-=lack; }
  s->sc[t]-=5; for(int k=0;k<5;k++) s->dan[OWN[t][k]]=1;
}
static int final_diff(const S*s){ int a=s->sc[0],b=s->sc[1]; for(int k=0;k<5;k++){a+=s->dan[OWN[0][k]]; b+=s->dan[OWN[1][k]];} return a-b; }
// tra ve diem an duoc; -1 neu vong lap vo han
static int move(S*s,int sq,int d){
  int t=s->turn, hand=s->dan[sq], pos=sq, got=0, sows=0; s->dan[sq]=0;
  for(;;){
    if(++sows>100000) return -1;
    while(hand>0){ pos=(pos+d+12)%12; s->dan[pos]++; hand--; }
    int nxt=(pos+d+12)%12;
    if(nxt==3||nxt==9){ if(has(s,nxt)) break; }
    else if(s->dan[nxt]>0){ hand=s->dan[nxt]; s->dan[nxt]=0; pos=nxt; continue; }
    int cur=nxt;
    for(;;){
      int tgt=(cur+d+12)%12;
      if(has(s,cur)||!has(s,tgt)) break;
      int p=s->dan[tgt]; s->dan[tgt]=0;
      if(tgt==3&&s->q3){p+=10;s->q3=0;} if(tgt==9&&s->q9){p+=10;s->q9=0;}
      s->sc[t]+=p; got+=p; cur=(tgt+d+12)%12;
    }
    break;
  }
  s->turn=1-t; return got;
}
static uint64_t perft(S s,int depth){
  prepare(&s); if(over(&s)) return 0; // van da ket thuc: khong con nuoc
  uint64_t n=0; int t=s.turn;
  for(int k=0;k<5;k++){ int sq=OWN[t][k]; if(s.dan[sq]==0) continue;
    for(int d=1;d>=-1;d-=2){ if(depth==1){n++;continue;} S c=s; move(&c,sq,d); n+=perft(c,depth-1);} }
  return n;
}
// minimax alpha-beta: gia tri = (diem A - diem B) nhin tu phia A
static int ab(S s,int depth,int alpha,int beta){
  prepare(&s);
  if(over(&s)) return final_diff(&s);
  if(depth==0) return s.sc[0]-s.sc[1];
  int t=s.turn;
  if(t==0){ int best=-10000;
    for(int k=0;k<5;k++){ int sq=OWN[0][k]; if(!s.dan[sq]) continue; for(int d=1;d>=-1;d-=2){ S c=s; move(&c,sq,d); int v=ab(c,depth-1,alpha,beta); if(v>best)best=v; if(best>alpha)alpha=best; if(alpha>=beta) return best; } }
    return best;
  } else { int best=10000;
    for(int k=0;k<5;k++){ int sq=OWN[1][k]; if(!s.dan[sq]) continue; for(int d=1;d>=-1;d-=2){ S c=s; move(&c,sq,d); int v=ab(c,depth-1,alpha,beta); if(v<best)best=v; if(best<beta)beta=best; if(alpha>=beta) return best; } }
    return best;
  }
}
int main(int argc,char**argv){
  S s; init(&s);
  if(argc>1 && !strcmp(argv[1],"perft")){ int D=atoi(argv[2]);
    for(int d=1;d<=D;d++){ printf("ply %d: %llu\n",d,(unsigned long long)perft(s,d)); fflush(stdout);} return 0; }
  if(argc>1 && !strcmp(argv[1],"open")){ int D=atoi(argv[2]);
    printf("do sau | gia tri (A-B) cua tung nuoc mo man: o8+ o8- o7+ o7- o6+ o6- o5+ o5- o4+ o4-\n");
    for(int depth=1;depth<=D;depth++){ printf("%2d |",depth);
      for(int k=0;k<5;k++) for(int d=1;d>=-1;d-=2){ S c=s; move(&c,OWN[0][k],d); int v=ab(c,depth-1,-10000,10000); printf(" %4d",v);} printf("\n"); fflush(stdout);} return 0; }
  return 0;
}
