"""Improved versions of the main logo to choose from.   python logooptions.py
Writes docs/brand/logo/options/<letter>-*.svg. All keep the round wave stamp and the wave in the A."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from logo import *
s=math.sin; T=2*math.pi; OUT=R+'/../docs/brand/logo/options'
KIND.update({'calm':dict(y=.25,amp=.062,th=.80,sw=0,tilt=0,per=1),'soft':dict(y=.25,amp=.070,th=.80,sw=.16,tilt=.03,per=1)})
def rect(x0,y0,x1,y1): p=Path(); q=p.getPen(); q.moveTo((x0,y0)); q.lineTo((x1,y0)); q.lineTo((x1,y1)); q.lineTo((x0,y1)); q.closePath(); return p
def rounded(x0,y0,x1,y1,r):
    p=Path(); q=p.getPen(); k=r*.4477; q.moveTo((x0+r,y0)); q.lineTo((x1-r,y0)); q.curveTo((x1-k,y0),(x1,y0+k),(x1,y0+r)); q.lineTo((x1,y1-r)); q.curveTo((x1,y1-k),(x1-k,y1),(x1-r,y1)); q.lineTo((x0+r,y1)); q.curveTo((x0+k,y1),(x0,y1-k),(x0,y1-r)); q.lineTo((x0,y0+r)); q.curveTo((x0,y0+k),(x0+k,y0),(x0+r,y0)); q.closePath(); return p
def name(w=500,air=170,kind='calm'):
    """KARLISLE with the same amount of white between every two letters, measured, not guessed"""
    G=wave_name(kind,0,w,wide=30,parts=True); H=max(g.bounds[3] for g in G); n=28
    def side(g,right):
        o=[]
        for i in range(n):
            y=H*(i+.5)/n; c=op(g,rect(-9999,y-H/n/2,99999,y+H/n/2),I); b=g.bounds
            try: e=c.bounds[2 if right else 0]
            except Exception: e=None
            o.append(H*.32 if e is None else min(H*.32,b[2]-e if right else e-b[0]))
        return np.array(o)
    x=0; out=[]
    for i,g in enumerate(G):
        b=g.bounds
        if i: x+=max(air*.52,air-.62*float(np.mean(side(G[i-1],1)+side(g,0))))
        out.append(move(g,x-b[0])); x+=b[2]-b[0]
    return join(*out)
def stripes(L,Rr,shape,amin=900):
    ps=[stripe(l,r) for l,r in zip(L,Rr)]; r=ps[0]
    for p in ps[1:]: r=op(r,p,U)
    return clean(op(shape,r,I),amin)
disc=circle(500,500,500)
def field(edges,wave):   # edges: [(left,right)] at rest; wave(x,y) bends them
    return [lambda y,a=a:a+wave(a,y) for a,_ in edges],[lambda y,b=b:b+wave(b,y) for _,b in edges]
def run(widths,gaps,x0):
    e=[]; x=x0
    for i,w in enumerate(widths): e.append((x,x+w)); x+=w+(gaps[i] if isinstance(gaps,list) else gaps)
    return e
def plane(W,H): return rect(0,0,W,H)
def cycle(v,n): return [v[i%len(v)] for i in range(n)]
def mA(shape=disc,W_=0,sm=0):  # the same stamp, calmer: seven waves, even white lines, whole edge
    W=lambda x,y:46*s(T*y/760+.55+x/900)+13*s(T*y/390+x/260)
    if sm: return stripes(*field(run([250,150,210,130,260],66,-60),W),shape,3000)
    return stripes(*field(run(cycle([96,150,66,128,84,110,58,140],W_//140+3) if W_ else [190,96,150,66,128,84,220],40,-160 if W_ else -55),W),shape)
def mB(shape=disc,W_=0,sm=0):  # engraved: fine lines that gather and open
    P,t=(98,40) if sm else (54,17); n=int(((W_ or 1000)+260)/P); W=lambda x,y:40*s(T*y/640+x/300)+26*s(T*y/900-x/170+1.1)
    return stripes(*field([(-130+i*P,-130+i*P+t) for i in range(n)],W),shape,300)
def cylinder(widths,gap,r,cx=500,amp=1):   # waves wrapped round, like the cap: wide in front, narrow at the sides
    t=sum(widths)+gap*(len(widths)-1); k=math.pi/t; a=-math.pi/2; e=[]
    for w in widths: e.append((a,a+w*k)); a+=(w+gap)*k
    def pos(th):
        if abs(th)>math.pi/2-.02: return lambda y:cx+math.copysign(r*1.2,th)   # the outer waves reach the edge, so the circle stays whole
        return lambda y:cx+r*s(max(-1.5,min(1.5,th+amp*(.125*s(T*y/620+th*.9+.5)+.04*s(T*y/330+th*2.3))*math.cos(th))))
    return [pos(a) for a,_ in e],[pos(b) for _,b in e]
def mC(shape=disc,W_=0,sm=0):
    if W_: n=max(11,round(W_/92)); return stripes(*cylinder(cycle([60,92,64,118,72,126,58,104,76,90],n),40,W_*.62,W_/2,.62*500/(W_*.62)),shape,700)
    return stripes(*(cylinder([130,120,165,215,175,120,130],66,500,500,.8) if sm else cylinder([84,84,60,112,70,120,58,100,72,86,84],38,500)),shape,700)
def mD(shape=disc,W_=0,sm=0):  # scent rising: each wave is thick at the foot and thins out to a hair at the top
    P=104 if sm else 66; H=shape.bounds[3]; n=int(((W_ or 1000)+300)/P); lo,hi=(.44,.10) if sm else (.455,.045)
    W=lambda x,y:(16+44*(y/H))*s(T*y/680+x/420+.4)+(12*(y/H))*s(T*y/360+x/200)
    h=lambda i,y:P*(hi+(lo-hi)*(1-max(0,min(1,y/H)))**1.35)*(1+.10*s(i*2.4))
    return stripes([lambda y,i=i:-150+i*P+W(-150+i*P,y)-h(i,y) for i in range(n)],[lambda y,i=i:-150+i*P+W(-150+i*P,y)+h(i,y) for i in range(n)],shape,300)
_K={}
def kmask():  # a soft K, drawn once
    if 'k' not in _K:
        im=Image.new('L',(1000,1000),0); d=ImageDraw.Draw(im); d.rectangle((268,196,402,804),fill=255); d.polygon([(402,470),(610,196),(776,196),(402,650)],fill=255); d.polygon([(470,520),(560,410),(790,804),(628,804)],fill=255); _K['k']=np.asarray(im.filter(ImageFilter.GaussianBlur(15)))/255.
    return _K['k']
def mE(shape=disc,W_=0,sm=0):  # the waves grow heavier where a K stands
    K=kmask(); P=76 if sm else 50; lo,hi=(9,33) if sm else (6.5,21); n=int(((W_ or 1000)+200)/P); w_=lambda x,y:17*s(T*y/520+x/420)
    def at(x,y):
        if W_: x=(x-140)%1400 if W_>1000 else x+500-W_/2
        return float(K[int(1000-y),int(x)]) if 0<x<999 and 1<y<1000 else 0
    def e(i,sg):
        def f(y): c=-75+(i+.5)*P+w_(-75+(i+.5)*P,y); return c+sg*(lo+(hi-lo)*at(c,y))
        return f
    return stripes([e(i,-1) for i in range(n)],[e(i,1) for i in range(n)],shape,300)
def lock(mark,wm,mw,gap):  # mark centred over the name; sizes measured in letter heights
    b=wm.bounds; m=mark.bounds; H=b[3]-b[1]; z=H*mw/(m[2]-m[0]); return join(move(wm,-(b[0]+b[2])/2),move(mark,-(m[0]+m[2])/2*z,b[3]+H*gap-m[1]*z,z))
OPT=[('a','calm',mA,dict(w=500,air=300),2.75,1.15),('b','engraved',mB,dict(w=400,air=340),3.1,1.25),('c','carved',mC,dict(w=500,air=300),2.75,1.15),('d','rising',mD,dict(w=450,air=320),2.9,1.2),('e','hidden-k',mE,dict(w=450,air=320),2.9,1.2)]
def build_all(write=True):
    os.makedirs(OUT,exist_ok=True); o={}
    for k,n,f,nm,mw,g in OPT:
        m=f(); sm=f(sm=1); w=name(**nm); o[k]=dict(n=n,mark=m,small=sm,name=w,main=lock(m,w,mw,g),wide=lock_h(sm,w,.8,1.9),pattern=f(plane(2400,1000),2400),sleeve=f(plane(560,1000),560))
        if write:
            for part in ('main','mark','small','name','wide','pattern','sleeve'):
                for suf,col in (('','#191615'),('-white','#ffffff')): open(f'{OUT}/{k}-{part}{suf}.svg','w').write(svg(o[k][part],fill=col)[0]+'\n')
    return o
def shapes(o):  # the outlines in the form bottle.py prints
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    J={}
    for k,v in o.items():
        for part in ('main','mark','small','name','wide','pattern','sleeve'): q=DecomposingRecordingPen(None); v[part].draw(q); J[f'{k}-{part}']={'b':v[part].bounds,'v':q.value}
    big=globals()['c'](); old=dict(main=lock_v(big,wm(),1.0,3.1),name=wm(130,520),sleeve=op(move(big,280-590,500-590,1.18),plane(560,1000),I)); old['wide']=lock_h(build(*small(*best()[1][1:]),amin=6000),wm(130,520),.75,1.85)   # today's logo, to compare
    for part,p in old.items(): q=DecomposingRecordingPen(None); p.draw(q); J[f'now-{part}']={'b':p.bounds,'v':q.value}
    return J
if __name__=='__main__':
    o=build_all(); json.dump(shapes(o),open(R+'/build/logo-options.json','w'))
    for k,v in o.items(): print(k,v['n'],os.path.getsize(f'{OUT}/{k}-main.svg'),'pattern',os.path.getsize(f'{OUT}/{k}-pattern.svg'))
