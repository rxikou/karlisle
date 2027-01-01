"""Puts the pictures the real website uses into src/images.   python siteimages.py [bottles bag perfumes prints home buying film textures]
Run pictures.py first. The website makes every smaller size by itself, so only one large file of each is kept here."""
import os,sys,shutil
from PIL import Image
from pictures import N,R,D,sky,save as _   # noqa: F401  (importing runs nothing: no picture sets are named)
S=R+'/../src/images/'; want=[a for a in sys.argv[1:]] or ['bottles','bag','perfumes','prints','home','buying','film','textures']; K=('ilocos','elemi','ylang','burgos','dalayap','saresa')
def put(im,to,w,q=90): os.makedirs(os.path.dirname(S+to),exist_ok=True); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS) if w<im.width else im; im.save(S+to+'.webp',quality=q,method=6); print(to,im.size,os.path.getsize(S+to+'.webp')//1024,'KB')
def copy(a,to): os.makedirs(os.path.dirname(S+to),exist_ok=True); shutil.copyfile(D+a+'.webp',S+to+'.webp')
render=lambda n: Image.open(f'{R}/build/{n}.png').convert('RGB')
for i,(slug,k) in enumerate(zip(N,K)):
    if 'bottles' in want: copy(slug,'bottles/'+slug)                      # cut out, stands on the page
    if 'bag' in want: put(render(f'r-sun-{i}'),'bag/'+slug,480)           # small, in the bag
    if 'perfumes' in want:                                                # perfume page: two scenes, two plain studio shots and the label
        for l,to,w in (('c','wide',1800),('a','tall',1200),('b','above',1200),('h','sun',1200),('g','open',1800)): im=render(f'x-{k}-{l}'); put(sky(im) if k+l in ('ylanga','ylangc') else im,f'perfumes/{slug}-{to}',w)
        im=render(f'ls-two-{i}'); put(im.crop((0,0,im.width,im.height//2)),f'perfumes/{slug}-label',1600)
    if 'prints' in want:                                                  # perfume page: the label up close, lit from the left and from the right
        for l,to in (('a','print'),('b','print-right')): put(render(f'r-print-{i}{l}'),f'perfumes/{slug}-{to}',1800)
if 'home' in want:
    for a,to in (('photo-ilocos','dune'),('cap-close','cap'),('studio-ylang','lead'),('studio-ylang-m','lead-tall'),('photo-elemi','elemi'),('studio-cap','open'),('vials','vials'),('vials-empty','vials-empty')): copy(a,'home/'+to)
if 'buying' in want:                                                      # sample set, gift and order pages
    for a,to in (('sampler','buying/box'),('gift','buying/gift'),('sampler-s','bag/sample-set')): copy(a,to)
if 'film' in want:                                                        # the sundial on each perfume page, drawn by notesfilm.py. AVIF, because the soft night light shows steps in WebP
    import glob
    from multiprocessing.pool import ThreadPool
    def frame(f):                                                           # only frames that are new or drawn again. The name changes last, so a stopped run leaves no half files
        n=os.path.basename(f)[:-4]; to=f'{R}/../public/film/{n[:-4]}/{n[-3:]}.avif'
        if not os.path.exists(to) or os.path.getmtime(to)<os.path.getmtime(f):
            os.makedirs(os.path.dirname(to),exist_ok=True); Image.open(f).convert('RGB').save(to+'.part','AVIF',quality=66,speed=6,subsampling='4:4:4',max_threads=2); os.replace(to+'.part',to)
        return os.path.getsize(to)
    for slug in N: sizes=ThreadPool(4).map(frame,sorted(glob.glob(f'{R}/build/film/hd/{slug}-[0-9][0-9][0-9].jpg'))); print('film',slug,len(sizes),'frames',sum(sizes)//1024,'KB',flush=True)
if 'textures' in want:
    for a in ('button-cap','cap-band','waves'): copy(a,'textures/'+a)
    shutil.copyfile(R+'/../docs/brand/logo/final/karlisle-white.svg',S+'karlisle-white.svg'); shutil.copyfile(D+'icon.svg',R+'/../src/app/icon.svg')
