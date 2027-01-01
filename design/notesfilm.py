"""Moving pictures for the notes section, one frame at a time. Run with Blender's Python.

    python notesfilm.py <scale%> <samples> sundial [hour ...]     the bottle's shadow moves like the hand of a sundial, 8 in the morning to 11 at night
    python notesfilm.py <scale%> <samples> elemi [hour ...]       the same for the other perfumes: elemi, ylang-sunrise, burgos-st, dalayap, saresa. After dark a full moon throws the shadow, twelve hours from the sun, so the hours still fit
    python notesfilm.py <scale%> <samples> evening [step ...]     a slow move past the rum, the tobacco leaf and the vanilla while the light goes, step 0 to 1

Frames go to build/film/<name>-<number>.jpg. Without numbers all frames are drawn; frames that exist are skipped."""
import sys
ARGS=sys.argv[3:]; sys.argv=sys.argv[:3]
from real import *
from real import _pm
import bottle
OUT=f'{R}/build/film/'; os.makedirs(OUT,exist_ok=True); V=Vector
HOURS=[8+.25*i for i in range(39)]+[17.75+.25*i for i in range(3)]+[18.5+.375*i for i in range(13)]     # every 15 minutes by day, slower after dark
STEPS=[i/59 for i in range(60)]
EXTRA={7: 1, 8: 2, 9: 2, 10: 2, 11: 3, 12: 3, 13: 3, 14: 3, 15: 3, 16: 2, 17: 1, 18: 1, 30: 1, 31: 1, 32: 2, 33: 1, 34: 2, 35: 2, 36: 2, 37: 1, 38: 1, 39: 1}     # in-between frames where the camera is fast: gap number, how many
BETWEEN=[(i+k/(m+1))/59 for i,m in EXTRA.items() for k in range(1,m+1)]     # evening between draws only these
DIALS={'elemi':(1,14,26),'ylang-sunrise':(2,1.5,11.5),'burgos-st':(3,16,28),'dalayap':(4,4.5,14.5),'saresa':(5,8.5,21)}     # the perfume's number, first and last hour. Past 24 is the next morning
dial=lambda n: [DIALS[n][1]+.25*i for i in range(round((DIALS[n][2]-DIALS[n][1])*4)+1)]
ease=lambda x: x*x*(3-2*x)
def mix(t,keys):
    """smooth value between (t, value) keys"""
    if t<=keys[0][0]: return np.array(keys[0][1],float)
    for (a,u),(b,v) in zip(keys,keys[1:]):
        if t<=b: return np.array(u,float)+(np.array(v,float)-np.array(u,float))*ease((t-a)/(b-a))
    return np.array(keys[-1][1],float)
name=lambda n,t,l: f'test-{n}-{t}' if ARGS[1:] else f'{n}-{l.index(t):02d}' if t in l else f'{n}-{t*59:05.2f}'
def world(): return next(n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND')
def light(kind,size): d=bpy.data.lights.new('L',kind); o=add('L',d); (setattr(d,'angle',rad(size)) if kind=='SUN' else setattr(d,'size',size)); return o
def point(o,d): o.rotation_euler=V(d).to_track_quat('Z','Y').to_euler()     # light comes from direction d
def dialstage(i):
    scene(1680,880,.0,.4); bpy.context.scene.render.use_persistent_data=True; T=15.
    m=emboss(f'{R}/build/h-water-wide.png','#f1eee8',.5,.085,.92,.03); next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE').extension='MIRROR'
    g=quad(60,60,(0,2,0),m)
    for c in g.data.uv_layers[0].data: c.uv=((c.uv[0]-.5)*60/T+.53,(c.uv[1]-.5)*60/(T*.75)+.46)
    place(rbottle(i),(0,0,0),0); ink=simple(Base_Color=C('#5d564f'),Roughness=.9)
    turn=lambda t: rad((t-12)/6*84)
    for h in range(8,18): a=turn(h); o=text(str((h-1)%12+1),'Jost-label-medium.ttf',.30,(2.25*math.sin(a),2.25*math.cos(a),.006),ink,.0005); o.rotation_euler=(0,0,0)
    t_=rad(41); at=V((-.62,.62,.35)); d=17.; cam(at+V((0,-math.cos(t_)*d,math.sin(t_)*d)),at,82); s=light('SUN',.9); moon=light('SUN',2.2); fill=softbox((2,-6,8),(0,0,0),7,7,60,'#eaf0ff'); bg=world()
    return turn,s,moon,fill,bg
def sundial(ts):
    turn,s,moon,fill,bg=dialstage(0)
    for t in ts:
        a=turn(min(t,18.2)); el=rad(max(1.5,13+45*max(0,math.cos((t-12)/6*math.pi/2)) if t<17.5 else 18.9-16*(t-17.5))); point(s,(-math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)))
        s.data.color=mix(t,((8,(1,.86,.68)),(10.5,(1,.95,.88)),(14.5,(1,.95,.88)),(17,(1,.76,.48)),(18.2,(1,.50,.25)))); s.data.energy=float(mix(t,((8,[3.6]),(11,[2.9]),(15,[2.9]),(17.5,[4.3]),(18.4,[0])))[0])
        bg.inputs[0].default_value=(*mix(t,((8,(.86,.93,1)),(12,(.93,.96,1)),(17,(.88,.86,.92)),(18.4,(.50,.47,.68)),(20,(.17,.22,.40)),(23,(.10,.14,.28)))),1); bg.inputs[1].default_value=float(mix(t,((8,[.50]),(12,[.46]),(17.5,[.34]),(18.6,[.26]),(20,[.13]),(23,[.10])))[0])
        point(moon,(.62,.55,.72)); moon.data.color=(.62,.75,1); moon.data.energy=float(mix(t,((18.6,[0]),(20.5,[.65]),(23,[.75])))[0]); fill.data.energy=float(mix(t,((8,[70]),(17,[50]),(18.6,[14]),(20,[4])))[0])
        yield name('sundial',t,HOURS)
def anyhour(n,ts):
    """like sundial, for any hour of the day: the moon moves too, and throws the shadow from dusk to dawn"""
    turn,s,moon,fill,bg=dialstage(DIALS[n][0]); high=lambda h: rad(max(1.5,13+45*max(0,math.cos((h-12)/6*math.pi/2)) if abs(h-12)<5.5 else 18.9-16*(abs(h-12)-5.5)))
    low=lambda h: rad(13+45*max(0,math.cos((h-12)/6*math.pi/2)))
    way=lambda a,el: (-math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el))
    for T in ts:
        t=T%24; d=min(18.2,max(5.8,t)); point(s,way(turn(d),high(d))); m=(t+12)%24; point(moon,way(turn(m),low(m)))
        s.data.color=mix(t,((5.8,(1,.50,.25)),(7,(1,.76,.48)),(8,(1,.86,.68)),(10.5,(1,.95,.88)),(14.5,(1,.95,.88)),(17,(1,.76,.48)),(18.2,(1,.50,.25)))); s.data.energy=float(mix(t,((5.7,[0]),(6.5,[3.9]),(8,[3.6]),(11,[2.9]),(15,[2.9]),(17.5,[4.3]),(18.4,[0])))[0])
        bg.inputs[0].default_value=(*mix(t,((1,(.10,.14,.28)),(4.5,(.17,.22,.40)),(5.8,(.50,.47,.68)),(7,(.88,.86,.92)),(8,(.86,.93,1)),(12,(.93,.96,1)),(17,(.88,.86,.92)),(18.4,(.50,.47,.68)),(20,(.17,.22,.40)),(23,(.10,.14,.28)))),1); bg.inputs[1].default_value=float(mix(t,((1,[.10]),(4.5,[.13]),(5.8,[.26]),(7,[.42]),(8,[.50]),(12,[.46]),(17.5,[.34]),(18.6,[.26]),(20,[.13]),(23,[.10])))[0])
        moon.data.color=(.62,.75,1); moon.data.energy=float(mix(t,((5.4,[1.2]),(5.9,[0]),(18.5,[0]),(19.75,[1.2])))[0]); fill.data.energy=float(mix(t,((4.5,[4]),(5.8,[14]),(8,[70]),(17,[50]),(18.6,[14]),(20,[4])))[0])
        yield name(n,T,dial(n))
def evening(ts):
    x_ilocos('d'); sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1680,880; sc.render.use_persistent_data=True; bpy.data.objects.remove(sc.camera)
    cam((0,-5,1),(0,0,.5),60,2.8,(0,0,.5)); c=sc.camera; L=[o for o in bpy.data.objects if o.type=='LIGHT']; key,front,side=L[:3]; E=[o.data.energy for o in L]
    next(o for o in bpy.data.objects if o.type=='EMPTY' and abs(o.location.x-.98)<.01).location.x=1.75     # the glass stands further right, so words fit beside it
    key.data.specular_factor=.3; front.data.specular_factor=.2; lamp=light('AREA',.5); lamp.location=(3.2,1.6,2.4); lamp.rotation_euler=(V((3.2,1.6,2.4))-V((.2,0,.3))).to_track_quat('Z','Y').to_euler(); lamp.data.color=(1,.62,.30)
    # camera place, what it looks at, what is sharp, lens
    K=((0,(2.42,-2.55,1.02),(1.36,.35,.34),(1.80,-.30,.42),60),(.10,(2.30,-2.55,.98),(1.33,.35,.34),(1.80,-.30,.42),60),(.36,(-1.55,-3.7,1.75),(-2.12,.02,.20),(-1.95,-.20,.22),58),(.46,(-1.65,-3.6,1.72),(-2.16,.02,.20),(-1.95,-.20,.22),58),(.70,(.98,-3.05,.86),(.02,-.70,.14),(.42,-.90,.12),66),(.80,(.92,-3.05,.86),(-.02,-.70,.14),(.42,-.90,.12),66),(1,(.25,-7.4,1.75),(-.98,0,.55),(-.25,-.43,.5),64))
    for t in ts:
        p,at,sh=(mix(t,[(k[0],k[i]) for k in K]) for i in (1,2,3)); aim(c,V(p),V(at)); c.data.lens=float(mix(t,[(k[0],[k[4]]) for k in K])[0]); f=c.matrix_world; bpy.context.view_layer.update(); c.data.dof.focus_distance=(V(sh)-V(p)).dot((V(at)-V(p)).normalized()); c.data.dof.aperture_fstop=float(mix(t,((0,[2.6]),(.3,[3.4]),(1,[4.5])))[0])
        day=float(mix(t,((0,[1]),(.40,[.62]),(.75,[.20]),(1,[.10])))[0]); key.data.energy=E[0]*day*1.15; key.data.color=mix(t,((0,(1,.62,.32)),(.45,(1,.46,.24)),(.8,(.45,.50,.85)))); front.data.energy=E[1]*(.25+.75*day); front.data.color=mix(t,((0,(1,.86,.70)),(.8,(.72,.76,1)))); side.data.energy=E[2]*day
        lamp.data.energy=float(mix(t,((.35,[0]),(.75,[150]),(1,[230])))[0]); yield name('evening',t,STEPS)
if __name__=='__main__':
    n=ARGS[0]; ts=BETWEEN if ARGS[1:]==['between'] and ARGS.pop() else [float(a) for a in ARGS[1:]] or {'sundial':HOURS,'evening':STEPS,**{k:dial(k) for k in DIALS}}[n]; s=None
    for f in (anyhour(n,ts) if n in DIALS else globals()[n](ts)):
        c=bpy.context.scene.cycles; c.denoising_use_gpu=True; c.adaptive_threshold=.03     # the frames move, so a little less exact is enough
        p=OUT+f+'.jpg'
        if os.path.exists(p) and not ARGS[1:]: continue
        t0=time.time(); s=bpy.context.scene; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=96; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('DONE',f,round(time.time()-t0,1),'s',flush=True)
