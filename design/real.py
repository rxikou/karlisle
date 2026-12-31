"""The realistic version of the perfume scenes: real leaves, petals and skin cut from photos, small flaws, window light and a camera finish.

    python assets.py; python photos.py               once: downloads the scans and photos
    python real.py <scale%> <samples> <shot>...      pictures go to build/x-<shot>.png
"""
from scenes import *
import scenes
P=A+'aratilis/'
def pic(n): return next(d+n+'.png' for d in (P,A+'plants/') if os.path.exists(d+n+'.png'))
# ---------- real plant parts ----------
def out(t): return next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL')
def over(t,base,layer,k):
    """lighten and darken a colour with a grey picture"""
    x=node(t,'ShaderNodeMix',data_type='RGBA',blend_type='LINEAR_LIGHT'); x.inputs[0].default_value=k; t.links.new(base,x.inputs[6]); t.links.new(layer,x.inputs[7]); return x.outputs[2]
_pm={}
def photom(n,mul=(1,1,1),gam=1.,sat=1.,back=None,through=.3,rough=.6,sheen=.12,bumpy=.35,dist=.010,light=(1.1,1.05,.6)):
    """material from a cut-out photo: see-through around the edge, lets light through, paler underneath"""
    if n in _pm: return _pm[n]
    m,t,o=mat(n); l=t.links; i=tnode(t,load(pic(n))); c=tint(t,i.outputs[0],mul,gam,sat)
    if back: g=node(t,'ShaderNodeNewGeometry'); x=node(t,'ShaderNodeMix',data_type='RGBA'); l.new(g.outputs['Backfacing'],x.inputs[0]); l.new(c,x.inputs[6]); l.new(tint(t,i.outputs[0],back,.55,.35),x.inputs[7]); c=x.outputs[2]
    b=node(t,'ShaderNodeBsdfPrincipled'); l.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Specular IOR Level'].default_value=.35; bump(t,i.outputs[0],bumpy,dist,b.inputs['Normal'])
    tr=node(t,'ShaderNodeBsdfTranslucent'); l.new(tint(t,i.outputs[0],light,gam*.8,sat*1.15),tr.inputs[0]); x=node(t,'ShaderNodeMixShader'); x.inputs[0].default_value=through; l.new(b.outputs[0],x.inputs[1]); l.new(tr.outputs[0],x.inputs[2])
    z=node(t,'ShaderNodeBsdfTransparent'); y=node(t,'ShaderNodeMixShader'); l.new(i.outputs[1],y.inputs[0]); l.new(z.outputs[0],y.inputs[1]); l.new(x.outputs[0],y.inputs[2]); l.new(y.outputs[0],o.inputs[0]); _pm[n]=m; return m
_al={}
def cutout(n,L,m,bend=.4,fold=.2,wave=.03,quilt=.012,seed=1,twist=0,mirror=False,pad=.12,nx=170,sidecurl=0.,curl=0.,sway=0.,fat=1.):
    """a flat cut-out photo turned into a real, bent leaf or petal; its foot is at the origin and it points along +x"""
    if n not in _al: im=Image.open(pic(n)); g=im.convert('L').resize((nx*2,int(nx*2*im.height/im.width))); _al[n]=(np.asarray(im.split()[3].resize((nx,int(nx*im.height/im.width)))).astype('f4')/255,np.asarray(g).astype('f4')/255)
    a,g=_al[n]; h,w=a.shape; T_,S=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h),indexing='ij'); W=L*(1+2*pad); H=W*h/w; X=T_*W-L*pad; Y=(.5-S)*H*fat; u=X/L
    q=np.asarray(Image.fromarray((g*255).astype('u1')).resize((w,h),Image.BILINEAR)).astype('f4')/255; a2=a.T; v=np.abs(Y)/(H*fat*.3); k=np.array([a[min(h-1,y0):min(h-1,y0)+3].max(0) for y0 in range(h)])   # noqa
    P2=np.stack([X,Y],-1)/L; Z=fold*np.abs(Y)**1.25*L**-.25+wave*L*(wob(P2,6,seed)*np.clip(v,0,1)+.45*wob(P2,17,seed+3)*np.clip(v,0,1)**1.5)+quilt*L*(q.T-.5)+sidecurl*v**3*L*.1
    c=twist*np.clip(u,0,1); Y,Z=Y*np.cos(c)-Z*np.sin(c),Y*np.sin(c)+Z*np.cos(c); e=bend*np.clip(u,-.12,1.1); s=np.where(np.abs(e)<1e-4,u,np.sin(e)/np.where(np.abs(bend)<1e-6,1,bend)); d=np.where(np.abs(bend)<1e-6,0,(1-np.cos(e))/(bend or 1)); XX=(s+0)*L+Z*np.sin(e); ZZ=-d*L+Z*np.cos(e)
    if curl or sway:                                                                  # bends more and more towards the tip, and wanders sideways
        t_=np.linspace(-.3,1.3,900); th=bend*t_+curl*np.clip(t_,0,2)**3; h_=t_[1]-t_[0]; cx,cz=np.cumsum(np.cos(th))*h_,-np.cumsum(np.sin(th))*h_; j=np.argmin(np.abs(t_)); cx-=cx[j]; cz-=cz[j]; e=np.interp(u,t_,th); XX=L*np.interp(u,t_,cx)+Z*np.sin(e); ZZ=L*np.interp(u,t_,cz)+Z*np.cos(e); Y=Y+sway*L*np.clip(u,0,2)**2
    big=np.asarray(Image.fromarray((a*255).astype('u1')).resize((w,h))).T>0; big=np.maximum.reduce([np.roll(big,(i,j),(0,1)) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2)]); uv=np.stack([T_,1-S],-1).reshape(-1,2)
    if mirror: Y=-Y
    o=grid(XX,Y,ZZ,m,uv,keep=big,name='leaf')
    n_=np.zeros(len(o.data.polygons)*3,'f4'); o.data.polygons.foreach_get('normal',n_)
    if n_[2::3].sum()<0: o.data.flip_normals()                                       # the photographed side faces up
    return o
def leafA(n=1): return photom(f'leaf-{n}',(.98,1.0,.70),.88,1.12,back=(.80,.95,.62)) if n<3 else photom('leaf-3',(.93,1.0,.80),1.05,1.3,through=.22,light=(1,1,.55))
STEM=None
def stemm(): m,t,b=flesh('#8a8a52',.2,(1,.8,.3),.02,.7,0); mottle(t,b,('#6f6a3c','#8f9156','#a8a56c'),7,.3,.7); bump(t,noise(t,60,4),.4,.006,b.inputs['Normal']); return m
def rope(pts,r0,r1,m,res=6,order=4):
    cu=bpy.data.curves.new('rope','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=res; cu.use_fill_caps=True; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=min(order,len(pts))
    for i,(c,p) in enumerate(zip(sp.points,pts)): c.co=(*p,1); c.radius=r0+(r1-r0)*i/(len(pts)-1)
    cu.materials.append(m); return add('rope',cu)
def sprig(pts,size,seed,n=6,r=.022,kinds=(1,1,2,1,3,1),lift=.04):
    """a twig lying on the table with its leaves on both sides"""
    q=np.random.default_rng(seed); st=stemm(); hair=simple(Base_Color=C('#d5d5b0'),Roughness=.9); u=np.linspace(0,1,len(pts)); p=np.array(pts,float); f=lambda t:np.array([np.interp(t,u,p[:,i]) for i in range(3)]); dense=[f(t) for t in np.linspace(0,1,24)]; o=[rope(dense,r,r*.45,st),fuzz(dense,r*.9,1300,.035,hair,q)]
    for i in range(n):
        t=.10+.88*i/(n-1); c=f(t); d=f(min(1,t+.02))-f(max(0,t-.02)); a=math.atan2(d[1],d[0]); side=1 if i%2 else -1; last=i==n-1; b=a+(0 if last else side*rad(q.uniform(38,62))); L=size*(.72+.5*math.sin(math.pi*min(1,.25+t*.7)))*q.uniform(.9,1.08); k=kinds[i%len(kinds)]
        g=np.array([math.cos(b),math.sin(b),0]); e=c+g*size*.085+np.array([0,0,.02]); o.append(rope([c,c+g*size*.045+np.array([0,0,.018]),e],r*.62,r*.5,st)); l_=cutout(f'leaf-{k}',L,leafA(k),q.uniform(.15,.55),q.uniform(.10,.26),q.uniform(.02,.035),.012,seed*7+i,q.uniform(-.3,.3),bool(side>0)^(k==3)); l_.location=e; l_.rotation_euler=(rad(q.uniform(-14,14)),-rad(q.uniform(2,11)),b); o.append(l_)
    return o
# ---------- aratilis ----------
def realskin(cols,seed=0,old=.0):
    """soft red skin: real grain from a photo, uneven ripeness, pale flecks, small scars; every berry gets its own shade"""
    m,t,o=mat('skin'); l=t.links; b=bsdf(t,o,Roughness=.42,Subsurface_Weight=.22,Subsurface_Scale=.035,Coat_Weight=.08,Coat_Roughness=.30,Specular_IOR_Level=.36,Sheen_Weight=.03,Sheen_Roughness=.5); b.inputs['Subsurface Radius'].default_value=(1,.22,.12); inf=node(t,'ShaderNodeObjectInfo'); tc=node(t,'ShaderNodeTexCoord'); ad=node(t,'ShaderNodeVectorMath',operation='ADD'); l.new(tc.outputs['Object'],ad.inputs[0])
    sc=node(t,'ShaderNodeVectorMath',operation='SCALE'); sc.inputs[0].default_value=(17.3,9.1,23.7); l.new(inf.outputs['Random'],sc.inputs['Scale']); l.new(sc.outputs[0],ad.inputs[1]); V=ad.outputs[0]
    def ns(s,d=5,r=.5): q=node(t,'ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=r; l.new(V,q.inputs['Vector']); return q.outputs[0]
    def mix(f,x,c): q=node(t,'ShaderNodeMix',data_type='RGBA'); l.new(f,q.inputs[0]); l.new(x,q.inputs[6]); q.inputs[7].default_value=C(c); return q.outputs[2]
    r=node(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.30; e[0].color=C(cols[0]); e[1].position=.72; e[1].color=C(cols[2]); z=e.new(.5); z.color=C(cols[1])
    sp=node(t,'ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); s1=node(t,'ShaderNodeMath',operation='MULTIPLY_ADD'); l.new(sp.outputs[2],s1.inputs[0]); s1.inputs[1].default_value=-.13; l.new(ns(1.1,4),s1.inputs[2]); l.new(s1.outputs[0],r.inputs[0])       # paler towards the stalk
    h=node(t,'ShaderNodeHueSaturation'); l.new(r.outputs[0],h.inputs['Color']); l.new(ramp(t,inf.outputs['Random'],.488,.512),h.inputs['Hue']); w=node(t,'ShaderNodeMath',operation='FRACT'); w2=node(t,'ShaderNodeMath',operation='MULTIPLY'); w2.inputs[1].default_value=7.31; l.new(inf.outputs['Random'],w2.inputs[0]); l.new(w2.outputs[0],w.inputs[0]); l.new(ramp(t,w.outputs[0],.74,1.06),h.inputs['Value'])
    mp=node(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.95,)*3; l.new(V,mp.inputs[0]); i=node(t,'ShaderNodeTexImage'); i.image=load(P+'skin.png',True); i.projection='BOX'; i.projection_blend=.4; l.new(mp.outputs[0],i.inputs[0]); c=over(t,h.outputs[0],i.outputs[0],.17)
    vo=node(t,'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=9; l.new(V,vo.inputs['Vector']); c=mix(ramp(t,vo.outputs['Distance'],.42,0,.035,.085),c,'#e9b79a')                                                      # pale pores
    sv=ns(3.1,9,.72); c=mix(ramp(t,sv,0,.60,.70,.735),c,'#8d6a4a'); br=ns(1.7,3); c=mix(ramp(t,br,0,.35,.62,.78),c,cols[3]); l.new(c,b.inputs['Base Color'])                                                             # scars and soft bruises
    q=node(t,'ShaderNodeMath',operation='ADD'); l.new(ramp(t,ns(5,6,.6),.32,.56,.3,.7),q.inputs[0]); l.new(ramp(t,sv,0,.25,.65,.70),q.inputs[1]); l.new(q.outputs[0],b.inputs['Roughness'])
    k=bump(t,i.outputs[0],.16,.010,b.inputs['Normal']); k2=node(t,'ShaderNodeBump'); k2.inputs['Strength'].default_value=.22; k2.inputs['Distance'].default_value=.05; l.new(ns(4.5,3),k2.inputs['Height']); l.new(k2.outputs[0],k.inputs['Normal']); return m
S_RED=('#941726','#b02430','#c13c3c','#74101f'); S_DEEP=('#7c1222','#971a2a','#ae2c34','#5c0c1a'); S_ROSE=('#aa2230','#bd3539','#ca4f49','#861c2a'); S_BLUSH=('#b43c33','#c65c40','#d08950','#93352b'); S_GREEN=('#55801f','#719a30','#94ad4c','#4b6a22')
def calyx(seed):
    """the dry, hairy star that stays between the stalk and the fruit"""
    q=np.random.default_rng(seed); m,t,b=flesh('#6a6249',.1,(1,.8,.4),.02,.85,0); mottle(t,b,('#4c4434','#6f6950','#8d8a66'),5,.3,.7); hair=simple(Base_Color=C('#c4bea4'),Roughness=.9); o=[]; a0=q.uniform(0,6.28)
    for i in range(5):
        a=a0+i*2*math.pi/5+q.uniform(-.16,.16); L=q.uniform(.55,.95); up=q.uniform(-.1,.45); g=[]
        for v in np.linspace(0,1,12): th=.06+L*v; k=1.02+.05*math.sin(v*3)+up*max(0,v-.45)**1.6*1.5; s=q.normal(0,.008); g.append((k*math.sin(th)*math.cos(a+s+.25*up*v),k*math.sin(th)*math.sin(a+s+.25*up*v),-k*math.cos(th)*.94))
        r_=rope(g,.085,.020,m,3); r_.scale=(1,1,1); o+=[r_,fuzz(g,.045,520,.055,hair,q)]
    o.append(blob(.13,seed,m,.15,4,0,3,(1,1,.5))); o[-1].location=(0,0,-.955); return o
def berries2(spots,seed=1,stalk=.34):
    """whole aratilis, no two alike. spots: (x, y, z, size)"""
    q=np.random.default_rng(seed); V,F=ico(5); d=np.hypot(V[:,0],V[:,1]); kinds=[(S_RED,.34),(S_DEEP,.22),(S_ROSE,.24),(S_BLUSH,.13),(S_GREEN,.07)]; M=[realskin(c,i) for i,(c,_) in enumerate(kinds)]; base=[[] for _ in kinds]
    for k in range(5):
        for j in range(4 if k<3 else 2):
            sq=q.uniform(.90,1.0) if k<4 else 1.05; n=k*10+j+seed; w=1+.022*wob(V,1.9,n)+.007*wob(V,5,n+1)+.0025*wob(V,13,n+2); W=V*w[:,None]*np.array([1,q.uniform(.96,1.0),sq]); W[:,2]+=np.where(V[:,2]>0,-.06*np.exp(-(d/.24)**2),.08*np.exp(-(d/.18)**2))
            e=Vector(q.normal(size=3)).normalized(); c=V@np.array(e); W-=np.array(e)*(.05*np.clip((c-.90)/.1,0,1)**1.5)[:,None]; o=npmesh('berry',W,F,M[k]); base[k].append((o.data,sq)); bpy.data.objects.remove(o)                # one side pressed a little flat
    X,Y,Z=tipmesh(); cr,t,b=flesh('#2a2018',.1,rough=.85,coat=0); mottle(t,b,('#1c1511','#3a2c1e','#5a4a32'),12,.3,.7); bump(t,noise(t,40,5),.8,.02,b.inputs['Normal']); st=stemm(); hair=simple(Base_Color=C('#cfcaa6'),Roughness=.9); tips=[]
    for j in range(4): tip=grid(X*(1+.12*wob(np.stack([X,Y],-1),14,j)),Y*(1+.12*wob(np.stack([X,Y],-1),14,j+9)),Z*(1+.35*wob(np.stack([X,Y],-1),22,j+4)),cr,name='tip'); tips.append(tip.data); bpy.data.objects.remove(tip)
    halo,t,b=flesh('#a4743c',.1,rough=.6,coat=0); hal=blob(.185,3,halo,.14,6,0,3,(1,1,.12)); hald=hal.data; bpy.data.objects.remove(hal); res=[]
    for x,y,z,r in spots:
        k=int(q.choice(5,p=[p for _,p in kinds])); me,sq=base[k][q.integers(len(base[k]))]; g=.80 if k==4 else 1; r*=g; z*=g; e=add('b',None); e.location=(x,y,z-r*.02); t=q.uniform(.6,2.4); a=q.uniform(0,6.28); has=q.uniform()<stalk and 1.1<t<2.05; e.rotation_euler=(0,t,a); e.scale=(r,r,r)
        o=add('berry',me); o.parent=e; o.rotation_euler=(0,0,q.uniform(0,6.28))
        for dd,zz in ((tips[q.integers(4)],.905*sq),(hald,.935*sq)): o=add('tip',dd); o.parent=e; o.location=(0,0,zz); o.rotation_euler=(0,0,q.uniform(0,6.28))
        if has:
            L=q.uniform(1.7,3.0); w=q.uniform(-.8,.8); g=[(w*v*v*.9,.35*w*math.sin(2*v),-.94*sq-L*v) for v in np.linspace(0,1,12)]
            for c in [rope(g,.072,.055,st,4),fuzz(g,.052,900,.10,hair,q)]+calyx(int(q.integers(1e6))): c.parent=e
        res.append(e)
    return res
def fib(n,q,jit=.35):
    i=np.arange(n)+.5; z=1-2*i/n; a=math.pi*(1+5**.5)*i; r=np.sqrt(1-z*z); P_=np.stack([r*np.cos(a),r*np.sin(a),z],-1)+q.normal(0,jit*2/math.sqrt(n),(n,3)); return P_/np.linalg.norm(P_,axis=1)[:,None]
_pu=[]
def pulpms():
    if not _pu:
        def one(cols,sss,rough,coat): m,t,b=flesh(cols[1],sss,(1,.62,.30),.05,rough,coat); b.inputs['Coat Roughness'].default_value=.06; mottle(t,b,cols,7,.3,.7); return m
        _pu.extend([one(('#b9823c','#d9a95e','#ebc583'),.85,.16,1.),one(('#cb9748','#e0b468','#edcc8c'),.78,.24,.7),one(('#dcb469','#ebcb88','#f4dfac'),.78,.22,.8)])
    return _pu
def opened(x,y,r,seed,flat_=False,turn=None,z=0.):
    """an aratilis torn open: ridged wet pulp packed with thousands of tiny seeds, in curling pieces of skin"""
    q=np.random.default_rng(seed); V,F=ico(6); base,sa,sb=pulpms(); sq=np.array([1.38,1.16,.40]) if flat_ else np.array([.93,.89,.98])
    def shape(U):
        ph=np.arctan2(U[:,1],U[:,0]); side=np.hypot(U[:,0],U[:,1]); rid=np.abs(np.cos(5*ph+1.1*U[:,2]+.5*wob(U,2,seed+7)))**.6; k=.84+.21*side*rid+.05*wob(U,2.6,seed)+.022*wob(U,9,seed+1)
        if flat_: k=k+.20*wob(U,2.4,seed+5)+.10*wob(U,5.5,seed+6)
        k=k-.30*np.clip((wob(U,2.4,seed+21)-.75)/.7,0,1)+.03*wob(U,5,seed+31); return U*k[:,None]*r*sq                                             # a bite where some pulp is missing
    W=shape(V); e=add('open',None); npmesh('pulp',W*.985,F,base).parent=e; n=6000; U=fib(n,q); U=U[U[:,2]>-.55]; B_=shape(U); s1,s2=ico(1); k=np.random.default_rng(seed+1).uniform(size=len(U))
    for lo,hi,m in ((0,.55,sa),(.55,.93,sb),(.93,1,base)):
        it=[]
        for u,p in zip(U[(k>=lo)&(k<hi)],B_[(k>=lo)&(k<hi)]): s=r*.0225*q.uniform(.65,1.25); nrm=u/sq; nrm/=np.linalg.norm(nrm); it.append((p+nrm*s*q.uniform(-1.05,.12),spin(q),(s*1.2,s*.95,s*.9)))
        swarm(s1,s2,it,m,'seeds').parent=e
    sk=realskin(S_RED if seed%2 else S_ROSE,seed); ph=np.arctan2(V[:,1],V[:,0]); n_=3+seed%2; saw=np.abs((((ph+.6*wob(V,1.3,seed+2))*n_/(2*math.pi))%1)*2-1); top=-.42+.85*saw**.8+.10*wob(V,6,seed+3)+.05*wob(V,17,seed+4); keep=V[:,2]<top; fl=np.clip((V[:,2]+.42)/.9,0,1)*np.clip(saw,0,1)
    S=V*(1.035+.03*wob(V,3,seed+5)+.02*wob(V,8,seed+6))[:,None]*r*(np.array([1.50,1.30,.44]) if flat_ else np.array([1.0,.97,1.02])); out_=V.copy(); out_[:,2]*=.2; S+=out_*(fl**1.4*r*(.30 if flat_ else .55))[:,None]; S[:,2]-=fl**2*r*(.05 if flat_ else .22)
    p=npmesh('skin',S,F[keep[F].all(1)],sk); inn,t,b=flesh('#d98f72',.4,(1,.4,.25),.03,.30,.5); mottle(t,b,('#c56a55','#dc9a78','#ecc59a'),6,.3,.7); p.data.materials.append(inn); so=p.modifiers.new('s','SOLIDIFY'); so.thickness=r*.055; so.offset=1; so.use_rim=True; so.material_offset=0; so.material_offset_rim=1; so.use_quality_normals=True; p.parent=e
    ii=npmesh('inside',S*.992,F[keep[F].all(1)],inn); ii.parent=e
    e.location=(x,y,z+r*(.34 if flat_ else .88)); e.rotation_euler=(0,0,q.uniform(0,6.28)) if flat_ else (q.uniform(.35,.8),q.uniform(-.25,.25),q.uniform(-.6,.6) if turn is None else turn)
    it=[]
    for _ in range(420): a=q.uniform(0,6.28); d=r*(1.05+abs(q.normal(0,.55))); it.append(((x+d*math.cos(a),y+d*math.sin(a),z+r*.02),spin(q),(r*.030,r*.024,r*.022)))
    swarm(s1,s2,it,sb,'loose'); return e
def clear(spots):
    """leave out berries that would push through a leaf or petal"""
    bpy.context.view_layer.update(); W=[]
    for o in bpy.data.objects:
        if o.name.startswith('leaf') and o.visible_camera: v=np.zeros(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); W.append((v@M[:3,:3].T+M[:3,3])[::3])
    W=np.concatenate(W); return [p for p in spots if np.min(np.linalg.norm(W-np.array(p[:3]),axis=1))>p[3]*.93]
def flower2(x,y,z,s=.30,tilt=(0,0,0),seed=1):
    """a white aratilis flower made from a photographed petal"""
    q=np.random.default_rng(seed); m=photom('petal',(1.10,1.10,1.07),.9,.5,through=.42,rough=.55,sheen=.05,bumpy=.25,dist=.006,light=(1.05,1.05,1.0)); e=add('flower',None); gr,t,b=flesh('#8c9a4a',.3,(1,.9,.3),.02,.6,0); ye,t,b=flesh('#e0a83a',.3,(1,.7,.2),.02,.7,0); fil=simple(Base_Color=C('#e9e2b0'),Roughness=.5,Subsurface_Weight=.3); o=[]
    for i in range(5):
        a=i*2*math.pi/5+q.uniform(-.09,.09); p=cutout('petal',s,m,-q.uniform(.1,.5),q.uniform(.1,.5),q.uniform(.03,.06),.01,seed*5+i,q.uniform(-.25,.25),bool(q.integers(2)),.06,90); p.location=(s*.07*math.cos(a),s*.07*math.sin(a),.01+.004*i); p.rotation_euler=(q.uniform(-.12,.12),-rad(q.uniform(8,26)),a); o.append(p)
        g=[(s*v*.98*math.cos(a+.63),s*v*.98*math.sin(a+.63),-.015+.10*s*v*v) for v in np.linspace(.05,1,7)]; o.append(rope(g,.020,.003,gr,3))
    o.append(blob(s*.115,seed,gr,.08,4,.02,4,(1,1,1.05))); o[-1].location=(0,0,s*.12); V,F=ico(2)
    for i in range(44): a=q.uniform(0,6.28); d=s*q.uniform(.17,.34); h=s*q.uniform(.16,.32); g=[(s*.09*math.cos(a),s*.09*math.sin(a),.02),(d*.7*math.cos(a),d*.7*math.sin(a),h*.75),(d*math.cos(a),d*math.sin(a),h)]; o+=[rope(g,.0024,.0018,fil,2,3),npmesh('an',V*np.array([1.5,.8,.8])*s*.021,F,ye,at=g[-1])]; o[-1].rotation_euler=tuple(q.uniform(0,6.28,3))
    for p in o: p.parent=e
    e.location=(x,y,z); e.rotation_euler=[rad(a) for a in tilt]; return e
BROWN=(('#a0642c',.30),('#bd8342',.40),('#84501f',.2),('#d6a867',.5)); WHITE=(('#fbfaf7',.05),('#ffffff',.22),('#f6f3ee',.0),('#ffffff',.6))
def sugar2(spots,seed,n,z=0.,cols=BROWN,mu=-5.5,big=.0080,lumps=1.,rough=.32,ground=None):
    """moist brown sugar: very small uneven crystals, some stuck together in lumps. spots: (x, y, spread, height)"""
    q=np.random.default_rng(seed); V=np.array([(a,b,c) for a in (-1,1) for b in (-1,1) for c in (-1,1)],float); F=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); ms=[]
    for c,tr in cols: m,t,b=flesh(c,.4,(1,.6,.3) if cols is BROWN else (1,1,1),.02,rough,.15); b.inputs['Transmission Weight'].default_value=tr; b.inputs['IOR'].default_value=1.5; ms.append(m)
    pts=[]
    for x,y,r,h in spots:
        H=lambda d,a:h*np.clip(1-d/r,0,1)**1.3*(1+.35*np.sin(3*a+x*9)+.2*np.sin(7*a+y*5))
        for _ in range(n): d=abs(q.normal(0,.46))*r; a=q.uniform(0,6.28); pts.append((x+d*math.cos(a),y+d*math.sin(a),z+float(H(d,a))+.004*q.uniform(.4,1.6),1))
        for _ in range(11):
            d=abs(q.normal(0,.6))*r; a=q.uniform(0,6.28); cx,cy,cz=x+d*math.cos(a),y+d*math.sin(a),float(H(d,a)); s=q.uniform(.012,.034)
            for _ in range(int(lumps*150*(s/.03)**2)): u=q.normal(size=3); u/=np.linalg.norm(u); pts.append((cx+u[0]*s,cy+u[1]*s,z+cz+s*.7+u[2]*s*.8,1))
        X,Y=np.meshgrid(np.linspace(x-r,x+r,110),np.linspace(y-r,y+r,110)); D=np.hypot(X-x,Y-y); grid(X,Y,z+H(D,np.arctan2(Y-y,X-x))-.004-.02*(D>r*.95)+(np.array([ground(a,b) for a,b in zip(X.ravel(),Y.ravel())]).reshape(X.shape) if ground else 0),ms[0],keep=D<r)
    k=q.uniform(size=len(pts)); pts=np.array(pts)
    if ground: pts[:,2]+=[ground(a,b) for a,b in pts[:,:2]]
    for lo,hi,m in ((0,.42,ms[0]),(.42,.76,ms[1]),(.76,.9,ms[2]),(.9,1,ms[3])): swarm(V,F,[(p[:3],spin(q),float(np.clip(q.lognormal(mu,.36 if cols is BROWN else .48),.0020,big))*q.uniform(.6,1.25,3)) for p in pts[(k>=lo)&(k<hi)]],m,'sugar').data.shade_flat()
def crumbs(n,seed,x0,x1,y0,y1):
    """the little things that are always on a real table"""
    q=np.random.default_rng(seed); V,F=ico(1)
    for c,k,s in (('#6b4a2a',.35,.0045),('#d9c19a',.4,.0035),('#4f5a30',.25,.0055)): swarm(V,F,[((q.uniform(x0,x1),q.uniform(y0,y1),s*.4),spin(q),s*q.uniform(.3,1.2,3)) for _ in range(int(n*k))],simple(Base_Color=C(c),Roughness=.8),'crumb')
# ---------- a bottle that has been handled ----------
def handled(objs,seed=1,dust=420,deep=1.):
    """faint finger marks on the glass and cap, and a little dust"""
    for o in objs:
        m=o.data.materials[0] if getattr(o.data,'materials',None) and len(o.data.materials) else None
        if not m: continue
        t=m.node_tree
        if o.name.startswith('liquid'):
            for n in t.nodes:
                if n.type=='VOLUME_ABSORPTION': n.inputs['Density'].default_value*=deep
        if m.name.startswith('rg') and o.name.startswith('glass'):
            g=next(n for n in t.nodes if n.type=='BSDF_GLASS'); a=ramp(t,noise(t,3.2,3),0,1,.56,.70); w=node(t,'ShaderNodeTexWave'); w.inputs['Scale'].default_value=26; w.inputs['Distortion'].default_value=5; tc=node(t,'ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],w.inputs['Vector']); x=node(t,'ShaderNodeMath',operation='MULTIPLY'); t.links.new(a,x.inputs[0]); t.links.new(ramp(t,w.outputs[1],.015,.075),x.inputs[1]); t.links.new(x.outputs[0],g.inputs['Roughness'])
        elif m.name.startswith('metal'):
            b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); old=b.inputs['Roughness'].links; 
            if old: s=old[0].from_socket; x=node(t,'ShaderNodeMath',operation='ADD'); t.links.new(s,x.inputs[0]); t.links.new(ramp(t,noise(t,4,6),-.05,.16,.42,.68),x.inputs[1]); t.links.new(x.outputs[0],b.inputs['Roughness'])
    q=np.random.default_rng(seed); V,F=ico(1); it=[]; H=2*RC+.03+CAP
    for _ in range(dust):
        a=q.uniform(-math.pi,math.pi); z=q.uniform(.05,H-.05); s=float(np.clip(q.lognormal(-6.75,.45),.0006,.0032))
        if 2*RC-.05<z<2*RC+.05: continue
        if labels.Z0-.02<z<labels.Z0+labels.TALL+.02 and abs(a)<labels.HALF+.03: continue                              # never on the lettering
        r=RC+(.0006 if z<2*RC else -.004); it.append(((r*math.sin(a),-r*math.cos(a),z),spin(q),s*q.uniform(.5,1.3,3)))
    return objs+[swarm(V,F,it,simple(Base_Color=C('#efe9dc'),Roughness=.95),'dust')]
# ---------- room ----------
def room(w,h,exp=0.,wall=3.4,fill=.55,turn=0,mul=(1,1,1)):
    """a table and wall of real plaster by a window, with the shadow of leaves"""
    _pm.clear(); _pu.clear(); outdoors(w,h,exp); sky('photo_studio_loft_hall',turn,fill); m=scan('beige_wall_001',.55,(1.04*mul[0],1.0*mul[1],.93*mul[2]),.62,.85,1.0,1.0,.35); o=[quad(16,16,(0,0,0),m),quad(16,16,(0,wall,0),m,(math.pi/2,0,0))] if wall else [quad(16,16,(0,0,0),m)]; return o
def leafshade(at,to,seed,n=9,size=1.5,k=.35,spread=1.3,shift=(0,0)):
    """branches outside the window: only their shadow is seen"""
    q=np.random.default_rng(seed); at,to=Vector(at),Vector(to); d=(at-to); c=to+d*k; sx=Vector((0,0,1)).cross(d).normalized(); sy=d.cross(sx).normalized()
    for _ in range(n):
        o=cutout('leaf-1',size*q.uniform(.7,1.1),leafA(1),.2,.1,.02,.0,int(q.integers(999)),0,bool(q.integers(2)),nx=60); o.location=c+sx*(shift[0]+q.normal(0,spread))+sy*(shift[1]+q.normal(0,spread*.7)); o.rotation_euler=(d.to_track_quat('Z','Y').to_matrix().to_4x4()@Euler((q.uniform(-.5,.5),q.uniform(-.5,.5),q.uniform(-.9,.9))).to_matrix().to_4x4()).to_euler(); o.visible_camera=o.visible_glossy=o.visible_transmission=False
# ---------- camera finish ----------
def develop(p,seed=1,grain=.012,glow=.10,vig=.10):
    """what a lens and sensor add: a little glow, soft corners, colour fringe and grain"""
    from PIL import ImageFilter
    im=Image.open(p).convert('RGB'); w,h=im.size; k=w/2400; a=np.asarray(im).astype('f4')/255; blur=lambda x,r:np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(r))).astype('f4')/255
    hi=np.clip((a-.72)/.28,0,1); L=a.mean(-1,keepdims=True); a=L+(a-L)*1.13; a=np.clip(a,0,1); a=a+(a*a*(3-2*a)-a)*.30; a=np.clip(a*1.035,0,1); a=1-(1-a)*(1-glow*(.6*blur(hi,14*k)+.6*blur(hi,60*k))); Y,X=np.mgrid[0:h,0:w]; d=((X/w-.5)**2+(Y/h-.5)**2*(h/w)**2); a*=(1-vig*np.clip(d*3.2,0,1)**1.4)[...,None]
    for c,s in ((0,1.00045),(2,.99955)): ch=Image.fromarray((np.clip(a[...,c],0,1)*255).astype('u1')); W,H=w*s,h*s; n=np.asarray(ch.transform((w,h),Image.AFFINE,(1/s,0,(w-w/s)/2,0,1/s,(h-h/s)/2),Image.BICUBIC)).astype('f4')/255; a[3:-3,3:-3,c]=n[3:-3,3:-3]
    q=np.random.default_rng(seed); g=q.normal(size=(h,w)).astype('f4'); f=np.asarray(Image.fromarray(((g*.12+.5).clip(0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(.75*max(k,.4)))).astype('f4')/255-.5; f/=f.std()+1e-6; col=q.normal(size=(h,w,3)).astype('f4'); L=a.mean(-1); a+=((f*.85)[...,None]+col*.25)*(grain*(1.15-.75*L))[...,None]
    Image.fromarray((np.clip(a,0,1)*255).astype('u1')).save(p)
# ---------- scenes ----------
def leaf_at(n,L,at,rot,seed=1,bend=.35,fold=.18,face=True):
    o=cutout(f'leaf-{n}',L,leafA(n),bend,fold,.03,.012,seed,.12); o.location=at; o.rotation_euler=[rad(a) for a in rot]
    if not face: o.data.flip_normals()
    return o
def x_saresa(k):
    q=np.random.default_rng(5); B_=.100
    if k=='b':
        room(2000,2000,.30,None,.36,150); at=(-5.2,3.6,5.0); area(at,(0,0,.2),.42,.42,2300,'#ffe6c8'); leafshade(at,(-.3,.4,.3),6,12,1.2,.30,1.0,(.3,.2)); softbox((4.5,-3,5),(0,0,0),2.6,2.6,120,'#fff6ec'); [setattr(o,'rotation_euler',(-math.pi/2,0,0)) or setattr(o,'location',(0,-.69,.4325)) for o in handled(rbottle(5),3,deep=1.3)]
        sprig([(-2.6,1.9,.04),(-1.9,1.35,.08),(-1.15,1.05,.05)],1.05,3,6); sprig([(2.6,-1.95,.04),(1.95,-1.45,.08),(1.25,-1.15,.05)],1.05,8,6); leaf_at(3,.95,(1.75,1.72,.05),(4,-6,205),5); leaf_at(1,.95,(-1.85,-1.75,.05),(-4,-6,28),7)
        sm=[(-.98,-.42,.108,0,.4),(1.05,.52,.112,0,-.5),(.36,-1.42,.108,1,0),(-1.42,-1.02,.108,1,0),(1.62,-.18,.10,0,1.2)]; fl=[(-.90,.12,.24),(.62,1.52,.25),(-.55,-1.62,.23)]; [flower2(x,y,.05,s_,(6*(-1)**i,8,40*i),4+i) for i,(x,y,s_) in enumerate(fl)]; su=[(1.50,.98,.36,.05),(-1.62,-.32,.32,.05)]; n=112; box=(.72,1.98); hole=[(0,0,.58),(0,.45,.56),(0,-.45,.58)]+[(x,y,s_*.95) for x,y,s_ in fl]; sq=1.; keep=lambda p:True
    else:
        room(*((1600,2000) if k=='a' else (2400,1600)),.34,3.6,.36,150); at=(-6.0,-1.2,4.8); area(at,(0,0,.3),.42,.42,2300,'#ffe6c8'); leafshade(at,(.3,.4,.5),4,12,1.1,.30,.95,(.2,.35)); softbox((3.4,-3.2,2.6),(0,0,.4),2.4,2.4,95,'#fff6ec'); place(handled(rbottle(5),3,deep=2.0),(0,0,0),{'d':15,'c':-14}.get(k,4))
        sprig([(3.0,1.35,.05),(2.35,1.22,.10),(1.65,1.05,.09),(.95,1.02,.05)],1.0,3,6); sprig([(-2.9,.5,.05),(-2.2,.75,.08),(-1.3,.95,.05)],1.0,8,5); leaf_at(1,1.,(1.60,.46,.22),(-52,-4,176),31,face=False)
        if k!='d': leaf_at(1,1.05,(-1.35,.40,.20),(50,-6,8),12)
        if k=='c': leaf_at(1,.95,(-1.95,-1.55,.05),(10,-6,14),14); leaf_at(3,.9,(2.05,-1.35,.05),(-6,-6,165),15)
        sm=[(.60,-.66,.108,0,.3),(1.03,-.44,.100,0,-.4),(.98,-.98,.108,1,0),(-.62,-.62,.104,1,0),(-1.05,-.40,.10,0,0)]; fl=[(.02,-.98,.21)] if k=='d' else [(-.30,-1.00,.22),(1.45,-.66,.22)] if k=='c' else [(-.34,-.96,.22)]; [flower2(x,y,.06,s_,(20,8,10+60*i),4+i) for i,(x,y,s_) in enumerate(fl)]
        su=[(1.02,-1.44,.42,.07),(-1.28,-1.22,.38,.06)]; n=150; box=(.54,2.15); hole=[(0,0,.44),(0,-.72,.20)]+[(x,y,s_*1.1) for x,y,s_ in fl]; sq=.80; keep=lambda p:not(p[1]<-.35 and abs(p[0])<.28) and not(p[1]<-1.12 and .62<p[0]<1.6)
    if k=='b':                                                                         # from far above the seeds are too small to see, so the pulp itself carries their colour
        for m in pulpms():
            for w in m.node_tree.nodes:
                if w.type=='VALTORGB': [setattr(e,'color',tuple(a**.55*b for a,b in zip(e.color[:3],(1,.97,.88)))+(1,)) for e in w.color_ramp.elements]
                if w.type=='BSDF_PRINCIPLED': w.inputs['Coat Weight'].default_value=.3; w.inputs['Roughness'].default_value=.45
    [opened(x,y,r,i+3,bool(f),t) for i,(x,y,r,f,t) in enumerate(sm)]; av=[(x,y,r*(1.9 if f else 1.45)) for x,y,r,f,_ in sm]+hole; berries2(clear([p for p in ring_of(q,n,*box,B_,avoid=av,squash=sq) if keep(p)]),3); juice([(x,y,r*.8) for x,y,r,*_ in sm],4,-2.4,2.4,-2.2,2.2 if k=='b' else 1.2,h=.006,m=juicem(20)); sugar2(su,2,24000); crumbs(420,9,-1.9,2.2,-1.9,1.9 if k=='b' else .6)
    {'a':lambda:cam((.25,-9.5,2.1),(0,0,.60),122,4.4,(0,-.43,.6)),'b':lambda:cam((0,0,12),(0,0,.2),124,5.6,(0,0,.8)),'c':lambda:cam((-2.6,-6.6,1.15),(.05,0,.60),72,3.2,(-.1,-.43,.6)),'d':lambda:cam((1.5,-4.4,1.0),(.40,-.36,.33),88,2.8,(.50,-.62,.2))}[k]()
# ---------- ylang-ylang ----------
def ylang2(loc,s=1.,seed=1,rot=(0,0,0),droop=1.,stalk=True):
    """a ylang-ylang flower from four photographed petals: long ribbons that curl at the tips"""
    q=np.random.default_rng(seed); e=add('ylang',None); kw=dict(through=.38,rough=.52,sheen=.10,bumpy=.5,dist=.008,light=(1.1,.95,.35)); M={'ylang-1':photom('ylang-1',(1.12,.86,.32),1.,1.05,**kw),'ylang-2':photom('ylang-2',(1.10,.88,.36),1.,1.1,**kw),'ylang-3':photom('ylang-3',(1.10,.90,.34),1.,1.08,**kw),'ylang-in':photom('ylang-in',(1.05,.80,1.6),1.05,.88,**kw)}; ks=['ylang-1','ylang-2','ylang-3','ylang-1','ylang-in','ylang-3']; a0=q.uniform(0,6.28); o=[]
    for i in range(6):
        k=ks[(i+seed)%6]; L=q.uniform(.92,1.18)*(.74 if k=='ylang-in' else 1); a=a0+i*math.pi/3+q.uniform(-.2,.2); p=cutout(k,L,M[k],q.uniform(.35,.95)*droop,q.uniform(.25,.7),q.uniform(.02,.045),.012,seed*10+i,q.uniform(-.7,.7),bool(q.integers(2)),.08,150,curl=q.uniform(.3,1.5)*droop,sway=q.uniform(-.22,.22),fat={'ylang-2':1.65,'ylang-3':1.6}.get(k,1.05)); p.location=(.055*math.cos(a),.055*math.sin(a),.02+.012*(i%2)); p.rotation_euler=(q.uniform(-.25,.25),-rad(q.uniform(20,44)),a); o.append(p)
    h,t,b=flesh('#8d8a35',.3,(1,.8,.2),.02,.65,0); mottle(t,b,('#6b5a24','#8d8a35','#b9b356'),9,.3,.7); bump(t,noise(t,120,3),.7,.01,b.inputs['Normal']); o.append(blob(.066,seed,h,.05,4,.05,4,(1,1,.62))); o[-1].location=(0,0,.058); st=stemm()
    sp=photom('ylang-back',(.80,.95,.45),1.1,1.1,through=.25)
    for i in range(3): a=a0+.5+i*2*math.pi/3; p=cutout('ylang-back',.17,sp,-.6,.5,.03,.01,seed+i,0,False,.10,40); p.location=(.03*math.cos(a),.03*math.sin(a),-.01); p.rotation_euler=(0,rad(12),a); o.append(p)
    if stalk: w=q.uniform(-.3,.3); o.append(rope([(0,0,.02),(.02,w*.05,-.07),(.09,w*.2,-.13),(.24,w*.5,-.16),(.42,w,-.15)],.018,.022,st))
    for p in o: p.parent=e
    e.location=loc; e.rotation_euler=[rad(a) for a in rot]; e.scale=(s,s,s); return e
def yleaf(n,L,at,rot,seed=1,bend=.35,fold=.2):
    m=photom('ylang-leaf',(1.15,1.12,.62),.86,1.15,back=(.85,.95,.6),through=.22,rough=.34,sheen=.0) if n=='ylang-leaf' else photom('ylang-back',(.72,.86,.48),1.25,1.05,through=.3); o=cutout(n,L,m,bend,fold,.03,.012,seed,.1,False,.10); o.location=at; o.rotation_euler=[rad(a) for a in rot]; return o
def salt2(spots,seed,n=42000,z=0.,ground=None): return sugar2(spots,seed,n,z,WHITE,-5.65,.013,.7,.28,ground)
def top_of(o):
    """height of an object's upper side at any point"""
    from mathutils.kdtree import KDTree
    v=np.zeros(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)+np.array(o.location); v=v[v[:,2]>o.location.z]; t=KDTree(len(v)); [t.insert((a,b,0),i) for i,(a,b,_) in enumerate(v)]; t.balance(); return lambda x,y:float(v[t.find((x,y,0))[1],2])
def x_ylang(k):
    if k=='b':
        room(2000,2000,.42,None,.40,150); at=(-5.2,3.6,3.4); area(at,(0,0,.2),.42,.42,2500,'#ffc08e'); leafshade(at,(-.2,.5,.3),9,9,1.3,.30,1.1,(.5,.2)); softbox((4.5,-3,5),(0,0,0),2.6,2.6,150,'#f3dcea'); [setattr(o,'rotation_euler',(-math.pi/2,0,0)) or setattr(o,'location',(0,-.69,.4325)) for o in handled(rbottle(2),4,deep=1.2)]
        for a in (((-1.16,.82,.16),.86,1),((1.18,1.08,.16),.88,2),((-1.22,-1.18,.16),.82,3),((1.02,-1.42,.16),.78,6)): ylang2(*a)
        yleaf('ylang-leaf',1.05,(-1.9,1.75,.05),(3,-6,-30),2); yleaf('ylang-back',1.0,(1.95,-1.95,.05),(3,-6,140),4); yleaf('ylang-leaf',.95,(-1.95,-.25,.05),(-4,-6,-20),6)
        coconut((1.48,-.35,.67),.62,(24,-20,0),2); salt2([(-.82,-.36,.34,.05),(.22,1.62,.36,.05),(.02,-1.40,.36,.045)],2); crumbs(260,9,-1.9,1.9,-1.9,1.9); cam((0,0,12),(0,0,.2),124,5.6,(0,0,.8)); return
    _pm.clear(); outdoors(*((1600,2000) if k=='a' else (2400,1600)),-.08); skyto('alkantstrand_sunrise',{'a':4.6,'c':20,'d':29}[k],.24,mul=(1.22,.82,.58),gam=1.25); sun({'a':184.6,'c':200,'d':209}[k],7,5.6,'#ff8f45',.9); softbox((-2.4,-6,3.4),(0,0,.6),2.4,2.4,290,'#ffd2b4',.4); softbox((3.8,-3.2,2.0),(0,0,.6),1.0,2.6,80,'#e6a9cf')
    st=scan('coast_sand_01',.55,(.80,.70,.66),1.1,.8,.8,.45); sea(-.10); rk=rock((0,.05,-.28),1.0,(1.55,1.15,.52),3,st); place(handled(rbottle(2),4,deep=1.2),(0,0,.005),{'d':-17,'c':-7}.get(k,4))
    ylang2((-1.0,-.46,.30) if k!='d' else (-1.02,-.46,.30),.80 if k!='d' else .66,1,(34,-12,-20 if k!='d' else -48),1.); ylang2((.88,-.62,.20),.62,2,(30,14,10),1.); ylang2((-1.40,.02,.22),.62,7,(24,-20,70),1.)
    coconut((1.30,.42,.30),.66,(38,-16,0),2); coconut((-1.55,.80,.20),.60,(34,24,0),5); salt2([(.22,-.74,.27,.05),(-.34,-.68,.19,.035)],2,32000,0.,top_of(rk))
    if k=='a': cam((.15,-9.5,1.55),(0,0,.64),112,6,(0,-.43,.6))
    if k=='c': cam((-1.5,-7.6,.95),(.10,0,.62),70,4.5,(0,-.43,.6))
    if k=='d': cam((-1.9,-4.0,1.05),(-.42,-.25,.42),78,3.2,(-.6,-.45,.3))
# ---------- lime ----------
_l2={}
def lime2(kind,loc,r=.36,rot=(0,0,0),seed=1):
    """whole, half or slice; the cut face and the peel come from a photo"""
    if kind=='whole':
        o=lime('whole',loc,r,rot,seed)
        for m in o.data.materials:
            if m.name not in _l2:
                _l2[m.name]=1; t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); c=b.inputs['Base Color'].links[0].from_socket; t.links.new(tint(t,c,(.60,.94,.42),1.05,1.12),b.inputs['Base Color'])
        return o
    if kind not in _l2:
        m,t,o=mat('lime'); l=t.links; b=node(t,'ShaderNodeBsdfPrincipled'); i=tnode(t,load(pic('lime-cut'))); c=tint(t,i.outputs[0],(.88,.97,.60),1.35,1.08); l.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.20; b.inputs['Coat Weight'].default_value=.8; b.inputs['Coat Roughness'].default_value=.04; b.inputs['Subsurface Weight'].default_value=.3; b.inputs['Subsurface Scale'].default_value=.05; b.inputs['Subsurface Radius'].default_value=(.8,1,.3); bump(t,tnode(t,load(pic('lime-cut-h'),True)).outputs[0],.55,.018,b.inputs['Normal'])
        tr=node(t,'ShaderNodeBsdfTranslucent'); l.new(tint(t,i.outputs[0],(.95,1,.45),1.25,1.25),tr.inputs[0]); x=node(t,'ShaderNodeMixShader'); x.inputs[0].default_value=.42 if kind=='slice' else .12; l.new(b.outputs[0],x.inputs[1]); l.new(tr.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); _l2[kind]=m
    if 'peel' not in _l2:
        p,t,b=flesh('#5d8a22',.12,(.6,1,.2),.03,.34,.35); mottle(t,b,('#4a761c','#6c9429','#9db23c'),2.2,.3,.75); base=b.inputs['Base Color'].links[0].from_socket; i=tnode(t,load(pic('lime-skin'),True),1.1,True); t.links.new(over(t,base,i.outputs[0],.12),b.inputs['Base Color']); bump(t,i.outputs[0],.5,.016,b.inputs['Normal']); _l2['peel']=p
    if 'h' not in _l2: im=Image.open(pic('lime-cut-h')).convert('L').resize((700,700),Image.LANCZOS); _l2['h']=np.asarray(im).astype(float)[::-1]/255
    m,p=_l2[kind],_l2['peel']; e=add('lime',None); A_,B_=np.meshgrid(np.linspace(0,2*math.pi,361),np.linspace(0,1,150)**.8,indexing='ij'); u,v=B_*np.cos(A_),B_*np.sin(A_); sd=1 if seed%2 else -1; oo=lambda a:1+.016*np.sin(2*a+seed)+.009*np.sin(3*a+seed*2)+.004*np.sin(7*a+seed*3); th=(.075+.012*(seed%3)) if kind=='slice' else 0; H=_l2['h']; hh=lambda U,V:.030*(sample(H,np.clip((U+1)/2,0,.999),np.clip((V+1)/2,0,.999))-.5)*np.clip((.93-B_)/.05,0,1)
    def face(sg):
        U,V=u*sd*sg,v; wg=1+(.25*u if kind=='slice' else 0)                                  # a hand-cut slice is a little thicker on one side
        return grid(u*.985*oo(A_),sg*v*.985*oo(sg*A_),sg*(th*wg+hh(U,V)+.012*np.exp(-((B_-.94)/.04)**2)),m,np.stack([(U+1)/2,(V+1)/2],-1).reshape(-1,2))
    parts=[face(1)]
    if kind=='slice': parts.append(face(-1)); a=A_[:,0]; A2,S=np.meshgrid(a,np.linspace(-1,1,18),indexing='ij'); rr=(.985+.022*np.sqrt(np.clip(1-S**4,0,1)))*oo(A2); parts.append(grid(rr*np.cos(A2),rr*np.sin(A2),S*(th*(1+.25*np.cos(A2)))*1.0,p))
    else: A2,S=np.meshgrid(A_[:,0],np.linspace(0,math.pi/2,80),indexing='ij'); rr=np.cos(S)*(.985+.022*np.clip(S*7,0,1))*oo(A2)*(1+.012*np.sin(5*A2)*np.sin(2*S)); zz=-np.sin(S)*1.02-.11*np.exp(-((math.pi/2-S)/.17)**2); parts.append(grid(rr*np.cos(A2),rr*np.sin(A2),zz,p))
    for x in parts: x.parent=e
    return put(e,loc,rot,r)
def greens2(spots,seed=3):
    st=stemm()
    for i,(x,y,z,s,rx,ry,rz) in enumerate(spots):
        n=1+i%2; m=photom(f'lime-leaf-{n}',(1.25,1.22,.45),.80,1.25,back=(1.0,1.1,.55),through=.28,rough=.30,sheen=0,bumpy=.25,dist=.006,light=(1.1,1.2,.35)); bd=.3+.12*(i%4); o=cutout(f'lime-leaf-{n}',s*1.05,m,bd,.28,.022,.008,seed+i,.15*(i%3-1),bool(i%3),.10); w=rope([(-.13,.0,-.01),(-.06,.004,.004),(.03,0,.004)],.009,.007,st); w.parent=o; put(o,(x,y,z),(rx,ry-(math.degrees(bd/2)-6 if z<.2 else 0),rz),1)
def zest(n,seed,x,y,k=.5):
    """small bits of pulp and drops next to the cut fruit"""
    q=np.random.default_rng(seed); V,F=ico(2); m,t,b=flesh('#c9d873',.5,(.8,1,.3),.03,.1,1.); b.inputs['Transmission Weight'].default_value=.5; swarm(V,F,[((x+q.normal(0,k),y+q.normal(0,k*.6),.008),np.array(Euler((0,0,q.uniform(0,6.28))).to_matrix()),(.030*q.uniform(.5,1.2),.010,.008)) for _ in range(n)],m,'pulp')
def x_dalayap(k):
    _l2.clear(); scenes._lm.clear(); G=(.66,.80,.52)
    if k=='b':
        room(2000,2000,.40,None,.42,150,(1.02,1.05,1.02)); at=(-5.2,3.6,5.0); area(at,(0,0,.2),.42,.42,2400,'#fff3df'); leafshade(at,(-.3,.4,.3),12,10,1.2,.30,1.0,(.4,.1)); softbox((4.5,-3,5),(0,0,0),2.6,2.6,130,'#f2f6ff'); [setattr(o,'rotation_euler',(-math.pi/2,0,0)) or setattr(o,'location',(0,-.69,.4325)) for o in handled(rbottle(4),5)]
        for a in (('whole',(-1.25,.85,.33),.37,(80,20,30),1),('half',(1.12,.72,.40),.40,(-14,10,0),1),('slice',(-1.05,-.25,.05),.38,(3,0,10),2),('slice',(-1.38,-.72,.12),.36,(9,8,50),3),('half',(-.70,-1.38,.40),.39,(12,-10,40),2),('slice',(1.0,-.52,.05),.36,(0,3,80),1),('whole',(1.35,-1.25,.34),.36,(70,60,10),1),('slice',(.38,1.42,.05),.35,(2,2,20),3),('slice',(.30,-1.42,.05),.33,(0,0,60),2)): lime2(*a)
        greens2([(-.95,1.25,.06,.8,0,-6,150),(1.25,1.15,.06,.85,0,-8,40),(1.40,-.15,.05,.7,0,-6,-20),(-1.55,.25,.05,.75,0,-6,200),(-.25,-1.55,.05,.7,0,-5,250),(.85,-1.50,.05,.75,0,-6,300),(-.45,1.5,.05,.62,0,-6,100)]); beads(3,150,((-2.2,2.2),(-2.2,2.2)),.017); zest(26,3,-1.1,-.5,.35); zest(20,4,.9,-.6,.3); cam((0,0,12),(0,0,.2),124,8,(0,0,.8)); return
    room(*((1600,2000) if k=='a' else (2400,1600)),.32,5,.40,150,(.90,1.06,.74) if k=='d' else G); area((-3.0,3.6,3.4),(0,0,.7),.8,.8,560,'#fff4e2'); area((3.2,3.4,2.4),(0,0,.7),.8,.8,260,'#f4ffe9'); softbox((-3.4,-4.2,3.6),(0,0,.7),1.5,1.5,330,'#fffaf0',.5); softbox((3.8,-3.0,1.8),(0,0,.7),.7,2.8,75,'#f0f6ff'); card((2.4,1.8,1.0),(0,0,.8),.5,3.2,'#000000'); card((-2.6,1.6,1.0),(0,0,.8),.4,3.2,'#000000'); place(handled(rbottle(4),5,60),(0,0,0),{'d':-14}.get(k,4))
    if k in 'ac':
        splash('crown-use' if k=='a' else 'side-use')
        for a in (('slice',(-1.02,-.30,1.32),.34,(68,18,20),1),('slice',(1.05,.05,1.55),.32,(75,-24,-30),2),('half',(1.22,-.42,.62),.36,(62,10,-24),1),('whole',(-1.35,.35,.62),.34,(30,60,20),1),('whole',(.72,.62,1.95),.30,(80,10,60),1),('slice',(-.60,.55,1.92),.28,(50,-30,10),3)): lime2(*a)
        greens2([(-1.0,-.1,1.85,.55,20,-30,140),(1.0,-.35,1.12,.55,30,-20,20),(-1.45,-.35,.95,.5,60,20,170)])
    else:
        for a in (('half',(-.80,-.42,.36),.36,(58,-6,-16),1),('slice',(.72,-.62,.04),.34,(0,0,10),2),('slice',(.98,-.42,.20),.34,(32,-10,30),3),('whole',(1.10,.35,.34),.36,(70,30,0),1),('whole',(-1.35,.30,.35),.37,(80,60,40),1),('slice',(-.35,-.98,.04),.32,(0,0,0),1)): lime2(*a)
        greens2([(-1.25,-.55,.05,.7,0,-8,190),(1.15,-.75,.05,.6,0,-8,-20)]); beads(4,420,((-2.4,2.4),(-1.8,1.6)),.018); zest(24,5,-.5,-.9,.3); zest(18,6,.7,-.8,.25)
        for o in drops_on(8,420,.022,trails=8): o.rotation_euler=(0,0,rad(4))
    if k=='a': cam((.15,-10.5,1.75),(0,0,1.30),120,9,(0,-.43,.7))
    if k=='c': cam((-.4,-9.8,1.35),(-.12,0,.96),92,9,(0,-.43,.7))
    if k=='d': cam((-1.6,-4.4,1.05),(-.22,-.25,.44),80,3.6,(-.4,-.5,.4))
# ---------- tobacco and vanilla ----------
def tobacco2(loc,s=1.,seed=1,rot=(0,0,0),bend=.5,kind=1):
    """a cured leaf: crumpled, with curled edges"""
    L=(1.95 if kind<3 else 1.55)*s; m=photom(f'tobacco-{kind}',(1.02,.96,.88),.92,1.0,through=.14,rough=.58,sheen=.06,bumpy=.9,dist=.022,light=(1.2,.8,.4)); q=np.random.default_rng(seed); o=cutout(f'tobacco-{kind}',L,m,bend,.55,.052,.030,seed,q.uniform(-.35,.35),bool(seed%2),.08,300,sidecurl=.35,curl=q.uniform(-.3,.5),sway=q.uniform(-.1,.1)); w=rope([(-.22*L,0,.03),(-.10*L,.005,.018),(.02*L,0,.0),(.45*L,0,-.004)],.026*s,.006*s,simple(Base_Color=C('#8a6236'),Roughness=.7)) if False else None
    return put(o,loc,(rot[0],rot[1]-math.degrees(bend/2),rot[2]),1)
def vanilla2(paths,r=.040):
    """cured vanilla: flat, deeply wrinkled along its length, dark and a little oily"""
    m,t,b=flesh('#26150c',.04,rough=.48,coat=.12); b.inputs['Coat Roughness'].default_value=.28; mottle(t,b,('#160c07','#2b190f','#47291a'),7,.3,.75); bump(t,noise(t,55,6),.35,.006,b.inputs['Normal']); out=[]
    for j,p in enumerate(paths):
        q=np.random.default_rng(j*7+int(abs(p[0][0])*100)); n,c=260,56; p=np.array(p,float); u0=np.linspace(0,1,len(p)); u=np.linspace(0,1,n); C_=np.stack([np.interp(u,u0,p[:,i]) for i in range(3)],-1); k=np.exp(-np.linspace(-3,3,61)**2); k/=k.sum(); C_=np.stack([np.convolve(np.pad(C_[:,i],30,mode='reflect',reflect_type='odd'),k,'valid') for i in range(3)],-1); T=np.gradient(C_,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S=np.cross(T,[0,0,1]); S/=np.linalg.norm(S,axis=1)[:,None]; U_=np.cross(S,T)
        a=np.linspace(0,2*math.pi,c); A_,I=np.meshgrid(a,np.arange(n)); x=u[I]; N=np.stack([np.cos(A_),np.sin(A_)],-1); ln=np.linalg.norm(p[-1]-p[0])/r; Q=lambda f,g:np.concatenate([N*f,(x*ln*g)[...,None]],-1); w=1+.10*wob(Q(3.2,.05),1,j)+.085*wob(Q(7,.09),1,j+3)+.03*wob(Q(12,.25),1,j+5)+.05*wob(Q(.2,.35),1,j+8); prof=np.clip(np.minimum(x/.05,1),0,1)**.6*np.clip((1-x)/.025,0,1)**.5*(.62+.42*np.sin(np.pi*np.clip(x*.9+.08,0,1))**.7); R_=r*w*prof; tw=.6*np.sin(3*x+j); X=np.cos(A_+0)*R_*1.12; Z=np.sin(A_)*R_*.80; X,Z=X*np.cos(tw)-Z*np.sin(tw),X*np.sin(tw)+Z*np.cos(tw); V=C_[I]+S[I]*X[...,None]+U_[I]*Z[...,None]; out.append(grid(V[...,0],V[...,1],V[...,2],m,name='pod'))
    return out
_drops=scenes.drops_on
def drops_on(seed,n,big=.030,label=False,trails=26,top=True): return _drops(seed,n,big,label,trails,top)      # on white paper drops look like dirt
scenes.drops_on=drops_on
def bundle2(loc,rz=0,n=6,L=1.7,seed=1,tied=True):
    """vanilla pods gathered in the middle and tied with string"""
    q=np.random.default_rng(seed); c,s_=math.cos(rad(rz)),math.sin(rad(rz)); W=lambda x,y,z:(loc[0]+x*c-y*s_,loc[1]+x*s_+y*c,loc[2]+z); ps=[]
    for i in range(n):
        o=(i-(n-1)/2)*.060; hi=i%2; sw=q.uniform(-.05,.05); l=L*q.uniform(.90,1.06); of=q.uniform(-.06,.06); p=[]
        for u in np.linspace(-.5,.5,11): k=min(1,(abs(u)/.5)**1.6); p.append(W(u*l+of,o*(1+1.1*k)+sw*k*np.sign(u)+.018*math.sin(9*u+i)*k,.040+(.066*hi)*(1-.75*k)+(.05 if abs(u)>.49 else 0)*q.uniform(0,1)))
        ps.append(p)
    o=vanilla2(ps,.038)
    if tied:
        m,t,b=flesh('#b89a6a',.1,rough=.9,coat=0); bump(t,noise(t,140,3),.8,.01,b.inputs['Normal']); hair=simple(Base_Color=C('#cbb184'),Roughness=.9); w=(n-1)/2*.060+.052; sg=lambda v,e:math.copysign(abs(v)**e,v)
        for i in range(5): a=(i-2)*.019; g=[W(a+.010*math.sin(v*2+i*1.7),w*sg(math.cos(v),.55),max(.008,.072+.082*sg(math.sin(v),.65))) for v in np.linspace(0,2*math.pi,48)]; rope(g,.0085,.0085,m,4); fuzz(g,.007,260,.020,hair,q)
        for d in (-1,1): g=[W(.01*d,-w*.35,.155),W(.05*d,-w*.55,.165),W(.10*d,-w*1.0,.12),W(.13*d,-w*1.35,.03),W(.19*d,-w*1.55,.012)]; rope(g,.008,.007,m,4); fuzz(g,.007,120,.020,hair,q)
    return o
def shreds(x,y,r,n,seed,z=0.):
    """loose cut tobacco"""
    q=np.random.default_rng(seed); base=[]
    for j in range(5): t=np.linspace(-1,1,14); w=np.array([-.06,.06]); T_,W=np.meshgrid(t,w,indexing='ij'); X=T_; Y=.35*np.sin(T_*q.uniform(1,3)+j)+W*(1-.5*T_**2); Z=.25*np.sin(T_*q.uniform(1.5,3.5)+j*2)+W*np.sin(T_*3); i=np.arange(28).reshape(14,2); base.append((np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([i[:-1,0],i[:-1,1],i[1:,1],i[1:,0]],-1)))
    for j,(V,F) in enumerate(base): m,t,b=flesh(('#6e431f','#8a5a2b','#4f2d14','#a5743c','#5f3a1a')[j],.1,rough=.7,coat=0); swarm(V,F,[((x+q.normal(0,r),y+q.normal(0,r*.7),z+.010+.03*abs(q.normal(0,.5))),np.array(Euler((q.normal(0,.35),q.normal(0,.25),q.uniform(0,6.28))).to_matrix()),.055*q.uniform(.5,1.2)) for _ in range(n//5)],m,'shred')
def grains(o,n,seed,box,cols=('#e8cfa4','#b98a5c','#7a5a40')):
    """single larger grains on top of the sand"""
    v=np.zeros(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); v=v[(v[:,0]>box[0])&(v[:,0]<box[1])&(v[:,1]>box[2])&(v[:,1]<box[3])]; q=np.random.default_rng(seed); V,F=ico(1); w=v[q.integers(len(v),size=n)]; w=w[q.uniform(size=n)<np.clip(.35+.9*wob(w[:,:2],2.2,seed),0,1)]; w[:,:2]+=q.normal(0,.035,(len(w),2))
    for j,c in enumerate(cols): m,t,b=flesh(c,.15,rough=.45,coat=.1); swarm(V,F,[((*p[:2],p[2]+.0015),spin(q),float(np.clip(q.lognormal(-5.75,.4),.0014,.006))*q.uniform(.6,1.2,3)) for p in w[j::3]],m,'grain')
# the dunes at their real size: 1 unit is about 7 cm, so ripples are a few centimetres apart and the dunes stand metres high
WIND,TILE=rad(27),13.
def ripplepic():
    im=bpy.data.images.get('ripples')
    if im: return im
    h=np.load(R+'/assets/ripples.npy'); n=len(h); im=bpy.data.images.new('ripples',n,n,float_buffer=True,is_data=True); p=np.ones((n,n,4),'f4'); p[...,:3]=h[...,None]; im.pixels.foreach_set(p.ravel()); im.pack(); return im
def ripple_at(X,Y,tile=TILE):
    h=np.load(R+'/assets/ripples.npy'); n=len(h); u=(X*math.cos(WIND)+Y*math.sin(WIND))/tile; v=(-X*math.sin(WIND)+Y*math.cos(WIND))/tile; x,y=u%1*n-.5,v%1*n-.5; i,j=np.floor(x).astype(int),np.floor(y).astype(int); a,b=x-i,y-j; g=lambda p,q:h[p%n,q%n]; return (g(j,i)*(1-a)+g(j,i+1)*a)*(1-b)+(g(j+1,i)*(1-a)+g(j+1,i+1)*a)*b
def crestline(pts):
    """a smooth crest through (y, x, height) points"""
    p=np.array(pts,float)
    def I(x,v):
        d=np.gradient(v,x)
        def f(q): i=np.clip(np.searchsorted(x,q)-1,0,len(x)-2); w=x[i+1]-x[i]; t=(q-x[i])/w; return (2*t**3-3*t*t+1)*v[i]+(t**3-2*t*t+t)*w*d[i]+(3*t*t-2*t**3)*v[i+1]+(t**3-t*t)*w*d[i+1]
        return f
    return I(p[:,0],p[:,1]),I(p[:,0],p[:,2]),p[0,0],p[-1,0]
RIDGES=[[(26,-16,0),(60,-15,5),(105,-2,12),(150,15,17),(205,24,20),(270,8,25),(350,-32,31),(460,-60,34)],[(150,122,0),(215,108,13),(300,78,24),(390,92,31),(520,150,38),(640,170,36)],[(520,-420,40),(700,-170,72),(860,10,88),(1040,190,92),(1250,420,104),(1500,640,90)]]
def land(X,Y,tall=1.):
    """height of the ground: long windward slopes, a sharp winding crest, and a steep face of sliding sand behind it"""
    P=np.stack([X,Y],-1); Z=np.zeros_like(X)
    for i,r in enumerate(RIDGES):
        cx,ch,a,b=crestline(r); y=np.clip(Y,a,b); h=ch(y)*tall*np.clip(1-(np.abs(Y-y)/(90 if i<2 else 400)),0,1); d=X-cx(y)-h*.10*wob(P/np.maximum(h,3)[...,None],1.5,i+3); up=np.clip(1+d/np.maximum(h*3.9,1),0,1); lee=np.maximum(h-d*.60,0); lee=lee+.05*h*np.exp(-((d-h/.6)/(h*.35+.1))**2)*(d>0); Z=np.maximum(Z,np.where(d<0,h*np.sin(up*math.pi/2)**1.7,lee))
    D=np.hypot(X,Y); far=np.clip((D-3.5)/22,0,1); return Z+far*(.34*wob(P,.13,21)+.11*wob(P,.42,22))+np.clip((D-40)/200,0,1)*1.6*wob(P,.022,23)
def dunes2(m,tall=1.,amp=.0165,top=False,seat=(0,0,.46)):
    n=k=1700 if pct>60 else 1100; x,near,far=(5.4,-5.4,5.4) if top else (1700,-6.5,1900); t=np.linspace(-1,1,n); X=x*t if top else x*np.sinh(8.2*t)/math.sinh(8.2)
    if top: Y=np.linspace(near,far,k)
    else: u=np.linspace(0,1,k); g=lambda v:np.sinh(9.0*(v-.24)); lo,hi=g(0),g(1); q=g(u); Y=np.where(q<0,q/abs(lo)*6.5,q/hi*far)
    X,Y=np.meshgrid(X,Y); P=np.stack([X,Y],-1); D=np.hypot(X,Y); Z=np.zeros_like(X) if top else land(X,Y,tall); f=1 if top else np.clip((13-D)/6,0,1); r=ripple_at(X,Y); d=np.hypot(X-seat[0],Y-seat[1]); a=np.arctan2(Y-seat[1],X-seat[0])-WIND
    keep=np.ones_like(X) if top else np.clip((d-seat[2]+.03)/.45,0,1)**.8; Z=Z+amp*r*f*keep*(.85+.25*wob(P,.8,9))+f*(.0035*wob(P,6,2)+.0016*wob(P,19,3))
    if not top:                                                                                                                                                # sand banked against the bottle, with a tail on the sheltered side
        Z+=.060*np.exp(-((d-seat[2]-.03)/.085)**2)*(.62-.38*np.cos(a)+.22*wob(P,5,4)); tail=np.clip((d-.40)/1.5,0,1); Z+=.050*np.exp(-(np.sin(a)*d/.20)**2)*np.exp(-tail*2.6)*(np.cos(a)>0)*(d>.40)
    return grid(X,Y,Z,m)
DUST=(.83,.61,.42)
def sandm2(cols=('#a87c4e','#caa06c','#e0c092'),haze=850.,mesh=True):
    """dry sand: every grain its own shade, paler crests, and dusty air in the distance"""
    m,t,o=mat('sand'); l=t.links; b=node(t,'ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.18; b.inputs['Sheen Weight'].default_value=.10; b.inputs['Sheen Roughness'].default_value=.6
    geo=node(t,'ShaderNodeNewGeometry'); im=ripplepic(); cd=node(t,'ShaderNodeCameraData')
    def rip(tile): p=node(t,'ShaderNodeMapping'); p.inputs['Rotation'].default_value=(0,0,-WIND); p.inputs['Scale'].default_value=(1/tile,1/tile,0); l.new(geo.outputs['Position'],p.inputs[0]); i=node(t,'ShaderNodeTexImage'); i.image=im; i.interpolation='Cubic'; l.new(p.outputs[0],i.inputs[0]); return i.outputs[0]
    def rng(x,a,c,lo,hi): q=node(t,'ShaderNodeMapRange'); q.inputs[1].default_value,q.inputs[2].default_value,q.inputs[3].default_value,q.inputs[4].default_value=a,c,lo,hi; l.new(x,q.inputs[0]); return q.outputs[0]
    def mth(op,x,y): q=node(t,'ShaderNodeMath',operation=op); [l.new(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((x,y))]; return q.outputs[0]
    near,wide=rip(TILE),rip(TILE*6.3); dist=cd.outputs['View Distance']; vo=node(t,'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=210; l.new(geo.outputs['Position'],vo.inputs['Vector']); sp=node(t,'ShaderNodeSeparateColor'); l.new(vo.outputs['Color'],sp.inputs[0])
    tone=mth('ADD',mth('ADD',mth('MULTIPLY',noise(t,.9,6),.55),mth('MULTIPLY',near,.050)),mth('MULTIPLY',mth('SUBTRACT',sp.outputs[0],.5),.42)); r=node(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.08; e[0].color=C(cols[0]); e[1].position=.52; e[1].color=C(cols[2]); q=e.new(.28); q.color=C(cols[1]); l.new(tone,r.inputs[0])
    dark=node(t,'ShaderNodeMix',data_type='RGBA'); l.new(rng(sp.outputs[1],.955,.965,0,.75),dark.inputs[0]); l.new(r.outputs[0],dark.inputs[6]); dark.inputs[7].default_value=C('#4a362a'); l.new(dark.outputs[2],b.inputs['Base Color'])
    x1=node(t,'ShaderNodeBump'); x1.inputs['Distance'].default_value=.0042; x1.inputs['Strength'].default_value=.75; l.new(mth('ADD',mth('MULTIPLY',sp.outputs[2],.8),noise(t,75,4)),x1.inputs['Height'])
    nz=node(t,'ShaderNodeSeparateXYZ'); l.new(geo.outputs['True Normal'],nz.inputs[0])                                                                    # sliding faces stay smooth
    x2=node(t,'ShaderNodeBump'); x2.inputs['Distance'].default_value=1; l.new(mth('ADD',mth('MULTIPLY',mth('MULTIPLY',near,.016),rng(dist,14,21,0,1)),mth('MULTIPLY',mth('MULTIPLY',wide,.075),mth('MULTIPLY',rng(dist,30,90,0,1),rng(nz.outputs[2],.89,.95,.05,1)))),x2.inputs['Height']); l.new(x2.outputs[0],x1.inputs['Normal']); l.new(x1.outputs[0],b.inputs['Normal'])
    if not haze: l.new(b.outputs[0],o.inputs[0]); return m
    em=node(t,'ShaderNodeEmission'); em.inputs[0].default_value=(*DUST,1); lp=node(t,'ShaderNodeLightPath'); fog=mth('SUBTRACT',1,mth('EXPONENT',mth('DIVIDE',dist,-haze),0)); mx=node(t,'ShaderNodeMixShader'); l.new(mth('MULTIPLY',fog,lp.outputs['Is Camera Ray']),mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); return m
def dustysky(top=(.34,.50,.66),light=.13):
    """the camera sees a hazy sky that melts into the dust at the horizon; the light still comes from the real sky model"""
    w=bpy.context.scene.world.node_tree; l=w.links; old=next(q for q in w.nodes if q.type=='BACKGROUND'); out=next(q for q in w.nodes if q.type=='OUTPUT_WORLD'); g=node(w,'ShaderNodeNewGeometry'); s=node(w,'ShaderNodeSeparateXYZ'); l.new(g.outputs['Incoming'],s.inputs[0]); r=node(w,'ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; r.inputs[1].default_value=.0; r.inputs[2].default_value=-.30; r.inputs[3].default_value=0; r.inputs[4].default_value=1; l.new(s.outputs[2],r.inputs[0]); c=node(w,'ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].color=(*DUST,1); e[1].color=(*top,1); q=e.new(.30); q.color=(.66,.635,.58,1); l.new(r.outputs[0],c.inputs[0]); bg=node(w,'ShaderNodeBackground'); l.new(c.outputs[0],bg.inputs[0]); lp=node(w,'ShaderNodeLightPath'); mx=node(w,'ShaderNodeMixShader'); l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new(old.outputs[0],mx.inputs[1]); l.new(bg.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
def veil(X,Y,Z,U,V,thick,stretch,seed,col=(1.02,.80,.58)):
    """blowing sand: a thin sheet, streaked along the wind, densest where it leaves the ground"""
    m,t,o=mat('veil'); l=t.links; a=node(t,'ShaderNodeAttribute'); a.attribute_name='uvw'; mp=node(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; mp.inputs['Location'].default_value=(seed*3.7,seed*1.3,seed); l.new(a.outputs['Vector'],mp.inputs[0]); n=node(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.58; n.inputs['Distortion'].default_value=.5; l.new(mp.outputs[0],n.inputs['Vector'])
    r=node(t,'ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.36; r.inputs[2].default_value=.72; l.new(n.outputs[0],r.inputs[0]); s=node(t,'ShaderNodeSeparateXYZ'); l.new(a.outputs['Vector'],s.inputs[0]); q=node(t,'ShaderNodeMath',operation='MULTIPLY'); l.new(r.outputs[0],q.inputs[0]); l.new(s.outputs[2],q.inputs[1]); w=node(t,'ShaderNodeMath',operation='MULTIPLY'); l.new(q.outputs[0],w.inputs[0]); w.inputs[1].default_value=thick; tr=node(t,'ShaderNodeBsdfTransparent'); em=node(t,'ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); mx=node(t,'ShaderNodeMixShader'); l.new(w.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    ob=grid(X,Y,Z,m); fade=(1-V)**2.2*np.clip(V/.04,0,1)*np.clip(U/.12,0,1)*np.clip((1-U)/.12,0,1); at=ob.data.attributes.new('uvw','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.stack([X+Y*.6,Z*1.,fade],-1).astype('f4').ravel()); ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False; return ob
def blowing(tall=1.,amount=1.):
    for i,(r,a,b,H,T) in enumerate(((RIDGES[0],62,330,8.5,1.),(RIDGES[1],200,600,15.,.9))):                                   # off the crests
        cx,ch,_,_=crestline(r); u=np.linspace(0,1,260); v=np.linspace(0,1,40); U,V=np.meshgrid(u,v); y=a+(b-a)*U; h=ch(y)*tall; veil(cx(y)+V*H*2.6,y+V*H*.9,h+V*H*(.62+.38*np.sin(U*9+i))-.15,U,V,T*amount,(.10,.55,1),i+1)
    for i,(y,W,H,T) in enumerate(((2.6,7,.42,.42),(6,12,.75,.46),(13,22,1.3,.50),(28,44,2.4,.55),(58,100,4.4,.60))):               # and low over the ground
        u=np.linspace(0,1,120); v=np.linspace(0,1,30); U,V=np.meshgrid(u,v); X=(U-.5)*W+y*.06; Y=np.full_like(X,y)+X*.12; veil(X,Y,land(X,Y,tall)+V*H-.02,U,V,T*amount,(3.2/W,5/H*.35,1),i+5)
def flying(n=900,seed=4,box=(-3.2,3.2,-2.2,4)):
    """grains caught in the air just above the ground"""
    q=np.random.default_rng(seed); V,F=ico(1); m,t,b=flesh('#ecd2aa',.2,rough=.6,coat=0); it=[]
    for _ in range(n):
        x,y=q.uniform(*box[:2]),q.uniform(*box[2:]); z=.03+q.exponential(.17); s=float(np.clip(q.lognormal(-5.95,.4),.0014,.0045))
        if math.hypot(x,y)<.62 or (y<0 and abs(x)<.55 and z>.05): continue
        it.append(((x,y,z),np.array(Euler((0,q.normal(.06,.12),WIND+q.normal(0,.1))).to_matrix()),(s*q.uniform(1.5,4.5),s*.8,s*.8)))
    swarm(V,F,it,m,'flying')
def dusted(n,seed,box,skip=('sand','grain','veil','flying'),clear=None):
    """fine sand settled on whatever faces up, and thrown against the foot of the glass; the label stays clean"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene; q=np.random.default_rng(seed); it=[]; V,F=ico(1)
    for _ in range(n):
        x,y=q.uniform(*box[:2]),q.uniform(*box[2:])
        if clear and clear[0]<x<clear[1] and clear[2]<y<clear[3]: continue
        if q.uniform()>.40+.6*float(wob(np.array([[x,y]]),2.6,seed)[0]): continue
        h=sc.ray_cast(dg,(x,y,4),(0,0,-1))
        if not h[0] or h[4].name.startswith(skip) or h[2].z<.45 or h[4].name.startswith(('label','paper','ink')): continue
        s=float(np.clip(q.lognormal(-6.0,.45),.0011,.005)); it.append(((h[1].x,h[1].y,h[1].z+s*.4),spin(q),s*q.uniform(.6,1.2,3)))
    for j,c in enumerate(('#ecd3ac','#c79c6c','#8a6646')): m,t,b=flesh(c,.12,rough=.7,coat=0); swarm(V,F,it[j::3],m,'grain')
    return len(it)
def splashed(n,seed):
    q=np.random.default_rng(seed); V,F=ico(1); it=[]
    for _ in range(n):
        a=q.uniform(-1.6,1.6); z=.0+q.exponential(.055); s=float(np.clip(q.lognormal(-6.15,.4),.001,.0036))
        if z>.5 or (abs(a)<labels.HALF+.02 and z-.0>labels.Z0-.05): continue
        it.append((((RC+.001)*math.sin(a),-(RC+.001)*math.cos(a),z),spin(q),s*q.uniform(.6,1.2,3)))
    m,t,b=flesh('#e2c39a',.12,rough=.7,coat=0); swarm(V,F,it,m,'grain')
def x_ilocos(k):
    _pm.clear()
    if k in 'bd':
        outdoors(*((2000,2000) if k=='b' else (2400,1600)),.16 if k=='b' else .62)
        if k=='b':
            sky('photo_studio_loft_hall',150,.30); dn=dunes2(sandm2(haze=0),top=True,amp=.0135); at=(-5.2,3.4,3.6); area(at,(0,0,.2),.40,.40,2700,'#ffd3a2'); softbox((4,-5,6),(0,0,0),3,3,170,'#eef0ff'); [setattr(o,'rotation_euler',(-math.pi/2,0,0)) or setattr(o,'location',(0,-.69,.4325)) for o in handled(rbottle(0),6)]
            tobacco2((-1.98,.20,.14),1.0,2,(6,0,40),.30,1); tobacco2((-2.1,1.25,.12),.8,5,(0,0,14),.25,4); tobacco2((.52,1.02,.14),1.0,4,(-4,0,16),.30,3); tobacco2((.62,-1.50,.12),.92,7,(0,0,30),.30,2); bundle2((-1.15,-.95,.0),-28,7,1.7,2); bundle2((1.35,-.12,.0),76,4,1.4,5,False); grains(dn,9000,3,(-2,2,-2,2)); shreds(-.85,-1.55,.16,160,4,.02); dusted(26000,5,(-1.95,1.95,-1.95,1.95),clear=(-.5,.5,-.8,1.05)); cam((0,0,12),(0,0,.2),124,8,(0,0,.8)); return
        wd=scan('dark_wood',.22,(1.0,.84,.70),1.1,.9,.8,.32); quad(30,30,(0,0,0),wd); quad(30,30,(0,6,0),flat('#3a2a20'),(math.pi/2,0,0)); sky('photo_studio_loft_hall',150,.05); area((-3.8,2.6,2.6),(0,0,.4),.9,.9,760,'#ffc78a'); softbox((-3.2,-4.0,3.4),(0,0,.6),1.4,1.4,540,'#ffe9d2',.5); softbox((3.8,-2.5,2.0),(0,0,.5),.7,2.6,80,'#ffd9b0'); place(handled(rbottle(0),6),(-.25,0,0),4); tb=tumbler((.98,.12,0))
        for o in bpy.data.objects:
            if o.type=='MESH' and o.data.materials and o.data.materials[0] and not o.name.startswith('liquid'):
                for nn in o.data.materials[0].node_tree.nodes:
                    if nn.type=='VOLUME_ABSORPTION' and abs(o.matrix_basis.translation.x-.98)<.05: nn.inputs['Density'].default_value*=1.45
        tobacco2((-2.35,.30,.14),1.05,2,(8,0,-8),.35,1); tobacco2((-1.9,-.62,.07),.85,4,(0,0,10),.25,3); tobacco2((1.2,.85,.12),1.0,7,(5,0,-10),.35,2); bundle2((.45,-.80,.0),8,7,1.7,3); shreds(-.75,-.98,.16,240,4); shreds(1.35,-.55,.08,60,5); crumbs(260,3,-2,2,-1.7,.5); cam((.45,-7.4,1.75),(.22,0,.52),78,4.5,(-.25,-.43,.5)); return
    outdoors(*((1600,2000) if k=='a' else (2400,1600)),.0); s=bpy.context.scene; w=s.world.node_tree; b=next(q for q in w.nodes if q.type=='BACKGROUND'); y=node(w,'ShaderNodeTexSky')
    for ty in ('MULTIPLE_SCATTERING','NISHITA'):
        try: y.sky_type=ty; break
        except TypeError: pass
    y.sun_disc=False; y.sun_elevation=rad(11); y.sun_rotation=rad(120 if k=='a' else 60); y.altitude=0; w.links.new(y.outputs[0],b.inputs[0]); b.inputs[1].default_value=.13
    dustysky(); T={'a':.62,'c':1.}[k]; sun(97,17,6.2,'#ffd2a2',.9); softbox((3.0,-6,2.6),(0,0,.6),2,2,120,'#ffe7cf',.4); dn=dunes2(sandm2(),T); blowing(T); flying(); grains(dn,9000,3,(-2.6,2.6,-3.4,.8)); place(handled(rbottle(0),6),(0,0,-.045),4)
    tobacco2((-2.02,.05,.06),.92,2,(8,2,-6),.34,1); tobacco2((-1.75,.42,.10),.8,9,(10,0,12),.3,4); tobacco2((.62,-.40,.02),.86,4,(-5,1,14),.34,3); bundle2((-.62,-.92,-.02),16,7,1.35,2); dusted(60000,5,(-2.7,2.4,-1.4,1.1)); splashed(1500,3)
    if k=='a': cam((.35,-9.5,1.35),(0,0,.66),104,7,(0,-.43,.6))
    if k=='c': cam((-1.1,-7.8,.95),(-.32,0,.74),64,7,(0,-.43,.6))
# ---------- elemi ----------
def resin2m(k=0):
    """soft Manila elemi: pale and waxy, cloudy like old honey, with a white dry crust and a few clear spots"""
    m,t,o=mat('resin'); l=t.links; w=node(t,'ShaderNodeBsdfPrincipled'); w.inputs['Subsurface Weight'].default_value=.85; w.inputs['Subsurface Scale'].default_value=.10; w.inputs['Subsurface Radius'].default_value=(1,.72,.28); w.inputs['Coat Weight'].default_value=.35; w.inputs['Coat Roughness'].default_value=.25; w.inputs['Transmission Weight'].default_value=.12
    r=node(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.28; e[0].color=C(('#d59a35','#dcaa48','#c88a2c')[k]); e[1].position=.74; e[1].color=C('#f4e8c6'); z=e.new(.52); z.color=C('#efc97c'); l.new(noise(t,4.5,8),r.inputs[0]); l.new(r.outputs[0],w.inputs['Base Color']); l.new(ramp(t,noise(t,9,8),.22,.80,.40,.62),w.inputs['Roughness']); x1=bump(t,noise(t,26,9),.55,.030,w.inputs['Normal']); b2=node(t,'ShaderNodeBump'); b2.inputs['Strength'].default_value=.4; b2.inputs['Distance'].default_value=.008; l.new(noise(t,120,4),b2.inputs['Height']); l.new(b2.outputs[0],x1.inputs['Normal'])
    g=node(t,'ShaderNodeBsdfPrincipled'); g.inputs['Base Color'].default_value=C('#f3c766'); g.inputs['Transmission Weight'].default_value=.95; g.inputs['IOR'].default_value=1.52; g.inputs['Roughness'].default_value=.10; x=node(t,'ShaderNodeMixShader'); l.new(ramp(t,noise(t,2.6,6),(.55,.4,.7)[k],0,.34,.52),x.inputs[0]); l.new(w.outputs[0],x.inputs[1]); l.new(g.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); v=node(t,'ShaderNodeVolumeAbsorption'); v.inputs[0].default_value=(.98,.74,.25,1); v.inputs[1].default_value=3.5; l.new(v.outputs[0],o.inputs[1]); return m
def resins2(spots,seed):
    ms=[resin2m(a) for a in range(3)]; q=np.random.default_rng(seed); V,F=ico(6); it=[]
    for i,(x,y,z,r) in enumerate(spots):
        n=seed*13+i; W=V*(1+.20*wob(V,1.7,n)+.07*wob(V,5,n+1)+.022*wob(V,14,n+2)+.010*wob(V,34,n+3))[:,None]
        for _ in range(int(q.integers(3,7))): d=q.normal(size=3); d/=np.linalg.norm(d); c=W@d; h=q.uniform(.48,.85); W-=d*(np.clip(c-h,0,9)*.86)[:,None]                    # broken faces
        o=npmesh('resin',W*r*np.array([1,q.uniform(.7,1),q.uniform(.62,.9)]),F,ms[i%3]); o.rotation_euler=(q.uniform(-.4,.4),q.uniform(-.4,.4),q.uniform(0,6.28)); o.location=(x,y,z+r*.55)
        for _ in range(int(60*r/.15)): a=q.uniform(0,6.28); d=r*(1+abs(q.normal(0,.5))); it.append(((x+d*math.cos(a),y+d*math.sin(a),z+.003),spin(q),float(np.clip(q.lognormal(-5.0,.6),.002,.022))*q.uniform(.6,1.1,3)))
    v,f_=ico(1); it=[p for p in it if p[0][2]<.02]; swarm(v,f_,it,ms[1],'crumbs').data.shade_flat()
def pepper2(spots,seed,r=.047):
    """pink peppercorns: thin wrinkled shells, every one a little different, some broken open around the dark seed"""
    q=np.random.default_rng(seed); V,F=ico(4); d=np.hypot(V[:,0],V[:,1]); base=[]
    for j,c in enumerate((('#9c2e42','#bd4a5a','#d67f83','#762030'),('#86213a','#a93a4e','#c45f69','#64182a'),('#b2505f','#cd7a80','#e2aaa5','#8a3644'))):
        m=realskin(c,j); b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Subsurface Weight'].default_value=.12
        for i in range(5): W=V*(1+.045*wob(V,3,j*9+i)+.030*wob(V,9,j*9+i+40)+.012*wob(V,20,j*9+i+70))[:,None]; W[:,2]-=np.where(V[:,2]>0,.18*np.exp(-(d/.16)**2),0); o=npmesh('p',W,F,m); base.append((o.data,W,m)); bpy.data.objects.remove(o)
    st=simple(Base_Color=C('#6a4a33'),Roughness=.9); s0,_=ico(2); seedm,t,b=flesh('#3a2219',.05,rough=.55,coat=.1); bump(t,noise(t,40,5),.6,.01,b.inputs['Normal']); it=[]
    for i,(x,y,z,s) in enumerate(spots):
        me,W,m=base[q.integers(15)]; R=r*s; broke=q.uniform()<.10
        if broke:
            k=F[(W[F]@np.array([0,0,1.])+.25*wob(V,6,i)[F]<q.uniform(-.1,.5)).all(1)]; o=npmesh('shell',W,k,m); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.07; o.scale=(R,R,R); o.location=(x,y,z+R*.95); o.rotation_euler=(q.uniform(-.7,.7),q.uniform(-.7,.7),q.uniform(0,6.28)); it.append(((x+q.normal(0,.02),y-q.uniform(0,.09),z+R*.55),spin(q),(R*.62,R*.62,R*.5)))
        else: o=add('pepper',me); o.scale=(R,R,R); o.location=(x,y,z+R*.95); e=Euler((q.uniform(0,6.28),q.uniform(0,3.14),q.uniform(0,6.28))); o.rotation_euler=e; up=e.to_matrix()@Vector((0,0,1)); t_=[(np.array([x,y,z+R*.95])+np.array(up)*R*h+np.array([.02*R*h,0,0])) for h in (.78,.95,1.05+.5*q.uniform()**3)]; rope([tuple(p) for p in t_],.0042,.0030,st,3,3)
    swarm(ico(3)[0]*(1+.05*wob(ico(3)[0],4,3))[:,None],ico(3)[1],it,seedm,'seed')
def x_elemi(k):
    q=np.random.default_rng(9); CR=(1.0,.97,.90)
    def barks(spec):
        b=import_('bark_debris_01',1.)
        for i,(x,y,z,s,rx,ry,rz) in enumerate(spec): o=copy(b[i%len(b)]); put(o,(x,y,z),(rx,ry,rz),s)
    if k=='b':
        room(2000,2000,.36,None,.38,150,CR); at=(-5.2,3.6,4.6); area(at,(0,0,.2),.40,.40,2500,'#ffe0b8'); leafshade(at,(-.3,.4,.3),21,9,1.3,.30,1.1,(.5,.2)); softbox((4.5,-3,5),(0,0,0),2.6,2.6,120,'#fff6ec'); [setattr(o,'rotation_euler',(-math.pi/2,0,0)) or setattr(o,'location',(0,-.69,.4325)) for o in handled(rbottle(1),7)]
        barks([(-1.30,.80,.16,1.5,0,0,20),(1.32,-.75,.16,1.6,0,0,200),(1.25,1.05,.14,1.2,0,0,100),(-1.25,-1.15,.14,1.3,0,0,300)]); rs=[(-1.05,-.10,0,.20),(-1.42,-.35,0,.13),(-.85,.42,0,.10),(1.0,.18,0,.17),(1.36,.35,0,.12),(.92,-1.25,0,.13),(-.55,1.30,0,.17),(.15,1.42,0,.11),(-.45,-1.35,0,.14),(.25,-1.25,0,.09),(-1.62,.15,0,.09),(.72,.80,0,.08)]; resins2(rs,4); pepper2(scatter(q,230,.7,2.2,[(0,0,.56),(0,.45,.55),(0,-.45,.56)]+[(x,y,r*1.1) for x,y,_,r in rs]+[(-1.30,.80,.55),(1.32,-.75,.6)]),3); crumbs(420,5,-1.9,1.9,-1.9,1.9); cam((0,0,12),(0,0,.2),124,6.5,(0,0,.8)); return
    room(*((1600,2000) if k=='a' else (2400,1600)),.34,5,.34,150,CR); at=(-5.0,1.4,3.6); area(at,(0,0,.3),.42,.42,1500,'#ffdcae'); leafshade(at,(.2,.3,.5),14,9,1.2,.30,1.0,(.3,.45)); softbox((-3.2,-3.8,3.6),(0,0,.6),1.6,1.6,200,'#fff3e2',.5); softbox((3.6,-3.4,1.6),(0,0,.6),.9,2.6,75,'#eef3ff'); place(handled(rbottle(1),7),(0,0,0),{'d':-15,'c':15}.get(k,4))
    barks([(-1.15,.55,.22,1.9,10,0,15),(1.20,.62,.25,2.0,8,0,190),(-1.9,-.45,.14,1.3,0,0,70),(1.95,-.25,.15,1.4,0,0,250),(.1,1.35,.30,2.2,20,0,5),(.98,-1.15,.09,.8,0,0,40)])
    rs=[(-.76,-.42,0,.21),(-1.12,-.72,0,.14),(-.52,-.88,0,.10),(.74,-.40,0,.17),(1.18,-.62,0,.21),(.52,-.92,0,.085),(1.55,-1.0,0,.13),(-1.62,-1.05,0,.16),(-.95,.42,.24,.15),(1.42,-.12,0,.15),(-1.35,.5,.20,.10),(-.18,-1.18,0,.07)]; resins2(rs,4)
    pepper2([p for p in scatter(q,300,.52,2.6,[(0,0,.5)]+[(x,y,r*1.1) for x,y,z,r in rs if z==0]+[(-1.15,.55,.6),(1.2,.62,.62)],squash=.85) if p[1]<.25],3); crumbs(420,5,-2.2,2.2,-1.9,.6)
    if k=='a': cam((.25,-9.5,2.0),(0,0,.60),122,5.0,(0,-.43,.6))
    if k=='c': cam((2.6,-6.6,1.05),(0,0,.58),72,3.6,(.1,-.43,.6))
    if k=='d': cam((-1.7,-4.2,.95),(-.50,-.30,.34),80,3.0,(-.70,-.5,.25))
# ---------- Burgos St. ----------
def x_burgos(k):
    """the wet street was already close to a photo: fallen leaves, grit and the camera finish are new"""
    _pm.clear(); s_burgos(k); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
    def ground(x,y): h=sc.ray_cast(dg,(x,y,1.6 if math.hypot(x,y)>.7 else .02),(0,0,-1)); return h[1].z if h[0] else 0.
    spots={'a':[(.86,-.95,.52,24,3),(-.95,-1.30,.44,200,4),(1.35,.55,.5,120,3)],'c':[(-1.05,-.72,.52,24,3),(.62,-1.35,.46,200,4),(-1.9,.5,.5,120,3)],'d':[(-.92,-.80,.5,30,3),(.75,-.62,.44,160,4)],'b':[(1.18,.55,.52,24,3),(-.55,-1.45,.46,200,4),(1.1,-1.2,.4,80,3)]}[k]
    for i,(x,y,L,rz,n) in enumerate(spots):
        m=photom(f'tobacco-{n}',(1.05,.80,.55),.95,1.1,through=.05,rough=.22,sheen=0,bumpy=.6,dist=.012); z=max(ground(x+dx*L*math.cos(rad(rz))-dy*L*math.sin(rad(rz)),y+dx*L*math.sin(rad(rz))+dy*L*math.cos(rad(rz))) for dx in (.1,.5,.9) for dy in (-.2,0,.2)); o=cutout(f'tobacco-{n}',L,m,.25,.18,.03,.02,i+3,.1,bool(i%2),.08,120); put(o,(x,y,z+.035),(0,-6,rz),1)
if __name__=='__main__':
    for a in names:
        f,_,k=a.partition('-'); t0=time.time(); globals()['x_'+f](k); s=bpy.context.scene; p=f'{R}/build/x-{a}{"" if os.environ.get("FINAL") else "-p"}.png'; s.render.filepath=p; s.render.image_settings.file_format='PNG'; t1=time.time(); bpy.ops.render.render(write_still=True); develop(p); print('DONE',a,'built',round(t1-t0,1),'drawn',round(time.time()-t1,1),'s',flush=True)
