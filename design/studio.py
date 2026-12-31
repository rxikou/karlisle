"""The plain studio set: one bottle, one paper background, no props. Four shots of each perfume, for the photo gallery.

    python studio.py <scale%> <samples> <perfume>-<letter>...      pictures go to build/x-<perfume>-<letter>.png

    e  straight from the front      f  window light, with a long shadow      g  cap off      h  low sun from behind, through the perfume
    w  very wide, with room for words      k  cap off, nearly square      all-e  the six in one line
"""
from real import *
KEYS=('ilocos','elemi','ylang','burgos','dalayap','saresa')
def paper(wall=4,r=1.8): return sweep('#f3f0ea',wall,r)
def bottle(i,on=True): return handled(rbottle(i,on),3+i,45,1.15)
def match(p,flat):
    """sets the white balance so the paper is the website's own paper colour. flat: the top corners are plain background"""
    a=np.asarray(Image.open(p).convert('RGB')).astype('f4'); h,w,_=a.shape; k=h//14; L=a.mean(-1); hi=np.percentile(L,82)
    bg=np.concatenate([a[:k,:k].reshape(-1,3),a[:k,-k:].reshape(-1,3)]).mean(0) if flat else np.median(a[L>hi],0)
    a=a*(np.array([243,241,236],'f4')/bg); a=np.where(a>240,240+15*(1-np.exp(-(a-240)/15)),a); Image.fromarray(np.clip(a+.5,0,255).astype('u1')).save(p)
def s_e(i):
    scene(1600,2000,-.06,.42,'#ffffff'); paper(5,2.4); dark(3.0); softbox((-4.4,-4.0,4.8),(0,0,.9),2.0,2.0,620,'#fffaf3',.6); softbox((-2.5,-3.3,1.2),(0,0,1.0),.30,3.2,34); softbox((3.3,-3.2,1.5),(0,0,1.0),.55,3.4,62,'#fbfaf8')
    area((0,2.2,5.2),(0,4.6,1.2),4,1.2,170,'#fffaf3'); card((1.25,.55,.7),(0,0,.7),.22,2.6,'#000000'); card((-1.25,.55,.7),(0,0,.7),.22,2.6,'#000000')
    place(bottle(i),(0,0,0),0); cam((0,-14,1.75),(0,0,.745),186,11,(0,-.43,.7))
def s_f(i):
    scene(2400,1600,-.02,.46,'#fbfaf8'); paper(1.35,.6); at=(-5.0,-5.2,3.7); area(at,(0,.2,.8),.6,.6,860,'#fff4e6'); softbox((3,-6,3),(0,0,1),4,4,80,'#f7f6f6'); softbox((-2.4,-3.6,1.7),(0,0,1.5),.26,2.4,16); card((2.0,-2.5,1.0),(0,0,1),.5,4,'#ffffff'); window(at,(.35,.2,1.0),3.7,12,.24,(1.0,-4.7),.07); dark(3.2,5,-6.5,.3)
    place(bottle(i),(-.42,0,0),4); cam((.32,-10,1.6),(.06,0,.86),112,10,(-.4,-.43,.7))
def s_g(i):
    scene(2400,1600,-.22,.40,'#fdfcfa'); paper(4,2); dark(3.6,5,-6.5,.2); softbox((-4.2,-3.2,4.4),(0,0,1.0),1.6,1.6,520,'#fff9f1',.6); softbox((-2.7,-3.4,1.3),(0,0,1.0),.26,2.8,22); softbox((3.8,-2.6,2.0),(0,0,1.0),.6,3.0,74,'#fbfaf8')
    place(bottle(i,False),(-.50,0,0),6); place(capalone(),(.88,-.32,0),24); cam((.30,-10,2.35),(.14,0,.56),112,8,(-.45,-.40,.8))
def s_h(i):
    scene(1600,2000,-.12,.30,'#f8f7f5'); paper(10,3); dark(3.2); area((-2.6,5.2,3.5),(0,0,.5),1.0,1.0,1500,'#fff0dd'); softbox((-2.4,-5.5,3.2),(0,0,.7),2.4,2.4,230,'#ffffff',.6); softbox((3.0,-3.2,1.4),(0,0,1.0),.4,3.0,40,'#fbfaf8'); card((1.2,.5,.7),(0,0,.7),.2,2.4,'#000000')
    place(bottle(i),(0,0,0),-6); cam((.5,-10,3.0),(.16,-.35,.46),134,8,(0,-.43,.6))
def s_k(i):
    """cap off, nearly square"""
    s_g(i); s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=1600,1728; s.camera.data.lens=121
def s_w(i):
    """very wide, with an empty wall on the left for words"""
    scene(2800,1200,-.02,.46,'#fbfaf8'); paper(1.35,.6); dark(3.2,5,-6.5,.3); at=(-5.0,-5.2,3.7); area(at,(-.4,.2,.8),.6,.6,900,'#fff4e6'); softbox((3,-6,3),(0,0,1),4,4,90,'#f7f6f6'); softbox((-2.4,-3.6,1.7),(0,0,1.5),.26,2.4,16); card((2.0,-2.5,1.0),(0,0,1),.5,4,'#ffffff'); window(at,(-.5,.2,1.0),5.2,12,.24,(.95,-4.7),.07)
    place(bottle(i),(0,0,0),4); cam((-.15,-10,1.6),(-.26,0,.72),78,10,(0,-.43,.7))
def s_all():
    scene(2880,1440,-.10,.42,'#ffffff'); paper(7,3); dark(9,5,-9); softbox((-7.5,-6.5,6.6),(0,0,.8),3.2,3.2,2100,'#fffaf3',.6); softbox((6.5,-6,2.4),(0,0,1.0),1.4,4,200,'#fbfaf8'); area((0,3,6),(0,6.5,1.4),9,1.5,420,'#fffaf3')
    for i in range(6): place(bottle(i),((i-2.5)*1.42,0,0),0)
    cam((0,-40,4.6),(0,0,.66),158)
if __name__=='__main__':
    for a in names:
        k,_,l=a.partition('-'); t0=time.time(); s_all() if k=='all' else globals()['s_'+l](KEYS.index(k)); s=bpy.context.scene; p=f'{R}/build/x-{a}{"" if os.environ.get("FINAL") else "-p"}.png'; s.render.filepath=p; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); develop(p,1,.006,.05,.03); match(p,l=='e'); print('DONE',a,round(time.time()-t0,1),'s',flush=True)
