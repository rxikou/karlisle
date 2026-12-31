"""Karlisle logo as vector outlines: the water stamp, and KARLISLE in Jost with a wave as the bar of the A.

    python logo.py    writes docs/brand/logo/final/*.svg and logo-shapes.json, which bottle.py prints on the label
"""
import math, json, os, pathops, uharfbuzz as hb
from pathops import Path, op, PathOp, LineCap, LineJoin
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
R=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
U,D_,I=PathOp.UNION,PathOp.DIFFERENCE,PathOp.INTERSECTION
def circle(cx,cy,r):
    p=Path(); q=p.getPen(); k=.5522847*r; q.moveTo((cx+r,cy)); q.curveTo((cx+r,cy+k),(cx+k,cy+r),(cx,cy+r)); q.curveTo((cx-k,cy+r),(cx-r,cy+k),(cx-r,cy)); q.curveTo((cx-r,cy-k),(cx-k,cy-r),(cx,cy-r)); q.curveTo((cx+k,cy-r),(cx+r,cy-k),(cx+r,cy)); q.closePath(); return p
def move(p,dx=0,dy=0,s=1): o=Path(); p.draw(TransformPen(o.getPen(),(s,0,0,s,dx,dy))); return o
def join(*ps):
    r=ps[0]
    for p in ps[1:]: r=op(r,p,U)
    return r
_c={}
def word(s,font,track=0,**ax):
    """-> list of (char, Path, x0, advance)"""
    if font not in _c: f=TTFont(f'{R}/fonts/{font}.ttf'); _c[font]=(f,hb.Face(hb.Blob.from_file_path(f'{R}/fonts/{font}.ttf')))
    f,face=_c[font]; hf=hb.Font(face); hf.set_variations(ax); u=1000/face.upem; gs=f.getGlyphSet(location=ax or None); b=hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(hf,b,{'liga':False,'kern':True})
    x=0; out=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        g=Path(); gs[f.getGlyphName(i.codepoint)].draw(TransformPen(g.getPen(),(u,0,0,u,x+p.x_offset*u,0))); g.convertConicsToQuads(); g.simplify(); out.append((s[i.cluster],g,x,p.x_advance*u)); x+=p.x_advance*u+track
    return out
def svg(p,pad=0,fill='currentColor',title='Karlisle'):
    x0,y0,x1,y1=p.bounds; q=SVGPathPen(None,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')); p.draw(TransformPen(q,(1,0,0,-1,-x0+pad,y1+pad)))
    W,H=x1-x0+2*pad,y1-y0+2*pad
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="{title}"><path fill="{fill}" fill-rule="nonzero" d="{q.getCommands()}"/></svg>',W/H
def clean(p,amin):
    o=Path(); q=o.getPen()
    for c in p.contours:
        if abs(c.area)>amin: c.draw(q)
    return o
def lock_v(mark,wm,gap=.75,ratio=2.6):
    b=wm.bounds; m=mark.bounds; h=b[3]*ratio; s=h/(m[3]-m[1]); w=(m[2]-m[0])*s; return join(move(wm,-(b[0]+b[2])/2),move(mark,-w/2-m[0]*s,b[3]*(1+gap)-m[1]*s,s))
def edge(f,y0=-40,y1=1040,n=36):
    h=(y1-y0)/n; P=[y0+i*h for i in range(n+1)]; d=lambda t:(f(t+.5)-f(t-.5)); return [((f(t),t),d(t)) for t in P],h
def stripe(l,r):
    L,h=edge(l); R_,_=edge(r); p=Path(); q=p.getPen(); q.moveTo(L[0][0])
    for (a,da),(b,db) in zip(L,L[1:]): q.curveTo((a[0]+da*h/3,a[1]+h/3),(b[0]-db*h/3,b[1]-h/3),b)
    R_=R_[::-1]; q.lineTo(R_[0][0])
    for (a,da),(b,db) in zip(R_,R_[1:]): q.curveTo((a[0]-da*h/3,a[1]-h/3),(b[0]+db*h/3,b[1]+h/3),b)
    q.closePath(); return p
def build(S,G,wave,sw=lambda i,y:1,gw=lambda i,y:1,x0=-60,amin=1500):
    """S strokes, G gaps (base widths); sw/gw change them along the groove; wave(x,y) bends everything"""
    def pos(i,y,right): # cumulative, keeps edges from crossing; anchored on the middle groove
        t=lambda m:sum(S[j]*sw(j,y)+G[j]*gw(j,y) for j in range(m)); m=len(S)//2; x=500+t(i)-(t(m)+S[m]*sw(m,y)/2); x+=S[i]*sw(i,y) if right else 0; return x+wave(x,y)
    ps=[stripe(lambda y,i=i:pos(i,y,0),lambda y,i=i:pos(i,y,1)) for i in range(len(S))]; r=ps[0]
    for p in ps[1:]: r=op(r,p,U)
    return clean(op(circle(500,500,500),r,I),amin)
s=math.sin; T=2*math.pi
def a(z=1): # thick and thin, steady along each groove
    S=[60,96,28,70,116,26,52,100,34,84,26,62,40]; G=[42]*13
    return zoom(S,G,lambda x,y:48*s(T*y/540+.4),z=z)
def b(z=1): # each groove swells and narrows, like a brush
    S=[62,84,44,88,56,94,46,86,62,92,48,80,60]; G=[47]*13
    return zoom(S,G,lambda x,y:56*s(T*y/560+.3),lambda i,y:1+.50*s(T*y/(600+61*(i%4))+i*1.15),lambda i,y:1-.16*s(T*y/500+i*1.7),z=z)
def c(z=1): # the bends drift too: closest to wood grain or water
    S=[55,87,36,70,98,32,66,94,41,82,50,92,42,68]; G=[47]*14
    return zoom(S,G,lambda x,y:(44+20*s(x/230))*s(T*y/520+x/330)+13*s(T*y/270+x/190),lambda i,y:1+.40*s(T*y/(560+53*(i%3))+i*2.1),lambda i,y:1+.24*s(T*y/480+i*1.3),z=z)
def zoom(S,G,wave,sw=lambda i,y:1,gw=lambda i,y:1,z=1,amin=900):
    """z>1: the same pattern seen closer, for small sizes"""
    if z==1: return build(S,G,wave,sw,gw,amin=amin)
    f=lambda y:500+(y-500)/z
    return build([v*z for v in S],[v*z*1.12 for v in G],lambda x,y:z*.92*wave(500+(x-500)/z,f(y)),lambda i,y:sw(i,f(y)),lambda i,y:gw(i,f(y)),amin=5000)
def hstripe(top,bot,x0,x1,n=24):
    h=(x1-x0)/n; p=Path(); q=p.getPen(); d=lambda f,t:(f(t+.5)-f(t-.5)); X=[x0+i*h for i in range(n+1)]; q.moveTo((X[0],top(X[0])))
    for a,b in zip(X,X[1:]): q.curveTo((a+h/3,top(a)+d(top,a)*h/3),(b-h/3,top(b)-d(top,b)*h/3),(b,top(b)))
    X=X[::-1]; q.lineTo((X[0],bot(X[0])))
    for a,b in zip(X,X[1:]): q.curveTo((a-h/3,bot(a)-d(bot,a)*h/3),(b+h/3,bot(b)+d(bot,b)*h/3),(b,bot(b)))
    q.closePath(); return p
KIND={'even':dict(y=.27,amp=.075,th=.74,sw=0,tilt=0,per=1),'swell':dict(y=.27,amp=.088,th=.74,sw=.42,tilt=0,per=1),'flow':dict(y=.26,amp=.10,th=.72,sw=.38,tilt=.10,per=1),'long':dict(y=.24,amp=.062,th=.66,sw=.35,tilt=0,per=1.5),'double':dict(y=.27,amp=.070,th=.50,sw=.35,tilt=0,per=1)}
def wave_name(kind='open',track=150,w=500,wide=36,bold=1,gap=10,parts=False):
    W=word('KARLISLE','Jost',track,wght=w); I_=[g for c,g,_,_ in W if c=='I'][0].bounds; st=I_[2]-I_[0]; H=I_[3]; o=KIND[kind]; out=[]; dx=0
    for c,g,x,a in W:
        if c!='A': out.append(move(g,dx)); continue
        x0,_,x1,_=g.bounds; x1+=2*wide; x0+=dx+gap; x1+=dx+gap; m=(x0+x1)/2; half=(x1-x0)/2; sl=(half-st*.5)/H; hs=st*math.sqrt(1+sl*sl); tri=Path(); q=tri.getPen()
        q.moveTo((x0,0));q.lineTo((m-hs*.5,H));q.lineTo((m+hs*.5,H));q.lineTo((x1,0));q.lineTo((x1-hs,0));q.lineTo((m,(half-hs)/sl));q.lineTo((x0+hs,0));q.closePath()
        full=Path(); q=full.getPen(); q.moveTo((x0,0));q.lineTo((m-hs*.5,H));q.lineTo((m+hs*.5,H));q.lineTo((x1,0));q.closePath()
        def bar(yy,th):
            e=half-hs-sl*yy+hs*.35; f=lambda t:(t-(m-e))/(2*e); c_=lambda t:yy-H*o['amp']*math.sin(T*o['per']*f(t))+H*o['tilt']*(f(t)-.5); hh=lambda t:st*th*bold/2*(1+o['sw']*math.cos(T*o['per']*f(t)+.6))
            return op(hstripe(lambda t:c_(t)+hh(t),lambda t:c_(t)-hh(t),m-e-40,m+e+40),full,I)
        bars=[bar(H*o['y'],o['th'])] if kind!='double' else [bar(H*.34,o['th']),bar(H*.15,o['th'])]
        out.append(join(tri,*bars)); dx+=2*wide+2*gap
    return out if parts else join(*out)
KIND.update({'open':dict(y=.235,amp=.105,th=.62,sw=.34,tilt=.05,per=1),'open2':dict(y=.25,amp=.125,th=.58,sw=.40,tilt=.10,per=1)})
S=[55,87,36,70,98,32,66,94,41,82,50,92,42,68]; G=[47]*14
W=lambda x,y:(44+20*s(x/230))*s(T*y/520+x/330)+13*s(T*y/270+x/190)
sw=lambda i,y:1+.40*s(T*y/(560+53*(i%3))+i*2.1); gw=lambda i,y:1+.24*s(T*y/480+i*1.3)
def small(z,dx,dy):
    f=lambda y:500+dy+(y-500)/z
    return ([v*z for v in S],[v*z*1.1 for v in G],lambda x,y:dx+z*.92*W(500+(x-500)/z,f(y)),lambda i,y:sw(i,f(y)),lambda i,y:gw(i,f(y)))
def score(a):
    S_,G_,w,sw_,gw_=a; m=7; bad=0
    for q in range(120):
        t=T*q/120; x=500+494*math.cos(t); y=500+494*math.sin(t); c=500; e=[]; tot=lambda n:sum(S_[j]*sw_(j,y)+G_[j]*gw_(j,y) for j in range(n)); o=tot(m)+S_[m]*sw_(m,y)/2; blk=False
        for i in range(14):
            l=500+tot(i)-o; r=l+S_[i]*sw_(i,y); 
            if l+w(l,y)<=x<=r+w(r,y): blk=True
        bad+=(not blk)*abs(math.cos(t))**2
    return bad
def best():
    c=[(score(small(z,dx,dy)),z,dx,dy) for z in (1.6,1.75,1.9) for dx in range(-120,121,40) for dy in range(-200,201,80)]; c.sort(); return c
def lock_h(mark,wm,gap,ratio):
    b=wm.bounds; m=mark.bounds; h=b[3]*ratio; z=h/(m[3]-m[1]); mk=move(mark,-m[0]*z,b[3]/2-h/2-m[1]*z,z); return join(mk,move(wm,mk.bounds[2]+b[3]*gap-b[0]))
def wm(track=150,w=500): return wave_name('open',track,w)
if __name__=='__main__':
    top=best()[:4]; print([(round(a,2),*b) for a,*b in top])
    big=c(); sm=[build(*small(*t[1:]),amin=6000) for t in top]
    P={'karlisle':lock_v(big,wm(),1.0,3.1),'karlisle-wide':lock_h(sm[1],wm(130,520),.75,1.85),'karlisle-name':wm(130,520),'karlisle-stamp':big,'karlisle-stamp-small':sm[1]}
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    D=R+'/../docs/brand/logo/final'; J={}
    for n,p in P.items():
        for suf,col in (('','#191615'),('-white','#ffffff')): open(f'{D}/{n}{suf}.svg','w').write(svg(p,fill=col)[0]+'\n')
        q=DecomposingRecordingPen(None); p.draw(q); J[n]={'b':p.bounds,'v':q.value}
    json.dump(J,open(R+'/logo-shapes.json','w'))
