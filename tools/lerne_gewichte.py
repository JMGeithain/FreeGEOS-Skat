#!/usr/bin/env python3
"""Lernt die Gewichte in Skat/skregel.goh (weights, putWeight), mit denen der
Computer ein Blatt beurteilt: laesst am PC viele Spiele austragen und passt
eine logistische Kurve an.   Aufruf: python3 tools/lerne_gewichte.py 24000 8 2
(Spiele je Runde, Versuche je Karte, Runden) - braucht numpy und gcc.
Gibt die neuen Tabellen aus; eingetragen werden sie von Hand.
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
import re, subprocess, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root = Path(__file__).resolve().parent.parent; tmp = Path(tempfile.mkdtemp())
src = (root/'Skat/skregel.goh').read_text(); a = src.index('static const sword weights'); b = src.index('\n};',a)+4
c = src.index('static const sword putWeight'); d = src.index(';',c)+1
W = [list(map(int,r.split(','))) for r in re.findall(r'\{([-\d, ]+)\}',src[a:b])]; P = list(map(int,re.findall(r'-?\d+',src[c:d].split('=')[1])))
def table(): return ('static const sword weights[6][NUM_FEAT] = {\n'+',\n'.join('    { '+', '.join(map(str,r))+' }' for r in W)+'\n};','static const sword putWeight[2] = { %d, %d };'%tuple(P))
def build():
    w,p = table(); (tmp/'regel.h').write_text(src[:a]+w+src[b:c]+p+src[d:])
    subprocess.check_call(['gcc','-O2','-w','-DREGEL="%s"'%(tmp/'regel.h'),'-o',str(tmp/'spiele'),str(root/'tools/probespiele.c')])
def data(n,art,mc,k,seed):
    f = lambda s: np.array([l.split() for l in subprocess.run([str(tmp/'spiele'),str(n//2),str(art),str(mc),str(s),str(k)],capture_output=True,text=True).stdout.split('\n') if l],float)
    with ThreadPoolExecutor(2) as e: return np.concatenate(list(e.map(f,(seed,seed+7919))))
def fit(X,y):
    v = np.zeros(X.shape[1])
    for _ in range(25):
        p = 1/(1+np.exp(-X@v)); v += np.linalg.solve((X*(p*(1-p))[:,None]).T@X+3*np.eye(len(v)),X.T@(y-p)-3*v)
    return v
n,mc,runden = [int(v) for v in (sys.argv[1:]+['24000','8','2'][len(sys.argv)-1:])]
for r in range(runden):
    for k in range(3):
        build(); q = data(n,0,mc,k,100+r*1000+k); X = q[:,18:34]
        v = fit(np.c_[X,q[:,1]] if k < 2 else X,q[:,0]); W[k] = [int(round(x*32)) for x in v[:16]]
        if k < 2: P[k] = int(round(v[16]*32))
        build(); q = data(n,1,mc,k,500+r*1000+k); W[3+k] = [int(round(x*32)) for x in fit(q[:,2:18],q[:,0])]
        print('Runde %d, Spiel %d: gewonnen %.0f%%'%(r+1,k,q[:,0].mean()*100),flush=True)
print(*table(),sep='\n')
