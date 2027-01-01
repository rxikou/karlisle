"""Karlisle bottle pictures, rendered with Blender.

    python waves.py                               once: makes the wave patterns the bottle needs
    python bottle.py <scale%> <samples> <shot>... pictures go to build/r-<shot>.png

Shots, where <i> is the perfume's number in PERFUMES:
    lay-<i>a  first screen, lying on paper      lay-0c  the empty paper    lay-0m  the bottle's outline
    sun-<i>   standing in window light          open-<i>  cap off          foot-<i>  glass base close up
    lab-0     all six labels, close. straight on
    print-<i>a  one label up close, light from the left (b: from the right)
    group     all six      cap-0  the caps      vials-0  sample set (vials-1 empty)      gift-0  wrapped box and an empty card      sampler-0  the sample set in its box (sampler-1 only the table)        one, near  brand sheet, with the box
"""
import bpy, sys, os, math, time, json, random
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import labels
from mathutils import Vector
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); F=R+'/fonts/'
pct, spp, names = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
def C(h):
    v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(((x+.055)/1.055)**2.4 if x > .04045 else x/12.92 for x in v) + (1,)
def reset(w, h, world='#000000', strength=1, look='AgX - Medium High Contrast', exposure=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c = s.cycles; c.device = 'GPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .015
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 24; c.transmission_bounces = 20; c.transparent_max_bounces = 24; c.glossy_bounces = 8
    c.sample_clamp_indirect = 6; c.blur_glossy = .5
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, pct
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True
    b = next((n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if not b:
        b = wd.node_tree.nodes.new('ShaderNodeBackground'); o = wd.node_tree.nodes.new('ShaderNodeOutputWorld'); wd.node_tree.links.new(b.outputs[0], o.inputs[0])
    b.inputs[0].default_value = C(world); b.inputs[1].default_value = strength
def aim(o, loc, at): o.location = loc; o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def add(name, data): o = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(o); return o
def cam(loc, at, lens=85, fstop=None, focus=None, shift=(0, 0)):
    d = bpy.data.cameras.new('c'); o = add('c', d); aim(o, loc, at); d.lens = lens; d.shift_x, d.shift_y = shift
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = (Vector(focus or at)-Vector(loc)).length
    bpy.context.scene.camera = o
def area(loc, at, sx, sy, power, col='#ffffff'):
    d = bpy.data.lights.new('a', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y, d.energy, d.color = sx, sy, power, C(col)[:3]
    o = add('a', d); aim(o, loc, at); o.visible_camera = False; return o
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); return m, t, t.nodes.new('ShaderNodeOutputMaterial')
def bsdf(t, o, **k):
    b = t.nodes.new('ShaderNodeBsdfPrincipled')
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    t.links.new(b.outputs[0], o.inputs[0]); return b
def simple(**k): m, t, o = mat('m'); bsdf(t, o, **k); return m
def link(name, v, f, m, sharp=35, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    if uv:
        u = me.uv_layers.new()
        for lp in me.loops: u.data[lp.index].uv = uv[lp.vertex_index]
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(sharp)); o = add(name, me)
    if m: me.materials.append(m)
    return o
def ring(w, d, r, z, n=14):
    r = max(1e-4, min(r, w/2, d/2)); p = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n):
            a = math.pi/2*(q+(i+.5)/n); p.append((sx*(w/2-r)+r*math.cos(a), sy*(d/2-r)+r*math.sin(a), z))
    return p
def shell(levels, flip=False):
    v, f = [], []; n = 0
    for lv in levels:
        k = ring(*lv); n = len(k); b = len(v); v += k
        if b: f += [(b-n+i, b-n+(i+1) % n, b+(i+1) % n, b+i) for i in range(n)]
    f.append(tuple(reversed(range(n)))); f.append(tuple(range(len(v)-n, len(v))))
    return v, [tuple(reversed(q)) for q in f] if flip else f
def body(w, d, r, z0, h, bev, sw, sd, sh, neck=None, r1=None, k=10):
    L = []; r1 = r if r1 is None else r1
    for i in range(k): a = math.pi/2*i/(k-1); s = bev*(1-math.sin(a)); L.append((w-2*s, d-2*s, max(r-s, .01), z0+bev*(1-math.cos(a))))
    for i in range(k): a = math.pi/2*i/(k-1); q = 1-math.cos(a); L.append((w-2*sw*q, d-2*sd*q, r+(r1-r)*q, z0+h-sh+sh*math.sin(a)))
    if neck: L += [(neck[0], neck[0], neck[0]/2, z0+h+.004), (neck[0], neck[0], neck[0]/2, z0+h+neck[1])]
    return L
def place(objs, loc, rz=0, tilt=None):
    e = add('g', None)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = tilt or (0, 0, math.radians(rz)); return e
def text(s, font, size, loc, m, ext=.002, space=1):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = bpy.data.fonts.load(F+font); c.size = size; c.extrude = ext; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = space; c.resolution_u = 6
    o = add('t', c); o.location = loc; o.rotation_euler = (math.pi/2, 0, 0); c.materials.append(m); return o
def quad(w, h, loc, m, rot=(0, 0, 0)):
    o = link('q', [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = loc; o.rotation_euler = rot; return o
def solid(levels, m, sharp=35): return link('s', *shell(levels), m, sharp)
def glassware(outer, inner, liquid, gm, lm):
    v, f = shell(outer); v2, f2 = shell(inner, True); b = len(v)
    return [link('glass', v+v2, f+[tuple(i+b for i in q) for q in f2], gm), link('liquid', *shell(liquid), lm)]
INK='#191615'; BG='#e6e4df'; LOOK='AgX - Base Contrast'
ring.__defaults__=(26,)
def flat(c,rough=.6): return simple(Base_Color=C(c),Roughness=rough)
def wrap(o,fy):
    """lay flat lettering onto a curved front"""
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); M=o.matrix_world.copy(); m=o.data.materials[0]
    for v in me.vertices: p=M@v.co; v.co=(p.x,fy(p.x,p.z)-.0015,p.z)
    bpy.data.objects.remove(o); n=add('wt',me); me.materials.clear(); me.materials.append(m); return n
def T(s,font,size,x,z,c,y,align='CENTER',space=1):
    o=text(s,font,size,(x,y,z),flat(c),.0004,space); o.data.align_x=align; return o
AMP={'water':.0135,'fluted':.0135,'diamond':.012,'wave':.0135,'hammered':.0105}; RC=.43
CAP=.48   # height of the cap; the glass is as tall as it is wide
def cap(k,z0,H=CAP):
    Z=np.load(f'{R}/build/cap-{k}.npy'); Z=Z[:round(len(Z)*(H-.07)/.53)]; row,seg=Z.shape; zs=np.linspace(.035,H-.035,row); a=np.arange(seg)/seg*2*math.pi-math.pi/2; V=[]; lv=[]
    b=.012
    for q in range(6): t=math.pi/2*q/5; lv.append((RC-b*(1-math.sin(t)),b*(1-math.cos(t))))
    lv.append((RC,.030)); lv.append((RC-AMP[k]*1.15,.0345)); n0=len(lv)
    for r_,z in lv: V+=[(r_*math.cos(t),r_*math.sin(t),z0+z) for t in a]
    for j in range(row): rr=RC-AMP[k]*(1.15-Z[j]); V+=list(zip(rr*np.cos(a),rr*np.sin(a),[z0+zs[j]]*seg))
    for r_,z in reversed(lv): V+=[(r_*math.cos(t),r_*math.sin(t),z0+H-z) for t in a]
    m=row+2*n0; F=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(m-1) for i in range(seg)]+[tuple(reversed(range(seg))),tuple(range((m-1)*seg,m*seg))]
    V=[tuple(float(c) for c in p) for p in V]
    return link('cap',V,F,simple(Base_Color=C('#55504b'),Metallic=1.,Roughness=.3),38)
def emboss(path,col,strength=.55,dist=.008,rough=.85,shade=.05):
    m,t,o=mat('emb'); n,l=t.nodes,t.links; b=bsdf(t,o,Roughness=rough); i=n.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path); i.image.colorspace_settings.name='Non-Color'; i.interpolation='Cubic'
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist; l.new(i.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    c=C(col); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=c; e[1].position=1; e[1].color=(c[0]*(1-shade),c[1]*(1-shade),c[2]*(1-shade*1.15),1); l.new(i.outputs[0],rp.inputs[0]); l.new(rp.outputs[0],b.inputs['Base Color'])
    return m
# name and notes on the label, in order; LIQUID below holds the matching colours
PERFUMES=(('Ilocos','Tobacco leaf, rum, vanilla','#dde8ea'),('Elemi','Manila elemi, pink pepper, incense','#e8c86a'),('Ylang Sunrise','Ylang-ylang, coconut, sea salt','#f4a548'),('Burgos St.','Wet pavement, leather, smoke','#6b3a1c'),('Dalayap','Dalayap zest, green leaf, vetiver','#cfe08a'),('Saresa','Saresa berry, brown sugar, musk','#a8202c'))
SH=json.load(open(f'{R}/logo-shapes.json'))
def mark(n,at,wmax,hmax,y,col=INK):
    """real vector logo as a flat curve, centred on at=(x,z)"""
    d=SH[n]; x0,y0,x1,y1=d['b']; s=min(wmax/(x1-x0),hmax/(y1-y0)); cu=bpy.data.curves.new('mark','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.resolution_u=8
    P=lambda p:((p[0]-(x0+x1)/2)*s,(p[1]-(y0+y1)/2)*s); seg=[]; subs=[]
    for op_,a in d['v']:
        if op_=='moveTo': seg=[('M',P(a[0]))]
        elif op_=='lineTo': seg.append(('L',P(a[0])))
        elif op_=='curveTo': seg.append(('C',*[P(q) for q in a]))
        elif op_=='qCurveTo':
            p0=seg[-1][-1]; pts=[P(q) for q in a]
            for j in range(len(pts)-1):
                c_=pts[j]; e=pts[j+1] if j==len(pts)-2 else ((pts[j][0]+pts[j+1][0])/2,(pts[j][1]+pts[j+1][1])/2)
                seg.append(('C',(p0[0]+2/3*(c_[0]-p0[0]),p0[1]+2/3*(c_[1]-p0[1])),(e[0]+2/3*(c_[0]-e[0]),e[1]+2/3*(c_[1]-e[1])),e)); p0=e
        elif op_ in('closePath','endPath'): subs.append(seg)
    lerp=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    for g in subs:
        n_=[[g[0][1],None,None]]
        for q in g[1:]:
            a=n_[-1]
            if q[0]=='L': a[2]=lerp(a[0],q[1],1/3); n_.append([q[1],lerp(q[1],a[0],1/3),None])
            else: a[2]=q[1]; n_.append([q[3],q[2],None])
        f,l=n_[0],n_[-1]
        if abs(f[0][0]-l[0][0])+abs(f[0][1]-l[0][1])<1e-6 and len(n_)>2: f[1]=l[1]; n_.pop()
        else: l[2]=lerp(l[0],f[0],1/3); f[1]=lerp(f[0],l[0],1/3)
        sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(n_)-1); sp.use_cyclic_u=True
        for b_,(p,hl,hr) in zip(sp.bezier_points,n_): b_.handle_left_type=b_.handle_right_type='FREE'; b_.co=(*p,0); b_.handle_left=(*hl,0); b_.handle_right=(*hr,0)
    o=add('mark',cu); cu.materials.append(flat(col)); o.location=(at[0],y,at[1]); o.rotation_euler=(math.pi/2,0,0); return o
BOXH=1.62
def crop(q,h,full=2.35):
    """use the top part of the pressed pattern, at its real size"""
    for u in q.data.uv_layers[0].data: u.uv[1]=1-(1-u.uv[1])*h/full
    return q
def pbox(k,i=0):
    w,h,d=1.08,BOXH,1.0; col='#efece4'; o=[solid(body(w,d,.008,0,h,.005,.005,.005,.005),simple(Base_Color=C(col),Roughness=.85))]
    o.append(quad(w-.004,h-.004,(0,-d/2-.0012,h/2),emboss(f'{R}/build/h-{k}-front.png',col,.42,.01,.85,.03),(math.pi/2,0,0)))
    crop(o[-1],h)
    for s_ in (-1,1): o.append(quad(d-.004,h-.004,(s_*(w/2+.0012),0,h/2),emboss(f'{R}/build/h-{k}-side.png',col,.42,.01,.85,.03),(math.pi/2,0,s_*math.pi/2))); crop(o[-1],h)
    y=-d/2-.0035; o+=[T(PERFUMES[i][0],'Jost-label.ttf',.118,0,h-.59,INK,y),T(PERFUMES[i][1],'Jost-label.ttf',.043,0,h-.705,INK,y),T('Karlisle','Jost-label.ttf',.06,0,h-.845,INK,y)]; return o
def lbox(k,n):
    o=pbox(k,0)
    for q in o[-3:]: bpy.data.objects.remove(q)
    o=o[:-3]; y=-.5-.0035; o.append(mark(n,(0,BOXH-.65),.54,.43,y)); return o
def table(mat_,y=.434): # upright sheet the bottle lies on, seen from above
    return quad(16,12,(0,y,1.0),mat_,(math.pi/2,0,0))
CLAMP=float(os.environ.get('CLAMP','0')); AMP['waterhi']=.0145; V3=Vector
LIQUID=((.36,.17,.06),(.97,.86,.48),(.99,.54,.38),(.33,.41,.55),(.87,.93,.62),(.58,.08,.10))
def absorb(T,width=.74):
    k=[-math.log(x)/width for x in T]; d=max(k); return tuple(1-x/d for x in k)+(1,),d
def noise(t,scale,detail=4,vec=None,stretch=None):
    n,l=t.nodes,t.links; q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=detail
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch or (1,1,1); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],q.inputs['Vector']); return q.outputs[0]
def bump(t,h,strength,dist,into):
    b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; t.links.new(h,b.inputs['Height']); t.links.new(b.outputs[0],into); return b
def ramp(t,x,a,b,lo=0,hi=1):
    m=t.nodes.new('ShaderNodeMapRange'); t.links.new(x,m.inputs[0]); m.inputs[1].default_value,m.inputs[2].default_value,m.inputs[3].default_value,m.inputs[4].default_value=lo,hi,a,b; return m.outputs[0]
def glassm(ior=1.52,tint=None,dens=.12,wave=.05):
    m,t,o=mat('rg'); g=t.nodes.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value=ior; g.inputs['Roughness'].default_value=0; g.inputs['Color'].default_value=(1,1,1,1); t.links.new(g.outputs[0],o.inputs[0])
    if wave: bump(t,noise(t,2.6,1),wave,.02,g.inputs['Normal'])
    if tint: v=t.nodes.new('ShaderNodeVolumeAbsorption'); v.inputs['Color'].default_value=C(tint) if isinstance(tint,str) else tint; v.inputs['Density'].default_value=dens; t.links.new(v.outputs[0],o.inputs[1])
    return m
def metal(col='#716c66',lo=.23,hi=.33,deep=None):
    """the cap: nearly black bronze. DEEP is how much darker than the first, lighter cap"""
    c=C(col); k=deep or DEEP; m,t,o=mat('metal'); b=bsdf(t,o,Base_Color=(c[0]*k[0],c[1]*k[1],c[2]*k[2],1),Metallic=1.); n=noise(t,14,8); t.links.new(ramp(t,n,lo,hi,.3,.7),b.inputs['Roughness']); bump(t,noise(t,260,3),.05,.002,b.inputs['Normal']); return m
DEEP=(.49,.52,.57)
def dark(w=3.4,h=5,y=-6.5,x=0,z=1.4): return card((x,y,z),(x,0,z),w,h,'#0b0a09')          # something dark for the cap to reflect, or it turns grey on white paper; the camera looks through it
def paperm(col='#f1eee7',fibre=150,strength=.22):
    m,t,o=mat('paper'); b=bsdf(t,o,Base_Color=C(col),Roughness=.92); b.inputs['Sheen Weight'].default_value=.12; bump(t,noise(t,fibre,8),strength,.004,b.inputs['Normal']); return m
def labelm(path):
    m=emboss(path,'#f0ede5',.85,.009,.92,.05); t=m.node_tree; bp=next(n for n in t.nodes if n.type=='BUMP'); b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    b2=t.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.18; b2.inputs['Distance'].default_value=.003; t.links.new(noise(t,130,8),b2.inputs['Height']); t.links.new(bp.outputs[0],b2.inputs['Normal']); t.links.new(b2.outputs[0],b.inputs['Normal']); return m
LABEL='two' # the half-pattern label in two colours, from halflabel.py; labelset.py swaps in the other designs
def printed(m,path):
    """print a finished label on the paper"""
    t=m.node_tree; b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED'); g=t.nodes.new('ShaderNodeTexImage'); g.image=bpy.data.images.load(path); g.interpolation='Cubic'; t.links.new(g.outputs[0],b.inputs['Base Color']); return m
def tubec(pts,r,m,res=16):
    cu=bpy.data.curves.new('tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=3
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    cu.materials.append(m); return add('tube',cu)
def cyl(r,z0,H,b,k=10): return body(2*r,2*r,r,z0,H,b,b,b,b,k=k)
def dome(rad,z,rise,n=12): return [(2*rad*q/n,2*rad*q/n,rad*q/n,z+rise*(1-(q/n)**2)) for q in range(1,n)]   # glass pushed up in the middle
def rbottle(i,cap_on=True,h=2*RC):
    col,dens=absorb(LIQUID[i]); t=.055; fl=.115; top=h-.155
    global ring; R0=ring; ring=lambda w,d,r,z,n=48:R0(w,d,r,z,n)   # 192 sides, so silhouettes and refractions stay smooth
    inner=body(2*(RC-t),2*(RC-t),RC-t,fl,h-fl-.065,.075,.08,.08,.08,k=16)
    v,f=shell(dome(RC-.075,0,.062)+cyl(RC,0,h,.034,14)); inner=dome(RC-t-.08,fl,.020)+inner; v2,f2=shell(inner,True); b=len(v); o=[link('glass',v+v2,f+[tuple(q+b for q in p) for p in f2],glassm(tint='#dbe9e4',dens=.22),40)]
    e=.0025; L=dome(RC-t-.08,fl-e,.020); ri=RC-t+e                                            # liquid, with its edge climbing the glass
    for q in range(16): a=math.pi/2*q/15; s=.075*(1-math.sin(a)); L.append((2*(ri-s),2*(ri-s),ri-s,fl-e+.075*(1-math.cos(a))))
    for d_,z in ((0,.020),(.004,.010),(.012,.004),(.026,.001),(.06,0)): L.append((2*(ri-d_),2*(ri-d_),ri-d_,top+z))
    m=glassm(1.36,col,dens,0); o.append(link('liquid',*shell(L),m,60))
    pl=simple(Base_Color=(.93,.93,.92,1),Roughness=.22,Transmission_Weight=.55,IOR=1.46); tub=simple(Base_Color=(.97,.97,.97,1),Roughness=.08,Transmission_Weight=.92,IOR=1.44)
    o+=[solid(cyl(.105,h-.16,.10,.012),pl),solid(cyl(.062,h-.24,.09,.012),pl),tubec([(0,0,h-.22),(.0,0,h*.62),(.02,.01,h*.42),(.06,.03,h*.26),(.10,.05,fl+.022)],.021,tub)]
    if cap_on: o+=[solid(cyl(RC-.03,h,.03,.004),simple(Base_Color=C('#0f0e0d'),Roughness=.5))]; c=cap('waterhi',h+.03); c.data.materials.clear(); c.data.materials.append(metal()); o.append(c)
    else:
        mt=metal('#8b8279',.10,.24); o+=[solid(cyl(.225,h,.045,.010),mt),solid(cyl(.185,h+.045,.10,.008),mt),solid(cyl(.150,h+.155,.20,.022),mt),solid(cyl(.10,h+.14,.03,.003),simple(Base_Color=C('#d9d6d0'),Roughness=.4))]
        a=solid(cyl(.024,0,.012,.003),simple(Base_Color=C('#2b2825'),Roughness=.45)); a.rotation_euler=(math.pi/2,0,0); a.location=(0,-.146,h+.27); d=solid(cyl(.0065,0,.004,.001),flat('#0a0a0a')); d.rotation_euler=(math.pi/2,0,0); d.location=(0,-.157,h+.27); o+=[a,d]
    ring=R0
    n=96; a0,z0_,tall=labels.HALF,labels.Z0,labels.TALL; rr=RC+.0006; V=[];U=[]; K=6
    for q in range(n+1):
        a=-a0+2*a0*q/n
        for j in range(K+1): z=z0_+tall*j/K; V.append((rr*math.sin(a),-rr*math.cos(a),z)); U.append((q/n,j/K))
    F=[(q*(K+1)+j,(q+1)*(K+1)+j,(q+1)*(K+1)+j+1,q*(K+1)+j+1) for q in range(n) for j in range(K)]
    lm_=printed(labelm(f'{R}/build/l-plain.png'),f'{R}/build/ls-{LABEL}-{i}-wrap.png')
    lab=link('lab',V,F,lm_,80,uv=U); so=lab.modifiers.new('s','SOLIDIFY'); so.thickness=.0065; so.offset=1; bv=lab.modifiers.new('b','BEVEL'); bv.width=.0012; bv.segments=2; bv.limit_method='ANGLE'; o.append(lab)
    return o
def capalone():
    c=cap('waterhi',0); c.data.materials.clear(); c.data.materials.append(metal()); return [c]
def scene(w,h,exp=0,world=.35,wc='#ffffff'):
    reset(w,h,wc,world,LOOK,exp); s=bpy.context.scene; vs=s.view_settings
    for vt in ('Khronos PBR Neutral','Standard'):
        try: vs.view_transform=vt; break
        except TypeError: pass
    vs.look='None'; c=s.cycles; c.caustics_reflective=True; c.caustics_refractive=True; c.blur_glossy=.25; c.sample_clamp_indirect=CLAMP; c.sample_clamp_direct=0; c.max_bounces=32; c.transmission_bounces=28; c.adaptive_threshold=.008; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
def softbox(loc,at,sx,sy,power,col='#ffffff',fall=1.0):
    """big light that is brighter in the middle, so highlights have soft ends"""
    o=area(loc,at,sx,sy,power,col); d=o.data; d.use_nodes=True; t=d.node_tree; n,l=t.nodes,t.links; em=next(q for q in n if q.type=='EMISSION'); g=n.new('ShaderNodeNewGeometry'); 
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1,-1,0); mp.inputs['Scale'].default_value=(2,2,0); gr=n.new('ShaderNodeTexGradient'); gr.gradient_type='QUADRATIC_SPHERE'
    l.new(g.outputs['Parametric'],mp.inputs[0]); l.new(mp.outputs[0],gr.inputs[0]); l.new(ramp(t,gr.outputs[1],1-.85*fall,2.0,0,.7),em.inputs['Strength']); return o
def card(loc,at,w,h,c):
    m,t,o=mat('card'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=C(c); e.inputs[1].default_value=1 if c!='#000000' else 0; t.links.new(e.outputs[0],o.inputs[0]); q=quad(w,h,(0,0,0),m); aim(q,loc,at); q.visible_camera=False; q.visible_diffuse=False; q.visible_shadow=False; return q
def sweep(col='#eeebe4',wall=2.6,r=1.6,rough=.9,grainy=True):
    v=[]; Q=[(-30,0)]+[(wall-r+r*math.sin(a*math.pi/80),r-r*math.cos(a*math.pi/80)) for a in range(41)]+[(wall,14)]
    for y,z in Q: v+=[(-20,y,z),(20,y,z)]
    return link('room',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(Q)-1)],paperm(col,40,.10) if grainy else flat(col,rough),60)
def window(at,to,w,h,dist=.3,shift=(0,0),bar=.10,tilt=0):
    """a two-pane window between the light and the bottle: only its light is seen"""
    at,to=V3(at),V3(to); d=(at-to).normalized(); c=to+d*((at-to).length*dist); sx=V3((0,0,1)).cross(d).normalized(); sy=d.cross(sx).normalized(); c+=sx*shift[0]+sy*shift[1]; m=flat('#777777'); B=9
    def pane(x0,x1,y0,y1):
        f=lambda x,y:(x+tilt*y,y); q=link('win',[tuple(c+sx*f(x,y)[0]+sy*y) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,1,2,3)],m); q.visible_camera=q.visible_glossy=q.visible_transmission=q.visible_diffuse=False
    pane(-B,-w/2,-B,B); pane(w/2,B,-B,B); pane(-w/2,w/2,h/2,B); pane(-w/2,w/2,-B,-h/2) if h<9 else None; pane(-w/2,w/2,-bar/2+h*.18,bar/2+h*.18) if bar else None
def glowbase():
    """soft light gradient seen only through the solid glass base, as if the paper under it were lit"""
    m,t,o=mat('gb'); n,l=t.nodes,t.links; e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=C('#f4f0e8'); g=n.new('ShaderNodeNewGeometry'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'],sp.inputs[0])
    a=ramp(t,sp.outputs[0],1.02,.62,-.36,.40); b=ramp(t,sp.outputs[2],1.0,.74,.02,.17); q=n.new('ShaderNodeMath'); q.operation='MULTIPLY'; l.new(a,q.inputs[0]); l.new(b,q.inputs[1]); l.new(q.outputs[0],e.inputs[1]); l.new(e.outputs[0],o.inputs[0])
    y=.4325; c=link('gb',[(-.60,y,-.10),(.60,y,-.10),(.60,y,.150),(-.60,y,.150)],[(0,1,2,3)],m); c.visible_camera=c.visible_diffuse=c.visible_glossy=c.visible_shadow=False; return c
def r_lay(a):
    """hero: lying on paper, seen from above. a: with bottle, c: paper alone, m: outline"""
    i,w=int(a[0]),a[1]; scene(1200,1488,.10,.50); s=bpy.context.scene
    if w=='m': s.render.film_transparent=True; s.cycles.film_transparent_glass=False; s.render.image_settings.color_mode='RGBA'; s.cycles.samples=24
    else: quad(16,12,(0,.434,1.0),flat('#f1eee8',.95),(math.pi/2,0,0))
    softbox((-4.8,-6.4,4.3),(0,0,1),1.6,1.6,600,'#fffaf4',.5); softbox((-2.3,-4.2,1.1),(0,0,1.05),.42,3.4,34); softbox((3.6,-4.4,.4),(0,0,1.0),.9,3.6,34,'#f3f7ff'); card((1.5,-3.0,1.0),(0,0,1.0),.35,5,'#000000'); softbox((-.5,-1.6,-3.4),(0,0,.2),1.5,1.5,150,'#ffffff',.5)
    dark(3.0,5,-6.5,.17)
    if w!='c': rbottle(i)
    if w=='a': glowbase()
    cam((.17,-24,.69),(.17,0,.69),330)
def r_sun(a):
    """each perfume standing in window light, its colour thrown on the wall"""
    i=int(a); scene(1200,1296,.04,.55,'#f1f4f8'); sweep('#f1eee8',1.25,.6); at=(-5.0,-5.2,4.0); area(at,(0,.2,.8),.8,.8,760,'#fff7ee'); softbox((3,-6,3),(0,0,1),4,4,80,'#f2f5ff'); card((2.0,-2.5,1.0),(0,0,1),.5,4,'#ffffff'); window(at,(.1,.2,1.0),3.9,12,.22,(1.12,-4.6),0)
    place(rbottle(i),(-.18,0,0),4); cam((.31,-9.5,1.55),(.14,0,.74),124,9,(0,-.43,.7))
def r_wide(a):
    """opening picture: one bottle on the right, an empty wall in window light on the left"""
    i=int(a); scene(2400,1350,.04,.55,'#f1f4f8'); sweep('#f1eee8',1.25,.6); at=(-5.0,-5.2,4.0); area(at,(-.6,.2,.8),.5,.5,900,'#fff7ee'); softbox((3,-6,3),(0,0,1),4,4,90,'#f2f5ff'); card((2.0,-2.5,1.0),(0,0,1),.5,4,'#ffffff'); window(at,(-.9,.2,1.1),3.46,7.7,.5,(.77,-2.95),.064)
    place(rbottle(i),(0,0,0),4); cam((-1.0,-10,1.55),(-1.15,0,.84),70,9,(0,-.43,.7))
def r_lab(a):
    """all six labels, straight on and close"""
    scene(3000,860*2,.10,.45,'#f1f4f8'); sweep('#f1eee8',9,3); area((-9,-8,7.5),(0,.4,.6),.9,.9,3000,'#fff5ea'); softbox((4,-8,5),(0,0,1),7,5,420,'#f4f6ff')
    for i in range(6): place(rbottle(i),((i-2.5)*1.12,0,0),0)
    cam((0,-46,1.5),(0,0,.66),246)
def r_print(a):
    """the label up close, its ink a little raised. <i>a: low light from the left, <i>b: the same from the right"""
    i,w=int(a[0]),a[1]; scene(2000,1600,.22,.26,'#f1f4f8'); sweep('#f1eee8',2.4,1.2); k=-1 if w=='a' else 1
    o=rbottle(i); t=next(q for q in o if q.name.startswith('lab')).data.materials[0].node_tree; b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED'); g=next(q for q in t.nodes if q.type=='TEX_IMAGE' and '-wrap' in q.image.filepath); l=t.links
    ink=ramp(t,g.outputs[0],1,0,.30,.86); before=b.inputs['Normal'].links[0].from_socket
    for h,f,d in ((noise(t,420,6),.30,.0016),(ink,.85,.0034)): q=t.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=f; q.inputs['Distance'].default_value=d; l.new(h,q.inputs['Height']); l.new(before,q.inputs['Normal']); before=q.outputs[0]
    l.new(before,b.inputs['Normal']); l.new(ramp(t,ink,.94,.52),b.inputs['Roughness'])
    softbox((k*3.4,-2.1,1.15),(0,-.3,.45),.7,.7,150,'#fff3e2',.4); softbox((-k*3.2,-3.0,2.2),(0,0,.5),1.2,3,34,'#eef3ff'); softbox((0,2.0,3.2),(0,2.4,.5),2.6,1.2,70,'#fff7ee',.5)
    place(o,(0,0,0),-9); cam((-1.205,-6.2,1.25),(-.022,-.40,.452),292,5.0,(0,-.43,.45))
def r_row(a):
    """the whole range in one line, evenly spaced so a page can put a name under each bottle"""
    scene(2880,1440,.10,.45,'#f1f4f8'); sweep('#f1eee8',9,3); area((-9,-8,7.5),(0,.4,.6),.9,.9,3000,'#fff5ea'); softbox((4,-8,5),(0,0,1),7,5,420,'#f4f6ff')
    for i in range(6): place(rbottle(i),((i-2.5)*1.72,0,0),0)
    cam((0,-46,5.2),(0,0,.46),160,None,None)
def r_long(a):
    """low sun from behind: long shadows and coloured light across the floor"""
    scene(2400,1200,.10,.42,'#f1f4f8'); sweep('#f1eee8',9,3); area((-4.6,6.2,3.3),(0,.6,.5),.55,.55,2300,'#fff1e0'); softbox((-2,-8,5),(0,0,1),5,4,330,'#f4f6ff')
    for i,x,y,t in ((1,-1.75,.9,8),(5,-.15,1.15,-5),(4,1.45,.8,3)): place(rbottle(i),(x,y,0),t)
    cam((.25,-11.5,4.8),(.25,0,.80),54,11,(0,.5,.7))
def r_bed(a):
    """from above: an open bottle and its cap on pressed paper"""
    i=int(a); scene(1600,1680,.10,.50); table(emboss(f'{R}/build/h-water-wide.png','#f1eee8',.5,.03,.92,.03)); q=[o for o in bpy.data.objects][-1]; q.scale=(5.6/16,3.7/12,1)
    softbox((-4.8,-6.4,4.3),(0,0,1),1.6,1.6,620,'#fffaf4',.5); softbox((-2.3,-4.2,1.1),(0,0,1.05),.42,3.4,30); softbox((3.6,-4.4,.4),(0,0,1.0),.9,3.6,34,'#f3f7ff'); glowbase()
    rbottle(i,False); c=capalone()
    for o in c: o.rotation_euler=(0,.5,0); o.location=(1.02,0,.18)
    cam((.50,-24,.62),(.50,0,.62),300)
def r_tall(a):
    """the opening picture for phones: empty wall above for the words"""
    i=int(a); scene(1170,2400,.04,.55,'#f1f4f8'); sweep('#f1eee8',1.25,.6); at=(-5.0,-5.2,4.0); area(at,(-.6,.2,.8),.5,.5,900,'#fff7ee'); softbox((3,-6,3),(0,0,1),4,4,90,'#f2f5ff'); card((2.0,-2.5,1.0),(0,0,1),.5,4,'#ffffff'); window(at,(-.1,.2,1.5),2.6,7.7,.5,(.2,-2.95),0)
    place(rbottle(i),(0,0,0),4); cam((.12,-10,1.60),(.12,0,1.38),90,9,(0,-.43,.7))
def sunny():
    scene(1200,1296,.04,.55,'#f1f4f8'); sweep('#f1eee8',1.25,.6); at=(-5.0,-5.2,4.0); area(at,(0,.2,.8),.8,.8,760,'#fff7ee'); softbox((3,-6,3),(0,0,1),4,4,80,'#f2f5ff'); card((2.0,-2.5,1.0),(0,0,1),.5,4,'#ffffff'); window(at,(.1,.2,1.0),3.9,12,.22,(1.12,-4.6),0)
def r_mid(a):
    """like sun, with the bottle in the middle of the picture"""
    sunny(); place(rbottle(int(a)),(0,0,0),4); cam((.22,-9.5,1.55),(0,0,.74),124,9,(0,-.43,.7))
def r_box(a):
    """the box in the same window light"""
    sunny(); place(lbox('water','karlisle'),(0,.1,0),14); cam((.22,-9.5,1.75),(0,0,.84),108,9,(0,-.43,.8))
def r_top(a):
    """one cap up close, in the middle"""
    scene(1300,1500,.06,.40,'#f3f5f9'); sweep('#f1eee8',4,1.6); softbox((-3.6,-2.6,4.4),(0,0,1.8),1.5,1.5,330,'#fff9f2',.6); softbox((-2.6,-3.6,1.7),(0,0,1.7),.3,2.6,34); softbox((3.4,-2.2,2.6),(0,0,1.8),.6,2.6,62,'#eaf1ff')
    dark(3.0,5,-6.5,-.2,1.9); place(rbottle(int(a)),(0,0,.76),0); cam((-.30,-5,2.56),(0,0,1.90),104,3.6,(0,-.43,1.9))
def r_open(a):
    i=int(a); scene(1600,1200,.08,.42,'#f3f5f9'); sweep('#f1eee8',3.0,1.6); softbox((-4.2,-3.0,4.4),(0,0,1.1),1.6,1.6,430,'#fff9f2',.6); softbox((3.8,-3.0,2.2),(0,0,1.2),.7,3.2,60,'#f2f6ff'); card((1.7,-2.2,1.2),(0,0,1.2),.4,4,'#000000')
    place(rbottle(i,False),(-.42,0,0),9); place(capalone(),(.86,-.30,0),30); cam((.35,-8.6,2.2),(.18,0,.58),102,6.5,(-.4,-.35,1.0))
def r_foot(a):
    """low and close: light from behind, through the perfume"""
    i=int(a); scene(1200,1500,.10,.42,'#f3f5f9'); sweep('#f1eee8',3.4,1.4); area((-3.2,3.0,2.6),(0,0,.4),1.0,1.0,420,'#fff6ea'); softbox((-3,-5,3.4),(0,0,.6),2.4,2.4,300,'#ffffff',.6); card((1.5,-1.6,.5),(0,0,.5),.35,3,'#000000')
    place(rbottle(i),(0,0,0),82); cam((.5,-6.6,1.35),(.12,-.1,.40),160,5.6,(.0,-.42,.4))
def r_group(a):
    scene(2200,1100,.04,.55,'#f1f4f8'); sweep('#f1eee8',1.9,.9); at=(-6.2,-5.4,4.4); area(at,(0,.2,.8),1.0,1.0,760,'#fff7ee'); softbox((3,-7,3),(0,0,1),5,4,110,'#f2f5ff'); window(at,(0,.2,1.0),9.6,12,.2,(.4,-4.5),0)
    for q,(x,y,z) in enumerate(((-2.80,.25,6),(-1.68,-.15,-4),(-.56,.2,3),(.56,-.2,-6),(1.68,.15,5),(2.80,-.1,-3))): place(rbottle(q),(x,y,0),z)
    cam((.15,-15,2.3),(.12,0,.74),76,11,(0,-.4,.7))
def r_cap(a):
    scene(2000,1250,.06,.40,'#f3f5f9'); sweep('#f1eee8',4,1.6); softbox((-3.6,-2.6,4.4),(0,0,1.8),1.5,1.5,330,'#fff9f2',.6); softbox((-2.6,-3.6,1.7),(0,0,1.7),.3,2.6,34); softbox((3.4,-2.2,2.6),(0,0,1.8),.6,2.6,62,'#eaf1ff'); 
    place(rbottle(0),(0,0,.70),0); place(rbottle(2),(1.02,.5,.70),40); cam((-.55,-5,2.35),(.22,0,1.72),112,3.6,(0,-.43,1.8))
def r_one(a):
    """brand sheet: the box and three bottles"""
    scene(2200,1160,.06,.50,'#f3f5f9'); sweep('#f1eee8',2.6,1.3); softbox((-5.0,-4.6,4.6),(0,0,1.1),1.8,1.8,560,'#fff9f2',.6); softbox((4.8,-4.0,2.4),(.5,0,1.2),1.0,3.6,110,'#f2f6ff'); place(lbox('water','karlisle'),(-2.02,.55,0),14)
    for q,j in enumerate((1,3,5)): place(rbottle(j),(-.55+1.28*q,0,0),(4,-3,-6)[q])
    cam((.10,-17,1.8),(.10,0,.82),104)
def r_near(a):
    scene(1500,1500,.06,.45,'#f3f5f9'); sweep('#f1eee8',3.4,1.5); softbox((-4.2,-3.6,4.4),(0,0,1.5),1.6,1.6,430,'#fff9f2',.6); softbox((-2.6,-3.6,1.7),(0,0,1.7),.3,2.6,26); softbox((3.6,-3.0,2.6),(0,0,1.6),.7,2.8,70,'#eef3ff')
    place(lbox('water','karlisle'),(-1.02,.62,0),16); place(rbottle(2),(.12,0,0),0); cam((-.9,-8,1.65),(-.13,0,.98),128,5,(.1,-.43,1.0))
def r_vials(a):
    scene(1800,1200,.06,.50); table(emboss(f'{R}/build/h-water-wide.png','#f1eee8',.5,.03,.92,.03),.115); q=[o for o in bpy.data.objects][-1]; q.scale=(4.6/16,3.0/12,1)
    softbox((-4.8,-6.0,4.6),(0,0,1),1.5,1.5,560,'#fffaf4',.5); softbox((-2.3,-4.2,1.1),(0,0,1.05),.42,3.4,26); softbox((3.6,-4.4,.4),(0,0,1.0),.9,3.6,34,'#f3f7ff')
    dark(3.0,5,-6.5,.03)
    sixvials(a=='1'); cam((.03,-14,1.13),(.03,0,1.13),178)
def sixvials(empty=False):
    global ring; R0=ring; ring=lambda w,d,r,z,n=24:R0(w,d,r,z,n); mt=metal(); pl=simple(Base_Color=(.97,.97,.97,1),Roughness=.1,Transmission_Weight=.9,IOR=1.44)
    for n,j in enumerate(range(6)):
        c_=lambda r,z0,H_,b:body(2*r,2*r,r,z0,H_,b,b,b,b); x=(n-2.5)*.40; h=.86; col,d=absorb(LIQUID[j],.36)
        o=glassware(c_(.112,.52,h,.022),c_(.090,.555,h-.05,.03),c_(.0912,.554,h*.70,.03),glassm(wave=0),glassm(1.36,col,d,0))
        if empty: bpy.data.objects.remove(o.pop())   # vials-1: the same picture with empty vials, for the filling effect
        o+=[solid(c_(.118,.52+h,.34,.012),mt),tubec([(0,0,1.36),(.004,0,1.0),(.03,.0,.60)],.010,pl,8)]
        for k_ in o: k_.location.x+=x
    ring=R0
def carve(o,cutters):
    """cut shapes out of a solid"""
    for c in cutters: q=o.modifiers.new('b','BOOLEAN'); q.operation='DIFFERENCE'; q.solver='EXACT'; q.object=c
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35))
    for c in cutters: bpy.data.objects.remove(c)
    return o
def r_sampler(a):
    """the sample set in its open box, seen from the front: six vials in fitted places, the logo on waved paper inside the lid (sampler-1: only the table, to level the background)"""
    scene(1800,1350,-.04,.55); table(paperm('#f1eee8',60,.08),.30)
    softbox((-5.6,-6.2,2.6),(0,0,1.2),1.6,1.6,560,'#fffaf4',.5); softbox((-2.3,-4.6,.6),(0,0,1.05),.42,3.4,24); softbox((3.8,-4.6,.2),(0,0,1.1),1.0,3.6,46,'#f3f7ff')
    t=math.radians(28); at=(.10,0,1.80); cam((.10,-14*math.cos(t),at[2]-14*math.sin(t)),at,106)
    if a=='1': return
    dark(3.0,4.5,-5.6,0,4.2); W,H,D,Z=2.74,1.64,.42,1.12; up=(math.pi/2,0,0); pm=paperm('#efebe4',60,.07)
    def lay(w,h,r_,z0,d,bev=.006): o=solid(body(w,h,r_,z0,d,bev,bev,bev,bev),pm); o.rotation_euler=up; o.location=(0,.30,Z); return o
    carve(lay(W,H,.02,0,D),[lay(W-.09,H-.09,.012,.05,1)])
    cut=[]
    for n in range(6): c=lay(.268,1.275,.05,.17,1,.012); c.location.x=(n-2.5)*.40; cut.append(c)
    carve(lay(W-.094,H-.094,.012,.04,.255,.004),cut); sixvials()
    m=emboss(f'{R}/build/h-water-wide.png','#f1ede6',.45,.03,.9,.03); lid=[solid(body(W,.05,.004,0,H,.006,.006,.006,.006),pm),quad(W-.07,H-.07,(0,-.0262,H/2),m,up)]
    for c in lid[1].data.uv_layers[0].data: c.uv=(.2+c.uv[0]*.6,.2+c.uv[1]*.5)
    lid.append(mark('karlisle',(0,H*.52),.80,.62,-.0275)); place(lid,(0,-.095,Z+H/2+.004),tilt=(math.radians(63),0,0))
def r_gift(a):
    """the wrapped box from above, tied with black ribbon, and a card without words: the website writes the message on it"""
    scene(1600,1120,.02,.50); table(paperm('#cfc8bd',60,.10),.30); softbox((-4.8,-6.0,5.2),(0,0,1),1.5,1.5,560,'#fffaf4',.5); softbox((3.6,-5.0,.4),(0,0,1.0),1.2,3.6,95,'#f3f7ff')
    x,z,w,h=-.30,1.13,2.02,1.62; m=emboss(f'{R}/build/h-water-wide.png','#efebe3',.5,.03,.88,.04); o=[solid(body(w,.60,.03,z-h/2,h,.02,.02,.02,.02),paperm('#efebe3',60,.08)),quad(w-.012,h-.012,(0,-.3015,z),m,(math.pi/2,0,0))]
    for c in o[1].data.uv_layers[0].data: c.uv=(.20+c.uv[0]*.46,.22+c.uv[1]*.55)   # only a part of the pattern, so the waves are large and calm
    rb=simple(Base_Color=C('#1b1816'),Roughness=.42,Sheen_Weight=.3); o+=[solid(body(.105,.012,.004,z-h/2-.004,h+.008,.003,.003,.003,.003),rb),solid(body(w+.008,.012,.004,z+.30,.105,.003,.003,.003,.003),rb)]
    for k,q in enumerate(o[2:]): q.location=(-.62 if not k else 0,-.306-.004*k,0)
    seal=link('seal',*shell([(.30-e,.30-e,.15-e/2,q) for e,q in ((.006,0),(0,.004),(0,.010),(.006,.014))]),paperm('#f6f3ec',60,.06)); seal.rotation_euler=(math.pi/2,0,0); seal.location=(-.62,-.314,z+.3525); o+=[seal,mark('karlisle-stamp-small',(-.62,z+.3525),.205,.205,-.3295)]
    place(o,(x,0,0)); place([solid(body(1.62,.014,.006,0,.98,.003,.003,.003,.003),paperm('#fbf9f5',60,.07))],(.36,-.345,.36)); cam((.0,-14,1.06),(.0,0,1.06),178)
if __name__=='__main__':
    for a in names:
        f,_,k=a.partition('-'); t0=time.time(); globals()['r_'+f](k); s=bpy.context.scene; s.render.filepath=f'{R}/build/r-{a}{"" if os.environ.get("FINAL") else "-p"}.png'; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('DONE',a,round(time.time()-t0,1),'s',flush=True)
