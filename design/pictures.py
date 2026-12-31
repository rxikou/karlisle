"""Turns the renders in build/ into the web pictures.

    python pictures.py hero sun rest layouts photos studio perfume brand labels    any of these; hero0 to hero5 does one bottle

 The hero bottle is cut out so the waves show behind it, keeping its shadow and the light it throws."""
import sys,os,numpy as np
from PIL import Image,ImageFilter
R=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); D=R+'/../docs/mockup/home/images/'
N=['ilocos','elemi','ylang-sunrise','burgos-st','dalayap','saresa']; PAPER=np.array([.953,.945,.925]); want=sys.argv[1:]
o=lambda n,m='RGB':np.asarray(Image.open(f'{R}/build/r-{n}.png').convert(m)).astype(float)/255
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
def blur(a,r): return gaussian_filter(a,(r,r,0))
def hero(i):
    A,C=o(f'lay-{i}a'),o('lay-0c'); m=o('lay-0m','RGBA')[...,3:]; h,w=m.shape[:2]; r=blur(A/np.maximum(C,1e-3),w/700)
    y,x=np.mgrid[0:h,0:w]; e=np.clip(np.minimum(np.minimum(x,w-1-x)/w,np.minimum(y,h-1-y)/h)/.08,0,1)[...,None]; e=e*e*(3-2*e)
    d=r-1; core=(m[...,0]>.5)|(gaussian_filter(d.min(-1),w/300)<-.045); f=np.clip(1-distance_transform_edt(~core)/(.115*h),0,1)[...,None]; f=f*f*(3-2*f)   # light bounced off the bottle tints a large part of the paper: let it fade out close by, or its end shows as a box
    d=d*e*f; d=np.sign(d)*np.maximum(np.abs(d)-.006,0); want_=np.clip(PAPER*(1+d),0,1)                     # what the paper should look like
    a=np.max(np.where(want_<PAPER,(PAPER-want_)/PAPER,(want_-PAPER)/(1-PAPER)),-1,keepdims=True); c=np.where(a>1e-4,(want_-(1-a)*PAPER)/np.maximum(a,1e-4),0) # thinnest layer that gives it
    al=m+a*(1-m); rgb=(A*m+np.clip(c,0,1)*a*(1-m))/np.maximum(al,1e-5); return Image.fromarray((np.clip(np.concatenate([rgb,al],-1),0,1)*255+.5).astype('uint8'),'RGBA')
def level(im,deep=None,q=50,like=None):
    """makes the plain background the page's own paper colour, or a clearly deeper one, so no photo almost matches the page"""
    a=np.asarray(im).astype(float); h,w,_=a.shape; k=h//12; g=np.asarray(like).astype(float) if like else a; b=np.concatenate([x.reshape(-1,3) for x in (g[:k],g[-k:],g[:,:k],g[:,-k:])]); t=np.array(deep or (243,241,236),float); a=a*(t/np.percentile(b,q,0)); a=np.where(a>240,240+15*(1-np.exp(-(a-240)/15)),a)
    return Image.fromarray(np.clip(a+np.random.default_rng(1).normal(0,.8,(h,w,1))+.5,0,255).astype('uint8'))
def sky(im):
    """the pale sunrise sky almost matches the page at the top edge: a little deeper and warmer there"""
    a=np.asarray(im).astype(float); h=len(a); t=np.clip(1-np.arange(h)/(.42*h),0,1)[:,None,None]**1.3; return Image.fromarray(np.clip(a*(1-t*np.array([.045,.10,.17]))+np.random.default_rng(1).normal(0,.8,(h,a.shape[1],1))+.5,0,255).astype('uint8'))
def save(im,n,w,q): im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS) if w<im.width else im; im.save(D+n+'.webp',quality=q,method=6); print(n,im.size,os.path.getsize(D+n+'.webp')//1024,'KB')
for i in range(6):
    if 'hero' in want or f'hero{i}' in want: im=hero(i); save(im,N[i],1200,90); save(im,N[i]+'-s',640,86)
    if 'sun' in want: save(Image.open(f'{R}/build/r-sun-{i}.png').convert('RGB'),N[i]+'-sun',1000,86)
if 'rest' in want:
    for a,b,w in (('cap-0','cap',1700),('open-2','open',1360),('foot-2','glass',1020),('group','group',1980)): save(Image.open(f'{R}/build/r-{a}.png').convert('RGB'),b,w,86)
if 'rest' in want or 'studio' in want: save(level(Image.open(f'{R}/build/r-vials-0.png').convert('RGB'),None,80),'vials',1530,90)
if 'empty' in want: F=Image.open(f'{R}/build/r-vials-0.png').convert('RGB'); save(level(Image.open(f'{R}/build/r-vials-1.png').convert('RGB'),None,80,F),'vials-empty',1530,90)   # the same vials without perfume, matched to the full picture
if 'layouts' in want: # the pictures added for the layout proposals
    for a,b,w,q in (('wide-2','wide',2200,95),('long-0','long',2200,93),('bed-3','bed',1400,84),('mid-1','elemi-mid',1000,90),('box-0','box',1000,92),('top-5','cap-mid',1200,88),('row-0','row',2880,92)): save(Image.open(f'{R}/build/r-{a}.png').convert('RGB'),b,w,q)
    save(Image.open(f'{R}/build/r-tall-2.png').convert('RGB'),'wide-m',1080,94) # for phones
if 'photos' in want: # gallery photos used on the home page, and the cap close-up
    for a,b,w,q in (('ilocos-c','photo-ilocos',2000,86),('burgos-d','photo-burgos',1800,84),('ylang-c','photo-ylang',2400,88),('ylang-a','photo-ylang-m',1080,86),('elemi-a','photo-elemi',1000,88)): save(Image.open(f'{R}/build/x-{a}.png').convert('RGB'),b,w,q)
if 'studio' in want: # studio photos mixed into the home page
    for a,b,w,q in (('ylang-w','studio-ylang',2400,92),('ylang-h','studio-ylang-m',1080,90)): save(Image.open(f'{R}/build/x-{a}.png').convert('RGB'),b,w,q)
if 'studio' in want: save(level(Image.open(f'{R}/build/x-saresa-k.png').convert('RGB'),(214,208,199)),'studio-cap',1200,92)
if 'studio' in want: # the cap close-up, cropped to the cap; a little grain stops stripes in the plain background
    import numpy as np
    im=Image.open(f'{R}/build/r-top-5.png').convert('RGB'); w,h=im.size; im=im.crop((round(.12*w),round(.115*h),round(.88*w),round(.735*h)))
    a=np.asarray(im).astype(float)+np.random.default_rng(1).normal(0,1.6,(im.height,im.width,1)); save(Image.fromarray(a.clip(0,255).round().astype('uint8')),'cap-close',1200,93)
if 'perfume' in want: # the perfume pages: four gallery photos and the flat label pattern for each
    for i,k in enumerate(('ilocos','elemi','ylang','burgos','dalayap','saresa')):
        for l,w in (('c',1800),('a',1100),('b',1200),('d',1800)): im=Image.open(f'{R}/build/x-{k}-{l}.png').convert('RGB'); save(sky(im) if k+l in ('ylanga','ylangc') else im,f'p-{N[i]}-{l}',w,82)
        im=Image.open(f'{R}/build/ls-two-{i}.png').convert('RGB'); save(im.crop((0,0,im.width,im.height//2)),f'p-{N[i]}-art',1600,90)
if 'labels' in want: # docs/brand/labels.html: the six stamps and the three label designs
    import labels as lb
    D2=D; D=D.replace('mockup/home','brand')
    x,z,r=lb.SEAL
    for i in range(6):
        g=np.linspace(-r*1.02,r*1.02,960); X,Z=np.meshgrid(g,-g); p=np.asarray(Image.open(f'{R}/build/l-{i}-seal.png')).astype(float)/65535; k=map_coordinates(p,[(lb.Z0+lb.TALL-Z-z)/lb.TALL*lb.H-.5,(np.arcsin((X+x)/lb.RAD)+lb.HALF)/(2*lb.HALF)*lb.W-.5],order=1)
        c=[int(lb.INKS[i][j:j+2],16) for j in (1,3,5)]; q=np.zeros((960,960,4),'uint8'); q[...,:3]=c; q[...,3]=(k*255).astype('uint8'); save(Image.fromarray(q,'RGBA'),f'stamp-{i}',480,92)
    for k in (1,2,3): save(Image.open(f'{R}/build/r-lab-{k}.png').convert('RGB'),f'labels-{k}',2400,90)
    save(Image.open(f'{R}/build/r-lab-stamp.png').convert('RGB').crop((0,470,3000,1250)),'labels-now',2400,90) # design 1 on the current bottle
    for k in (4,5,6): save(Image.open(f'{R}/build/r-set-{k}.png').convert('RGB'),f'labels-{k}',2400,90) # labelset.py
    for k in ('one','two'): # halflabel.py
        save(Image.open(f'{R}/build/r-set-{k}.png').convert('RGB'),f'half-{k}',2400,90)
        for i in range(6): save(Image.open(f'{R}/build/ls-{k}-{i}.png').convert('RGB'),f'half-{k}-{i}',720,90)
    D=D2
if 'brand' in want:
    D=D.replace('mockup/home','brand')
    for a,b,w in (('one','final-one-water',1980),('near','final-near-water',1350),('group','final-six-water',1980)): save(Image.open(f'{R}/build/r-{a}.png').convert('RGB'),b,w,88)
