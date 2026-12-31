"""Cuts real leaves, petals, fruit and skin out of photos, so the pictures are made with the real thing.

    python photos.py     fills design/assets/aratilis/ and design/assets/plants/ (not kept in git)

The photos are from iNaturalist, and the cut lime from rawpixel. All were released as CC0: free for any use, no credit needed.
"""
import os, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','aratilis'); os.makedirs(D,exist_ok=True)
PHOTOS=dict(leaves='180227401/original.jpeg',berry='395045864/original.jpg',backs='59414701/original.jpeg',flower='261607611/original.jpeg')
def photo(n):
    p=f'{D}/{n}-photo.jpg'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(urllib.request.Request('https://inaturalist-open-data.s3.amazonaws.com/photos/'+PHOTOS[n],headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read())
    return np.asarray(Image.open(p).convert('RGB')).astype('f4')/255
def poly(shape,pts): m=Image.new('L',(shape[1],shape[0])); ImageDraw.Draw(m).polygon([tuple(p) for p in pts],fill=1); return np.asarray(m)>0
def biggest(m):
    m=nd.binary_opening(m,iterations=1); l,n=nd.label(m); m=l==1+np.argmax(nd.sum(m,l,range(1,n+1))); return nd.binary_fill_holes(m)
def cut(name,a,m,foot,tip,w=1600,pad=.12,wide=.62):
    """turn the piece so it runs from left (foot) to right (tip), and save it with a clear background"""
    f,t=np.array(foot,float),np.array(tip,float); d=t-f; L=np.hypot(*d); d/=L; n=np.array([-d[1],d[0]]); h=int(w*wide); s=L*(1+2*pad)/w
    X,Y=np.meshgrid(np.arange(w)*s-L*pad,(np.arange(h)-h/2)*s); px=f[0]+X*d[0]+Y*n[0]; py=f[1]+X*d[1]+Y*n[1]
    _,(iy,ix)=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=2),return_indices=True); b=a[iy,ix]                 # colours spread past the edge, so no dark rim
    c=np.stack([nd.map_coordinates(b[...,k],[py,px],order=1,mode='nearest') for k in range(3)]+[np.clip((nd.map_coordinates(nd.gaussian_filter(m.astype('f4'),.7),[py,px],order=1)-.35)/.3,0,1)],-1)
    Image.fromarray((np.clip(c,0,1)*255).astype('u1'),'RGBA').save(f'{D}/{name}.png'); print(name,c.shape,'covers',round(float(c[...,3].mean()),2))
def leaves():
    a=photo('leaves'); g=a[...,1]; r=a[...,0]; o=np.array([640,560]); lit=a.max(-1)>.13
    edge=[(120,322),(200,312),(262,322),(350,333),(430,350),(520,374),(600,396),(692,416)]
    low=poly(g.shape,np.array(edge+[(760,425),(850,455),(930,500),(1010,575),(1130,665),(1000,710),(500,690),(200,625),(120,520),(20,480),(20,400),(70,330)])+o)
    up=poly(g.shape,np.array([(168,112),(235,106),(300,114),(352,118),(400,112),(480,96),(560,76),(640,54),(760,42),(830,30),(900,24),(1100,50),(1260,115),(1200,200),(1080,320),(900,395),(692,414)]+edge[-2:0:-1][:-1]+[(250,300),(248,262),(190,255),(165,200)])+o)
    cut('leaf-1',a,biggest(low&lit&(g>r*1.02)),np.array((140,500))+o,np.array((1106,668))+o); cut('leaf-2',a,biggest(up&lit&(g>r*1.12)),np.array((252,264))+o,np.array((1246,122))+o)
def backs():
    a=photo('backs'); r,g,b=a[...,0],a[...,1],a[...,2]; m=(r>b*1.02)&(g<r*1.035)&(a.mean(-1)>.40); cut('leaf-3',a,biggest(nd.binary_closing(m,iterations=3)&poly(m.shape,[(1098,1046),(1180,1038),(1400,1046),(1520,1090),(1620,1160),(1720,1270),(1792,1356),(1700,1372),(1450,1362),(1250,1306),(1130,1256),(1088,1185),(1090,1160),(1112,1120)])),(1092,1170),(1780,1357))
def petal():
    a=photo('flower'); v=a.min(-1); m=(v>.36)&(a[...,2]>a[...,1]*.93)&poly(v.shape,[(985,950),(1060,950),(1090,1015),(1165,1100),(1205,1200),(1195,1330),(1110,1412),(1020,1482),(880,1482),(765,1330),(672,1220),(672,1110),(800,1035),(900,975)]); cut('petal',a,biggest(m),(1012,955),(945,1475),900,.06,1.1)
def skin(n=1024):
    """a patch of real skin without its light and shade, that repeats without a seam"""
    a=photo('berry'); s=1370/900; x0,y0,q=int(330+300*s),int(380+375*s),int(330*s); p=a[y0:y0+q,x0:x0+q]; k=q/12
    b=lambda x,k:np.stack([nd.gaussian_filter(x[...,i],k,mode='reflect') for i in range(3)],-1); d=p-b(p,k*.5); d/=np.sqrt(b(d*d,k*2))+.004; d=np.clip(d,-3,3.5)
    def over(x,sh):                                                      # hide the seam under a copy moved by half
        u=np.abs(np.linspace(-1,1,q)); e=np.clip((1-u)/.4,0,1); W=(np.minimum(e[:,None],e[None]))[...,None]; W=W*W*(3-2*W); return (x*W+np.roll(x,sh,(0,1))*(1-W))/np.sqrt(W**2+(1-W)**2)
    d=over(d,(q//2,q//2)); d=d.mean(-1,keepdims=True)*.75+d*.25; Image.fromarray((np.clip(.5+d*.13,0,1)*255).astype('u1')).resize((n,n),Image.LANCZOS).save(f'{D}/skin.png'); print('skin',q)
# ---------- ylang-ylang, tobacco and lime ----------
D2=os.path.join(os.path.dirname(D),'plants'); os.makedirs(D2,exist_ok=True); INAT='https://inaturalist-open-data.s3.amazonaws.com/photos/'
MORE=dict(ylang=INAT+'468270219/original.jpeg',ylangin=INAT+'52749694/original.jpeg',ylangleaf=INAT+'587718911/original.jpg',ylangback=INAT+'587718928/original.jpg',tobacco1=INAT+'177487895/original.jpg',tobacco2=INAT+'63308223/original.jpeg',limeleaf=INAT+'582876218/original.jpg',
    lime='https://images.rawpixel.com/editor_1024/cHJpdmF0ZS9zdGF0aWMvaW1hZ2Uvd2Vic2l0ZS8yMDIyLTA0L2xyL3B4ODE5NDIzLWltYWdlLWt3dnV5MnN5LmpwZw.jpg')
def more(n):
    p=f'{D2}/{n}-photo.jpg'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(MORE[n],headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read())
    return np.asarray(Image.open(p).convert('RGB')).astype('f4')/255
def smooth(pts,n=400):
    """an even, smooth line through a few points, and its length"""
    p=np.array(pts,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; k=np.linspace(0,t[-1],n)
    if len(p)>2:
        from scipy.interpolate import PchipInterpolator as I; q=I(t,p)(k)
    else: q=np.stack([np.interp(k,t,p[:,i]) for i in (0,1)],-1)
    q=np.stack([nd.gaussian_filter1d(q[:,i],n*.03,mode='nearest') for i in (0,1)],-1); q[0],q[-1]=p[0],p[-1]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; k=np.linspace(0,s[-1],n); return np.stack([np.interp(k,s,q[:,i]) for i in (0,1)],-1),s[-1]
def spread(a,ok):
    """fill what must not be seen with the colours next to it"""
    _,(iy,ix)=nd.distance_transform_edt(~ok,return_indices=True); b=a[iy,ix]; g=np.stack([nd.gaussian_filter(b[...,k],7) for k in range(3)],-1); e=np.clip(nd.distance_transform_edt(~ok)/8,0,1)[...,None]; return b*(1-e)+g*e
def straight(name,a,shape,path,w=1600,pad=.12,wide=.62,hide=None,twin=None,shift=0,colour=None):
    """cut along a curved middle line, so the piece comes out straight from foot (left) to tip (right).
    hide: area covered by something else, filled from around it. twin: area filled with the mirrored other half ('up', 'down' or an outline)"""
    c,L=smooth(path); n=len(c); d=np.gradient(c,axis=0); d/=np.hypot(d[:,0],d[:,1])[:,None]; h=int(w*wide); s=L*(1+2*pad)/w; u=np.arange(w)*s-L*pad; v=(np.arange(h)-h/2)*s; k=np.clip(u/L,0,1)*(n-1); at=lambda q:np.stack([np.interp(k,np.arange(n),q[:,i]) for i in (0,1)],-1)
    C_,T=at(c),at(d); T/=np.hypot(T[:,0],T[:,1])[:,None]; C_=C_+T*(np.minimum(u,0)+np.maximum(u-L,0))[:,None]; N=np.stack([-T[:,1],T[:,0]],-1); px=C_[None,:,0]+v[:,None]*N[None,:,0]; py=C_[None,:,1]+v[:,None]*N[None,:,1]
    ok=nd.binary_erosion(shape,iterations=2)
    if hide is not None: ok&=~nd.binary_dilation(hide,iterations=3)
    x0,x1,y0,y1=[int(np.clip(q,0,m)) for q,m in ((px.min()-9,a.shape[1]),(px.max()+9,a.shape[1]),(py.min()-9,a.shape[0]),(py.max()+9,a.shape[0]))]; sub=(slice(y0,y1),slice(x0,x1)); b=spread(a[sub],ok[sub]); g=lambda z,o=1:nd.map_coordinates(z,[py-y0,px-x0],order=o,mode='nearest')
    rgb=np.stack([g(b[...,i]) for i in range(3)],-1); al=np.clip((g(nd.gaussian_filter(shape[sub].astype('f4'),.7))-.35)/.3,0,1)*((px>=0)&(px<a.shape[1]-1)&(py>=0)&(py<a.shape[0]-1))
    l,k=nd.label(al>.02); al=al*(l==1+np.argmax(nd.sum(al,l,range(1,k+1))))
    if twin is not None:
        fl=np.roll(rgb[::-1],shift,1); fa=np.roll(al[::-1],shift,1)
        if isinstance(twin,str): y=np.arange(h)-h/2; e=np.clip((-y if twin=='up' else y)/(h*.012)-.6,0,1)[:,None]*np.ones(w); al=al*(1-e)+fa*e
        else: e=nd.gaussian_filter(g(twin[sub].astype('f4')),5); e=np.clip(e*2.2,0,1); near=nd.gaussian_filter((nd.binary_dilation(e>.02,iterations=40)&(e<.02)&(al>.9)).astype('f4'),1); q=lambda z:(z*near[...,None]).sum((0,1))/near.sum(); fl=fl*(q(rgb)/q(fl))
        rgb=rgb*(1-e[...,None])+fl*e[...,None]
    if colour: rgb=colour(rgb,al)
    Image.fromarray((np.clip(np.dstack([rgb,al]),0,1)*255).astype('u1'),'RGBA').save(f'{D2}/{name}.png'); print(name,'length',round(L),'covers',round(float(al.mean()),2))
def trim(m,keep=None,soft=3,inner=2,rag=0,seed=1):
    """a smooth outline without slivers of background; rag makes it uneven like a dry leaf"""
    if keep is not None: m=biggest(nd.binary_closing(m&keep,iterations=3))
    if keep is not None: m=biggest(nd.binary_opening(m,iterations=6))
    d=nd.gaussian_filter(m.astype('f4'),soft); e=nd.distance_transform_edt(d>.5)
    if rag: q=np.random.default_rng(seed); z=sum(k*(lambda n:n/n.std())(nd.gaussian_filter(q.normal(size=m.shape).astype('f4'),w)) for w,k in ((22,.5),(7,.35),(2.5,.18))); return biggest(e>inner+rag*(1+z))
    return e>inner
def ylangs():
    a=more('ylang'); yel=(a[...,0]>a[...,1]*.90)&(a[...,0]>a[...,2]*1.12)&(a.mean(-1)>.38); S=lambda p:poly(a.shape[:2],p); Y=lambda p:trim(S(p),yel|S([(630,725),(765,725),(790,930),(600,930)]))          # the base of the first petal is dark
    straight('ylang-1',a,Y([(645,735),(640,800),(628,860),(605,915),(598,960),(600,1010),(618,1070),(640,1125),(648,1200),(648,1290),(640,1380),(636,1480),(620,1545),(602,1600),(589,1635),(594,1660),(620,1684),(650,1699),(672,1665),(690,1630),(700,1570),(701,1500),(712,1430),(722,1360),(733,1290),(748,1220),(758,1160),(774,1105),(790,1050),(798,990),(797,940),(785,890),(770,840),(758,790),(752,735)]),[(698,738),(698,950),(700,1150),(682,1400),(662,1550),(640,1690)],1400,.08,.34)
    straight('ylang-2',a,Y([(752,745),(790,700),(840,718),(900,748),(960,785),(1005,835),(1060,895),(1110,955),(1165,1005),(1230,1060),(1290,1125),(1345,1195),(1390,1260),(1422,1335),(1436,1420),(1440,1500),(1428,1570),(1395,1625),(1345,1660),(1290,1678),(1255,1668),(1243,1645),(1290,1652),(1330,1640),(1360,1600),(1390,1540),(1402,1470),(1396,1400),(1372,1330),(1330,1268),(1280,1215),(1215,1155),(1150,1105),(1085,1050),(1030,1008),(975,985),(925,930),(870,870),(815,820),(775,785)]),[(770,735),(880,810),(1000,920),(1120,1020),(1240,1115),(1340,1230),(1405,1350),(1422,1480),(1395,1580),(1330,1652),(1252,1658)],1500,.08,.26,hide=S([(1340,1260),(1400,1330),(1408,1450),(1396,1450),(1370,1340)]))
    straight('ylang-3',a,Y([(655,700),(600,708),(530,745),(470,800),(415,870),(375,945),(345,1020),(305,1085),(265,1150),(243,1215),(240,1265),(248,1320),(250,1390),(240,1450),(215,1500),(180,1522),(155,1508),(148,1478),(143,1520),(165,1548),(200,1561),(235,1548),(265,1510),(295,1455),(312,1390),(322,1310),(332,1230),(345,1140),(362,1070),(400,1005),(440,965),(462,925),(490,880),(545,830),(600,790),(640,760)]),[(650,725),(560,780),(450,890),(390,980),(320,1100),(285,1220),(284,1340),(268,1440),(225,1520),(185,1545),(146,1500)],1400,.08,.28,hide=S([(310,1130),(350,1100),(345,1200),(330,1200)]))
    a=more('ylangin'); bright=a[...,0]>a[...,2]*1.6; S=lambda p:poly(a.shape[:2],p)
    straight('ylang-in',a,trim(S([(1000,525),(1030,490),(1060,452),(1120,418),(1200,390),(1300,371),(1400,363),(1480,365),(1560,382),(1625,425),(1668,470),(1690,500),(1655,520),(1600,530),(1500,545),(1400,562),(1370,570),(1300,595),(1200,625),(1120,632),(1060,626),(1015,606)]),bright|S([(1355,480),(1560,350),(1720,420),(1720,560),(1500,560),(1385,566)])),[(1005,565),(1150,520),(1350,470),(1550,455),(1685,498)],1300,.08,.44,hide=S([(1355,500),(1390,488),(1500,485),(1565,455),(1580,430),(1570,385),(1600,370),(1720,470),(1700,600),(1500,600),(1395,575)]))
    a=more('ylangleaf'); S=lambda p:poly(a.shape[:2],p)
    straight('ylang-leaf',a,trim(S([(563,672),(620,674),(668,705),(710,755),(742,820),(778,890),(800,960),(815,1020),(820,1060),(812,1130),(805,1200),(786,1280),(762,1360),(725,1430),(680,1490),(630,1522),(590,1530),(530,1527),(490,1505),(450,1470),(415,1435),(395,1390),(380,1330),(371,1200),(377,1100),(388,1040),(402,940),(420,860),(440,800),(470,740),(510,692),(540,675)]),None,5,5),[(525,1528),(548,1420),(575,1290),(590,1160),(592,1030),(585,900),(577,770),(572,674)],1600,.10,.66,twin=S([(330,1230),(400,1230),(470,1205),(515,1215),(545,1265),(520,1330),(460,1385),(420,1450),(380,1470),(330,1440)]),shift=26)
    a=more('ylangback'); S=lambda p:poly(a.shape[:2],p)
    straight('ylang-back',a,trim(S([(672,578),(683,640),(688,700),(705,760),(735,830),(765,895),(778,960),(795,1020),(802,1080),(812,1150),(822,1220),(820,1300),(805,1370),(798,1440),(785,1500),(755,1560),(710,1610),(665,1640),(630,1655),(618,1668),(560,1640),(480,1500),(480,1200),(520,900),(620,680)]),(a[...,1]>a[...,0]*.90)&(a[...,1]>a[...,2]*1.12)),[(616,1672),(600,1580),(590,1450),(586,1330),(588,1210),(602,1060),(622,930),(640,810),(658,690),(672,580)],1600,.10,.66,twin='up',shift=34)
def tobaccos():
    H=lambda c:np.array([int(c[i:i+2],16)/255 for i in (1,3,5)])
    def cured(cols,seed):
        """dry the green leaf: brown and gold in patches, veins and folds kept from the photo"""
        def f(c,al):
            q=np.random.default_rng(seed); L=c.mean(-1); m=al>.5; L=np.where(m,L,L[m].mean()); hp=L-nd.gaussian_filter(L,45); fine=L-nd.gaussian_filter(L,9); hp/=hp[m].std(); fine/=fine[m].std(); big=nd.gaussian_filter(q.normal(size=L.shape),110); big/=big.std(); mid=nd.gaussian_filter(q.normal(size=L.shape),24); mid/=mid.std(); edge=np.exp(-nd.distance_transform_edt(m)/60)
            k=np.clip(.50+.10*np.clip(hp,-2.6,2.6)+.035*np.clip(fine,-3,3)+.13*big+.05*mid-.18*edge,0,1); e=np.linspace(0,1,len(cols)); C_=np.array([H(x) for x in cols]); return np.stack([np.interp(k,e,C_[:,i]) for i in range(3)],-1)
        return f
    a=more('tobacco1'); S=poly(a.shape[:2],[(510,1120),(528,1095),(565,1070),(620,1050),(680,1010),(720,975),(760,955),(800,905),(830,860),(900,842),(960,830),(1040,832),(1120,832),(1165,820),(1230,830),(1330,845),(1420,870),(1500,895),(1580,925),(1660,960),(1750,995),(1810,1040),(1860,1085),(1920,1130),(1975,1160),(2005,1177),(1975,1168),(1930,1172),(1850,1245),(1790,1280),(1700,1318),(1600,1345),(1500,1380),(1400,1385),(1340,1420),(1290,1440),(1240,1430),(1180,1418),(1110,1452),(1060,1455),(1000,1440),(900,1445),(800,1455),(700,1450),(610,1445),(588,1400),(585,1368),(575,1350),(548,1345),(560,1290),(568,1215),(540,1180),(518,1150)]); S=trim(S,(a[...,1]>a[...,2]*1.25)&(a.mean(-1)>.20),2,2,2,4); p=[(575,1352),(800,1318),(1100,1268),(1400,1222),(1700,1192),(2000,1174)]
    b=more('tobacco2'); T=poly(b.shape[:2],[(520,722),(560,705),(640,700),(740,712),(768,760),(820,800),(862,850),(905,900),(945,955),(975,1010),(985,1070),(978,1150),(965,1215),(955,1255),(930,1310),(905,1370),(880,1430),(840,1490),(790,1525),(740,1555),(700,1562),(680,1590),(655,1590),(620,1575),(570,1545),(520,1530),(470,1490),(440,1440),(400,1380),(365,1330),(345,1260),(342,1190),(335,1110),(335,1040),(350,985),(370,935),(400,890),(440,850),(480,800),(505,760)]); T=trim(T,None,8,3,4,7); t=[(638,700),(648,850),(655,1000),(660,1150),(662,1300),(662,1450),(664,1590)]
    gold=('#2e160a','#5a3115','#8a5224','#b17a3a','#d6ab68','#ecd3a0'); brown=('#1c0d07','#3d1f10','#65391b','#8c5628','#b98c50','#d9b98a'); dark=('#120806','#28130b','#442413','#613719','#8c6236','#b8905c')
    for n,c,s_ in ((1,gold,3),(2,brown,8)): straight(f'tobacco-{n}',a,S,p,1900,.08,.56,colour=cured(c,s_))
    for n,c,s_ in ((3,brown,5),(4,dark,6)): straight(f'tobacco-{n}',b,T,t,1700,.08,.82,colour=cured(c,s_))
def limes():
    a=more('limeleaf'); S0=lambda p:poly(a.shape[:2],p); S=lambda p:trim(S0(p),None,3,5); g=lambda c,al:np.clip(c,0,1)**.80
    straight('lime-leaf-1',a,S([(1093,790),(1085,740),(1078,690),(1082,610),(1100,550),(1118,505),(1150,455),(1195,400),(1240,335),(1285,290),(1310,260),(1360,222),(1400,193),(1450,178),(1500,150),(1560,122),(1620,102),(1700,80),(1780,65),(1850,52),(1920,40),(1965,24),(1978,32),(1950,65),(1925,110),(1880,175),(1830,230),(1780,300),(1725,370),(1670,430),(1610,500),(1560,550),(1500,600),(1430,665),(1370,710),(1310,750),(1250,785),(1170,806),(1115,802)]),[(1098,788),(1250,650),(1450,480),(1650,325),(1820,175),(1972,28)],1600,.10,.56,hide=S0([(1060,560),(1100,640),(1150,640),(1155,690),(1115,740),(1060,760)]),colour=g)
    straight('lime-leaf-2',a,S([(930,940),(945,890),(938,820),(915,750),(880,670),(840,610),(790,555),(720,490),(650,435),(610,420),(560,375),(500,340),(430,318),(350,285),(280,262),(200,240),(130,234),(70,240),(30,262),(12,300),(8,345),(22,410),(60,470),(110,530),(170,600),(230,660),(300,720),(360,790),(430,845),(500,885),(580,935),(660,965),(740,982),(800,990),(870,982),(925,968)]),[(930,945),(780,845),(600,725),(420,600),(230,465),(12,320)],1600,.10,.62,colour=g)
    a=more('lime'); h,w=a.shape[:2]; m=biggest(a.min(-1)<.80)&poly((h,w),[(0,0),(516,0),(516,h),(0,h)]); n=1400; cx,cy,rx,ry=262.,368.,234.,228.; t=np.linspace(0,2*np.pi,721)[:-1]; R=np.array([next((r for r in np.arange(1.03,.90,-.002) if m[int(np.clip(cy+ry*r*np.sin(q),0,h-1)),int(np.clip(cx+rx*r*np.cos(q),0,w-1))]),.95) for q in t]); R=np.minimum(nd.gaussian_filter1d(R,5,mode='wrap'),1.0)*.99                        # follow the uneven outline of the real slice
    y,x=np.mgrid[0:n,0:n]; X,Y=(x+.5)/n*2-1,(y+.5)/n*2-1; r=np.hypot(X,Y); q=np.mod(np.arctan2(Y,X),2*np.pi); k=np.interp(q,np.r_[t,2*np.pi],np.r_[R,R[0]])*np.minimum(r,1.0)/.985; k=np.where(r>.985,np.interp(q,np.r_[t,2*np.pi],np.r_[R,R[0]]),k); px,py=cx+rx*k*np.cos(q),cy+ry*k*np.sin(q); c=np.stack([nd.map_coordinates(a[...,i],[py,px],order=3,mode='nearest') for i in range(3)],-1); L=c.mean(-1); c=np.clip(c+(L-nd.gaussian_filter(L,3))[...,None]*.7,0,1)
    Image.fromarray((c*255).astype('u1')).save(f'{D2}/lime-cut.png'); hp=L-nd.gaussian_filter(L,14); hp/=hp.std(); Image.fromarray((np.clip(.5+hp*.14,0,1)*255).astype('u1')).save(f'{D2}/lime-cut-h.png')
    p=a[240:520,640:920]; s=len(p); b=lambda z,k:np.stack([nd.gaussian_filter(z[...,i],k,mode='reflect') for i in range(3)],-1); d=p-b(p,9); d/=np.sqrt(b(d*d,30))+.004; u=np.abs(np.linspace(-1,1,s)); e=np.clip((1-u)/.4,0,1); W=np.minimum(e[:,None],e[None])[...,None]; W=W*W*(3-2*W); d=d.mean(-1,keepdims=True); d/=d.std(); d=(d*W+np.roll(d,(s//2,s//2),(0,1))*(1-W))/np.sqrt(W**2+(1-W)**2); Image.fromarray((np.clip(.5+np.clip(d[...,0],-3,3.5)*.15,0,1)*255).astype('u1')).resize((1024,1024),Image.LANCZOS).save(f'{D2}/lime-skin.png'); print('lime cut and skin')
if __name__=='__main__':
    todo=sys.argv[1:] or ['leaves','backs','petal','skin','ylangs','tobaccos','limes']
    for n in todo: globals()[n]()
