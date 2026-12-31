"""Draws the wave textures for the button designs: images/button-lines.svg and button-cap.webp.   python buttonwaves.py
Same irregular waves as waves.js, so the button, the paper and the cap belong together."""
import os
import numpy as np
from PIL import Image,ImageFilter
D=os.path.dirname(os.path.abspath(__file__))+'/../docs/mockup/home/images/'; s=np.sin
def lane(px,py,scale):
    x,y=px/scale+13.8,py/scale+.6; q=x
    x=x+.20*s(2.3*y+1.5*s(.9*q+.4))+.085*s(4.9*y+1.9*s(1.4*q+2.))+.035*s(8.3*y+2.4*q)
    return 6.1*x+.78*s(1.9*x+.45*y+.7)+.52*s(4.3*x-.6*y+2.1)+.20*s(9.7*x+.8*y)
# fine lines
W,H=360,72; X=np.linspace(-80,W+80,2400); ys=np.linspace(-4,H+4,17); rows=[np.maximum.accumulate(lane(X,y,118)*2.6) for y in ys]; d=''
for n in range(int(min(r[0] for r in rows)),int(max(r[-1] for r in rows))+1):
    p=np.array([(np.interp(n,r,X),y) for r,y in zip(rows,ys)])
    if p[:,0].max()<0 or p[:,0].min()>W: continue
    d+=f'M{p[0][0]:.1f} {p[0][1]:.1f}'
    for i in range(len(p)-1):
        a,b,c,e=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]; u,v=b+(c-a)/6,c-(e-b)/6; d+=f'C{u[0]:.1f} {u[1]:.1f} {v[0]:.1f} {v[1]:.1f} {c[0]:.1f} {c[1]:.1f}'
open(D+'button-lines.svg','w',encoding='utf-8',newline='\n').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><path fill="none" stroke="#fff" stroke-width=".9" d="{d}"/></svg>\n')
open(D+'button-lines-ink.svg','w',encoding='utf-8',newline='\n').write(open(D+'button-lines.svg',encoding='utf-8').read().replace('#fff','#191615'))
# the carved cap, seen close: dark metal lit from the upper left
def carve(w,h,zoom=3):
    y,x=np.mgrid[0:h,0:w].astype(float); g=(.5-.5*np.cos(2*np.pi*lane(x/zoom,y/zoom,84)))**.78*13*zoom/3
    gy,gx=np.gradient(g); n=np.stack([-gx,-gy,np.ones_like(g)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    l=np.array([-.55,-.45,.70]); l/=np.linalg.norm(l); half=l+[0,0,1]; half/=np.linalg.norm(half)
    lit=np.clip(n@l,0,1); shine=np.clip(n@half,0,1)**26
    v=.085+.16*lit+.30*shine-.05*(1-g/(13*zoom/3)); return np.clip(v,0,.455)[...,None]*np.array([1.,.965,.93])
Image.fromarray((carve(2400,420,5)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.9)).save(D+'cap-band.webp',quality=86)   # the wide band for the banner and footer
c=carve(1080,216)
im=Image.fromarray((c*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8)); im.save(D+'button-cap.webp',quality=88)
lum=lambda t:np.where(t<=.04045,t/12.92,((t+.055)/1.055)**2.4); L=(lum(np.asarray(im)/255.)@[.2126,.7152,.0722]).max(); print('white text on the brightest part of the cap: %.1f to 1'%(1.05/(L+.05)))
