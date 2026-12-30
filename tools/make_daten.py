#!/usr/bin/env python3
"""Erzeugt Skat/skdaten.goh (Farben, Mischtabellen, Nummern der Bilder),
skbild1.goc und skbild2.goc (Bilder in drei Groessen) und traegt die Ressourcen in skat.gp ein.
Aufruf: python3 tools/make_daten.py      (braucht cairocffi, scipy, Pillow,
die Schrift DejaVu Serif und die FreeGEOS-Quellen: ROOT_DIR oder GEODECK)
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
import karten as K
root = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(16506)

# --------------------------------------------------- feste Farben
def ramp(cols,n):
    c = np.array(cols,float); x = np.linspace(0,len(c)-1,n); i = np.minimum(x.astype(int),len(c)-2); f = (x-i)[:,None]
    return list(c[i]*(1-f)+c[i+1]*f)
LV = 12
pal = [(0,0,0)]*8+[(0,0,0),(255,255,255),(204,204,204)]         # 0 .. 7 Kennungen, dann Tafel
C_CARD = len(pal); pal += list(K.EGA)
C_SUIT = len(pal); pal += ramp([K.EGA[15],(20,18,26)],8)+ramp([K.EGA[15],(204,24,34)],8)
C_CONF = len(pal); pal += [(226,58,64),(54,110,220),(255,206,50),(60,176,84),(236,120,190),(255,146,40)]
C_GOLD = len(pal); pal += ramp([(150,84,0),(255,196,40),(255,255,214)],8)
C_WOOD = len(pal); pal += ramp([(38,18,8),(112,62,32),(176,112,62)],LV)
C_FELT = len(pal); pal += ramp([(8,40,26),(24,92,58),(58,140,92)],LV)
C_ART = len(pal)

# --------------------------------------------------- Bilder malen
names = []; imgs = {2:[],3:[],4:[]}; cour = {}
for sz in (2,3,4):
    L = imgs[sz]; names = []; q = 1.5 if sz == 4 else 1; w,h = K.SIZE[sz]; ws,hs = K.SMALL[sz]
    def add(n,a,kind): names.append(n); L.append((a,kind))      # kind: 0 Bild, 1 Stufen, 2 Praegung
    add('PAPER',K.paper(w,h),0); add('PAPER_S',K.paper(ws,hs),0)
    for b in K.BACKS: add('BACK',K.back(b,sz,1),0)
    add('BACK',K.alpen(w,h),0)
    for b in K.BACKS: add('BACK_S',K.back(b,sz,0),0)
    add('BACK_S',K.alpen(ws,hs),0)
    for s in range(4):
        for r in 'QKJ': a,x,y = K.court(s,r,sz); cour.setdefault(sz,[]).append((x,y)); add('COURT',a,0)
    for t in ('7','8','9','D','K','10','A','B'): add('RANK',K.glyph(t,14*q,9.5*q),1)
    for t in ('7','8','9','D','K','10','A','B'): add('RANK_S',K.glyph(t,17*q,15*q),1)
    for t in 'GN': add('RANK_S',K.glyph(t,6*sz-1,6*sz),1)
    for n,r in (('PIP',8.4),('PIP_C',4.6),('PIP_A',19),('PIP_S',6.6),('PIP_T',11)):
        for s in range(4): add(n,K.pips(s,r*q),1)
    for a in range(3):
        for m in range(5): add('PORT',K.portrait(sz,a,m),0)
    for i in range(4): add('MUG',K.mug(sz,i),0)
    for t in 'UO': add('RANK_G',K.glyph(t,17*q,15*q),1)
    for s in range(4):                                  # deutsches Blatt: halbe Karten
        for r in ('7','8','9','o','k','10','a','u'): add('GER',K.gcard(s,r,sz),0)
    for s in range(4): add('GER_S',K.gpip(s,int(14*q)),0)
    for s in range(4): add('GER_T',K.gpip(s,int(24*q)),0)
    for r in (6,3.5): add('STAR',K.star(sz,r),0)
    e = K.emblem(sz)
    for i in range(4): add('EMBLEM',e[len(e)//4*i:len(e)//4*(i+1)],2)       # vier Streifen, sonst zu gross
for sz in (2,3,4):                                      # Buchstaben und Zeichen eng beschneiden
    for i,(a,k) in enumerate(imgs[sz]):
        if k == 1: r = np.nonzero(a.any(1))[0]; c = np.nonzero(a.any(0))[0]; imgs[sz][i] = (a[r[0]:r[-1]+1,c[0]:c[-1]+1],1)

# --------------------------------------------------- Palette
wt = np.array([.55,.77,.40])**.5
P = np.concatenate([a[a[...,3]>127][:,:3] for sz in (3,4) for (a,k),n in zip(imgs[sz],names) if k == 0 and n[:3] != 'GER'])
F = np.concatenate([a[a[...,3]>127][:,:3] for sz in (3,4) for (a,k),n in zip(imgs[sz],names) if n in ('PORT','MUG')])
G = np.concatenate([a[a[...,3]>127][:,:3] for sz in (3,4) for (a,k),n in zip(imgs[sz],names) if n[:3] == 'GER'])
def far(x): return x[cKDTree(np.array(pal[8:])*wt).query(x*wt)[0] > 5]
def km(x,n): x = x[rng.choice(len(x),50000)]*wt; c,_ = kmeans2(x,n,iter=30,minit='++',seed=5); return list(np.clip(c/wt,0,255))
pal += km(far(F),76); pal += km(far(G),28); pal += km(far(P),252-len(pal))
pal = np.clip(np.round(np.array(pal)),0,255).astype(int); N = len(pal); print('Farben',N)
tree = cKDTree(pal[8:]*wt)
def index(rgb): return tree.query(np.asarray(rgb,float).reshape(-1,3)*wt)[1].reshape(np.shape(rgb)[:-1])+8
def sprite(a,k):
    if k == 1: return a
    al = a[...,3]
    if k == 2: v = np.where(a[...,1]>a[...,0],6,1); return np.where(al<90,0,v)
    v = index(a[...,:3]); return np.where(al>127,v,np.where(al>50,2,0))         # Rand: Untergrund dunkler

# --------------------------------------------- Abdunkeln, Aufhellen, Mischen
fak = [.86,.72,.56,.42,.28]; shade = np.zeros((8,256),int)
for g in range(8):
    c = pal*fak[g] if g < 5 else pal+(255-pal)*[.12,.30,.6][g-5]; shade[g,:N] = index(c); shade[g,:8] = 8
    for B in (C_WOOD,C_FELT):                                                   # Holz bleibt Holz, Filz Filz
        d = ((c[B:B+LV,None]-pal[None,B:B+LV])**2).sum(-1).argmin(1)
        if g in (0,1,5,6) or B == C_FELT: shade[g,B:B+LV] = B+d
lut8 = np.zeros((16,256),int); lut4 = np.zeros((16,256),int)
ega = np.array([(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),(170,170,170),(85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)],float)
def linr(c): return (np.asarray(c,float)/255)**2.0
gw = np.array([.30,.59,.11]); pairs = [(a,b,k) for a in range(16) for b in range(a,16) for k in ((0,) if a==b else (4,8,12))]
pm = np.array([linr(ega[a])*(16-k)/16+linr(ega[b])*k/16 for a,b,k in pairs]); pc = np.array([abs(((ega[a]-ega[b])/255*gw).sum())+.25*np.abs((ega[a]-ega[b])/255).sum()/3 for a,b,k in pairs])
def lab(l):                                             # aus linearem RGB
    m = np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]); q = (np.asarray(l)@m.T)/[.9505,1,1.089]; q = np.where(q>.008856,np.cbrt(q),7.787*q+16/116)
    return np.stack([116*q[...,1]-16,500*(q[...,0]-q[...,1]),200*(q[...,1]-q[...,2])],-1)
plab = lab(pm); pu = np.array([a in (5,13) or b in (5,13) for a,b,k in pairs])  # Violett nur fuer Violettes
bf = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]).ravel()
for i in range(N):
    for t in range(16):
        th = (bf[t]+.5)/16; r,g,b = [int(min(5,v/51+1-th if v/51 % 1 else v/51)) for v in pal[i]]; lut8[t][i] = 40+36*r+6*g+b
    t0 = lab(linr(pal[i])); c0 = np.hypot(*t0[1:]); t0[1:] *= 1.45; ch = np.hypot(*t0[1:])
    pcx = np.hypot(plab[:,1],plab[:,2]); cs = (plab[:,1:]@t0[1:])/(ch*pcx+1e-6)  # gleicher Farbton?
    d = np.sqrt(((plab[:,0]-t0[0])*1.0)**2+((pcx-ch)**2)*.12+(np.minimum(pcx,60)*min(1,c0/16)*(1-cs))**2*1.6+(pcx*max(0,1-c0/16))**2*.6)+15*pc+np.where(pu & ~((t0[1]>25)&(t0[2]<-8)),60,0)
    only = (0,6) if C_WOOD <= i < C_WOOD+LV else (0,2) if C_FELT <= i < C_FELT+LV else None
    if only: d += np.array([0 if a in only and b in only else 99 for a,b,k in pairs])
    a,b,k = pairs[int(np.argmin(d))]
    for t in range(16): lut4[t][i] = b if bf[t] < k else a
for i,c in enumerate((0,15,7)): lut4[:,8+i] = c
for i in range(16): lut4[:,C_CARD+i] = i                # GeoDeck: die echten 16 Farben
for q in range(8): lut4[:,C_SUIT+q] = 0 if q > 3 else 15; lut4[:,C_SUIT+8+q] = 4 if q > 3 else 15
def cube(rgb): r,g,b = [int(round(v/51)) for v in rgb]; return 40+36*r+6*g+b
for i in list(range(C_CARD,C_CARD+16))+list(range(C_SUIT,C_SUIT+16)): lut8[:,i] = cube(pal[i])       # Karten ohne Raster

# --------------------------------------------------- Holz und Filz, je 256 x 64
W,H = 256,64; y,x = np.mgrid[0:H,0:W]
def noise(fx,fy,seed):
    r = np.random.default_rng(seed); out = np.zeros((H,W))
    for _ in range(14): out += np.cos(2*np.pi*(r.integers(-fx,fx+1)*x/W+r.integers(-fy,fy+1)*y/H)+r.uniform(0,6.3))
    return out/14**.5
warp = noise(3,2,1)*2.2+noise(6,3,2)*.8; rings = np.sin(2*np.pi*(y/H*5)+warp*1.6)
fine = rng.normal(size=(H,W)); k = np.ones(23)/23**.5; fine = np.real(np.fft.ifft(np.fft.fft(fine,axis=1)*np.fft.fft(k,W)[None,:],axis=1))
wood = np.clip(np.round(6.0+rings*.9+fine*.6+noise(2,1,3)*.5+rng.uniform(-.3,.3,(H,W))),2,10).astype(int)
felt = np.clip(np.round(5.0+rng.normal(size=(H,W))*.52+noise(5,2,8)*.28),3,7).astype(int)

# --------------------------------------------------- Ausgabe
def hexes(v,per=24): v = list(map(int,v)); return ',\n'.join('    '+','.join('0x%02x'%q for q in v[i:i+per]) for i in range(0,len(v),per))
o = ['''/***********************************************************************
 *
 *  PROJEKT:   Skat 1.2 fuer FreeGEOS
 *  DATEI:     skdaten.goh  -  Farben und Bilder
 *
 *  Erzeugt von tools/make_daten.py - nicht von Hand aendern.
 *  Figurenkarten und Rueckseiten (ausser der letzten) aus GeoDeck, dem
 *  Kartensatz von FreeGEOS, Apache License 2.0.
 *
 ***********************************************************************/

/* Eigene Palette. Die Nummern 0 .. 7 sind keine Farben: Sie bedeuten in den
 * Bildern "durchsichtig" (0) und "Untergrund dunkler" (1 .. 5) oder "heller". */
#define PAL_NUM     %d
#define C_INK       8           /* Schwarz, Weiss, Grau der Tafel */
#define C_SNOW      9
#define C_GREY      10
#define C_CARD      %d          /* die 16 Farben der Figurenkarten; */
#define C_PAPER     (C_CARD + 15)       /* ... die letzte ist das Papier */
#define C_SUIT      %d          /* Papier .. Schwarz und Papier .. Rot, je 8 */
#define C_CONF      %d          /* Konfetti, 6 Farben */
#define C_GOLD      %d          /* Markierungen, 8 Stufen */
#define C_WOOD      %d          /* Tischrand, %d Stufen */
#define C_FELT      %d          /* Filz, %d Stufen */

#define NUM_BACKS   %d          /* Rueckseiten */

/* Nummern der Bilder; es gibt jedes in drei Groessen */
''' % (N,C_CARD,C_SUIT,C_CONF,C_GOLD,C_WOOD,LV,C_FELT,LV,len(K.BACKS)+1)]
note = dict(PAPER='leere Karte, gross',PAPER_S='... und klein',BACK='Rueckseiten, gross',BACK_S='... klein',COURT='Figuren: je Farbe Dame, Koenig, Bube',RANK='Buchstaben 7 8 9 D K 10 A B (Stufen, siehe DrawInk)',RANK_S='... auf der kleinen Karte, dazu G und N',
  PIP='Farbzeichen: Zahlenkarten',PIP_C='... Ecke',PIP_A='... Ass',PIP_S='... kleine Karte, oben',PIP_T='... und unten',PORT='je Spieler: normal, blinzelt, froh, traurig, denkt',MUG='Bierkrug, voll .. leer',STAR='Funkeln, gross und klein',RANK_G='U und O fuer das deutsche Blatt, klein',GER='deutsches Blatt: obere Haelfte, je Farbe 7 8 9 O K 10 A U',GER_S='... Farbzeichen, klein',GER_T='... gross',
  EMBLEM='in den Filz gestickt, vier Streifen')
seen = set()
for i,n in enumerate(names):
    if n not in seen: seen.add(n); o.append('#define SP_%-9s%-4d        /* %s */\n'%(n,i,note[n]))
o.append('#define NUM_SPRITES %d\n\n'%len(names))
res = []; cur = None; LIM = 16500
def start(n):
    global cur; end(); cur = [n,0]; res.append(n); o.append('@start %s, data;\n'%n)
def end():
    global cur
    if cur: o.append('@end %s;\n\n'%cur[0])
    cur = None
def pack(a): v = a.ravel(); return v[0::2]<<4|v[1::2]
start('DataArt')
for n,k,v in (('ArtPal','Rot, Gruen, Blau je Farbe',pal.ravel()),('ArtWood','Holz 256 x 64, 4 Bit: Helligkeit',pack(wood)),('ArtFelt','Filz, ebenso',pack(felt)),('ArtShade','je 256 Farben: fuenfmal dunkler, dreimal heller',shade.ravel())): o.append('/* %s */\n@chunk byte %s[] = {\n%s\n};\n'%(k,n,hexes(v)))
start('DataMix')
for n,k,v in (('ArtMix8','Farbe je Rasterpunkt (4 x 4) bei 256 Farben',lut8.ravel()),('ArtMix4','... und bei 16 Farben',lut4.ravel())): o.append('/* %s */\n@chunk byte %s[] = {\n%s\n};\n'%(k,n,hexes(v)))
end()
o.append('''/* Zu jedem Bild: Daten, Breite, Hoehe. Die Bilder selbst stehen in
 * skbild1.goc (1fach, 1,5fach) und skbild2.goc (2fach), weil der Uebersetzer
 * so viele Daten in einer Datei nicht schafft. */
#ifndef SPRITE_DEFINED
#define SPRITE_DEFINED
typedef struct {
    optr    data;
    word    w, h;
} Sprite;
#endif
extern const Sprite sprTab2[NUM_SPRITES], sprTab3[NUM_SPRITES], sprTab4[NUM_SPRITES];
static const Sprite * const sprTab[3] = { sprTab2, sprTab3, sprTab4 };

''')
o.append('/* Ecke der zwoelf Figuren auf der Karte */\nstatic const byte courtAt[3][12][2] = {\n'+',\n'.join('    { '+', '.join('{ %d, %d }'%p for p in cour[sz])+' }' for sz in (2,3,4))+'\n};\n')
(root/'Skat/skdaten.goh').write_text(''.join(o),newline='\n')

total = 0
for part,sizes in ((1,(2,3)),(2,(4,))):
    o.clear(); have = {}; tab = []
    o.append('''/***********************************************************************
 *
 *  PROJEKT:   Skat 1.2 fuer FreeGEOS
 *  DATEI:     skbild%d.goc  -  die Bilder, %s
 *
 *  Erzeugt von tools/make_daten.py - nicht von Hand aendern.
 *  Figurenkarten und Rueckseiten (ausser der letzten) aus GeoDeck, dem
 *  Kartensatz von FreeGEOS, Apache License 2.0. Deutsches Blatt (GER) von
 *  Gunter Gerhardt, CC BY-SA 3.0, siehe tools/deutsches-blatt/LIZENZ.txt.
 *
 ***********************************************************************/

@include <stdapp.goh>

typedef struct {
    optr    data;
    word    w, h;
} Sprite;

''' % (part,('1fach und 1,5fach','2fach')[part-1]))
    for sz in sizes:
        q = 0; start('Spr%d%02d'%(sz,q)); row = []
        for i,(a,k) in enumerate(imgs[sz]):
            v = sprite(a,k); h,w = v.shape; key = (h,w,v.astype(np.uint8).tobytes())
            if key not in have:                         # gleiche Bilder nur einmal
                if cur[1] and cur[1]+h*w > LIM: q += 1; start('Spr%d%02d'%(sz,q))
                have[key] = 'S%d_%d'%(sz,i); o.append('@chunk byte %s[] = {\n%s\n};\n'%(have[key],hexes(v.ravel()))); cur[1] += h*w; total += h*w
            row.append((have[key],w,h))
        tab.append((sz,row))
    end()
    for sz,row in tab: o.append('const Sprite sprTab%d[%d] = {\n'%(sz,len(row))+',\n'.join('    { @%s, %d, %d }'%r for r in row)+'\n};\n\n')
    (root/('Skat/skbild%d.goc'%part)).write_text(''.join(o),newline='\n')
gp = root/'Skat/skat.gp'
if gp.exists():
    t = gp.read_text(); a,b = t.index('# >>> Bilder\n')+13,t.index('# <<< Bilder'); gp.write_text(t[:a]+''.join('resource %-12s lmem read-only shared\n'%n for n in res)+t[b:],newline='\n')
print('Bilder',len(names),'Bytes',total,'Ressourcen',len(res))
