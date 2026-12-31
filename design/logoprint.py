"""The logo options printed on real things, rendered with Blender.   python logoprint.py <scale%> <samples> a b c d e
Run logooptions.py first. Pictures go to build/r-print-<letter>.png
SET=lettering prints the new lettering from logotype.py instead."""
import sys
from bottle import *
import bottle
bottle.SH.update(json.load(open(f'{R}/build/logo-{os.environ.get("SET","options")}.json')))
PAPER='#efece4'; BLACK='#1d1a18'
def face(k,part,x,z,w,h,y,col=INK): return mark(f'{k}-{part}',(x,z),w,h,y,col)
def bag(k):
    w,h,d=1.42,1.86,.60; y=-d/2-.0035; o=[solid(body(w,d,.006,0,h,.004,.004,.004,.004),paperm(BLACK,60,.10)),face(k,'main',0,1.0,.74,.60,y,'#f3f1ec')]
    for s_ in (-1,1):
        yy=s_*(d/2-.02); o.append(tubec([(-.27,yy,h-.03),(-.27,yy,h+.14),(-.20,yy,h+.37),(0,yy,h+.44),(.20,yy,h+.37),(.27,yy,h+.14),(.27,yy,h-.03)],.013,flat(BLACK,.7),6))
    return o
def boxed(k):
    w,h,d=1.08,1.50,1.0; return [solid(body(w,d,.008,0,h,.005,.005,.005,.005),paperm(PAPER,60,.12)),face(k,'main',0,.83,.60,.48,-d/2-.0035)]
def sleeve(k):   # the sample box, wrapped in the pattern
    w,h,d=.616,1.10,.34; y=-d/2; m=paperm(PAPER,60,.10); o=[solid(body(w,d,.004,0,h,.003,.003,.003,.003),m),face(k,'sleeve',0,h/2,w-.006,h-.004,y-.0030)]
    o+=[quad(w+.002,.27,(0,y-.0050,.255),m,(math.pi/2,0,0)),face(k,'name',0,.255,.36,.1,y-.0065)]; return o
def cardp(k): return [solid(body(.80,.012,.004,0,.50,.002,.002,.002,.002),paperm('#f8f6f1',60,.08)),face(k,'wide',0,.25,.50,.13,-.0085)]
def r_print(k):
    scene(1800,1125,.02,.50,'#f5f6f8'); sweep('#dedad2',2.7,1.4); softbox((-5.0,-4.6,4.8),(0,0,1.0),1.7,1.7,600,'#fff9f2',.6); softbox((4.8,-4.4,2.6),(.4,0,1.0),1.1,3.4,120,'#f2f6ff')
    place(bag(k),(-1.22,.55,0),9); place(boxed(k),(.36,.42,0),-7); place(sleeve(k),(1.42,.02,0),-14)
    place(cardp(k),(-.42,-.62,.004),tilt=(math.radians(-14),0,math.radians(5)))
    cam((.10,-15,2.5),(.10,0,.93),112)
if __name__=='__main__':
    for k in names:
        t0=time.time(); r_print(k); s=bpy.context.scene; s.render.filepath=f'{R}/build/r-print-{"" if os.environ.get("SET","options")=="options" else os.environ["SET"]+"-"}{k}.png'; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('DONE',k,round(time.time()-t0,1),'s')
