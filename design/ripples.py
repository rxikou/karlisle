"""Grows wind ripples for the Ilocos dunes: long crests that bend, split and join, with a gentle windward side and a steep lee.

    python ripples.py      writes assets/ripples.npy (a height map that repeats without a seam) in a few seconds
"""
import os, time
import numpy as np
from scipy import ndimage as nd
def grow(n=1024,waves=26,steps=260,seed=7):
    """a pattern-forming equation (Swift-Hohenberg) that prefers crests across the wind, which blows along +x"""
    r=np.random.default_rng(seed); f=np.fft.fftfreq(n,1/n); kx,ky=np.meshgrid(f/waves,f/waves); k2=kx**2+ky**2
    L=.32-(1-k2)**2*1.0-1.15*ky**2; dt=.5; E=1/(1-dt*L); u=r.normal(0,.2,(n,n))
    bend=nd.gaussian_filter(r.normal(0,1,(n,n)),n/11,mode='wrap'); bend/=bend.std(); patch=nd.gaussian_filter(r.normal(0,1,(n,n)),n/16,mode='wrap'); patch/=patch.std()
    for i in range(steps): u=np.real(np.fft.ifft2(np.fft.fft2(u+dt*(-u**3+.25*u**2+(.006*r.normal(0,1,(n,n)))))*E))
    u/=u.std(); y,x=np.mgrid[:n,:n].astype(float); w=n/waves
    u=nd.map_coordinates(u,[y,x+bend*w*.9],order=1,mode='wrap')                                                                       # slow bends
    for _ in range(3): u=nd.map_coordinates(u,[y,x-u*w*.035],order=1,mode='wrap')                                                      # crests lean downwind
    h=u+.35*np.maximum(u,0)**2; h*=np.clip(.82+.22*patch,.3,1.25); h=nd.gaussian_filter(h,1.1,mode='wrap'); return ((h-h.mean())/h.std()).astype('f4')
if __name__=='__main__':
    t=time.time(); A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets'); h=grow(); np.save(A+'/ripples.npy',h); print('seconds',round(time.time()-t))
