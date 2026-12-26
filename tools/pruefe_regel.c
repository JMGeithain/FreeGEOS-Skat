/* Laesst die Computergegner aus Skat/skregel.goh auf dem PC ganze Listen
 * gegeneinander spielen und zaehlt nach, ob dabei alles stimmt.
 *      gcc -O2 -w -o pruefe tools/pruefe_regel.c && ./pruefe 2000
 * Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char byte; typedef signed char sbyte; typedef unsigned short word; typedef short sword;
typedef unsigned int dword; typedef int sdword; typedef word Boolean;
#define TRUE 1
#define FALSE 0
#include "../Skat/skregel.goh"
static void fail(const char *s) { printf("FEHLER: %s\n", s); exit(1); }
#define IS(a, b) do { if ((a) != (b)) { printf("%s = %d statt %d: ", #a, (int)(a), (int)(b)); fail("Regel"); } } while (0)
static byte C(const char *s) {              /* "PB" = Pik-Bube, "H10" = Herz-Zehn */
    static const char *r[8] = {"7","8","9","D","K","10","A","B"}; int i, f = strchr("rHPK", s[0] == 'C' ? 'r' : s[0]) - "rHPK";
    f = s[0] == 'C' ? 0 : s[0] == 'H' ? 1 : s[0] == 'P' ? 2 : 3; for (i = 0; i < 8; i++) if (!strcmp(r[i], s+1)) return f*8+i; fail(s); return 0; }
static dword set(const char *t) { char b[99], *q; dword m = 0; strcpy(b, t); for (q = strtok(b, " "); q; q = strtok(0, " ")) m |= 1u << C(q); return m; }   /* C = Karo */
static void rules(void) {
    static const int want[] = {18,20,22,23,24,27,30,33,35,36,40,44,45,46,48,50,54,55,59,60,63,66,70,72,77,80,81,84,88,90,96,99,100,108,110,117,120,121,126,130,132,135,140,143,144,150,153,154,156,160,162,165,168,170,176,180,187,192,198,204,216,240,264};
    int i; word v = 0; Boolean w;
    for (i = 0; i < sizeof want/sizeof *want; i++) { v = NextBid(v); IS(v, want[i]); } IS(NextBid(264), 264);
    IS(GameValue(set("KB HB"), 3, 0), 24); IS(GameValue(set("KB PB HB CB KA K10 KK"), 3, 0), 96);
    IS(GameValue(set("HB CB"), G_GRAND, 0), 72); IS(GameValue(set("CB"), G_GRAND, MOD_HAND), 120); IS(GameValue(set("PB"), 0, 0), 18);
    IS(GameValue(set("C7"), 0, 0), 9*11); IS(GameValue(set("CA"), 0, 0), 9*5);
    IS(GameValue(set("KB PB HB CB"), G_GRAND, 15), 24*11); IS(NullValue(MOD_HAND|MOD_OUVERT), 59);
    memset(&sGame, 0, sizeof sGame); sGame.game = 3; sGame.own = set("KB HB"); sGame.bid = 24;
#define J(p, tr, wn, val) sGame.pl.pts = p; sGame.pl.tricks = tr; Judge(); IS(sRes.won, wn); IS(sRes.value, val)
    J(61, 5, 1, 24); J(60, 5, 0, 24); J(90, 8, 1, 36); J(89, 8, 1, 24); J(120, 10, 1, 48); J(30, 3, 0, 36); J(31, 3, 0, 24); J(0, 0, 0, 48);
    sGame.bid = 33; J(70, 6, 0, 36); J(91, 7, 1, 36); sGame.bid = 24; sGame.mods = MOD_HAND|MOD_SCHN; J(80, 7, 0, 60); J(95, 7, 1, 60);
    sGame.game = G_NULL; sGame.mods = 0; sGame.bid = 23; J(0, 0, 1, 23); J(9, 1, 0, 23); sGame.bid = 24; J(0, 0, 0, 46);
    sGame.game = 0; tGame = 0xff; SetTables(0); IS(Beats(C("CB"), C("CA")), 1); IS(Beats(C("HB"), C("CB")), 1); IS(Beats(C("C7"), C("HA")), 1); IS(Beats(C("PA"), C("H7")), 0); IS(Beats(C("H10"), C("HK")), 1);
    SetTables(G_NULL); IS(Beats(C("HB"), C("H10")), 1); IS(Beats(C("HD"), C("HB")), 1); IS(Beats(C("PA"), C("H7")), 0);
}
static void check(void) { byte seen[32] = {0}; int i, p, n = 0, a = 0; Play *s = &sGame.pl;
    for (p = 0; p < 3; p++) for (i = 0; i < s->n[p]; i++) { if (seen[s->hand[p][i]]++) fail("doppelt"); if (s->gone[s->hand[p][i]]) fail("gefallen"); n++; }
    for (i = 0; i < 32; i++) if (s->gone[i]) { if (seen[i]++) fail("doppelt gefallen"); n++; } for (i = 0; i < 2; i++) if (seen[sGame.skat[i]]++) fail("Skat doppelt"); if (n != 30) fail("Kartenzahl"); }
static int tries = 20;
static word pick(int lv) { Play *s = &sGame.pl; word i; if (lv < LV_HARD || OnlyOne(s)) { i = lv ? QuickCard(s) : EasyCard(s); if (!MayPlay(s, i)) fail("nicht bedient"); return i; }
    ThinkStart(); for (i = 0; i < tries; i++) ThinkMore(s); i = ThinkEnd(s); if (!MayPlay(s, i)) fail("nicht bedient"); return i; }
static long kind[7], kwon[7], in, handN, schn, over, vals;
static void one(const int *lv) {
    word mx[3], a, b, bid = 0; int i, p, d, V, M, H; Play *s = &sGame.pl; DealCards(); V = (sGame.dealer+1)%3; M = (V+1)%3; H = sGame.dealer;
    for (i = 0; i < 3; i++) mx[i] = MaxBid(i, lv[i]);
    d = V; for (i = 0; i < 2; i++) { int q = i ? H : M; for (;;) { word n = NextBid(bid); if (mx[q] < n) break; bid = n; if (mx[d] < bid) { d = q; break; } } }
    if (!bid) { if (mx[V] >= 18) { bid = 18; d = V; } else { in++; WriteList(3); return; } }
    sGame.bid = bid; s->decl = d; b = PlanHand(d);
    if (b != NO_CARD) { sGame.game = b; sGame.mods = MOD_HAND; handN++; }
    else { byte *h = s->hand[d]; word x, y; h[10] = sGame.skat[0]; h[11] = sGame.skat[1]; sGame.game = PlanGame(d, &x, &y); sGame.skat[0] = h[x]; sGame.skat[1] = h[y]; for (i = a = 0; i < 12; i++) if (i != x && i != y) h[a++] = h[i]; }
    SortHand(d, sGame.game); StartPlay(); check();
    while (!PlayOver()) { PlayCard(s, pick(lv[s->cur])); if (s->tn == 3) { TakeTrick(s); check(); } }
    Judge(); if (sGame.game != 5 && s->done == 10) { if (s->pts > 120) fail("Augen"); } kind[sGame.game]++; kwon[sGame.game] += sRes.won; schn += sRes.schn; over += sRes.over; WriteList(d); }
int main(int argc, char **argv) {
    int games = argc > 1 ? atoi(argv[1]) : 1000, g, i, m; static const int mix[5][3] = {{0,0,0},{1,1,1},{2,2,2},{0,1,1},{1,2,2}};
    if (argc > 2) tries = atoi(argv[2]); rules(); puts("Regeln und Spielwerte stimmen.");
    for (m = 0; m < 5; m++) { double sc[3] = {0}; long won = 0, n = 0; memset(kind, 0, sizeof kind); memset(kwon, 0, sizeof kwon); in = handN = schn = over = 0; sSeed = 4711;
        for (g = 0; g < games; g++) { int lv[3]; if (g % 36 == 0) { for (i = 0; i < 3 && g; i++) sc[(i+g/36-1)%3] += sGame.score[i]; memset(&sGame, 0, sizeof sGame); sGame.tour = 1; }
            for (i = 0; i < 3; i++) lv[i] = mix[m][(i+g/36)%3]; sGame.dealer = g % 3; one(lv); }
        for (i = 0; i < 6; i++) n += kind[i], won += kwon[i];
        printf("Staerke %d %d %d: eingepasst %.0f%%, gewonnen %.0f%%, Hand %.1f%%, Schneider %.0f%%, ueberreizt %.1f%%\n   Farbe %ld (%ld%%) Grand %ld (%ld%%) Null %ld (%ld%%)   je 36 Spiele: %.0f %.0f %.0f\n", mix[m][0], mix[m][1], mix[m][2], 100.*in/games, 100.*won/n, 100.*handN/n, 100.*schn/n, 100.*over/n,
            kind[0]+kind[1]+kind[2]+kind[3], 100*(kwon[0]+kwon[1]+kwon[2]+kwon[3])/(1+kind[0]+kind[1]+kind[2]+kind[3]), kind[4], 100*kwon[4]/(1+kind[4]), kind[5], 100*kwon[5]/(1+kind[5]), sc[0]*36/games, sc[1]*36/games, sc[2]*36/games); }
    puts("Alles in Ordnung."); return 0;
}
