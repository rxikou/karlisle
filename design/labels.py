"""Six waves for six labels: the Karlisle line, bent into the place or plant behind each perfume.

    python labels.py    writes build/l-<number>-seal.png, the round stamp each label is printed with

 0 Ilocos: sand dunes          1 Elemi: bark around drops of resin    2 Ylang Sunrise: petals opening like a sunrise
 3 Burgos St.: slanting rain   4 Dalayap: the veins of a leaf         5 Saresa: a cluster of berries
Sizes are in bottle units, the same as bottle.py: seen from the front the label is a 0.54 square, like the square glass it sits on.
"""
import numpy as np, os
from PIL import Image
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')
RAD,HALF,Z0,TALL=.4325,.674,.160,.54      # bottle radius, half the label's angle, foot and height of the label
W,H=3000,2779
SEAL=(0.,.545,.112)                      # x, z and radius of the round stamp
INKS=('#6f4120','#a3761a','#c4512f','#364a6b','#58722a','#8c182c')   # one deep ink for each perfume
smooth=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def lines(f,width,seed,spread=.55):
    """turns a field into irregular ridges, about `width` apart; 1 on a ridge, 0 between"""
    r=np.random.default_rng(seed); lo,hi=float(f.min())-width,float(f.max())+width; n=int((hi-lo)/width)+2
    e=np.concatenate([[0],np.cumsum(r.uniform(1-spread,1+spread,n))]); e=lo+(hi-lo)*e/e[-1]
    return .5-.5*np.cos(2*np.pi*np.interp(f,e,np.arange(n+1)))
def field(i,x,z,k=1.):
    """x, z measured from the middle of the pattern; k makes the lines finer"""
    s=np.sin
    if i==0:   # dunes: long low ridges, wider towards the front
        f=z+.050*s(5.2*x+.6)+.022*s(11*x+9*z+2)+.010*s(23*x-14*z); return lines(np.sign(f)*np.abs(f+.6)**1.25,.036*k,3)
    if i==1:   # bark: upright lines that part around drops
        f=x+.014*s(9*z+4*x)+.006*s(21*z+1)
        for a,b,g in ((-.030,.020,.056),(.105,-.085,.036),(.30,.09,.050),(-.30,-.09,.052),(-.150,.13,.036),(.17,.17,.036)):
            u,v=x-a,z-b; f=f-1.02*u*np.exp(-(u/g)**2-(v/(g*1.55))**2)
        return lines(f,.030*k,11)
    if i==2:   # petals: rays from a low sun, swaying as they open
        u,v=x,z+.215; r=np.hypot(u,v); t=np.arctan2(u,v); f=t+.10*s(16*r+2.2*s(3*t))+.05*s(34*r+5*t); return lines(f,.150*k,5)
    if i==3:   # rain: slanting, nearly straight, never even
        f=x*.90+z*.43+.010*s(13*z-5*x)+.005*s(31*z+2); return lines(f,.027*k,21,.75)
    if i==4:   # leaf: veins rising from a soft middle line
        a=np.sqrt(x*x+.0005); f=z-.78*a+.95*a*a+.007*s(24*x+9*z); return lines(f,.034*k,8,.45)*smooth(np.abs(x-.012*s(9*z))/.011)
    # berries: uneven rings around each fruit, meeting between them
    c=((-.050,-.045,.098),(.088,.055,.078),(-.062,.118,.068),(.075,-.120,.070),(.200,-.040,.070),(-.190,.040,.080),(.050,.185,.062),(-.180,-.130,.080),(-.02,-.215,.075),(.200,.170,.080),(.330,.060,.080),(.300,-.150,.085),(-.330,-.040,.085),(-.320,.160,.085),(-.170,.220,.070),(-.310,-.220,.08),(.170,-.240,.075),(.44,-.05,.08),(-.46,.06,.08))
    d=[]
    for n,(a,b,g) in enumerate(c):
        u,v=x-a,z-b; t=np.arctan2(v,u); r=np.hypot(u,v)/g; d.append(r*(1+np.clip(r,0,1)*(.15*s(2*t+n*2.1)+.09*s(3*t+n*1.3)))+.10*s(t+n*1.9)*np.clip(r,0,1))
    near=-.10*np.log(np.exp(-np.stack(d)/.10).sum(0)); return lines(near+.04*s(19*x+3)*s(17*z),.36*k,4,.40)
def save(a,n): Image.fromarray((np.clip(a,0,1)*65535).astype(np.uint16)).save(os.path.join(B,n))
if __name__=='__main__':
    os.makedirs(B,exist_ok=True); a=(np.arange(W)+.5)/W*2*HALF-HALF; X,Z=np.meshgrid(a*RAD,Z0+TALL*(1-(np.arange(H)+.5)/H)); XF=np.meshgrid(RAD*np.sin(a),np.arange(H))[0]
    for i in range(6):
        x,z,r=SEAL; p=field(i,(XF-x)*.165/r,(Z-z)*.165/r); px=TALL/H; d=np.hypot(XF-x,Z-z); g=np.hypot(*np.gradient(p))+1e-6
        save(np.clip((p-.42)/g+.5,0,1)*np.clip((r-d)/px+.5,0,1),f'l-{i}-seal.png')
    save(np.zeros((8,8)),'l-plain.png'); print('ok')
