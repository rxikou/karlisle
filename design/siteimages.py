"""Puts the pictures the real website uses into src/images.   python siteimages.py [bottles bag perfumes home buying film textures]
Run pictures.py first. The website makes every smaller size by itself, so only one large file of each is kept here."""
import os,sys,shutil
from PIL import Image
from pictures import N,R,D,sky,save as _   # noqa: F401  (importing runs nothing: no picture sets are named)
S=R+'/../src/images/'; want=[a for a in sys.argv[1:]] or ['bottles','bag','perfumes','home','buying','film','textures']; K=('ilocos','elemi','ylang','burgos','dalayap','saresa')
def put(im,to,w,q=90): os.makedirs(os.path.dirname(S+to),exist_ok=True); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS) if w<im.width else im; im.save(S+to+'.webp',quality=q,method=6); print(to,im.size,os.path.getsize(S+to+'.webp')//1024,'KB')
def copy(a,to): os.makedirs(os.path.dirname(S+to),exist_ok=True); shutil.copyfile(D+a+'.webp',S+to+'.webp')
render=lambda n: Image.open(f'{R}/build/{n}.png').convert('RGB')
for i,(slug,k) in enumerate(zip(N,K)):
    if 'bottles' in want: copy(slug,'bottles/'+slug)                      # cut out, stands on the page
    if 'bag' in want: put(render(f'r-sun-{i}'),'bag/'+slug,480)           # small, in the bag
    if 'perfumes' in want:                                                # perfume page: two scenes, two plain studio shots and the label
        for l,to,w in (('c','wide',1800),('a','tall',1200),('b','above',1200),('h','sun',1200),('g','open',1800)): im=render(f'x-{k}-{l}'); put(sky(im) if k+l in ('ylanga','ylangc') else im,f'perfumes/{slug}-{to}',w)
        im=render(f'ls-two-{i}'); put(im.crop((0,0,im.width,im.height//2)),f'perfumes/{slug}-label',1600)
if 'home' in want:
    for a,to in (('photo-ilocos','dune'),('cap-close','cap'),('studio-ylang','lead'),('studio-ylang-m','lead-tall'),('photo-elemi','elemi'),('studio-cap','open'),('vials','vials'),('vials-empty','vials-empty')): copy(a,'home/'+to)
if 'buying' in want:                                                      # sample set, gift and order pages
    for a,to in (('sampler','buying/box'),('gift','buying/gift'),('sampler-s','bag/sample-set')): copy(a,to)
if 'film' in want:                                                        # the sundial on each perfume page, drawn by notesfilm.py
    import glob
    for slug in N:
        o=f'{R}/../public/film/{slug}/'; os.makedirs(o,exist_ok=True); k=0
        for f in sorted(glob.glob(f"{R}/build/film/{'sundial' if slug=='ilocos' else slug}-[0-9][0-9].jpg")): Image.open(f).convert('RGB').save(o+os.path.basename(f)[-6:-4]+'.webp',quality=70,method=5); k+=1
        print('film',slug,k,'frames')
if 'textures' in want:
    for a in ('button-cap','cap-band','waves'): copy(a,'textures/'+a)
    shutil.copyfile(R+'/../docs/brand/logo/final/karlisle-white.svg',S+'karlisle-white.svg'); shutil.copyfile(D+'icon.svg',R+'/../src/app/icon.svg')
