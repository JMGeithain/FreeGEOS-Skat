#!/usr/bin/env python3
"""Programmsymbol von Skat: drei Karten im Faecher.

Erzeugt Skat/skicon.goh (64x40, 48x30, 32x20, 15x15 - 4 Bit mit Maske),
icon/skat-64x40.pcx zum Nachbearbeiten im Icon-Editor und icon/vorschau.png.
Aufruf: python3 tools/make_icon.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np, karten as K
EGA = [(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),(170,170,170),
       (85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)]
S = 8
def small(p,w,h):
    """auf Zielgroesse: haeufigste Farbe je Punkt, 255 = durchsichtig"""
    a = np.array(p).reshape(h,S,w,S).transpose(0,2,1,3).reshape(h,w,S*S); out = np.zeros((h,w),int)
    for y in range(h):
        for x in range(w): v,c = np.unique(a[y,x],return_counts=True); out[y,x] = v[np.argmax(c)]
    return np.where(out == 255,-1,out)
def card(p,cx,cy,w,h,ang,marks,back=None):
    """marks: (Farbe, x, y, Halbmesser) in Kartenbreiten bzw. -hoehen"""
    W,H = int((w+2)*S),int((h+2)*S); q = Image.new('L',(W,H),0); d = ImageDraw.Draw(q); d.rectangle((S,S,W-S-1,H-S-1),fill=15)
    if back is not None: d.rectangle((2.4*S,2.4*S,W-2.4*S,H-2.4*S),fill=back)
    for s,x,y,r in marks:
        c = K.cv(W,H); K.pip(c.k,s,S+x*w*S,S+y*h*S,r*w*S); c.k.set_source_rgb(0,0,0); c.k.fill(); q.paste(4 if s < 2 else 0,(0,0),Image.fromarray((c.out()[...,3]>127).astype(np.uint8)*255))
    m = Image.new('L',(W,H),255); q = q.rotate(-ang,Image.NEAREST,expand=True); m = m.rotate(-ang,Image.NEAREST,expand=True); p.paste(q,(int(cx*S-q.width/2),int(cy*S-q.height/2)),m)
def icon(w,h):
    p = Image.new('L',(w*S,h*S),255); f = h/40
    if w == 15: card(p,5.2,7.5,6.5,10,-12,[],9); card(p,9.4,7.5,7.5,11,8,[(1,.5,.5,.40)]); return small(p,w,h)
    card(p,16*f,21.5*f,19*f,28*f,-20,[],9); card(p,31*f,19.5*f,20*f,30*f,-3,[(1,.36,.44,.32)]); card(p,46*f,21*f,20*f,30*f,14,[(3,.5,.5,.42)])
    return small(p,w,h)
def raw(p):
    """unkomprimiertes 4-Bit-Bitmap mit Maske, je Zeile Maske und Punkte"""
    out = []; h,w = p.shape
    for r in p:
        out += [int(''.join('1' if v >= 0 else '0' for v in r[x:x+8]).ljust(8,'0'),2) for x in range(0,w,8)]
        v = [max(int(q),0) for q in r]+[0]*(w&1); out += [v[i]<<4|v[i+1] for i in range(0,len(v),2)]
    return out
root = Path(__file__).resolve().parent.parent
out = ['/* Erzeugt von tools/make_icon.py - Skat-Symbol */\n\n']; pics = []
for name,size,style,w,h in (('SKLargeIconMoniker','large','icon',64,40),('SKSmallIconMoniker','standard','icon',48,30),
                            ('SKTinyIconMoniker','tiny','icon',32,20),('SKMiniIconMoniker','tiny','tool',15,15)):
    p = icon(w,h); pics.append(p); d = raw(p)
    out.append('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n    color = color4;\n'
               '    cachedSize = %d, %d;\n    gstring {\n\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
               '%s,\n\tGSEndString()\n    }\n}\n\n'%(name,size,style,w,h,len(d)+6,w,h,
               ',\n'.join('\t\t'+', '.join('0x%02x'%v for v in d[i:i+16]) for i in range(0,len(d),16))))
(root/'Skat/skicon.goh').write_text(''.join(out),newline='\n')
im = Image.fromarray(np.where(pics[0] < 0,15,pics[0]).astype(np.uint8),'P'); im.putpalette(sum(map(list,EGA),[])+[0]*720)
im.save(root/'icon/skat-64x40.pcx')
sheet = Image.new('RGB',(840,176),(170,170,170)); x = 8
for p in pics:
    a = np.array(EGA,np.uint8)[np.maximum(p,0)]; a[p < 0] = 170
    i = Image.fromarray(a).resize((p.shape[1]*4,p.shape[0]*4),0); sheet.paste(i,(x,8)); x += i.width+20
sheet.crop((0,0,x,176)).save(root/'icon/vorschau.png')
