"""The Karlisle wave as height maps, for the cap, box, label and paper. One pattern for everything.

    python waves.py    writes build/h-water-*.png and build/cap-waterhi.npy
"""
import numpy as np, math, os
from PIL import Image
R_=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(R_,'build')
R=.43; CIRC=2*math.pi*R
def soft(x): return (.5-.5*np.cos(2*math.pi*x))**.75
_q=np.random.default_rng(8); NW=44; _w=_q.uniform(.45,1.55,NW); _lam=_q.uniform(.42,.72,NW); _ph=_q.uniform(0,6.283,NW)
def _wat(u,v):
    k=2*math.pi/CIRC; D=lambda x:(.030+.012*np.sin(3*k*x+1))*np.sin(2*math.pi*v/.36+1.5*np.sin(2*k*x)+.9*np.sin(5*k*x))+.010*np.sin(2*math.pi*v/.19+2*np.sin(3*k*x))
    x=u.copy()
    for _ in range(12): x=u-D(x)
    x=np.mod(x,CIRC); out=np.zeros_like(u)
    for r in range(u.shape[0]):
        w=_w*(1+.40*np.sin(2*math.pi*v[r,0]/_lam+_ph)); e=np.concatenate([[0],np.cumsum(w)]); e*=CIRC/e[-1]; j=np.clip(np.searchsorted(e,x[r],side='right')-1,0,NW-1); out[r]=soft((x[r]-e[j])/(e[j+1]-e[j]))
    return out
height=lambda k,u,v:_wat(u,v)
def image(k,w,h,ppu,scale=1,clear=None,fade=None):
    """height picture for paper. clear: smooth panel (x0,x1,z0,z1); fade: (z full, z none)"""
    W,H=int(w*ppu),int(h*ppu); u,v=np.meshgrid((np.arange(W)+.5)/ppu/scale,(np.arange(H)[::-1]+.5)/ppu/scale); z=height(k,u,v)*.75+.25
    x,y=u*scale,v*scale
    if clear is not None:
        a,b,c,d=clear; q=np.minimum(np.minimum(x-a,b-x),np.minimum(y-c,d-y)); z=np.where(q>0,0,z)
    if fade is not None: z=np.where(y<fade,z,0.)
    return z
def save(z,f): Image.fromarray((np.clip(z,0,1)*65535).astype(np.uint16)).save(os.path.join(B,f))
def smooth(a,s,ax,wrap):
    n=int(s*3)+1; k=np.exp(-.5*(np.arange(-n,n+1)/s)**2); k/=k.sum(); o=np.zeros_like(a)
    for i,w in zip(range(-n,n+1),k): o+=w*(np.roll(a,i,ax) if wrap else np.take(a,np.clip(np.arange(a.shape[ax])+i,0,a.shape[ax]-1),ax))
    return o
if __name__=='__main__':
    os.makedirs(B,exist_ok=True)
    save(image('water',1.08,2.35,1000,1.15,clear=(.17,.91,1.42,1.98)),'h-water-front.png'); save(image('water',1.0,2.35,1000,1.15),'h-water-side.png')
    save(image('water',2*1.18*(R+.0025),.76,1500,.8,fade=.33),'h-water-label.png'); save(image('water',4.6,3.0,560,1.7),'h-water-wide.png')
    row,seg=520,2600; U,V=np.meshgrid(np.arange(seg)/seg*CIRC,np.linspace(.035,.565,row))
    np.save(os.path.join(B,'cap-waterhi.npy'),smooth(smooth(height('water',U,V),4.0,1,True),4.0,0,False).astype(np.float32)); print('ok')
