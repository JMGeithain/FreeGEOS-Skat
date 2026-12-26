/* Probespiele fuer lerne_gewichte.py: Ein Spieler bekommt ein zufaelliges
 * Blatt, drueckt und spielt; ausgegeben werden Ergebnis und Merkmale.
 * Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char byte; typedef signed char sbyte; typedef unsigned short word; typedef short sword;
typedef unsigned int dword; typedef int sdword; typedef word Boolean;
#define TRUE 1
#define FALSE 0
#include REGEL
static word strong(int mc){ Play*s=&sGame.pl; if(!mc||OnlyOne(s)) return QuickCard(s); ThinkStart(); for(int i=0;i<mc;i++)ThinkMore(s); return ThinkEnd(s);}
static int playout(int mc){ StartPlay(); Play*s=&sGame.pl; while(!PlayOver()){ PlayCard(s,strong(mc)); if(s->tn==3)TakeTrick(s);} 
  if(sGame.game==G_NULL) return s->tricks==0; return s->pts>=61; }
/* Aufruf: Anzahl, Art (0 = mit Zufall gedrueckt), Versuche je Karte, Startwert, Spiel (0 Farbe, 1 Grand, 2 Null) */
int main(int c,char**v){ int n=atoi(v[1]),mode=atoi(v[2]),mc=atoi(v[3]); sSeed=atoi(v[4]); int kind=atoi(v[5]);
 for(int k=0;k<n;){ DealCards(); sGame.dealer=Rnd(3); int p=Rnd(3); byte*h=sGame.pl.hand[p]; sGame.pl.decl=p; sGame.bid=0;
  byte g; sword e=-32000; sbyte f[16],f2[16]; 
  if(kind==0){ for(int q=0;q<4;q++){sword x=HandScore(h,10,q,TRUE,0); if(x>e)e=x,g=q;} } else g=kind==1?4:5;
  e=HandScore(h,10,g,TRUE,0);
  /* Auswahl: brauchbare Blaetter */
  int lim=kind==0?-40:kind==1?-45:-60; if(e<lim && Rnd(12)) continue;
  if(g==5)NullFeatures(h,10,f);else Features(h,10,g,f);
  h[10]=sGame.skat[0];h[11]=sGame.skat[1]; int bi=0,bj=1;sword be=-32000;
  for(int i=0;i<11;i++)for(int j=i+1;j<12;j++){ if(g!=5&&(RANK(h[i])==7||RANK(h[j])==7))continue; byte r[10];int m=0;for(int q=0;q<12;q++)if(q!=i&&q!=j)r[m++]=h[q];
    sword x=HandScore(r,10,g,FALSE,PTS(h[i])+PTS(h[j]))+(mode==0?Rnd(24):0); if(x>be)be=x,bi=i,bj=j;}
  sGame.skat[0]=h[bi];sGame.skat[1]=h[bj]; {int m=0;byte r[12];for(int q=0;q<12;q++)if(q!=bi&&q!=bj)r[m++]=h[q];memcpy(h,r,10);} 
  int put=PTS(sGame.skat[0])+PTS(sGame.skat[1]);
  if(g==5)NullFeatures(h,10,f2);else Features(h,10,g,f2);
  sGame.game=g;sGame.mods=0; int w=playout(mc); k++;
  printf("%d %d",w,put); for(int i=0;i<16;i++)printf(" %d",f[i]); for(int i=0;i<16;i++)printf(" %d",f2[i]); puts(""); }
}
