"""Draws the waves that show in a dark button when you point at it: docs/mockup/home/images/waves-button.svg.   python hoverwaves.py
The same irregular waves as waves.js, so the button, the paper and the cap belong together."""
import os
import numpy as np
W,H=360,72; s=np.sin; X=np.linspace(-60,W+60,2400)
def lane(px,py):
    x,y=px/118+13.8,py/118+.6; q=x
    x=x+.20*s(2.3*y+1.5*s(.9*q+.4))+.085*s(4.9*y+1.9*s(1.4*q+2.))+.035*s(8.3*y+2.4*q)
    return 6.1*x+.78*s(1.9*x+.45*y+.7)+.52*s(4.3*x-.6*y+2.1)+.20*s(9.7*x+.8*y)
ys=np.linspace(-4,H+4,21); rows=[np.maximum.accumulate(lane(X,y)) for y in ys]; at=lambda v:[float(np.interp(v,r,X)) for r in rows]
line=lambda xs:' '.join(f'{x:.1f} {y:.1f}' for x,y in zip(xs,ys))
def curve(p): # smooth path through the points
    p=np.array(p); o=''
    for i in range(len(p)-1): a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]; u,v=b+(c-a)/6,c-(d-b)/6; o+=f'C{u[0]:.1f} {u[1]:.1f} {v[0]:.1f} {v[1]:.1f} {c[0]:.1f} {c[1]:.1f}'
    return o
d=''
for n in range(int(min(r[0] for r in rows)),int(max(r[-1] for r in rows))+1):
    l,r=list(zip(at(n-.17),ys)),list(zip(at(n+.17),ys))[::-1]
    if max(x for x,_ in r)<0 or min(x for x,_ in l)>W: continue
    d+=f'M{l[0][0]:.1f} {l[0][1]:.1f}{curve(l)}L{r[0][0]:.1f} {r[0][1]:.1f}{curve(r)}Z'
f=os.path.dirname(os.path.abspath(__file__))+'/../docs/mockup/home/images/waves-button.svg'
open(f,'w',encoding='utf-8',newline='\n').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><path fill="#fff" d="{d}"/></svg>\n'); print('waves-button.svg',os.path.getsize(f)//1024,'KB',d.count('M'),'waves')
