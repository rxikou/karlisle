"""The half-pattern label: a pattern on top, the perfume's name and Karlisle below.

    python halflabel.py        draws build/ls-one-<perfume>.png and build/ls-two-<perfume>.png (N=900 in front makes a quick small test)
    python labelset.py <scale%> <samples> one two      puts them on the bottles

Every pattern is painted with three numbers: 0 paper, 1 the perfume's ink, 2 its second colour, which the one-colour version leaves out.
x runs -.27 to .27 and z -.135 to .135, in bottle units.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw
import labels
from labelset import D, N, PAPER, INK, NAMES, rgb, font, wordmark, wrap
SECOND=('#dba557','#5f3d22','#eeb04a','#dfa24c','#bccb5c','#e9a197')          # sun on sand, bark, pollen, lamp light, lime flesh, blush
Q=2*N; s=np.sin; x,z=np.meshgrid(((np.arange(Q)+.5)/Q-.5)*.54,(.25-(np.arange(Q//2)+.5)/Q)*.54); pos=lambda a:np.clip(a,0,9)
def soft(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def ridges(f,width,seed,spread=.45,span=None):
    """lines about `width` apart: 0 in the middle of a line, .5 halfway to the next one, and the line's number"""
    r=np.random.default_rng(seed); lo,hi=span or (float(f.min()),float(f.max())); lo,hi=lo-width,hi+width; n=int((hi-lo)/width)+2; e=np.concatenate([[0],np.cumsum(r.uniform(1-spread,1+spread,n))]); e=lo+(hi-lo)*e/e[-1]; k=np.interp(f,e,np.arange(n+1)); i=np.floor(k).astype(int); return np.abs(k-i-.5),i
def around(v,spots,fall=.05):
    """bends a flow of lines round each (x, z, radius, squash), like water round a stone"""
    o=v.copy()
    for a,b,R,q in spots:
        p=np.hypot(x-a,(z-b)*q); k=np.unravel_index(np.argmin(p),p.shape); o=o-(v-v[k])*np.clip(R*R/np.maximum(p*p,1e-9),0,1)*np.exp(-pos(p-R)/fall)
    return o
def rings(c,a,b,R,q,parts,wob=0.):
    """clears a round spot and draws rings in it: (from, to, colour) as parts of the radius"""
    h=np.arctan2((z-b)*q,x-a); k=np.hypot(x-a,(z-b)*q)*(1+wob*s(2*h+a*40)+wob*.6*s(3*h+b*50))/R; c=np.where(np.hypot(x-a,(z-b)*q)<R*1.17,0,c)
    for lo,hi,n in parts: c=np.where((k>=lo)&(k<hi),n,c)
    return c
def lines(f,at,width,seed,spread=.22):
    """like ridges, but with a paper gap exactly at each value in `at`, so whatever sits there has clean lines on both sides"""
    r=np.random.default_rng(seed); at=sorted(at); e=[at[0]]
    for g in at[1:]: n=max(1,round((g-e[-1])/width)); w=r.uniform(1-spread,1+spread,n); e+=list(e[-1]+(g-e[-1])*np.cumsum(w)/w.sum())
    while e[-1]<f.max()+width: e.append(e[-1]+width*r.uniform(1-spread,1+spread))
    while e[0]>f.min()-width: e.insert(0,e[0]-width*r.uniform(1-spread,1+spread))
    k=np.interp(f,e,np.arange(len(e))); i=np.floor(k).astype(int); return np.abs(k-i-.5),i
# ---------- Ilocos ----------
def dunes(two):
    """waves that climb slowly and fall away steeply, thicker on the shaded side"""
    f=z.copy(); lee=np.zeros(x.shape)
    for a,h,up,dn,sway,ph in ((-.150,.082,.150,.070,.034,.4),(.110,.098,.165,.078,.040,2.3),(.350,.070,.130,.070,.034,1.)):
        u=x-a-sway*s(15*z+ph)+.30*z; b=np.where(u<0,np.exp(-(pos(-u)/up)**1.9),np.exp(-(pos(u)/dn)**1.75)); f=f-h*b; lee=np.maximum(lee,np.where(u>0,4*b*(1-b),0)*soft(u/.03))
    t,i=ridges(f+.0050*s(23*x+9*z)+.0022*s(47*x-13*z),.0290,3,.50); return np.where(t<.200+.150*lee,np.where((i%2==0)&two,2,1),0)
# ---------- Elemi ----------
def resin(two):
    """broad upright waves of bark; two of them swell into drops of resin and the rest flow round"""
    X=x+.0085*s(15*z+.6); base=X.copy(); body=np.zeros(x.shape,bool); rim=body.copy(); shine=body.copy(); gap=.0100; D2=((-.070,.0120,.0440,-.090),(.138,.0100,.0320,-.026))
    def run(st,r,end): zc=end+r; k=soft(1-np.clip((z-zc)/(r*3.2),0,1))**1.2; return np.where(z>zc,st+(r-st)*k,np.sqrt(pos(r*r-(z-zc)**2)))
    for a,st,r,end in D2:
        zc=end+r; u=base-a; au=np.abs(u); body|=au<run(st,r,end); g=run(st+gap,r+gap,end-gap); rim|=au<g; dz=z-zc; R=r+gap; rr=u*u+np.where(dz<0,dz*dz,0); G=np.where(dz<0,R,np.maximum(g,.0004)); X=X-u*np.clip(G*G/np.maximum(rr,1e-9),0,1)*np.exp(-pos(np.sqrt(rr)-G)/.090); shine|=np.hypot((u+r*.34)/(r*.14),(dz-r*.04)/(r*.36))<1
    t,i=lines(X,[d[0] for d in D2],.0410,4); c=np.where(t<.262,2 if two else 1,0); c=np.where(rim,0,c); c=np.where(body,1,c); return np.where(shine&body,0,c)
# ---------- Burgos St. ----------
def street(two):
    """broad slanting waves of rain with a few loose drops, bending round the rings in one puddle"""
    A=2 if two else 1; a,b,R,q=(.030,-.046,.084,2.2); f=x*.90+z*.43+.011*s(12*z-5*x); v=around(f,[(a,b,R*1.14,q)],.090); p=np.hypot(x-a,(z-b)*q); t,i=lines(v,[float(f.ravel()[np.argmin(p)])],.0450,9); al=z*.90-x*.43; m=i-int(i.ravel()[np.argmin(p)])
    c=np.where(t<.262,np.where(m%3==0,A,1),0)
    for n,cut in ((-4,.030),(3,.030)):                                                                                             # two of the lines break into a loose drop
        d=np.abs(al-cut); k=np.clip((d-.0270)/.0240,0,1); th=np.where(d>.0270,.262*np.sqrt(1-(1-k)**2),.235*np.sqrt(pos(1-(d/.0150)**2))); c=np.where((m==n)&(t>=th),0,c)
    return rings(c,a,b,R,q,((.82,1.,1),(.45,.63,A),(0,.24,1)))
# ---------- Ylang Sunrise and Dalayap, as they were in design 4 ----------
def same(f,width,seed,spread,shift=0.):
    k=.92; GX,GZ=np.meshgrid(np.linspace(-.27,.27,900)*k,(np.linspace(.135,-.405,900)+shift)*k); g=f(GX,GZ); return ridges(f(x*k,(z+shift)*k),width,seed,spread,(float(g.min()),float(g.max())))
def petals(two):
    def f(x,z): v=z+.215; r=np.hypot(x,v); a=np.arctan2(x,v); return a+.10*s(16*r+2.2*s(3*a))+.05*s(34*r+5*a)
    t,i=same(f,.150,5,.55,-.075); return np.where(t<.275,np.where((i%2==0)&two,2,1),0)
def leaf(two):
    def f(x,z): a=np.sqrt(x*x+.0005); return z-.78*a+.95*a*a+.007*s(24*x+9*z)
    t,i=same(f,.034,8,.45); c=np.where(t<.275,1,2 if two else 0); c=np.where((t>=.275)&(t<.325),0,c); return np.where(np.abs(x*.92-.012*s(9*z*.92))<.0060,0,c)
def berries(two):
    C=((-.050,-.045,.098),(.088,.055,.078),(-.062,.118,.068),(.075,-.120,.070),(.200,-.040,.070),(-.190,.040,.080),(.050,.185,.062),(-.180,-.130,.080),(-.02,-.215,.075),(.200,.170,.080),(.330,.060,.080),(.300,-.150,.085),(-.330,-.040,.085),(-.320,.160,.085),(-.170,.220,.070),(-.310,-.220,.08),(.170,-.240,.075),(.44,-.05,.08),(-.46,.06,.08))
    def f(x,z):
        o=0
        for n,(a,b,g) in enumerate(C): u,v=x-a,z-b; h=np.arctan2(v,u); r=np.hypot(u,v)/g; k=np.clip(r,0,1); o=o+np.exp(-(r*(1+k*(.15*s(2*h+n*2.1)+.09*s(3*h+n*1.3)))+.10*s(h+n*1.9)*k)/.10)
        return -.10*np.log(o)+.04*s(19*x+3)*s(17*z)
    t,i=same(f,.36,4,.40); return np.where(t<.275,np.where(two&((i-i.min())%2==1),2,1),0)
PAINT=(dunes,resin,petals,street,leaf,berries)
def art(kind,i):
    c=PAINT[i](kind=='two'); pal=np.array([rgb(PAPER),rgb(labels.INKS[i]),rgb(SECOND[i])],'f4'); top=sum(pal[c[a::2,b::2]] for a in (0,1) for b in (0,1))/4; a=np.empty((N,N,3),'f4'); a[:]=pal[0]; a[:N//2]=top; im=Image.fromarray(np.clip(a+.5,0,255).astype('u1'))
    ImageDraw.Draw(im).text((N/2,N*.750),NAMES[i],font=font(round(N*.134)),fill=INK,anchor='ms'); m=wordmark(round(N*.36)); im.paste(Image.new('RGB',m.size,INK),(round(N/2-m.width/2),round(N*.872-m.height/2)),m); im.save(f'{D}/build/ls-{kind}-{i}.png'); wrap(im,f'{D}/build/ls-{kind}-{i}-wrap.png')
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    jobs=[(k,i) for k in ('one','two') for i in ([int(q) for q in sys.argv[1:]] or range(6))]
    with ProcessPoolExecutor(4) as p: list(p.map(art,*zip(*jobs)))
    print('ok')
