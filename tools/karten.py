"""Bilder fuer Skat: Karten, Figuren, Bierkruege.
Die zwoelf Figurenkarten und vierzehn Rueckseiten stammen aus GeoDeck, dem
Kartensatz von FreeGEOS (Appl/Art/Decks/GeoDeck, Apache License 2.0); sie
werden hier aus den .asm-Dateien gelesen. Das deutsche Blatt zeichnete Gunter
Gerhardt (CC BY-SA 3.0), siehe tools/deutsches-blatt/LIZENZ.txt. Alles andere ist neu gemalt.
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
import numpy as np, cairocffi as cairo, math, re, os
from PIL import Image
from scipy.ndimage import gaussian_filter, label
DECK = os.environ.get('GEODECK', os.path.join(os.environ.get('ROOT_DIR','/home/claude/pcgeos'),'Appl/Art/Decks/GeoDeck'))
SS = 4; pi = math.pi
# Die 16 Farben von GeoDeck, etwas weicher: 0 Schwarz ... 15 Weiss (= Kartenpapier)
EGA = np.array([(22,20,28),(28,44,140),(30,132,62),(36,140,158),(168,28,34),(136,44,128),(156,88,30),(178,176,172),
                (92,90,96),(72,96,206),(104,204,104),(126,210,232),(226,64,58),(214,92,190),(248,214,84),(255,253,247)],float)
SIZE = {2:(71,100),3:(71,100),4:(107,150)}; SMALL = {2:(44,62),3:(44,62),4:(66,93)}
BACKS = ['Classic','Geoback','Eagle','Grapes','Flowers','Bubbles','Cheese','Masks','Nefertite','Pyramid','Hinge','Fractal1','Fractal2','Win']

# ------------------------------------------------------------- GeoDeck
def deck(name):
    """Karte als Farbnummern 0 .. 15, -1 = durchsichtig"""
    t = open(os.path.join(DECK,'LC%s.asm'%name)).read(); m = re.search(r'Bitmap\s*<(\d+),\s*(\d+)',t); w,h = int(m[1]),int(m[2])
    b = bytes(int(x,16) for x in re.findall(r'0x([0-9a-fA-F]+)',t[m.end():])); o = bytearray(); i = 0; mr = (w+7)//8; row = mr+(w+1)//2
    while i < len(b) and len(o) < row*h:                        # PackBits
        c = b[i]; i += 1
        if c < 128: o += b[i:i+c+1]; i += c+1
        elif c > 128: o += bytes([b[i]])*(257-c); i += 1
    a = np.full((h,w),-1)
    for y in range(h):
        r = o[y*row:(y+1)*row]
        for x in range(w):
            if r[x//8]>>(7-x%8)&1: v = r[mr+x//2]; a[y,x] = v>>4 if x%2 == 0 else v&15
    return a
def rgba(a): return np.concatenate([EGA[np.maximum(a,0)],np.where(a<0,0,255)[...,None]],-1).astype(float)
def epx(a):
    """Scale2x: doppelt so gross mit glatten Schraegen"""
    p = np.pad(a,1,mode='edge'); A,B,C,D = p[:-2,1:-1],p[1:-1,2:],p[1:-1,:-2],p[2:,1:-1]; o = np.repeat(np.repeat(a,2,0),2,1)
    o[0::2,0::2] = np.where((C==A)&(C!=D)&(A!=B),A,a); o[0::2,1::2] = np.where((A==B)&(A!=C)&(B!=D),B,a)
    o[1::2,0::2] = np.where((D==C)&(D!=B)&(C!=A),C,a); o[1::2,1::2] = np.where((B==D)&(B!=A)&(D!=C),D,a); return o
def scale(a,w,h,soft=0):
    """Farbnummern auf w x h Punkte; soft glaettet das Raster"""
    q = rgba(epx(epx(a))); al = q[...,3:]; q[...,:3] *= al/255
    if soft: q = np.stack([gaussian_filter(q[...,i],soft if i < 3 else 0) for i in range(4)],-1)
    r = np.stack([np.array(Image.fromarray(q[...,i].astype(np.float32)).resize((w,h),Image.LANCZOS if w > a.shape[1] else Image.BOX)) for i in range(4)],-1)
    A = np.clip(r[...,3:],0,255); return np.concatenate([np.clip(r[...,:3]*255/np.maximum(A,1),0,255),A],-1)
def back(name,sz,big):
    a = deck(name); w,h = (SIZE if big else SMALL)[sz]
    return rgba(a) if (w,h) == (71,100) else scale(a,w,h,1.6 if big else 0)
def court(suit,rank,sz):
    """Figur ohne die englischen Buchstaben am Rand; suit 0 .. 3, rank J Q K.  -> Bild, x, y"""
    a = deck(('Diamond','Heart','Spade','Club')[suit]+rank).copy(); a[:3] = a[-3:] = 15; a[:,:2] = a[:,-2:] = 15
    a[a<0] = 15; a[:33,:12] = 15; a[-33:,-12:] = 15; w,h = SIZE[sz]
    r = rgba(a) if w == 71 else scale(a,w,h,.9); m = np.abs(r[...,:3]-EGA[15]).sum(-1) > 14
    y = np.nonzero(m.any(1))[0]; x = np.nonzero(m.any(0))[0]; return r[y[0]:y[-1]+1,x[0]:x[-1]+1],int(x[0]),int(y[0])

# ------------------------------------------------------------- Zeichnen
class cv:
    """Zeichenflaeche mit w x h Punkten; gemalt wird in W x H Einheiten"""
    def __init__(s,w,h,W=None,H=None):
        s.w,s.h = int(w),int(h); s.S = cairo.ImageSurface(cairo.FORMAT_ARGB32,s.w*SS,s.h*SS)
        s.k = cairo.Context(s.S); s.k.scale(s.w*SS/(W or w),s.h*SS/(H or h))
    def out(s):
        a = np.frombuffer(s.S.get_data(),np.uint8).reshape(s.h*SS,s.w*SS,4).astype(float).reshape(s.h,SS,s.w,SS,4).mean((1,3)); al = a[...,3:]
        return np.concatenate([np.clip(a[...,2::-1]*255/np.maximum(al,1),0,255),al],-1)
def hx(c): return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
def ell(k,x,y,rx,ry,c,rot=0,al=1):
    k.save(); k.translate(x,y); k.rotate(rot); k.scale(rx,ry); k.arc(0,0,1,0,2*pi); k.restore(); k.set_source_rgba(*hx(c),al); k.fill()
def poly(k,pts,c,al=1):
    k.move_to(*pts[0]); [k.line_to(*p) for p in pts[1:]]; k.close_path(); k.set_source_rgba(*hx(c),al); k.fill()
def rr(k,x,y,w,h,r):
    k.new_sub_path(); k.arc(x+w-r,y+r,r,-pi/2,0); k.arc(x+w-r,y+h-r,r,0,pi/2); k.arc(x+r,y+h-r,r,pi/2,pi); k.arc(x+r,y+r,r,pi,1.5*pi); k.close_path()
def rad(k,x,y,r,*cs):
    g = cairo.RadialGradient(x,y,0,x,y,r)
    for i,c in enumerate(cs): g.add_color_stop_rgb(i/(len(cs)-1),*hx(c))
    k.set_source(g)
def lin(k,x0,y0,x1,y1,*cs):
    g = cairo.LinearGradient(x0,y0,x1,y1)
    for i,c in enumerate(cs): g.add_color_stop_rgb(i/(len(cs)-1),*hx(c))
    k.set_source(g)
def pip(k,s,x,y,r):
    """Farbzeichen s: 0 Karo, 1 Herz, 2 Pik, 3 Kreuz; Hoehe etwa 2 r"""
    k.save(); k.translate(x,y); k.scale(r,r); k.new_path()
    if s == 0: k.move_to(0,-1); k.curve_to(.2,-.62,.45,-.28,.78,0); k.curve_to(.45,.28,.2,.62,0,1); k.curve_to(-.2,.62,-.45,.28,-.78,0); k.curve_to(-.45,-.28,-.2,-.62,0,-1)
    if s == 1: k.move_to(0,.98); k.curve_to(-.2,.5,-.95,.15,-.95,-.4); k.curve_to(-.95,-1.05,-.15,-1.1,0,-.45); k.curve_to(.15,-1.1,.95,-1.05,.95,-.4); k.curve_to(.95,.15,.2,.5,0,.98)
    if s == 2: k.move_to(0,-1); k.curve_to(.2,-.5,.95,-.2,.95,.32); k.curve_to(.95,.88,.25,.9,.1,.45); k.curve_to(.12,.75,.25,.95,.42,1); k.line_to(-.42,1); k.curve_to(-.25,.95,-.12,.75,-.1,.45); k.curve_to(-.25,.9,-.95,.88,-.95,.32); k.curve_to(-.95,-.2,-.2,-.5,0,-1)
    if s == 3:
        for a,b in ((0,-.52),(-.5,.2),(.5,.2)): k.new_sub_path(); k.arc(a,b,.46,0,7)
        k.rectangle(-.25,-.25,.5,.5); k.move_to(0,0); k.curve_to(.1,.7,.25,.95,.42,1); k.line_to(-.42,1); k.curve_to(-.25,.95,-.1,.7,0,0)
    k.close_path(); k.restore()
def levels(c):
    """Deckung als Stufen 0 .. 7 zwischen Papier und Druckfarbe"""
    return np.round(c.out()[...,3]/255*7).astype(int)
def pips(s,r):
    w = int(2*r+1.5); c = cv(w,w); pip(c.k,s,w/2,w/2,r); c.k.set_source_rgb(0,0,0); c.k.fill(); return levels(c)
def glyph(t,h,maxw):
    """Buchstabe oder Zahl, h Punkte hoch, hoechstens maxw breit"""
    c = cv(int(maxw*2+6),int(h*2)); k = c.k; k.select_font_face('DejaVu Serif',0,1); k.set_font_size(100); x,y,w,H = k.text_extents(t)[:4]
    s = h/73; q = min(s,maxw/w); k.translate(2,h*1.4); k.scale(q,s); k.move_to(-x,0); k.text_path(t); k.set_source_rgb(0,0,0); k.fill_preserve(); k.set_line_width(2.5/s/3); k.stroke(); return levels(c)
def paper(w,h):
    c = cv(w,h); k = c.k; r = 4.5*w/71
    rr(k,0,0,w,h,r); k.set_source_rgb(*hx('4a4640')); k.fill(); rr(k,1,1,w-2,h-2,r-.8); k.set_source_rgb(*(EGA[15]/255)); k.fill(); return c.out()

# ------------------------------------------------------------- Mitspieler
# 0 Baer Bruno (der Mensch), 1 Kater Moritz, 2 Eule Eulalia
PW,PH = 44,48
def eyes(k,ex,ey,rx,ry,mood,ink='24160c',brow='4a2c14',iris=None,look=0):
    for o in (-1,1):
        x = o*ex
        if mood in (1,2):
            k.set_source_rgb(*hx(ink)); k.set_line_width(1.35); k.set_line_cap(1)
            if mood == 1: k.arc(x,ey-.6,rx*.8,.3,pi-.3)
            else: k.arc(x,ey+1.2,rx*.85,pi+.25,2*pi-.25)
            k.stroke(); continue
        ell(k,x,ey,rx,ry,'ffffff'); dx,dy = (0,.4) if mood == 0 else (0,1.0) if mood == 3 else (look,1.1)
        if iris: ell(k,x+dx,ey+dy*.6,rx*.78,ry*.78,iris)
        ell(k,x+dx-o*.2,ey+dy,rx*.52,ry*.58,ink); ell(k,x+dx-.8,ey+dy-1.0,.7,.7,'ffffff')
        if mood == 3: k.set_source_rgb(*hx(brow)); k.set_line_width(1.3); k.set_line_cap(1); k.move_to(x-o*rx*.9,ey-ry-2.2); k.line_to(x+o*rx*.9,ey-ry-.4); k.stroke()
        if mood == 4: k.set_source_rgb(*hx(brow)); k.set_line_width(1.3); k.set_line_cap(1); k.move_to(x-o*rx*.8,ey-ry-.8); k.line_to(x+o*rx*.8,ey-ry-1.9); k.stroke()
def mouth(k,x,y,w,mood,ink='4a2412'):
    k.set_source_rgb(*hx(ink)); k.set_line_width(1.15); k.set_line_cap(1)
    if mood == 2: k.arc(x,y,w,.05,pi-.05); k.close_path(); k.set_source_rgb(*hx('7a1c1c')); k.fill(); ell(k,x,y+w*.62,w*.55,w*.28,'ff8f8a')
    elif mood == 3: k.arc(x,y+w*1.1,w*.75,pi+.45,2*pi-.45); k.stroke()
    elif mood == 4: k.move_to(x-w*.4,y+.8); k.line_to(x+w*.5,y+.5); k.stroke()
    else: k.arc(x-w*.45,y,w*.47,.2,pi-.35); k.stroke(); k.arc(x+w*.45,y,w*.47,.35,pi-.2); k.stroke()
def body(k,c1,c2):
    k.move_to(3,48); k.curve_to(4,37,12,35.5,22,35.5); k.curve_to(32,35.5,40,37,41,48); k.close_path(); lin(k,0,35,0,48,c1,c2); k.fill()
def bear(k,m):
    body(k,'3f7d4a','28552f'); poly(k,[(15,36),(29,36),(22,46)],'f6efe0'); poly(k,[(15,35.6),(22,40),(17,43.5)],'e9dfc8'); poly(k,[(29,35.6),(22,40),(27,43.5)],'e9dfc8')
    poly(k,[(20.6,39.6),(23.4,39.6),(24.4,48),(19.6,48)],'c23a34')
    for o in (-1,1): ell(k,22+o*12.2,13.5,5.4,5.4,'7a4a22'); ell(k,22+o*12.2,14,3.0,3.0,'d79c66')
    rad(k,18,17,22,'b87a40','a56a34','7c4a20'); k.save(); k.translate(22,24.5); k.scale(15.6,14); k.arc(0,0,1,0,7); k.restore(); k.fill()
    ell(k,22,30.2,8.2,6.4,'ecc797'); ell(k,22,26.8,3.4,2.4,'2c1a12'); ell(k,21,26,1.0,.6,'ffffff',al=.7)
    for o in (-1,1): ell(k,22+o*11,28.6,2.6,1.7,'e0785a',al=.55)
    k.save(); k.translate(22,20.8); eyes(k,6.2,0,2.9,3.3,m,look=.0); k.restore(); mouth(k,22,30.6,3.6,m)
    k.move_to(7.5,14.5); k.curve_to(5.5,4,15,1.6,23,2.2); k.curve_to(33,2.8,38,8,36.6,14.5); k.curve_to(28,10.6,16,10.6,7.5,14.5); lin(k,6,2,36,14,'8f98a8','5c6678'); k.fill()        # Schiebermuetze
    k.move_to(6,14.8); k.curve_to(14,9.6,30,9.6,38.2,14.8); k.curve_to(30,13.2,14,13.2,6,14.8); k.set_source_rgb(*hx('3e4656')); k.fill()
    k.set_source_rgba(1,1,1,.28); k.set_line_width(.55)
    for i in range(5): k.move_to(12+i*5,11.4-abs(i-2)*-.3); k.line_to(13.6+i*4.4,3.4+abs(i-2)*.5)
    k.stroke(); ell(k,22,2.6,1.7,1.1,'3e4656')
def cat(k,m):
    body(k,'34507e','1e3358'); poly(k,[(14.5,36),(29.5,36),(22,47)],'fbf7ee')
    for o in (-1,1): poly(k,[(22,39.6),(22+o*7,36.4),(22+o*7,43)],'d8a020'); poly(k,[(22,39.6),(22+o*7,40.2),(22+o*7,43)],'b07c10')
    ell(k,22,39.7,1.6,1.7,'8c5e08')
    for o in (-1,1): poly(k,[(22+o*5,13),(22+o*14.6,2),(22+o*15.4,20)],'6c7078'); poly(k,[(22+o*8.4,11.6),(22+o*13.2,6),(22+o*13.6,16)],'e8a8a4')
    rad(k,18,16,22,'a9aeb8','949aa6','6c727e'); k.save(); k.translate(22,24); k.scale(16,13.2); k.arc(0,0,1,0,7); k.restore(); k.fill()
    k.set_source_rgb(*hx('545a66')); k.set_line_width(1.7); k.set_line_cap(1)
    for x0,y0,x1,y1 in ((22,11.6,22,16),(17.8,12.2,18.6,15.8),(26.2,12.2,25.4,15.8),(6.6,23,10,23.6),(7.2,27,10.4,26.6),(37.4,23,34,23.6),(36.8,27,33.6,26.6)): k.move_to(x0,y0); k.line_to(x1,y1)
    k.stroke(); ell(k,18.6,30.4,4.6,3.8,'f4f4f2'); ell(k,25.4,30.4,4.6,3.8,'f4f4f2'); ell(k,22,33.4,3.6,2.6,'f4f4f2')
    poly(k,[(19.9,26.8),(24.1,26.8),(22,29.2)],'d8707a')
    k.save(); k.translate(22,21.6); eyes(k,6.4,0,3.4,3.3,m,ink='16181c',brow='444a56',iris='9ccc3a',look=-.3); k.restore(); mouth(k,22,30.3,3.0,m,'4c4244')
    k.set_source_rgba(1,1,1,.85); k.set_line_width(.55)
    for o in (-1,1):
        for d in (-1.2,1,3.2): k.move_to(22+o*8,29.6+d*.5); k.line_to(22+o*17.6,28.6+d*1.5)
    k.stroke()
def owl(k,m):
    body(k,'8c3a4e','5e2233'); ell(k,22,44,9,8,'efe0c0')
    for i in range(3):
        for j in range(4): k.arc(16+j*4+(i%2)*1.5,39.4+i*3,1.5,.2,pi-.2); k.set_source_rgb(*hx('a8804c')); k.set_line_width(.8); k.stroke()
    for o in (-1,1): poly(k,[(22+o*4,11),(22+o*15.4,2.6),(22+o*15.6,17)],'6e4c2c'); poly(k,[(22+o*8,11),(22+o*13.4,6.4),(22+o*13.6,14)],'a87c4c')
    rad(k,18,16,23,'a87a48','946638','6a4522'); k.save(); k.translate(22,23.6); k.scale(16,14); k.arc(0,0,1,0,7); k.restore(); k.fill()
    for o in (-1,1): ell(k,22+o*6.8,22.6,8.2,8.8,'f1e2c4'); ell(k,22+o*6.8,22.6,6.8,7.2,'fbf3e0')
    poly(k,[(18.4,11.2),(25.6,11.2),(22,19)],'6e4c2c')
    k.save(); k.translate(22,22.2); eyes(k,6.8,0,3.9,4.1,m,brow='5a3a1c',iris='f0a81c',look=.3); k.restore()
    k.set_source_rgb(*hx('30343c')); k.set_line_width(1.25)                                 # Brille
    for o in (-1,1): k.new_sub_path(); k.arc(22+o*6.8,22.4,6.1,0,7); k.stroke()
    k.arc(22,22.8,1.9,pi+.5,2*pi-.5); k.stroke()
    k.set_source_rgba(1,1,1,.5); k.set_line_width(.9)
    for o in (-1,1): k.arc(22+o*6.8,22.4,4.9,pi+.25,pi+1.0); k.stroke()
    if m == 2: poly(k,[(19.2,28),(24.8,28),(22,31.4)],'f0a020'); ell(k,22,33.2,2.2,1.8,'8a2420'); poly(k,[(20.4,33.8),(23.6,33.8),(22,36)],'d88410')
    else: poly(k,[(19,27.6),(25,27.6),(22,34)],'f0a020'); poly(k,[(22,27.6),(25,27.6),(22,34)],'d08010')
    if m == 3: k.set_source_rgb(*hx('8cc8f0')); ell(k,32.2,30.6,1.3,2.1,'8cc8f0')
    k.save(); k.translate(33,9.5); k.rotate(.3)                                            # Blume am Ohr
    for i in range(6): a = i*pi/3; ell(k,3*math.cos(a),3*math.sin(a),2.1,1.6,'f4f0ff',rot=a)
    ell(k,0,0,1.9,1.9,'f4c430'); k.restore()
def portrait(sz,a,m):
    c = cv(PW*sz//2,PH*sz//2,PW,PH); (bear,cat,owl)[a](c.k,m); return c.out()
def mug(sz,lv):
    """Bierkrug; lv 0 voll .. 3 leer"""
    c = cv(18*sz//2,22*sz//2,18,22); k = c.k; k.set_line_width(2.0); k.set_source_rgb(*hx('b8c8d0')); rr(k,11,8.4,5.4,8.4,2.4); k.stroke()
    rr(k,1.6,4.2,11.6,16.6,1.6); lin(k,1,0,13,0,'dfeaee','f8fcff','b4c4cc'); k.fill()
    top = 6.2+lv*3.9
    if lv < 3:
        k.rectangle(2.8,top,9.2,19.4-top); lin(k,2,0,13,0,'e89a10','ffcf3c','d88a0c'); k.fill()
        for x,y in ((5,17),(8,14.5),(9.6,17.6),(6.2,12.4)): 
            if y > top+1: ell(k,x,y,.6,.6,'fff2b0')
        for x,q in ((3.8,2.2),(7,2.7),(10.6,2.3)): ell(k,x,top,q,q*.85,'fffdf4')
        if lv == 0: ell(k,5.4,3.4,2.4,1.9,'ffffff'); ell(k,9.2,3.2,2.3,1.8,'fffaf0')
    else: k.rectangle(2.8,17.6,9.2,1.8); k.set_source_rgb(*hx('ecb23c')); k.fill()
    k.set_source_rgba(1,1,1,.55); k.set_line_width(1.1); k.move_to(4.4,8); k.line_to(4.4,18); k.stroke()
    k.set_source_rgba(.3,.4,.5,.55); k.set_line_width(.7); rr(k,1.6,4.2,11.6,16.6,1.6); k.stroke(); return c.out()
def star(sz,r):
    c = cv(int(r*sz),int(r*sz),2*r,2*r); k = c.k; k.translate(r,r)
    poly(k,[((r if i%2 == 0 else r*.26)*math.cos(i*pi/4),(r if i%2 == 0 else r*.26)*math.sin(i*pi/4)) for i in range(8)],'fffbd0'); ell(k,0,0,r*.3,r*.3,'ffffff'); return c.out()
def emblem(sz):
    """in den Filz gestickt: Kranz mit den vier Farben; Rot = dunkler, Gruen = heller"""
    c = cv(104*sz//2,104*sz//2,130,130); k = c.k; k.translate(65,65)
    k.set_source_rgb(0,1,0); k.set_line_width(1.4); k.arc(0,0,62,0,7); k.stroke(); k.set_line_width(.8); k.arc(0,0,58.5,0,7); k.stroke()
    for i in range(24):
        k.save(); k.rotate(i*pi/12); k.move_to(0,-58); k.curve_to(5,-55,5,-51,0,-48); k.curve_to(-5,-51,-5,-55,0,-58); k.set_source_rgb(1,0,0); k.fill(); k.restore()
    for i,s in enumerate((3,1,2,0)): a = -pi/2+i*pi/2; pip(k,s,27*math.cos(a),27*math.sin(a),13.5); k.set_source_rgb(1,0,0); k.fill()
    pip(k,0,0,0,6); k.set_source_rgb(0,1,0); k.fill(); return c.out()
def alpen(w,h):
    """Rueckseite aus Gipfelglueck: Berg im Medaillon"""
    c = cv(w,h,46,66); k = c.k
    rr(k,0,0,46,66,3); k.set_source_rgb(*hx('4a4640')); k.fill(); rr(k,.65,.65,44.7,64.7,2.6); lin(k,0,0,0,66,'fffdf4','f2ead6'); k.fill()
    rr(k,2.6,2.6,40.8,60.8,2); k.clip(); lin(k,0,0,0,66,'1d5f74','134a5e','0c3546'); k.paint(); k.set_line_width(.9); k.set_source_rgba(1,1,1,.10)
    for i in range(-8,16): k.move_to(i*7,0); k.line_to(i*7+66,66); k.move_to(i*7,66); k.line_to(i*7+66,0)
    k.stroke(); ell(k,23,33,15.5,15.5,'e9d9a8'); k.save(); k.arc(23,33,14.2,0,7); k.clip(); lin(k,0,18,0,48,'5cb4dc','cfeef6'); k.paint()
    poly(k,[(4,48),(16,30),(22,38),(24,48)],'5d7f98'); poly(k,[(10,49),(26,23),(42,49)],'48647e'); poly(k,[(26,23),(42,49),(29,49),(27,38)],'34495f')
    poly(k,[(26,23),(20.2,32.4),(23.4,31),(25.6,34),(28,31.2),(31.8,32.4)],'ffffff'); poly(k,[(0,50),(0,44),(16,41),(32,44.5),(46,42),(46,50)],'3f9a48'); k.restore()
    for x,y in ((23,9.5),(23,56.5)):
        for i in range(8): a = i*pi/4; ell(k,x+2.7*math.cos(a),y+2.7*math.sin(a),2.2,.95,'f4f2e4',rot=a)
        ell(k,x,y,1.5,1.5,'f0c040')
    return c.out()

# ------------------------------------------------------------- Deutsches Blatt
GERMAN = os.path.join(os.path.dirname(os.path.abspath(__file__)),'deutsches-blatt'); GSUIT = ('schellen','rot','gruen','eichel')
GCOL = ('b06a00','c4161c','1c7a2c','20308c')             # Wertschilder
def german(s,r):
    """Vorlage auf weissem Grund, Farben etwas weicher; r = 7 8 9 o k 10 a u"""
    i = Image.open(os.path.join(GERMAN,'%s-%s.png'%(GSUIT[s],r))).convert('RGBA'); w = Image.new('RGBA',i.size,'white'); w.alpha_composite(i)
    a = np.array(w)[...,:3].astype(float); g = a@[.3,.59,.11]; a = a*.84+g[...,None]*.10+.06*np.array([255,236,206]); return a*EGA[15]/a.max((0,1))
def shrink(a,w,h): return np.clip(np.stack([np.array(Image.fromarray(a[...,i].astype(np.float32)).resize((w,h),Image.LANCZOS)) for i in range(3)],-1),0,255)
def gcard(s,r,sz):
    """obere Haelfte einer Karte; die untere ist dieselbe, auf den Kopf gestellt"""
    w,h = SIZE[sz]; q = w/71; p = paper(w,h); a = german(s,r); a = shrink(a[14:-14],w,h); m = int(2*q+.5); p[m:h-m,m:w-m,:3] = a[m:h-m,m:w-m]
    c = cv(w,h); k = c.k; ell(k,8.8*q,15.6*q,7.7*q,9.6*q,'20201c'); ell(k,8.8*q,15.6*q,6.9*q,8.8*q,GCOL[s])
    k.select_font_face('DejaVu Sans',0,1); k.set_font_size(100); t = r.upper(); x,y,W,H = k.text_extents(t)[:4]; f = 11.2*q/73; g = min(f,10.4*q/W)
    k.translate(8.8*q-g*(x+W/2),15.6*q+11.2*q/2); k.scale(g,f); k.set_source_rgb(1,1,1); k.move_to(0,0); k.show_text(t)
    o = c.out(); al = o[...,3:]/255; p[...,:3] = p[...,:3]*(1-al)+o[...,:3]*al; return p[:h//2]
def gpip(s,h):
    """einzelnes Farbzeichen, h Punkte hoch, vom Papier freigestellt"""
    a = german(s,'a')[int(779*.285):int(779*.435),int(500*.40):int(500*.60)].copy(); d = np.abs(a-a[3,int(50)]).sum(-1); # aus dem Schild im Ass
    n,_ = label(d >= 60); n = n == np.bincount(n.ravel())[1:].argmax()+1; a[~n] = EGA[15]; d = np.where(n,d,0)      # nur das Zeichen, nicht der Rand
    y = np.nonzero((d>60).any(1))[0]; x = np.nonzero((d>60).any(0))[0]; a = a[y[0]:y[-1]+1,x[0]:x[-1]+1]; w = max(3,round(h*a.shape[1]/a.shape[0]))
    b = shrink(a,w,h); return np.concatenate([b,np.where(np.abs(b-EGA[15]).sum(-1) > 40,255,0)[...,None]],-1)
