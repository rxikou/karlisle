"""Three more label designs, half pattern and half name, on the current bottle.

    python labelset.py art                       draws build/ls-<design>-<perfume>.png, the flat labels, about half a minute
    python labelset.py <scale%> <samples> 4 5 6  pictures of all six bottles go to build/r-set-<design>.png (CPU=1 leaves the graphics card free)

 4  pattern over name       coloured lines on paper, straight edge
 5  colour block            solid colour with paler lines, and an edge cut along a wave
 6  side by side            pattern on the left, name on the right
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import labels
N=int(os.environ.get('N',2400)); PAPER='#f3f0e8'; INK='#1d1a18'; NAMES=('Ilocos','Elemi','Ylang Sunrise','Burgos St.','Dalayap','Saresa')
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
def wordmark(w):
    """the Karlisle wordmark as a mask, w pixels wide"""
    d=json.load(open(D+'/logo-shapes.json'))['karlisle-name']; x0,y0,x1,y1=d['b']; k=4*w/(x1-x0); size=(4*w+8,round((y1-y0)*k)+8); out=Image.new('1',size); P=lambda p:((p[0]-x0)*k+4,(y1-p[1])*k+4); pts=[]
    def close():
        nonlocal out,pts
        if len(pts)>2: m=Image.new('1',size); ImageDraw.Draw(m).polygon(pts,fill=1); out=ImageChops.logical_xor(out,m)
        pts=[]
    for op,a in d['v']:
        if op=='moveTo': close(); pts=[P(a[0])]
        elif op=='lineTo': pts.append(P(a[0]))
        elif op=='qCurveTo':
            q=[P(p) for p in a]; off=q[:-1]
            for i,c in enumerate(off):
                e=q[-1] if i==len(off)-1 else tuple((c[j]+off[i+1][j])/2 for j in (0,1)); s=pts[-1]; pts+=[tuple((1-t)**2*s[j]+2*t*(1-t)*c[j]+t*t*e[j] for j in (0,1)) for t in np.linspace(.08,1,12)]
        elif op=='curveTo': s=pts[-1]; b,c,e=[P(p) for p in a]; pts+=[tuple((1-t)**3*s[j]+3*t*(1-t)**2*b[j]+3*t*t*(1-t)*c[j]+t**3*e[j] for j in (0,1)) for t in np.linspace(.06,1,16)]
        else: close()
    close(); return out.convert('L').resize((size[0]//4,size[1]//4),Image.LANCZOS)
def font(px,wt=650): f=ImageFont.truetype(D+'/fonts/Jost.ttf',px); f.set_variation_by_axes([wt]); return f
def lay(i,x,z):
    """the perfume's pattern, crisp; x and z run about -.27 to .27"""
    p=labels.field(i,x,z); g=np.hypot(*np.gradient(p))+1e-6; return np.clip((p-.42)/g+.5,0,1)
def wrap(im,path):
    """stretches the flat label so it looks square from the front of the round bottle"""
    a_=(np.arange(3000)+.5)/3000*2*labels.HALF-labels.HALF; c=(labels.RAD*np.sin(a_)/.54+.5)*N-.5; j=np.clip(np.floor(c).astype(int),0,N-2); w=np.clip(c-j,0,1)[None,:,None]; q=np.asarray(im).astype(float); Image.fromarray((q[:,j]*(1-w)+q[:,j+1]*w).astype('u1')).save(path)
def art(design,i):
    u=(np.arange(N)+.5)/N; X,Y=np.meshgrid(u,u); s=.54; col,paper=rgb(labels.INKS[i]),rgb(PAPER); x=(X-.5)*s; mid=.25 if design!=6 else .5; z=(mid-Y)*s
    if design==6: x=(X-.25)*s
    if i==2: z=z+(-.075 if design!=6 else .03)                      # the petals open from the foot of the pattern
    k=.92 if design!=6 else 1.; p=lay(i,x*k,z*k)[...,None]
    if design==4: a=paper+(col-paper)*p*np.clip((.5-Y)*N+.5,0,1)[...,None]
    if design==5: e=.515+.026*np.sin(X*7.2+.5+i*.9)+.010*np.sin(X*15+i*2); two=col+(np.clip(col*1.34+16,0,255)-col)*(1-p); a=paper+(two-paper)*np.clip((e-Y)*N+.5,0,1)[...,None]
    if design==6: a=paper+(col-paper)*p*np.clip((.5-X)*N+.5,0,1)[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype('u1')); d=ImageDraw.Draw(im); n=NAMES[i]
    def mark(w,at,left=False): m=wordmark(w); im.paste(Image.new('RGB',m.size,INK),(round(at[0]) if left else round(at[0]-m.width/2),round(at[1]-m.height/2)),m)
    if design==4: d.text((N/2,N*.750),n,font=font(round(N*.134)),fill=INK,anchor='ms'); mark(round(N*.36),(N/2,N*.872))
    if design==5: d.text((N*.085,N*.775),n,font=font(round(N*.127)),fill=INK,anchor='ls'); mark(round(N*.36),(N*.090,N*.885),True)
    if design==6:
        L=n.split(' ') if len(n)>7 else [n]; f=font(round(N*.104)); y=N*.52-(len(L)-1)*N*.058
        for q in L: d.text((N*.555,y),q,font=f,fill=INK,anchor='ls'); y+=N*.116
        mark(round(N*.32),(N*.560,y-N*.026),True)
    im.save(f'{D}/build/ls-{design}-{i}.png'); wrap(im,f'{D}/build/ls-{design}-{i}-wrap.png')
if __name__=='__main__' and sys.argv[1]=='art':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(5) as p: list(p.map(art,*zip(*[(d,i) for d in (4,5,6) for i in range(6)])))
    print('ok')
elif __name__=='__main__':
    import bpy, bottle as b, time
    for a in sys.argv[3:]:
        t=time.time(); b.LABEL=a; b.r_lab('0'); s=bpy.context.scene; r=s.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,1-1250/1720,1-470/1720
        if os.environ.get('CPU'): s.cycles.device='CPU'
        r.filepath=f'{D}/build/r-set-{a}{"" if os.environ.get("FINAL") else "-p"}.png'; r.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('DONE',a,round(time.time()-t,1),'s',flush=True)
