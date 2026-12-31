"""Each perfume photographed with what it is made of. 1 unit is about 7 cm.

    python assets.py                                 once: downloads the scans
    python scenes.py <scale%> <samples> <shot>...    pictures go to build/s-<shot>.png

Shots are <perfume>-<angle>: ilocos, elemi, ylang, burgos, dalayap, saresa, and a front, b from above, c low and wide, d close.
"""
from bottle import *
import bottle, bmesh
from mathutils import Matrix, Euler
A=R+'/assets/'; rad=math.radians
# ---------- meshes ----------
def npmesh(name,V,F,m,uv=None,at=None):
    V=np.asarray(V,'f4'); F=np.asarray(F,'i4'); k=F.shape[1]; me=bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype='i4'))
    if uv is not None: me.uv_layers.new().data.foreach_set('uv',np.asarray(uv,'f4')[F.ravel()].ravel())
    me.update(calc_edges=True); me.validate(); me.shade_smooth(); o=add(name,me)
    if m: me.materials.append(m)
    if at: o.location=at
    return o
def grid(X,Y,Z,m,uv=None,keep=None,name='grid'):
    r,c=X.shape; i=np.arange(r*c).reshape(r,c); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    if keep is not None: F=F[keep.ravel()[F].all(1)]
    return npmesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),F,m,uv)
def wob(P,f,seed,n=18):
    """smooth random field, about -1 to 1"""
    q=np.random.default_rng(seed); d=q.normal(size=(n,P.shape[-1])); d/=np.linalg.norm(d,axis=1)[:,None]; k=f*q.uniform(.55,1.5,n); p=q.uniform(0,6.283,n); o=0
    for a,b,c in zip(d,k,p): o=o+np.sin((P@a)*b+c)
    return o/math.sqrt(n)
_ico={}
def ico(s):
    if s not in _ico:
        b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=s,radius=1); b.verts.ensure_lookup_table(); _ico[s]=(np.array([v.co[:] for v in b.verts]),np.array([[v.index for v in f.verts] for f in b.faces])); b.free()
    return _ico[s]
def blob(r,seed,m,amp=.2,f=2.,fine=.0,sub=5,sq=(1,1,1)):
    V,F=ico(sub); k=1+amp*wob(V,f,seed)+fine*wob(V,f*5,seed+1); return npmesh('blob',V*k[:,None]*r*np.array(sq),F,m)
def swarm(V,F,items,m,name='swarm'):
    """many copies in one mesh. items: (location, rotation matrix 3x3, scale or 3 scales)"""
    n=len(V); VV=[]; FF=[]
    for i,(p,M,s) in enumerate(items): VV.append((V*np.asarray(s))@np.asarray(M).T+np.asarray(p)); FF.append(F+i*n)
    return npmesh(name,np.concatenate(VV),np.concatenate(FF),m)
def put(o,loc,rot=(0,0,0),s=1):
    for q in (o if isinstance(o,(list,tuple)) else [o]): q.location=loc; q.rotation_euler=[rad(a) for a in rot]; q.scale=(s,s,s) if not isinstance(s,tuple) else s
    return o
def copy(o): q=o.copy(); bpy.context.collection.objects.link(q); return q
def spin(q): return np.array(Euler(tuple(q.uniform(0,6.283,3))).to_matrix())
# ---------- materials ----------
def node(t,k,**v):
    n=t.nodes.new(k)
    for a,b in v.items(): setattr(n,a,b)
    return n
def image(name,a,data=False):
    """picture from an array, first row at the top, values as seen on a screen"""
    a=np.asarray(a,'f4'); h,w=a.shape[:2]; a=a if a.ndim==3 else np.repeat(a[...,None],3,2); im=bpy.data.images.new(name,w,h,float_buffer=data); im.colorspace_settings.name='Non-Color' if data else 'sRGB'
    im.pixels.foreach_set(np.concatenate([np.clip(a,0,1),np.ones((h,w,1),'f4')],-1)[::-1].ravel().astype('f4')); im.pack(); return im
def tnode(t,im,scale=None,box=False):
    i=node(t,'ShaderNodeTexImage'); i.image=im; i.interpolation='Cubic'
    if scale or box:
        c=node(t,'ShaderNodeTexCoord'); m=node(t,'ShaderNodeMapping'); m.inputs['Scale'].default_value=(scale or 1,)*3; t.links.new(c.outputs['Object' if box else 'UV'],m.inputs[0]); t.links.new(m.outputs[0],i.inputs[0])
        if box: i.projection='BOX'; i.projection_blend=.3
    return i
def load(n,data=False):
    im=bpy.data.images.load(n,check_existing=True); im.colorspace_settings.name='Non-Color' if data else 'sRGB'; return im
def tint(t,out,mul=(1,1,1),gam=1.,sat=1.,val=1.):
    g=node(t,'ShaderNodeGamma'); g.inputs[1].default_value=gam; h=node(t,'ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; m=node(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m.inputs[0].default_value=1; m.inputs[7].default_value=(*mul,1)
    t.links.new(out,g.inputs[0]); t.links.new(g.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],m.inputs[6]); return m.outputs[2]
def scan(n,scale,mul=(1,1,1),gam=1.,sat=1.,val=1.,rough=1.,nor=1.,box=True,**k):
    """material from a downloaded scan"""
    m,t,o=mat(n); b=bsdf(t,o,**k); e=lambda f:next(A+n+'/'+f+x for x in ('.jpg','.png') if os.path.exists(A+n+'/'+f+x)); l=t.links
    l.new(tint(t,tnode(t,load(e('col')),scale,box).outputs[0],mul,gam,sat,val),b.inputs['Base Color'])
    q=node(t,'ShaderNodeMath',operation='MULTIPLY'); q.inputs[1].default_value=rough; l.new(tnode(t,load(e('rough'),True),scale,box).outputs[0],q.inputs[0]); l.new(q.outputs[0],b.inputs['Roughness'])
    if box: bump(t,tnode(t,load(e('disp'),True),scale,box).outputs[0],nor,.05,b.inputs['Normal'])
    else: w=node(t,'ShaderNodeNormalMap'); w.inputs[0].default_value=nor; l.new(tnode(t,load(e('nor'),True),scale).outputs[0],w.inputs[1]); l.new(w.outputs[0],b.inputs['Normal'])
    return m
def heights(n): 
    im=Image.open(next(A+n+'/disp'+x for x in ('.png','.jpg') if os.path.exists(A+n+'/disp'+x))); a=np.asarray(im).astype(float); a=a[...,0] if a.ndim==3 else a; a=(a-a.min())/(a.max()-a.min()); return a[::-1]
def sample(a,u,v):
    h,w=a.shape; x=np.mod(u,1)*w; y=np.mod(v,1)*h; i=x.astype(int); j=y.astype(int); f=x-i; g=y-j; i%=w; j%=h; i1=(i+1)%w; j1=(j+1)%h; return (a[j,i]*(1-f)+a[j,i1]*f)*(1-g)+(a[j1,i]*(1-f)+a[j1,i1]*f)*g
def water(col=(.90,.97,.95),d=.12): m=glassm(1.333,col+(1,),d,0); return m
def flesh(col,sss=.4,rad_=(1,.4,.2),scale=.06,rough=.3,coat=.4,spec=.5):
    m,t,o=mat('flesh'); b=bsdf(t,o,Base_Color=C(col) if isinstance(col,str) else (*col,1),Roughness=rough,Subsurface_Weight=sss,Subsurface_Scale=scale,Coat_Weight=coat,Coat_Roughness=.08); b.inputs['Subsurface Radius'].default_value=rad_; return m,t,b
def mottle(t,b,cols,scale,lo=.35,hi=.65,detail=5):
    r=node(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=lo; e[0].color=C(cols[0]); e[1].position=hi; e[1].color=C(cols[-1])
    for i,c in enumerate(cols[1:-1]): q=e.new(lo+(hi-lo)*(i+1)/(len(cols)-1)); q.color=C(c)
    t.links.new(noise(t,scale,detail),r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
# ---------- light ----------
def sky(n,rot=0,strength=1.,tilt=0,mul=None,gam=1.):
    w=bpy.context.scene.world.node_tree; b=next(q for q in w.nodes if q.type=='BACKGROUND'); e=node(w,'ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(A+n+'.hdr'); c=node(w,'ShaderNodeTexCoord'); m=node(w,'ShaderNodeMapping'); m.inputs['Rotation'].default_value=(rad(tilt),0,rad(rot)); w.links.new(c.outputs['Generated'],m.inputs[0]); w.links.new(m.outputs[0],e.inputs[0]); w.links.new(tint(w,e.outputs[0],mul,gam) if mul else e.outputs[0],b.inputs[0]); b.inputs[1].default_value=strength
def sun(az,el,power,col='#ffe2bd',size=1.):
    """az: where the light comes from, 0 behind the camera, 90 from the left, 180 from behind the bottle"""
    d=bpy.data.lights.new('sun','SUN'); d.energy=power; d.color=C(col)[:3]; d.angle=rad(size); o=add('sun',d); a=rad(az); v=Vector((-math.sin(a)*math.cos(rad(el)),-math.cos(a)*math.cos(rad(el)),math.sin(rad(el)))); o.rotation_euler=v.to_track_quat('Z','Y').to_euler(); return o
def outdoors(w,h,exp=0,look='AgX - Medium High Contrast'):
    scene(w,h,exp); v=bpy.context.scene.view_settings; v.view_transform='AgX'; v.look=look
def plaster(col='#ece7de',size=14,wall=None):
    m=paperm(col,9,.35); o=[quad(size,size,(0,0,0),m)]
    if wall: o.append(quad(size,size,(0,wall,0),m,(math.pi/2,0,0)))
    return o
def lying(i): return place(rbottle(i),(0,-.69,.4325),0,(-math.pi/2,0,0))
# ---------- things from nature ----------
def import_(n,size):
    """a downloaded model, one object per piece, each centred on the ground and `size` long"""
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}{n}/{n}.gltf'); out=[]
    for o in [q for q in bpy.data.objects if q not in old]:
        if o.type!='MESH': continue
        me=o.data.copy(); me.transform(o.matrix_world); c=np.zeros(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); lo,hi=c.min(0),c.max(0); k=size/max(hi-lo); me.transform(Matrix.Scale(k,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-(lo[2]+hi[2])/2))); out.append(bpy.data.objects.new(n,me))
    for q in [q for q in bpy.data.objects if q not in old and q not in out]: bpy.data.objects.remove(q)
    for o in out: bpy.context.collection.objects.link(o); o['h']=float((hi-lo)[2]*k); o.location=(0,0,-50)
    return out
def leafmesh(L,W,m,bend=.6,fold=.25,crinkle=.02,tip=1.6,seed=1,twist=0,base=.02,cup=0,n=90,k=36,teeth=0,lop=0):
    """a leaf or petal lying along +x from the origin. bend: how much it arches"""
    t=np.linspace(0,1,n); s=np.linspace(-1,1,k); T_,S=np.meshgrid(t,s,indexing='ij'); w=W*(np.sin(np.pi*np.clip(T_,0,1)**(1/tip)))**.8*.5+W*base*(1-T_)
    a=bend*t; dx=np.cos(a); dz=-np.sin(a); x=np.concatenate([[0],np.cumsum((dx[1:]+dx[:-1])/2)])*L/(n-1); z=np.concatenate([[0],np.cumsum((dz[1:]+dz[:-1])/2)])*L/(n-1)
    if teeth: w=w*(1-teeth*np.abs(S)**5*np.mod(-T_*24,1)*np.clip((T_-.06)*9,0,1))
    if lop: w=w*(1-lop*(S>0)*np.exp(-(T_/.16)**2))
    y=S*w; h=fold*np.abs(S)**1.3*w+cup*S*S*w; P=np.stack([T_*L,y],-1); h=h+crinkle*wob(P,9/L*1.2,seed)*np.abs(S)**.6+crinkle*.45*wob(P,34/L,seed+3)
    q=twist*T_; y,h=y*np.cos(q)-h*np.sin(q),y*np.sin(q)+h*np.cos(q); X=x[:,None]+h*np.sin(a)[:,None]; Z=z[:,None]+h*np.cos(a)[:,None]
    return grid(X,y,Z,m,np.stack([T_,(S+1)/2],-1).reshape(-1,2),name='leaf')
def leafpic(cols,veins=11,seed=1,vein=(.9,.9,.6),spots=.0,sharp=1.,w=1400,h=700,sweep=.20,fine_=1.):
    """leaf colours with a middle rib and side veins. cols: from rib to edge"""
    x,y=np.meshgrid(np.linspace(0,1,w),np.linspace(-1,1,h)); P=np.stack([x*3,y],-1); a=np.abs(y); n=wob(P,5,seed); n2=wob(P,26,seed+2); c0,c1,c2=[np.array([int(c[i:i+2],16)/255 for i in (1,3,5)]) for c in cols]
    k=np.clip(a*.8+.28*n+.10*n2,0,1)[...,None]; c=np.where(k<.5,c0+(c1-c0)*k*2,c1+(c2-c1)*(k*2-1))
    f=(x-sweep*a**1.2+.006*wob(P,14,seed+4))*veins; g=np.abs(f-np.round(f))/veins; v=np.exp(-(g/(.0035*sharp))**2)*np.clip(1.15-a,0,1); v2=np.exp(-(a/(.030*sharp*(1.15-x)))**2); fine=np.exp(-(np.abs(np.mod(f*6+.07*n2,1)-.5)/.16)**2)*np.clip(.9-a,0,1)*.13*fine_
    q=np.clip(np.maximum(v*.75,v2)+fine,0,1)[...,None]; c=c*(1-q*.62)+np.array(vein)*q*.62
    if spots: c=c*(1-spots*np.clip(wob(P,40,seed+7)-.7,0,1)[...,None])
    return c,np.maximum(np.maximum(v,v2)[...],fine*2)
def leafm(pic,rough=.45,through=.35,coat=.0,bumpy=.5,sheen=0,dist=.012):
    c,h=pic; m,t,o=mat('leaf'); b=node(t,'ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.15; i=tnode(t,image('leaf',c)); t.links.new(i.outputs[0],b.inputs['Base Color']); q=bump(t,tnode(t,image('leafh',h,True)).outputs[0],bumpy,dist,b.inputs['Normal']); q2=node(t,'ShaderNodeBump'); q2.inputs[0].default_value=.25; q2.inputs[1].default_value=.004; t.links.new(noise(t,60,6),q2.inputs['Height']); t.links.new(q2.outputs[0],q.inputs['Normal'])
    tr=node(t,'ShaderNodeBsdfTranslucent'); t.links.new(tint(t,i.outputs[0],(1,1,.8),.8,1.2),tr.inputs[0]); x=node(t,'ShaderNodeMixShader'); x.inputs[0].default_value=through; t.links.new(b.outputs[0],x.inputs[1]); t.links.new(tr.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0]); return m
def puddle(f,x0,x1,y0,y1,m,h=.02,n=700,z=0.,soft=.5):
    """still liquid where the field f(x,y) is above 0, with rounded edges"""
    X,Y=np.meshgrid(np.linspace(x0,x1,int(n*(x1-x0)/max(x1-x0,y1-y0))),np.linspace(y0,y1,int(n*(y1-y0)/max(x1-x0,y1-y0)))); F_=f(X,Y); q=np.clip(F_/soft,0,1); Z=h*np.sqrt(np.clip(1-(1-q)**2,0,1)); Z=np.where(F_<0,F_*h*4,Z); return grid(X,Y,Z+z,m,keep=F_>-.12,name='puddle')   # the edge dips under the ground, so it stays smooth
def pods(paths,m,r=.05):
    """vanilla pods: long thin tapering tubes"""
    out=[]
    for p in paths:
        cu=bpy.data.curves.new('pod','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=8; cu.resolution_u=24; cu.use_fill_caps=True; sp=cu.splines.new('NURBS'); sp.points.add(len(p)-1); sp.use_endpoint_u=True; sp.order_u=4
        for i,(c,q) in enumerate(zip(sp.points,p)): u=i/(len(p)-1); c.co=(*q,1); c.radius=.30+.75*math.sin(math.pi*min(1,u*.93+.05))**.55
        cu.materials.append(m); out.append(add('pod',cu))
    return out
def drops_on(seed,n,big=.030,label=True,trails=26,top=True):
    """rain on the standing bottle: beads, larger drops and a few that have run down"""
    q=np.random.default_rng(seed); V,F=ico(3); V=V.copy(); V[:,1]=np.where(V[:,1]>0,V[:,1]*.25,V[:,1]); it=[]; seen=[]
    H=2*RC+.03+CAP
    def one(a,z,s,tall,r):
        if not label and labels.Z0-s*tall<z<labels.Z0+labels.TALL+s*tall and abs(a)<labels.HALF+s/RC: return                   # keep the paper dry
        for b,y,t in seen:
            if abs((a-b)*RC)<(s+t)*.95 and abs(z-y)<(s*tall+t)*.95: return
        seen.append((a,z,s)); M=np.array(Matrix.Rotation(a,3,'Z')); it.append(((r*math.sin(a),-r*math.cos(a),z),M,(s,s*.55,s*tall)))
    def surf(z,a): return RC+.002 if z<2*RC-.03 and not(labels.Z0<z<labels.Z0+labels.TALL and abs(a)<labels.HALF) else RC+.0075 if z<2*RC-.03 else RC-.012
    for _ in range(trails):
        a=q.uniform(-1.5,1.5); z=q.uniform(.12,H-.1); s=q.uniform(.45,.75)*big
        if 2*RC-.05<z<2*RC+.06: continue
        one(a,z,s,q.uniform(1.5,2.6),surf(z,a))
    for _ in range(n):
        a=q.uniform(-1.6,1.6); z=q.uniform(.05,H-.03); s=big*float(np.clip(q.lognormal(-1.55,.62),.08,1))
        if 2*RC-.045<z<2*RC+.05: continue
        one(a,z,s,q.uniform(1,1.25),surf(z,a))
    o=[swarm(V,F,it,water(d=.02),'rain')]
    if top:
        V2=ico(3)[0].copy(); V2[:,2]=np.where(V2[:,2]<0,V2[:,2]*.1,V2[:,2]); it=[]
        for _ in range(170): r=RC*.93*math.sqrt(q.uniform()); a=q.uniform(0,6.28); s=big*float(np.clip(q.lognormal(-1.2,.6),.1,1.4)); it.append(((r*math.cos(a),r*math.sin(a),H+.0005),np.eye(3),(s,s,s*.5)))
        o.append(swarm(V2,F,it,water(d=.02),'rain'))
    return o
# ---------- Saresa: whole and crushed berries, brown sugar ----------
def skinm(cols,seed=0,scar=None):
    """aratilis skin: soft and slightly powdery, with pale flecks; the colour changes a little around the fruit"""
    m,t,b=flesh(cols[1],.28,(1,.22,.12),.03,.40,.10); b.inputs['Coat Roughness'].default_value=.30; b.inputs['Sheen Weight'].default_value=.10; mottle(t,b,cols,1.1+.1*seed,.32,.70,3); old=b.inputs['Base Color'].links[0].from_socket
    x=node(t,'ShaderNodeMix',data_type='RGBA'); t.links.new(ramp(t,noise(t,17,2),0,.17,.70,.78),x.inputs[0]); t.links.new(old,x.inputs[6]); x.inputs[7].default_value=C('#e0a07c'); t.links.new(x.outputs[2],b.inputs['Base Color']); bump(t,noise(t,30,5),.10,.006,b.inputs['Normal']); return m
RED=('#a81c26','#bd2b30','#cc4640'); BLUSH=('#bb3f35','#cb6245','#d68f56'); GREEN=('#4a7d1c','#639a2a','#86b242')
def fuzz(p,rad_,n,l,m,q):
    """short soft hairs along a line of points"""
    p=np.array(p); V=np.array([(-.5,0,0),(.5,0,0),(0,0,1.)]); F=np.array([(0,1,2)]); it=[]
    for _ in range(n): u=q.uniform(0,len(p)-1.001); i=int(u); c=p[i]+(p[i+1]-p[i])*(u-i); d=Vector(q.normal(size=3)).normalized(); it.append((c+np.array(d)*rad_,np.array(d.to_track_quat('Z','Y').to_matrix()),(l*.05,1,l*q.uniform(.5,1.2))))
    return swarm(V,F,it,m,'fuzz')
def tipmesh():
    """the small dark crown left by the flower, with five lobes"""
    a=np.linspace(0,2*math.pi,81); g=np.linspace(0,1,14); A_,G=np.meshgrid(a,g,indexing='ij'); R_=G*.155*(1+.16*np.cos(5*A_)*G); Z=.055+.075*np.exp(-((G-.62)/.22)**2)*(1+.35*np.cos(5*A_))-.075*np.clip((G-.75)/.25,0,1)**2; return R_*np.cos(A_),R_*np.sin(A_),Z
def berries(spots,seed=1):
    """whole aratilis: mostly ripe red, some blush, a few green; dark crown at the tip, fuzzy stalk. spots: (x, y, z, size)"""
    q=np.random.default_rng(seed); V,F=ico(5); out=[]; crown=simple(Base_Color=C('#2b2118'),Roughness=.75); halo=simple(Base_Color=C('#b08a4a'),Roughness=.6); st=simple(Base_Color=C('#7d8a4a'),Roughness=.85); hair=simple(Base_Color=C('#c9cc98'),Roughness=.8); base=[]
    X,Y,Z=tipmesh(); tip=grid(X,Y,Z,crown,name='tip'); tipd=tip.data; bpy.data.objects.remove(tip); hal=blob(.185,3,halo,.10,5,0,3,(1,1,.12)); hald=hal.data; bpy.data.objects.remove(hal)
    for k,(c,sq) in enumerate(((RED,.95),(RED,.93),(RED,.97),(BLUSH,.98),(BLUSH,.95),(GREEN,1.06))):
        W=V*(1+.018*wob(V,2.0,k+seed)+.004*wob(V,9,k))[:,None]*np.array([1,1,sq]); d=np.hypot(V[:,0],V[:,1]); W[:,2]+=np.where(V[:,2]>0,-.05*np.exp(-(d/.24)**2),.07*np.exp(-(d/.18)**2)); o=npmesh('berry',W,F,skinm(c,k)); base.append(o.data); bpy.data.objects.remove(o)
    for i,(x,y,z,r) in enumerate(spots):
        k=int(q.choice(6,p=(.27,.25,.22,.11,.09,.06))); g=k==5; r=r*(.82 if g else 1); z=z*(.82 if g else 1); e=add('b',None); e.location=(x,y,z); t=q.uniform(.75,2.3); a=q.uniform(0,6.28)   # they rest on their side, crown or stalk showing
        e.rotation_euler=Euler((0,t,a)); e.scale=(r,r,r); sq=(.95,.93,.97,.98,.95,1.06)[k]
        for d,zz in ((base[k],0),(tipd,.905*sq),(hald,.935*sq)): o=add('berry',d); o.parent=e; o.location=(0,0,zz)
        if q.uniform()<.42 and 1.15<t<2.0:
            L=q.uniform(2.0,3.1); w=q.uniform(-.7,.7); u=np.linspace(0,1,9); p=[(w*v*v*.9,.35*w*math.sin(2*v),-.94*sq-L*v) for v in u]; c=tubec(p,.060,st,6); c.parent=e
            nb=blob(.12,i,st,.08,3,0,3,(1,1,.55)); nb.parent=e; nb.location=(0,0,-.98*sq); nb2=blob(.085,i,st,.10,3,0,3); nb2.parent=e; nb2.location=p[-1]; h=fuzz(p,.050,420,.16,hair,q); h.parent=e
        out.append(e)
    return out
def juicem(d=60): return glassm(1.35,(.99,.52,.26,1),d,0)
def pulpm():
    m,t,b=flesh('#e2b878',.8,(1,.58,.26),.06,.12,.9); mottle(t,b,('#c98f4e','#e0b472','#efd29c'),9,.3,.72); bump(t,noise(t,55,3),.30,.006,b.inputs['Normal']); return m
def seedy(P,N,n,size,q,m):
    """thousands of tiny seeds sitting on the pulp"""
    V,F=ico(1); i=q.choice(len(P),n); return swarm(V,F,[(P[j]+N[j]*size*.35+q.normal(0,size*.6,3),spin(q),(size*1.25,size*.95,size*.9)) for j in i],m,'seeds')
def smash(x,y,r,seed,z=0.,flat_=None):
    """an opened aratilis: ridged cream pulp full of tiny seeds, coming out of its torn red skin"""
    q=np.random.default_rng(seed); V,F=ico(6); fl=q.uniform()<.55 if flat_ is None else flat_; pm=pulpm(); sm=skinm(RED,seed%3); sd=flesh('#e6bf80',.6,(1,.62,.3),.03,.16,.8)[0]; ph=np.arctan2(V[:,1],V[:,0]); side=np.hypot(V[:,0],V[:,1])
    k=1+.15*side*np.abs(np.cos(5.5*ph+1.5*V[:,2]+.5*wob(V,2,seed+7)))**.7-.08+.06*wob(V,3,seed)+.025*wob(V,11,seed+1)+(.24*wob(V,2.6,seed+5)+.11*wob(V,6,seed+6) if fl else 0); W=V*k[:,None]*r*(np.array([1.42,1.22,.36]) if fl else np.array([.92,.86,1.0])); N=V/np.linalg.norm(V,axis=1)[:,None]
    e=add('open',None); o=npmesh('pulp',W,F,pm); o.parent=e; keep=np.where(V[:,2]>(-.1 if fl else -.25))[0]; c=seedy(W[keep],N[keep],1500 if fl else 950,r*.024,q,sd); c.parent=e
    tear=V[:,2]+.20*wob(V,2.6,seed+1)+.07*wob(V,8,seed+2)+.30*V[:,0]; K=F[(tear[F]<(-.02 if not fl else -.12)).all(1)]; S=V*(1.04+.03*wob(V,3,seed+4))[:,None]*(1+(.10*wob(V,4,seed+12) if fl else .03*wob(V,3,seed+12)))[:,None]*r*(np.array([1.55,1.36,.42]) if fl else np.array([1.02,.97,1.04])); S[:,:2]*=(1+.16*np.clip(tear+.55,0,1))[:,None]
    p=npmesh('skin',S,K,sm); so=p.modifiers.new('s','SOLIDIFY'); so.thickness=r*.045; so.offset=1; p.parent=e
    g=V[:,2]+.22*wob(V,3,seed+8)+.10*wob(V,9,seed+9); K=F[(g[F]>.50).all(1)]; a=q.uniform(0,6.28); p=npmesh('skin',V*(1+.06*wob(V,4,seed+3))[:,None]*r*np.array([1.05,.95,.55]),K,sm,at=(x+r*1.75*math.cos(a),y+r*1.55*math.sin(a),z-r*.18)); p.rotation_euler=(q.uniform(-.25,.25),q.uniform(-.25,.25),a); so=p.modifiers.new('s','SOLIDIFY'); so.thickness=r*.045
    e.location=(x,y,z+r*(.27 if fl else .84)); e.rotation_euler=(0,0,q.uniform(0,6.28)) if fl else (q.uniform(.5,1.0),q.uniform(-.3,.3),q.uniform(-.6,.6))
    v,f=ico(1); it=[]
    for _ in range(300): a=q.uniform(0,6.28); d=r*(1.1+abs(q.normal(0,.7))); it.append(((x+d*math.cos(a),y+d*math.sin(a),z+r*.035),spin(q),(r*.030,r*.024,r*.022)))
    swarm(v,f,it,sd,'loose')
def aleaves(spots,seed=2):
    """aratilis leaves: long, toothed, soft to the touch, with a lopsided foot. spots: (x, y, z, size, turn)"""
    out=[]
    for i,(x,y,z,s_,rz) in enumerate(spots):
        pic=leafpic((('#8a9c62','#66804c','#50693c'),('#98a870','#748c58','#5b7446'))[i%2],7,seed+i%3,(.78,.82,.60),.10,.8,sweep=.34,fine_=.25); m=leafm(pic,.78,.24,.0,.8,.5,.020); bd=.30+.10*(i%3); out.append(put(leafmesh(1.25,.50,m,bd,.26,.020,1.75,seed+i,.12*(i%3-1),.05,.12,220,90,.085,.45),(x,y,z),(0,-math.degrees(bd/2)+3,rz),s_))
    return out
def blossoms(spots,seed=4):
    """white aratilis flowers, five crumpled petals. spots: (x, y, z, tilt, turn)"""
    q=np.random.default_rng(seed); m,t,b=flesh('#fbfaf5',.35,(1,1,.9),.02,.6,0); ye=simple(Base_Color=C('#e3b52e'),Roughness=.6); gr=simple(Base_Color=C('#8fa83e'),Roughness=.6)
    for x,y,z,tl,rz in spots:
        e=add('flower',None)
        for i in range(5): o=leafmesh(.155,.150,m,.35,.12,.0022,2.4,seed+i,0,.10,.10,40,24); o.parent=e; o.rotation_euler=(0,-rad(q.uniform(10,24)),i*2*math.pi/5+q.uniform(-.1,.1)); o.location=(0,0,.02)
        o=blob(.026,2,gr,.08,4,0,3,(1,1,1.1)); o.parent=e; o.location=(0,0,.035); V,F=ico(1); it=[]
        for _ in range(46): a=q.uniform(0,6.28); d=q.uniform(.030,.058); it.append(((d*math.cos(a),d*math.sin(a),q.uniform(.045,.075)),np.eye(3),(.0062,.0062,.0062)))
        o=swarm(V,F,it,ye,'pollen'); o.parent=e; e.location=(x,y,z); e.rotation_euler=(rad(tl),0,rad(rz))
def juice(spots,seed,x0,x1,y0,y1,z=0.,h=.018,m=None):
    q=np.random.default_rng(seed); drops=[]
    for x,y,r in spots:
        for _ in range(int(60*r/.2)): a=q.uniform(0,6.28); d=r*(1.2+abs(q.normal(0,1.3))); drops.append((x+d*math.cos(a),y+d*math.sin(a),r*float(np.clip(q.lognormal(-2.6,.55),.025,.24)),a))
    def f(X,Y):
        P=np.stack([X,Y],-1); o=np.full(X.shape,-1.)
        for x,y,r in spots: d=np.hypot(X-x,Y-y)/r; o=np.maximum(o,1.25-d+.22*wob(P,5.5/r*.5,int(abs(x*97+y*31))+3)+.10*wob(P,14/r*.5,7))
        return o
    m=m or juicem(); V,F=ico(4); V=V.copy(); V[:,2]=np.where(V[:,2]<0,V[:,2]*.1,V[:,2]); swarm(V,F,[((x,y,z+.0004),np.array(Matrix.Rotation(a,3,'Z')),(r*1.45,r,min(r*.5,.02))) for x,y,r,a in drops],m,'drops')
    return puddle(f,x0,x1,y0,y1,m,h,1100,z,.35)
def sugar(spots,seed,n,z=0.,size=.0115):
    """brown sugar: heaps of small amber crystals. spots: (x, y, spread, height)"""
    q=np.random.default_rng(seed); V=np.array([(a,b,c) for a in (-1,1) for b in (-1,1) for c in (-1,1)],float); F=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); out=[]
    ms=[]
    for c in ('#a8662c','#c98d4b','#8a4c1d'): m,t,b=flesh(c,.35,(1,.6,.3),.03,.25,.3); b.inputs['Transmission Weight'].default_value=.35; ms.append(m)
    for j,m in enumerate(ms):
        it=[]
        for x,y,r,h in spots:
            for _ in range(int(n/3)): d=abs(q.normal(0,.5))*r; a=q.uniform(0,6.28); e=max(0,1-d/r); it.append(((x+d*math.cos(a),y+d*math.sin(a),z+h*e*e*q.uniform(.2,1)+.008),spin(q),size*q.uniform(.5,1.15)))
        o=swarm(V,F,it,m,'sugar'); o.data.shade_flat(); out.append(o)
    for x,y,r,h in spots:
        if h>.04: X,Y=np.meshgrid(np.linspace(x-r,x+r,90),np.linspace(y-r,y+r,90)); e=np.clip(1-np.hypot(X-x,Y-y)/r,0,1); grid(X,Y,z+h*e*e*.8-.01,ms[0])
    return out
def ring_of(q,n,r0,r1,size,z=0.,gap=.94,avoid=(),half=None,squash=1.):
    """n places around the bottle that do not touch each other"""
    p=[]
    for _ in range(n*60):
        a=q.uniform(*(half or (0,6.283))); d=q.uniform(r0,r1); s=size*q.uniform(.82,1.15); x,y=d*math.cos(a),d*math.sin(a)*squash
        if all(math.hypot(x-u,y-v)>(s+t)*gap for u,v,_,t in p) and all(math.hypot(x-u,y-v)>s+t for u,v,t in avoid): p.append((x,y,z+s*.93,s))
        if len(p)>=n: break
    return p
def s_saresa(k):
    q=np.random.default_rng(5); B_=.102
    if k=='b':
        scene(2000,2000,.05,.45); plaster('#eee9e1'); softbox((-5,3.5,5.5),(0,0,0),1.3,1.3,620,'#fff4e6',.5); softbox((5,-3,5),(0,0,0),3,3,120,'#eef3ff'); lying(5)
        lv=[(-1.62,.62,.05,.98,34),(1.02,1.18,.05,.95,-22),(2.02,-1.30,.05,1.0,190),(-.72,-1.62,.05,.92,158)]; aleaves(lv); sm=[(-.98,-.50,.112),(1.02,.42,.115),(.88,-1.02,.108),(-.90,1.10,.108),(-1.45,-.95,.105),(1.50,-.30,.105)]; blossoms([(-1.38,.18,.04,6,20),(.42,1.42,.04,-5,50),(1.52,.72,.09,8,10)])
        berries(ring_of(q,74,.72,1.95,B_,avoid=[(0,0,.58),(0,.45,.56),(0,-.45,.58),(-1.38,.18,.16),(.42,1.42,.16),(1.52,.72,.16)]+[(x,y,r*1.9) for x,y,r in sm]),3); juice(sm,4,-2.2,2.2,-2.2,2.2,h=.016); [smash(x,y,r,i+3,flat_=i%2==0) for i,(x,y,r) in enumerate(sm)]; sugar([(1.38,.05,.42,.08),(-1.50,-.38,.36,.06),(.05,1.62,.40,.04)],2,6500); cam((0,0,12),(0,0,.2),124,8,(0,0,.8)); return
    scene(1600,2000,.05,.45) if k=='a' else scene(2400,1600,.05,.45); plaster('#eee9e1',30,4.5); softbox((-4.4,-2.2,4.6),(0,0,.5),1.2,1.2,520,'#fff3e4',.5); softbox((3.6,2.2,2.6),(0,0,.6),.8,2.4,150,'#ffe9dc'); softbox((3,-6,3),(0,0,.6),3,3,110,'#f2f5ff'); place(rbottle(5),(0,0,0),{'d':15,'c':-14}.get(k,4))
    sm=[(-.62,-.60,.118),(.60,-.66,.122),(1.02,-.42,.112),(-1.05,-.40,.110),(.98,-1.00,.116),(-.98,-.98,.112)]; fl=[(-.33,-.93,.03,14,0),(1.42,-.62,.03,16,40)]; aleaves([(-1.75,.28,.05,1.0,-12),(.62,.52,.05,1.05,12),(-.22,-1.66,.02,.80,188),(1.95,-.98,.02,.80,168)]); blossoms(fl)
    av=[(x,y,r*1.8) for x,y,r in sm]+[(0,0,.45),(0,-.72,.27)]+[(a,b,.15) for a,b,*_ in fl]; berries([p for p in ring_of(q,88,.54,2.15,B_,avoid=av,squash=.80) if not(p[1]<-.35 and abs(p[0])<.30)],3); juice(sm,4,-2.4,2.4,-2.2,1.2,h=.016); [smash(x,y,r,i+3,flat_=i in (0,1,3,5)) for i,(x,y,r) in enumerate(sm)]; sugar([(.98,-1.42,.42,.07),(-1.28,-1.22,.38,.06)],2,7500)
    if k=='a': cam((.25,-9.5,2.1),(0,0,.60),122,5.6,(0,-.43,.6))
    if k=='c': cam((-2.6,-6.6,1.15),(.05,0,.60),72,4.,(-.1,-.43,.6))
    if k=='d': cam((1.5,-4.4,1.0),(.40,-.36,.33),88,3.6,(.55,-.62,.2))
# ---------- Elemi: bark, drops of resin, pink pepper ----------
def resinm(col=(.99,.82,.34),d=3.0,milk=.22):
    """fresh resin: clear yellow with milky parts"""
    m,t,o=mat('resin'); g=node(t,'ShaderNodeBsdfPrincipled'); g.inputs['Base Color'].default_value=(1,.97,.88,1); g.inputs['Transmission Weight'].default_value=1; g.inputs['IOR'].default_value=1.5; t.links.new(ramp(t,noise(t,7,6),.03,.38,.40,.72),g.inputs['Roughness'])
    b=node(t,'ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=C('#f1dfa9'); b.inputs['Subsurface Weight'].default_value=.8; b.inputs['Subsurface Scale'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(1,.7,.3); b.inputs['Roughness'].default_value=.3; b.inputs['Coat Weight'].default_value=.6
    x=node(t,'ShaderNodeMixShader'); t.links.new(ramp(t,noise(t,3.4,5),0,min(1,milk*3.2),.42,.70),x.inputs[0]); t.links.new(g.outputs[0],x.inputs[1]); t.links.new(b.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0])
    v=node(t,'ShaderNodeVolumeAbsorption'); v.inputs[0].default_value=(*col,1); v.inputs[1].default_value=d; t.links.new(v.outputs[0],o.inputs[1]); return m
def resins(spots,seed):
    """lumps and tears of resin. spots: (x, y, z, size)"""
    ms=[resinm(milk=a) for a in (.08,.22,.34)]; q=np.random.default_rng(seed); out=[]
    for i,(x,y,z,r) in enumerate(spots):
        o=blob(r,seed*13+i,ms[i%3],.20,1.9,.022,5,(1,q.uniform(.7,1),q.uniform(.62,.95))); o.rotation_euler=(q.uniform(-.4,.4),q.uniform(-.4,.4),q.uniform(0,6.28)); o.location=(x,y,z+r*.62); out.append(o)
    return out
def pepper(spots,seed,r=.047):
    """pink peppercorns, some with their papery shells broken"""
    q=np.random.default_rng(seed); V,F=ico(4); out=[]
    for j,cols in enumerate((('#a33346','#cf5868','#e39a9c'),('#8e2438','#c04256','#d9777f'),('#b9566a','#dd8a92','#efc0ba'))):
        m,t,b=flesh(cols[1],.18,(1,.3,.25),.02,.42,.25); mottle(t,b,cols,26,.3,.7); bump(t,noise(t,60,5),.35,.004,b.inputs['Normal']); W=V*(1+.035*wob(V,5,j)+.03*wob(V,13,j+5))[:,None]; d=np.hypot(V[:,0],V[:,1]); W[:,2]-=np.where(V[:,2]>0,.16*np.exp(-(d/.14)**2),0)
        it=[((x,y,z+r*s*.95),spin(q),r*s) for i,(x,y,z,s) in enumerate(spots) if i%3==j]; out.append(swarm(W,F,it,m,'pepper'))
        k=F[(V[F][:,:,2]+.25*wob(V,6,j)[F]>.15).all(1)]; it=[((x+q.uniform(-.2,.2),y+q.uniform(-.2,.2),z+r*.25),np.array(Euler((q.uniform(-.5,.5)+(3.14 if q.uniform()<.6 else 0),q.uniform(-.5,.5),q.uniform(0,6.28))).to_matrix()),r*1.03) for x,y,z,s in spots[j::11]]; out.append(swarm(W,k,it,m,'shell'))
    return out
def scatter(q,n,r0,r1,avoid=(),z=0.,squash=1.,power=.7,gap=.09,box=None):
    p=[]
    for _ in range(n*30):
        a=q.uniform(0,6.283); d=r0+(r1-r0)*q.uniform()**power; x,y=(q.uniform(*box[0]),q.uniform(*box[1])) if box else (d*math.cos(a),d*math.sin(a)*squash)
        if all(math.hypot(x-u,y-v)>t for u,v,t in avoid) and all(math.hypot(x-u[0],y-u[1])>gap for u in p): p.append((x,y,z,q.uniform(.78,1.18)))
        if len(p)>=n: break
    return p
def s_elemi(k):
    q=np.random.default_rng(9)
    def barks(spec):
        b=import_('bark_debris_01',1.)
        for i,(x,y,z,s,rx,ry,rz) in enumerate(spec): o=copy(b[i%len(b)]); put(o,(x,y,z),(rx,ry,rz),s)
    if k=='b':
        scene(2000,2000,.02,.40); plaster('#e9e2d5'); softbox((-5,3.5,5.0),(0,0,0),1.1,1.1,640,'#fff0da',.5); softbox((5,-3,5),(0,0,0),3,3,100,'#eef3ff'); lying(1)
        barks([(-1.30,.80,.16,1.5,0,0,20),(1.32,-.75,.16,1.6,0,0,200),(1.25,1.05,.14,1.2,0,0,100),(-1.25,-1.15,.14,1.3,0,0,300)]); rs=[(-1.05,-.10,0,.20),(-1.42,-.35,0,.13),(-.85,.42,0,.10),(1.0,.18,0,.17),(1.36,.35,0,.12),(.92,-1.25,0,.13),(-.55,1.30,0,.17),(.15,1.42,0,.11),(-.45,-1.35,0,.14),(.25,-1.25,0,.09),(-1.62,.15,0,.09),(.72,.80,0,.08)]; resins(rs,4); pepper(scatter(q,230,.7,2.2,[(0,0,.56),(0,.45,.55),(0,-.45,.56)]+[(x,y,r*.95) for x,y,_,r in rs]+[(-1.30,.80,.55),(1.32,-.75,.6)]),3); cam((0,0,12),(0,0,.2),124,8,(0,0,.8)); return
    scene(1600,2000,.0,.32) if k=='a' else scene(2400,1600,.0,.32); plaster('#dfd5c4',30,5); area((-3.6,3.2,3.0),(0,0,.4),.8,.8,520,'#ffe3b8'); softbox((-3.2,-3.8,3.6),(0,0,.6),1.6,1.6,260,'#fff3e2',.5); softbox((3.6,-3.4,1.6),(0,0,.6),.9,2.6,60,'#eef3ff'); place(rbottle(1),(0,0,0),{'d':-15,'c':15}.get(k,4))
    barks([(-1.15,.55,.22,1.9,10,0,15),(1.20,.62,.25,2.0,8,0,190),(-1.9,-.45,.14,1.3,0,0,70),(1.95,-.25,.15,1.4,0,0,250),(.1,1.35,.30,2.2,20,0,5),(.98,-1.15,.09,.8,0,0,40)])
    rs=[(-.76,-.42,0,.21),(-1.12,-.72,0,.14),(-.52,-.88,0,.10),(.74,-.40,0,.17),(1.18,-.62,0,.21),(.52,-.92,0,.085),(1.55,-1.0,0,.13),(-1.62,-1.05,0,.16),(-.95,.42,.24,.15),(1.42,-.12,0,.15),(-1.35,.5,.20,.10),(-.18,-1.18,0,.07)]; resins(rs,4)
    pepper([p for p in scatter(q,300,.52,2.6,[(0,0,.5)]+[(x,y,r) for x,y,z,r in rs if z==0]+[(-1.15,.55,.6),(1.2,.62,.62)],squash=.85) if p[1]<.25],3)
    if k=='a': cam((.25,-9.5,2.0),(0,0,.60),122,5.6,(0,-.43,.6))
    if k=='c': cam((2.6,-6.6,1.05),(0,0,.58),72,4.,(.1,-.43,.6))
    if k=='d': cam((-1.7,-4.2,.95),(-.50,-.30,.34),80,3.2,(-.76,-.5,.25))
# ---------- Ylang Sunrise: the sun coming up over the sea ----------
def skyto(n,az,strength=1.,**k):
    """turn a sky so that its sun stands at `az` degrees to the right of straight ahead"""
    im=bpy.data.images.load(A+n+'.hdr'); w,h=im.size; a=np.empty(w*h*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[...,:3].sum(-1); a=a[:h//4*4,:w//4*4].reshape(h//4,4,w//4,4).mean((1,3)); j,i=np.unravel_index(a.argmax(),a.shape); t=2*math.pi*((i+.5)/a.shape[1]-.5); th=-math.degrees(t); sky(n,th-(90-az),strength,**k); el=((j+.5)/a.shape[0]-.5)*180; print('sun of',n,'height',round(el,1),flush=True); return el
def petalset(kind=0):
    c,v=leafpic(('#d9c22f','#f2d23a','#f8e27c') if kind==0 else ('#b9bf40','#dfd04a','#ecdf72'),5,3+kind,(1,.93,.55),sharp=.5); g=np.linspace(0,1,c.shape[1])[None,:,None]; base=np.array([.45,.33,.12]); e=np.exp(-(g/.07)**2)*.8; return leafm((c*(1-e)+base*e,v*.6),.42,.42,.15,.35,dist=.006)
def ylang(loc,s=1.,seed=1,rot=(0,0,0),droop=1.,m=None):
    """a ylang-ylang flower: six long curling petals around a small brown heart"""
    q=np.random.default_rng(seed); e=add('ylang',None); m=m or petalset()
    for i in range(6):
        o=leafmesh(q.uniform(.92,1.22),q.uniform(.15,.20),m,q.uniform(1.1,2.3)*droop,q.uniform(-.2,.45),.030,1.35,seed*10+i,q.uniform(-1.9,1.9),.10); o.parent=e; o.rotation_euler=(0,-rad(q.uniform(18,48)),i*math.pi/3+q.uniform(-.16,.16)); o.location=(0,0,.03+.02*(i%2))
    h,t,b=flesh('#7a5b22',.2); bump(t,noise(t,90,4),.6,.01,b.inputs['Normal']); o=blob(.075,seed,h,.05,4,.03,4,(1,1,.55)); o.parent=e; o.location=(0,0,.06); e.location=loc; e.rotation_euler=[rad(a) for a in rot]; e.scale=(s,s,s); return e
def coconut(loc,r=.74,rot=(0,0,0),seed=1,cut=0.):
    """half a coconut: white flesh in a hairy brown shell. cut: how ragged the edge is"""
    n,p=260,70; a=np.linspace(0,2*math.pi,n+1); e=add('coconut',None); fl,t,b=flesh('#fbf8f0',.7,(1,.9,.75),.08,.5,0); bump(t,noise(t,24,6),.18,.006,b.inputs['Normal'])
    hs,t2,b2=flesh('#5b3a20',0,rough=.85,coat=0); mottle(t2,b2,('#2f1c10','#5e3d22','#8c6540'),6,.3,.7,8); bump(t2,noise(t2,9,9,stretch=(1,1,.12)),.9,.04,b2.inputs['Normal'])
    def lathe(prof,m,rough=0.,sd=0):
        P=np.array(prof); A_,I=np.meshgrid(a,np.arange(len(P)),indexing='ij'); R_=P[:,0][I]; Z_=P[:,1][I]; X,Y=R_*np.cos(A_),R_*np.sin(A_)
        if rough: k=1+rough*wob(np.stack([X,Y,Z_],-1)/r,7,sd)+rough*.5*wob(np.stack([X,Y,Z_],-1)/r,19,sd+1); X,Y,Z_=X*k,Y*k,Z_*k
        if cut: Z_=Z_+np.where(Z_>-.12*r,cut*wob(np.stack([np.cos(A_),np.sin(A_)],-1),3,sd+5),0)
        o=grid(X,Y,Z_,m); o.parent=e; return o
    T_=np.linspace(-math.pi/2,0,p); out=[(r*.93*math.cos(t),r*1.02*math.sin(t)) for t in T_]; inn=[(r*.76*math.cos(t),r*.84*math.sin(t)) for t in T_[::-1]]
    lathe(out+[(r*.925,.004),(r*.90,.010),(r*.79,.010),(r*.768,.004)]+inn,fl,.004,seed); sh=[(r*math.cos(t),r*1.08*math.sin(t)) for t in T_]; lathe(sh+[(r*.998,.012),(r*.965,.016),(r*.932,.006)],hs,.016,seed+3); e.location=loc; e.rotation_euler=[rad(q) for q in rot]; return e
def salt(spots,seed,n,z=0.):
    """coarse sea salt. spots: (x, y, spread, height)"""
    q=np.random.default_rng(seed); V=np.array([(a,b,c) for a in (-1,1) for b in (-1,1) for c in (-1,1)],float); F=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); m,t,b=flesh('#ffffff',.8,(1,1,1),.05,.18,0); b.inputs['Transmission Weight'].default_value=.18; bump(t,noise(t,40,4),.3,.006,b.inputs['Normal']); it=[]
    for x,y,r,h in spots:
        for _ in range(n): d=min(abs(q.normal(0,.5)),.98)*r; a=q.uniform(0,6.28); e=max(0,1-d/r); s=float(np.clip(q.lognormal(-4.25,.5),.006,.036)); it.append(((x+d*math.cos(a),y+d*math.sin(a),z+h*e*q.uniform(.1,1)+s*.7),spin(q),(s*q.uniform(.7,1.2),s*q.uniform(.7,1.2),s*q.uniform(.5,1.1))))
    o=swarm(V,F,it,m,'salt'); o.data.shade_flat(); return o
def sea(level=0.,x=60,y0=-14,y1=260,m=None,calm=1.,n=1100):
    """shallow sea, finer near the camera"""
    s=np.linspace(-1,1,n); u=np.linspace(0,1,n); X,Y=np.meshgrid(x*np.sinh(3.4*s)/math.sinh(3.4),y0+(y1-y0)*(np.exp(4.6*u)-1)/(math.exp(4.6)-1)); P=np.stack([X*.55,Y],-1); d=np.exp(-np.abs(Y)/16); Z=level+calm*(.012*wob(P,3.2,3)*d+.006*wob(P,9,5)*d+.020*wob(P,.8,8))
    r=np.hypot(X,Y); Z+=calm*.010*np.sin(16*r)*np.exp(-((r-.8)/.55)**2)
    if not m: m,t,o=mat('sea'); b=bsdf(t,o,Base_Color=(.16,.11,.10,1),Roughness=.035,IOR=1.33); b.inputs['Specular IOR Level'].default_value=.75
    return grid(X,Y,Z,m)
def rock(loc,r,sq,seed,m,sub=6): V,F=ico(sub); W=V*(1+.10*wob(V,1.8,seed)+.035*wob(V,6,seed+1)+.010*wob(V,22,seed+2))[:,None]; W[:,2]=np.where(W[:,2]>.55,.55+(W[:,2]-.55)*.12,W[:,2]); return npmesh('rock',W*r*np.array(sq),F,m,at=loc)
def s_ylang(k):
    q=np.random.default_rng(4)
    if k=='b':
        scene(2000,2000,.0,.62,'#eed9ee'); plaster('#f3e6da'); sun(118,34,6.6,'#ffc79a',1.4); softbox((3,-5,7),(0,0,0),4,4,420,'#fbeef0'); lying(2)
        ylang((-1.12,.75,.02),.92,1); ylang((1.22,.85,.02),.95,2); ylang((-1.25,-1.10,.02),.85,3); ylang((.98,-1.55,.02),.8,6); coconut((1.45,-.42,.67),.62,(24,-20,0),2); coconut((-1.75,-.05,.59),.55,(8,40,0),5); salt([(-.75,-.45,.35,.05),(.55,1.35,.42,.05),(.2,-1.3,.4,.03)],2,1500); cam((0,0,12),(0,0,.2),124,8,(0,0,.8)); return
    outdoors(*((1600,2000) if k=='a' else (2400,1600)),.10); skyto('alkantstrand_sunrise',{'a':4.6,'c':20,'d':29}[k],.24,mul=(1.25,.80,.56),gam=1.25); sun({'a':184.6,'c':200,'d':209}[k],7,6.5,'#ff8a3d',.9); softbox((-2.4,-6,3.4),(0,0,.6),2.4,2.4,230,'#ffc9a8',.4); softbox((3.8,-3.2,2.0),(0,0,.6),1.0,2.6,80,'#e6a9cf')
    st=scan('coast_sand_01',.55,(.80,.70,.66),1.1,.8,.8,.45); sea(-.10); rock((0,.05,-.28),1.0,(1.55,1.15,.52),3,st); place(rbottle(2),(0,0,.005),{'d':-17,'c':-7}.get(k,4))
    ylang((-1.02 if k!='d' else -1.10,-.50,.30),.78 if k!='d' else .66,1,(52,-14,-22 if k!='d' else -48),.8); ylang((.92,-.70,.20),.62,2,(46,16,10),.8); ylang((-1.42,-.10,.20),.66,7,(30,-20,70),.9); coconut((1.30,.42,.30),.66,(38,-16,0),2); coconut((-1.55,.80,.20),.60,(34,24,0),5); salt([(.25,-.78,.34,.05),(-.42,-.72,.26,.03)],2,1100,.0)
    if k=='a': cam((.15,-9.5,1.55),(0,0,.64),112,6,(0,-.43,.6))
    if k=='c': cam((-1.5,-7.6,.95),(.10,0,.62),70,4.5,(0,-.43,.6))
    if k=='d': cam((-1.9,-4.0,1.05),(-.42,-.25,.42),78,3.2,(-.7,-.45,.25))
# ---------- Ilocos: the sand dunes ----------
def dunes(m,x=34,near=-9,far=95,n=1500,big=1.,flat_=(2.2,9)):
    """rippled sand running back into tall dunes with sharp crests; a shallow dip holds the bottle"""
    t=np.linspace(-1,1,n); X=x*np.sinh(4.0*t)/math.sinh(4.0); u=np.linspace(0,1,n); c=-near/(far-near); g=lambda v:np.sinh(4.6*(v-.42)); Y=near+(far-near)*(g(u)-g(0))/(g(1)-g(0)); X,Y=np.meshgrid(X,Y); P=np.stack([X,Y],-1); R_=np.hypot(X,Y)
    def crest(v): p=np.mod(v,1); return np.where(p<.68,np.sin(p/.68*math.pi/2)**1.5,1-((p-.68)/.32)**.85)
    k=np.clip((R_-flat_[0])/(flat_[1]-flat_[0]),0,1); k=k*k*(3-2*k)*(Y>-3); Z=big*k*(2.9*crest((X*.55+Y*.80+3.0*np.sin(X*.16+Y*.05+.6)+1.0*np.sin(X*.42+2))/17+.36)+1.0*crest((X*-.35+Y*.9+1.5*np.sin(X*.30))/11+.1))
    w=(Y*.93+X*.24+.22*wob(P,1.1,5)+.05*wob(P,4,6)); q=w*6.283/.30; rip=np.sin(q+.5*np.sin(q)); fade=np.exp(-R_/26); Z+=.020*rip*fade*(.72+.28*wob(P,.7,9))+.010*wob(P,2.5,2)*fade
    calm=np.clip((R_-.42)/.5,0,1); Z=Z*calm**.7+.050*np.exp(-((R_-.50)/.11)**2)*(1+.35*wob(P,5,4)); return grid(X,Y,Z,m)
def sandm(cols=('#bd8c5c','#d3a577','#e4c097')):
    m,t,o=mat('sand'); b=bsdf(t,o,Roughness=.92); b.inputs['Specular IOR Level'].default_value=.25; r=node(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.30; e[0].color=C(cols[0]); e[1].position=.72; e[1].color=C(cols[2]); q=e.new(.5); q.color=C(cols[1])
    n=node(t,'ShaderNodeMix',data_type='FLOAT'); n.inputs[0].default_value=.55; t.links.new(noise(t,1.1,6),n.inputs[2]); t.links.new(noise(t,170,2),n.inputs[3]); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color']); x=bump(t,noise(t,120,3),.55,.012,b.inputs['Normal']); y=node(t,'ShaderNodeBump'); y.inputs[0].default_value=.4; y.inputs[1].default_value=.02; t.links.new(noise(t,22,5),y.inputs['Height']); t.links.new(y.outputs[0],x.inputs['Normal']); return m
def tobacco(loc,s=1.,seed=1,rot=(0,0,0),bend=.5,kind=0):
    pic=leafpic((('#8a5a2b','#7a4a20','#4d2b12'),('#a06c34','#8b5a29','#5e3818'),('#6b4220','#5a3417','#38200e'))[kind],9,seed,(.78,.58,.34),.35,1.15); o=leafmesh(2.0,.86,leafm(pic,.55,.22,.10,.9,dist=.02),bend,.55,.055,1.35,seed,.35,.03,.25,170,80); return put(o,loc,(rot[0],rot[1]-math.degrees(bend/2),rot[2]),s)
def vanilla(paths,r=.040):
    m,t,b=flesh('#23130c',.05,rough=.50,coat=.08); mottle(t,b,('#120a06','#2a170d','#43271a'),9,.3,.75); bump(t,noise(t,16,6,stretch=(.22,.22,1.6)),.75,.022,b.inputs['Normal']); return pods(paths,m,r)
def bundle(loc,rz=0,n=5,L=1.7,seed=1):
    """a handful of vanilla pods"""
    q=np.random.default_rng(seed); c,s_=math.cos(rad(rz)),math.sin(rad(rz)); ps=[]
    for i in range(n):
        o=(i-(n-1)/2)*.085; p=[]
        for j in range(7): u=j/6-.5; a=u*L; b=o+.10*math.sin(3*u+i)+q.uniform(-.02,.02)+(.10*abs(u)**2*(i-(n-1)/2)); z=.045+.05*(i%2)*(1-abs(u)*1.3)+(.05 if j in(0,6) else 0); p.append((loc[0]+a*c-b*s_,loc[1]+a*s_+b*c,loc[2]+max(.035,z)))
        ps.append(p)
    return vanilla(ps)
def tumbler(loc,r=.50,h=.72,fill=.34):
    """a heavy glass of rum"""
    def turn(prof,m): a=np.linspace(2*math.pi,0,241); P=np.array(prof); A_,I=np.meshgrid(a,np.arange(len(P)),indexing='ij'); return grid(P[:,0][I]*np.cos(A_),P[:,0][I]*np.sin(A_),P[:,1][I],m)
    w=.034; b=.13; c=lambda x0,z0,q,t0,t1:[(x0+q*math.cos(t),z0+q*math.sin(t)) for t in np.linspace(t0,t1,9)]; H=math.pi/2
    inner=[(0,b)]+c(r-w-.07,b+.07,.07,-H,0); outer=[(0,0)]+c(r-.035,.035,.035,-H,0)+c(r-w/2,h-w/2,w/2,0,math.pi)
    glass=turn(outer+inner[::-1],glassm(wave=.03)); col,d=absorb((.93,.46,.10),1.7); e=.0008; top=b+fill
    rum=turn([(0,b-e)]+c(r-w-.07,b+.07-e,.07+e,-H,0)+[(r-w+e,top+.012),(r-w-.012,top+.002),(r-w-.05,top),(0,top)],glassm(1.36,col,d,0)); return place([glass,rum],loc)
def s_ilocos(k):
    if k in 'bd':
        scene(*((2000,2000) if k=='b' else (2400,1600)),.0,.34,'#fff1de')
        if k=='b':
            dn=dunes(sandm(),6,-6,6,1500,0.); sun(112,27,6.6,'#ffdcb4',1.2); softbox((4,-5,6),(0,0,0),4,4,230,'#e9eeff'); lying(0); tobacco((-1.95,.25,.12),.95,2,(6,0,38),.35,0); tobacco((.55,.95,.12),.92,4,(-4,0,14),.4,1); tobacco((.62,-1.55,.10),.85,7,(0,0,28),.35,2); bundle((-1.15,-.95,.03),-28,5,1.7,2); bundle((1.35,-.10,.03),76,3,1.4,5); cam((0,0,12),(0,0,.2),124,8,(0,0,.8)); return
        wd=scan('dark_wood',.22,(1.0,.82,.68),1.15,.9,.75,.75); quad(30,30,(0,0,0),wd); quad(30,30,(0,6,0),flat('#3a2a20'),(math.pi/2,0,0)); area((-3.8,2.6,2.6),(0,0,.4),.9,.9,640,'#ffcf96'); softbox((-3.2,-4.0,3.4),(0,0,.6),1.4,1.4,460,'#ffe9d2',.5); softbox((3.8,-2.5,2.0),(0,0,.5),.7,2.6,60,'#ffd9b0'); place(rbottle(0),(-.25,0,0),4); tumbler((.98,.12,0)); tobacco((-2.35,.30,.12),1.0,2,(8,0,-8),.4,0); tobacco((-1.8,-.65,.05),.8,4,(0,0,10),.3,1); tobacco((1.2,.85,.10),1.0,7,(5,0,-10),.4,2); bundle((.45,-.78,.0),8,5,1.7,3); cam((.45,-7.4,1.75),(.22,0,.52),78,4.5,(-.25,-.43,.5)); return
    outdoors(*((1600,2000) if k=='a' else (2400,1600)),.0); s=bpy.context.scene; w=s.world.node_tree; b=next(q for q in w.nodes if q.type=='BACKGROUND'); y=node(w,'ShaderNodeTexSky')
    for ty in ('MULTIPLE_SCATTERING','NISHITA'):
        try: y.sky_type=ty; break
        except TypeError: pass
    y.sun_disc=False; y.sun_elevation=rad(11); y.sun_rotation=rad(120 if k=='a' else 60); y.altitude=0; w.links.new(y.outputs[0],b.inputs[0]); b.inputs[1].default_value=.13
    sun(97,17,6.2,'#ffcb96',.55); softbox((3.0,-6,2.6),(0,0,.6),2,2,120,'#ffe7cf',.4); dunes(sandm()); place(rbottle(0),(0,0,-.045),4)
    tobacco((-2.02,.02,.0),.86,2,(6,2,-6),.40,0); tobacco((.60,-.42,-.03),.80,4,(-5,1,14),.40,1); bundle((-.62,-.92,-.035),16,5,1.35,2)
    if k=='a': cam((.35,-9.5,1.35),(0,0,.66),104,7,(0,-.43,.6))
    if k=='c': cam((-1.1,-7.8,.95),(-.32,0,.74),64,7,(0,-.43,.6))
# ---------- Burgos St.: a wet street at night ----------
def street(scale=8.2,x=16,y0=-9,y1=46,n=1700,deep=.27,level=.60):
    """scanned cobbles with rain standing between the stones"""
    a=heights('cobblestone_floor_08'); t=np.linspace(-1,1,n); X=x*np.sinh(3.2*t)/math.sinh(3.2); u=np.linspace(0,1,n); g=lambda v:np.sinh(4.2*(v-.36)); Y=y0+(y1-y0)*(g(u)-g(0))/(g(1)-g(0)); X,Y=np.meshgrid(X,Y)
    gx=np.linspace(-.42,.42,15); best=(-9,0,0)   # slide the street so a flat stone sits under the bottle
    for i in range(60):
        for j in range(60):
            h=sample(a,(gx[:,None]+0)/scale+i/60,(gx[None,:]+0)/scale+j/60); v=h.mean()-2.2*h.std()
            if v>best[0]: best=(v,i/60,j/60,np.percentile(h,85))
    _,du,dv,top=best; U,V_=X/scale+du,Y/scale+dv; H=sample(a,U,V_); R_=np.hypot(X,Y); e=np.exp(-(np.clip(R_-.30,0,9)/.22)**2); H=np.minimum(H,H*(1-e)+top*e); H=H*(1-e*.85)+top*e*.85; Z=(H-top)*deep
    m=scan('cobblestone_floor_08',None,(.78,.84,1.0),1.25,.65,.62,.36,1.1,False); b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value=.7; b.inputs['Coat Roughness'].default_value=.06; grid(X,Y,Z,m,np.stack([U,V_],-1).reshape(-1,2))
    q=np.random.default_rng(3); z=(np.percentile(H,100*level*.55)-top)*deep; W=np.full(X.shape,z); near=(R_<9)
    for _ in range(46):
        cx,cy=q.uniform(-3.4,3.4),q.uniform(-2.8,4); r=np.hypot(X-cx,Y-cy); rr=q.uniform(.06,.34); W=W+np.where(near,.0075*np.sin((r-rr)*70)*np.exp(-((r-rr)/.055)**2),0)
    wm,t_,o=mat('film'); b=bsdf(t_,o,Base_Color=(.015,.018,.025,1),Roughness=.02,IOR=1.33); b.inputs['Specular IOR Level'].default_value=.8; bump(t_,noise(t_,3.5,2),.05,.02,b.inputs['Normal']); grid(X,Y,W,wm); return z
def rain(n,seed,box=((-3.5,3.5),(-1.3,5),(-.1,4.2)),slant=.10):
    q=np.random.default_rng(seed); V,F=ico(2); it=[]; M=np.array(Matrix.Rotation(slant,3,'Y'))
    for _ in range(n):
        x,y,z=[q.uniform(*b) for b in box]
        if math.hypot(x,y)<.6 and z<1.5: continue
        l=q.uniform(.07,.24); it.append(((x,y,z),M,(.0042,.0042,l)))
    return swarm(V,F,it,water(d=0),'streaks')
def splashes(n,seed,z):
    """little crowns where rain hits the ground"""
    q=np.random.default_rng(seed); V,F=ico(2); it=[]
    for _ in range(n):
        x,y=q.uniform(-2.6,2.6),q.uniform(-2.2,2.6)
        if math.hypot(x,y)<.62: continue
        r=q.uniform(.04,.10)
        for i in range(int(q.integers(5,11))): a=q.uniform(0,6.28); d=r*q.uniform(.5,1.5); s=q.uniform(.004,.012); it.append(((x+d*math.cos(a),y+d*math.sin(a),z+q.uniform(.02,.17)),np.eye(3),(s,s,s*q.uniform(1,1.7))))
    return swarm(V,F,it,water(d=0),'spray')
def leather(loc,rz=0,L=1.5,r=.30,turns=2.6,col=(1.0,.86,.74)):
    """a rolled hide tied with a strap"""
    e=add('hide',None); t=np.linspace(0,turns*2*math.pi,420); y=np.linspace(-L/2,L/2,120); T_,Y=np.meshgrid(t,y,indexing='ij'); k=(r*.40+r*.60*T_/t[-1])*(1+.030*wob(np.stack([np.cos(T_),np.sin(T_),Y*1.4],-1),2.2,4)); a=T_+.4; tail=np.clip((T_-(t[-1]-1.1))/1.1,0,1); X=k*np.cos(a); Z=k*np.sin(a); Y2=Y+.05*np.sin(T_*.7)*np.sign(Y)*(np.abs(Y)/(L/2))**6
    m=scan('brown_leather',1.5,col,1.2,1.05,.80,.55,.55,False); b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.18; o=grid(X,Y2,Z,m,np.stack([T_*r*.6,Y],-1).reshape(-1,2)); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.030; o.parent=e
    for yy in (-L*.22,L*.22):
        A_,B_=np.meshgrid(np.linspace(0,2*math.pi,200),np.linspace(-.055,.055,10),indexing='ij'); rr=r*1.045+.016+.012*np.cos(B_/.055*math.pi/2); q=grid(rr*np.cos(A_),yy+B_,rr*np.sin(A_),m,np.stack([A_*r+3,B_],-1).reshape(-1,2)); q.parent=e
        bk=metal('#a98d5c',.18,.3,(1,1,1)); w=tubec([(rr.max()*math.cos(.9)+dx*.8,yy+dy,rr.max()*math.sin(.9)-dx+.012) for dx,dy in ((-.05,-.075),(.05,-.075),(.05,.075),(-.05,.075),(-.05,-.075))],.009,bk,6); w.parent=e
    e.location=(loc[0],loc[1],loc[2]+r*1.03); e.rotation_euler=(0,0,rad(rz)); return e
def mist(d=.018,box=(24,20,3.2),y=6):
    m,t,o=mat('mist'); v=node(t,'ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=d; v.inputs['Anisotropy'].default_value=.45; q=node(t,'ShaderNodeMath',operation='MULTIPLY'); q.inputs[1].default_value=d; t.links.new(ramp(t,noise(t,.55,5),0,2.4,.38,.75),q.inputs[0]); t.links.new(q.outputs[0],v.inputs['Density']); t.links.new(v.outputs[0],o.inputs[1]); c=solid(body(box[0],box[1],.01,0,box[2],.01,.01,.01,.01),m); c.location=(0,y+box[1]/2,0); return c
def s_burgos(k):
    outdoors(*((1600,2000) if k=='a' else (2000,2000) if k=='b' else (2400,1600)),.55); skyto('cobblestone_street_night',{'a':-101,'b':0,'c':-109,'d':-84}[k],.8); w=drops_on(3,900,.030); lv=street(level=.62)
    if k=='b':
        softbox((-4.5,3.5,5.0),(0,0,0),1.2,1.2,620,'#dbe6ff',.5); softbox((4.5,-2.5,4),(0,0,0),1.2,3,260,'#ffc58a'); place(rbottle(3)+drops_on(4,900,.030,top=False),(0,-.69,.4325),0,(-math.pi/2,0,0)); [bpy.data.objects.remove(o) for o in w]; leather((-1.32,.15,0),8,1.9,.33); splashes(26,2,lv); cam((0,0,12),(0,0,.2),124,8,(0,0,.8)); return
    place(rbottle(3)+w,(0,0,0),{'d':-11,'c':7}.get(k,4)); area((-3.4,3.4,3.2),(0,0,.6),.9,.9,620,'#ffb566'); softbox((-3.0,-4.4,3.0),(0,0,.6),1.3,1.3,260,'#dfe8ff',.5); softbox((3.6,-1.6,2.2),(0,0,.7),.5,2.6,120,'#9fc0ff'); area((2.6,3.6,2.4),(0,0,.6),.7,.7,260,'#7fa6ff')
    leather((-1.12,.62,0) if k!='c' else (1.35,.72,0),62 if k!='c' else -58,1.7,.33); rain(420,5); splashes(60,2,lv)
    if k=='a': cam((.2,-9.5,1.45),(0,0,.70),110,1.3,(0,-.43,.6))
    if k=='c': cam((1.3,-7.4,.80),(.15,0,.70),66,1.0,(0,-.43,.6))
    if k=='d': cam((-1.1,-3.9,1.10),(-.04,-.1,.57),86,2.2,(0,-.43,.6))
# ---------- Dalayap: limes and a splash ----------
def limepic(seed=1,n=10,w=1500):
    """the cut face of a lime, colour and height"""
    g=np.linspace(-1,1,w); X,Y=np.meshgrid(g,-g); r=np.hypot(X,Y); a=np.arctan2(Y,X)+.05*wob(np.stack([X,Y],-1),2.4,seed); q=np.random.default_rng(seed); ed=np.sort((np.arange(n)+q.uniform(-.16,.16,n))/n*2*math.pi-math.pi); d=np.min([np.abs(np.angle(np.exp(1j*(a-e)))) for e in ed],0)*r; seg=np.argmin([np.abs(np.angle(np.exp(1j*(a-e-math.pi/n)))) for e in ed],0)
    P=np.stack([np.cos(a)*7+seg*3,np.sin(a)*7,r*2.2],-1); ves=wob(P,5.5,seed+1,26); v2=wob(np.stack([np.cos(a)*22,np.sin(a)*22,r*3.5],-1),4.5,seed+2,26); H=lambda h:np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])
    k=np.clip(.5+.34*ves+.22*v2,0,1)[...,None]; c=H('#7d9a22')*(1-k)+H('#dbe486')*k; mem=np.exp(-(d/.016)**2)+np.exp(-((r-.875)/.016)**2)*(r<.9)+np.exp(-(r/.055)**4); mem=np.clip(mem,0,1)[...,None]; c=c*(1-mem*.85)+H('#eef0c4')*mem*.85
    p=np.clip((r-.880)/.020,0,1)[...,None]; c=c*(1-p)+H('#eef0cf')*p; p=np.clip((r-.945)/.022,0,1)[...,None]; c=c*(1-p)+H('#5e8420')*p; h=np.where(r<.88,.45+.16*ves+.16*v2,.62)*(1-.35*mem[...,0]); return c,np.clip(h,0,1)
def limem(pic,through=.45):
    c,h=pic; m,t,o=mat('lime'); b=node(t,'ShaderNodeBsdfPrincipled'); i=tnode(t,image('lime',c)); t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.16; b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.05; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Scale'].default_value=.05; b.inputs['Subsurface Radius'].default_value=(.8,1,.3); bump(t,tnode(t,image('limeh',h,True)).outputs[0],.55,.022,b.inputs['Normal'])
    tr=node(t,'ShaderNodeBsdfTranslucent'); t.links.new(tint(t,i.outputs[0],(1,1,.75),.8,1.25),tr.inputs[0]); x=node(t,'ShaderNodeMixShader'); x.inputs[0].default_value=through; t.links.new(b.outputs[0],x.inputs[1]); t.links.new(tr.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0]); return m
_lm={}
def lime(kind,loc,r=.36,rot=(0,0,0),seed=1):
    """kind: whole, half or slice"""
    if kind=='whole':
        if 'w' not in _lm: _lm['w']=import_('food_lime_01',2.)[0]
        return put(copy(_lm['w']),loc,rot,r)
    if seed%3 not in _lm: _lm[seed%3]=limem(limepic(seed%3+1),.45 if kind=='slice' else .15)
    m=_lm[seed%3]
    if 'p' not in _lm: p,t,b=flesh('#6d9426',.15,(.6,1,.2),.03,.30,.45); mottle(t,b,('#4f7a1c','#76992a','#a9b93c'),2.4,.3,.75); bump(t,noise(t,34,2),.35,.010,b.inputs['Normal']); _lm['p']=p
    e=add('lime',None); A_,B_=np.meshgrid(np.linspace(0,2*math.pi,220),np.linspace(0,1,60),indexing='ij'); u=B_*np.cos(A_); v=B_*np.sin(A_); th=.085 if kind=='slice' else 0
    top=grid(u*.985,v*.985,np.full(u.shape,th)+.012*np.exp(-((B_-.92)/.05)**2),m,np.stack([(u+1)/2,(v+1)/2],-1).reshape(-1,2)); parts=[top]
    if kind=='slice': parts.append(grid(u*.985,-v*.985,np.full(u.shape,-th),m,np.stack([(u+1)/2,(v+1)/2],-1).reshape(-1,2))); s_=np.linspace(-1,1,16); A2,S=np.meshgrid(A_[:,0],s_,indexing='ij'); rr=.985+.018*np.sqrt(np.clip(1-S**4,0,1)); parts.append(grid(rr*np.cos(A2),rr*np.sin(A2),S*th,_lm['p']))
    else: t_=np.linspace(0,math.pi/2,70); A2,S=np.meshgrid(A_[:,0],t_,indexing='ij'); rr=np.cos(S)*(1+.006*np.sin(3*A2)); zz=-np.sin(S)*1.06-.07*np.exp(-((math.pi/2-S)/.16)**2); parts.append(grid(rr*np.cos(A2)*1.0,rr*np.sin(A2),zz,_lm['p']))
    for q in parts: q.parent=e
    return put(e,loc,rot,r)
def greens(spots,seed=3):
    pic=leafpic(('#5f8a2c','#3f7024','#2c551b'),9,seed,(.72,.82,.42),.0,.8); m=leafm(pic,.30,.30,.45,.55); out=[]
    for i,(x,y,z,s,rx,ry,rz) in enumerate(spots): bd=.35+.12*(i%4); out.append(put(leafmesh(1.0,.50,m,bd,.40,.018,1.25,seed+i,.15*(i%3-1),.05,.1),(x,y,z),(rx,ry-(math.degrees(bd/2)-6 if z<.2 else 0),rz),s))
    return out
def splash(n,m=None,at=(0,0,0)):
    a=np.load(f'{R}/build/splash-{n}.npz'); return npmesh('splash',a['V'],a['F'],m or water((.93,.99,.93),.10),at=at)
def beads(seed,n,box,size=.018,z=0.):
    q=np.random.default_rng(seed); V=ico(3)[0].copy(); F=ico(3)[1]; V[:,2]=np.where(V[:,2]<0,V[:,2]*.1,V[:,2]); it=[]
    for _ in range(n): x,y=q.uniform(*box[0]),q.uniform(*box[1]); s=size*float(np.clip(q.lognormal(-.3,.6),.2,3)); it.append(((x,y,z),np.eye(3),(s,s*q.uniform(.8,1),s*.5)))
    return swarm(V,F,[i for i in it if math.hypot(i[0][0],i[0][1])>.47],water(d=0),'beads')
def s_dalayap(k):
    _lm.clear()
    if k=='b':
        scene(2000,2000,.05,.50); plaster('#eef0e6'); softbox((-5,3.5,5.0),(0,0,0),1.0,1.0,640,'#fffaf0',.5); softbox((5,-3,5),(0,0,0),3,3,110,'#eef3ff'); lying(4)
        for a in (('whole',(-1.25,.85,.33),.37,(80,20,30),1),('half',(1.12,.72,.40),.40,(-14,10,0),1),('slice',(-1.05,-.25,.05),.38,(3,0,10),2),('slice',(-1.38,-.72,.12),.36,(9,8,50),3),('half',(-.70,-1.38,.40),.39,(12,-10,40),2),('slice',(1.0,-.52,.05),.36,(0,3,80),1),('whole',(1.35,-1.25,.34),.36,(70,60,10),1),('slice',(.38,1.42,.05),.35,(2,2,20),3),('slice',(.30,-1.42,.05),.33,(0,0,60),2)): lime(*a)
        greens([(-.95,1.25,.06,.8,0,-6,150),(1.25,1.15,.06,.85,0,-8,40),(1.40,-.15,.05,.7,0,-6,-20),(-1.55,.25,.05,.75,0,-6,200),(-.25,-1.55,.05,.7,0,-5,250),(.85,-1.50,.05,.75,0,-6,300),(-.45,1.5,.05,.62,0,-6,100)]); beads(3,320,((-2.2,2.2),(-2.2,2.2)),.022); cam((0,0,12),(0,0,.2),124,8,(0,0,.8)); return
    scene(1600,2000,.05,.50) if k=='a' else scene(2400,1600,.05,.50); col='#e6ebdc' if k=='d' else '#98a27c'; plaster(col,40,5); area((-3.0,3.6,3.4),(0,0,.7),1.0,1.0,620,'#ffffff'); area((3.2,3.4,2.4),(0,0,.7),.8,.8,300,'#f4ffe9'); softbox((-3.4,-4.2,3.6),(0,0,.7),1.5,1.5,330,'#fffdf6',.5); softbox((3.8,-3.0,1.8),(0,0,.7),.7,2.8,75,'#f0f6ff'); card((2.4,1.8,1.0),(0,0,.8),.5,3.2,'#000000'); card((-2.6,1.6,1.0),(0,0,.8),.4,3.2,'#000000'); place(rbottle(4),(0,0,.0),{'d':-14}.get(k,4))
    if k in 'ac':
        splash('crown-use' if k=='a' else 'side-use')
        for a in (('slice',(-1.02,-.30,1.32),.34,(68,18,20),1),('slice',(1.05,.05,1.55),.32,(75,-24,-30),2),('half',(1.22,-.42,.62),.36,(62,10,-24),1),('whole',(-1.35,.35,.62),.34,(30,60,20),1),('whole',(.72,.62,1.95),.30,(80,10,60),1),('slice',(-.60,.55,1.92),.28,(50,-30,10),3)): lime(*a)
        greens([(-1.0,-.1,1.85,.55,20,-30,140),(1.0,-.35,1.12,.55,30,-20,20),(-1.45,-.35,.95,.5,60,20,170)])
    else:
        for a in (('half',(-.80,-.42,.36),.36,(58,-6,-16),1),('slice',(.72,-.62,.04),.34,(0,0,10),2),('slice',(.98,-.42,.20),.34,(32,-10,30),3),('whole',(1.10,.35,.34),.36,(70,30,0),1),('whole',(-1.35,.30,.35),.37,(80,60,40),1),('slice',(-.35,-.98,.04),.32,(0,0,0),1)): lime(*a)
        greens([(-1.25,-.55,.05,.7,0,-8,190),(1.15,-.75,.05,.6,0,-8,-20)]); beads(4,420,((-2.4,2.4),(-1.8,1.6)),.018)
        for o in drops_on(8,420,.022,trails=8): o.rotation_euler=(0,0,rad(4))
    if k=='a': cam((.15,-10.5,1.75),(0,0,1.30),120,9,(0,-.43,.7))
    if k=='c': cam((-.4,-9.8,1.35),(-.12,0,.96),92,9,(0,-.43,.7))
    if k=='d': cam((-1.6,-4.4,1.05),(-.22,-.25,.44),80,3.6,(-.4,-.5,.4))
# SCENES
if __name__=='__main__':
    for a in names:
        f,_,k=a.partition('-'); t0=time.time(); globals()['s_'+f](k); s=bpy.context.scene; s.render.filepath=f'{R}/build/s-{a}{"" if os.environ.get("FINAL") else "-p"}.png'; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('DONE',a,round(time.time()-t0,1),'s',flush=True)
