"""New lettering for the logo; the stamp stays exactly as it is.   python logotype.py
Writes docs/brand/logo/lettering/<letter>-*.svg and build/logo-lettering.json for logoprint.py.
Belleza and Marcellus come from Google Fonts under the SIL Open Font License."""
import math, os
import numpy as np
from logo import *
from logooptions import rect, name
s=math.sin; T=2*math.pi; OUT=R+'/../docs/brand/logo/lettering'
def runs(g,y):   # where a level line crosses the letter
    try: q=op(g,rect(-9999,y-.5,99999,y+.5),I); b=sorted((c.bounds[0],c.bounds[2]) for c in q.contours)
    except Exception: return []
    o=[]
    for l,r in b:
        if o and l<=o[-1][1]+1: o[-1]=(o[-1][0],max(r,o[-1][1]))
        else: o.append((l,r))
    return o
def poly(*p): o=Path(); q=o.getPen(); q.moveTo(p[0]); [q.lineTo(v) for v in p[1:]]; q.closePath(); return o
def space(G,air):
    """the same amount of white between every two letters, measured"""
    H=max(g.bounds[3] for g in G); n=28
    def side(g,right):
        o=[]
        for i in range(n):
            r=runs(g,H*(i+.5)/n); b=g.bounds; o.append(H*.32 if not r else min(H*.32,b[2]-r[-1][1] if right else r[0][0]-b[0]))
        return np.array(o)
    x=0; out=[]
    for i,g in enumerate(G):
        b=g.bounds
        if i: x+=max(air*.52,air-.62*float(np.mean(side(G[i-1],1)+side(g,0))))
        out.append(move(g,x-b[0])); x+=b[2]-b[0]
    return join(*out)
def wave_a(g,th,amp=.06,swell=.3,y=None):
    """take the straight bar out of an A and put the small wave in"""
    H=g.bounds[3]; ys=[H*i/200 for i in range(4,180)]; k=[len(runs(g,v)) for v in ys]; lo=next(v for v,n in zip(ys,k) if n==1); hi=next(v for v,n in zip(ys,k) if v>lo and n==2); a,b=runs(g,lo-H*.03),runs(g,hi+H*.03)
    ya,yb=lo-H*.03,hi+H*.03; at=lambda e0,e1,v:e0+(e1-e0)*(v-ya)/(yb-ya); L=lambda v:at(a[0][1],b[0][1],v); Q=lambda v:at(a[1][0],b[1][0],v)
    g=op(g,poly((L(lo-9),lo-9),(Q(lo-9),lo-9),(Q(hi+9),hi+9),(L(hi+9),hi+9)),D_); c=(lo+hi)/2 if y is None else H*y; x0,x1=L(c),Q(c); f=lambda t:(t-x0)/(x1-x0)
    m=lambda t:c-H*amp*s(T*f(t)); h=lambda t:th/2*(1+swell*math.cos(T*f(t)+.6)); w=hstripe(lambda t:m(t)+h(t),lambda t:m(t)-h(t),x0-H*.2,x1+H*.2)
    v0,v1=c-H*.2,c+H*.2; return join(g,op(w,poly((L(v0)-6,v0),(Q(v0)+6,v0),(Q(v1)+6,v1),(L(v1)-6,v1)),I))
def letters(font,**ax): return [g for _,g,_,_ in word('KARLISLE',font,0,**ax)]
def nA(): return name(500,300)
def nB(): G=letters('Jost',wght=330); G[1]=wave_a(G[1],38,.055,0,.27); return space(G,560)
def nC(): G=letters('Belleza-Regular'); G[1]=wave_a(G[1],36,.052,.35); return space(G,330)
def nD(): G=letters('Marcellus-Regular'); G[1]=wave_a(G[1],42,.050,.35); return space(G,330)
def flow(y0,y1,x0,x1,st,amp):  # a leg shaped like one wave of the stamp
    u=lambda y:(y1-y)/(y1-y0); f=lambda y:x0+(x1-x0)*u(y)+amp*s(T*u(y)); d=lambda y:(f(y+1)-f(y-1))/2; h=lambda y:st/2*math.sqrt(1+d(y)**2)
    return op(stripe(lambda y:f(y)-h(y),lambda y:f(y)+h(y)),rect(-999,y0,9999,y1),I)
def nE():
    G=letters('Jost',wght=480); H=G[4].bounds[3]; st=G[4].bounds[2]-G[4].bounds[0]; t=st*.94
    W=H*.70; f=lambda y:st*.6+(W-st*.6)*(y-H*.30)/(H*.70); h=t/2*math.sqrt(1+((W-st*.6)/(H*.7))**2); arm=op(stripe(lambda y:f(y)-h,lambda y:f(y)+h),rect(st*.5,0,9999,H),I)
    yj=H*.60; G[0]=join(rect(0,0,st,H),arm,op(op(flow(0,yj,f(yj)-t*.35,W+st*.35,t,-H*.052),rect(st*.5,0,9999,yj),I),stripe(f,lambda y:9999),I))
    r=G[2]; b=r.bounds; x0=runs(r,H*.1)[0]; yb=next(v for v in (H*i/200 for i in range(20,160)) if runs(r,v)[0][1]>x0[1]+st*.15); top=op(r,rect(x0[1],-9,9999,yb),D_); G[2]=join(top,flow(0,yb+st*.5,x0[1]+H*.13,b[2]+st*.25,t,-H*.045))
    G[1]=wave_a(G[1],st*.72,.056,.1,.26); return space(G,310)
OPT=[('a','refined',nA,3.1),('b','light',nB,3.4),('c','thick-thin',nC,3.1),('d','flared',nD,3.1),('e','flowing',nE,3.1)]
def build_all():
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    os.makedirs(OUT,exist_ok=True); big=c(); tiny=build(*small(*best()[1][1:]),amin=6000); sleeve=op(move(big,280-590,500-590,1.18),rect(0,0,560,1000),I); J={}; o={}
    P={'now':dict(name=wm(),main=lock_v(big,wm(),1.0,3.1),wide=lock_h(tiny,wm(130,520),.75,1.85))}
    for k,n,f,r in OPT: w=f(); P[k]=dict(name=w,main=lock_v(big,w,1.0,r),wide=lock_h(tiny,w,.85,1.95))
    for k,v in P.items():
        v['sleeve']=sleeve
        for part,p in v.items():
            q=DecomposingRecordingPen(None); p.draw(q); J[f'{k}-{part}']={'b':p.bounds,'v':q.value}
            for suf,col in (('','#191615'),('-white','#ffffff')): 
                if part!='sleeve': open(f'{OUT}/{k}-{part}{suf}.svg','w').write(svg(p,fill=col)[0]+'\n')
    json.dump(J,open(R+'/build/logo-lettering.json','w')); return P
if __name__=='__main__': build_all(); print('done')
