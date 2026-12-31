"""Real water splashing around the bottle, worked out once and kept in build/splash-<name>.npz for scenes.py. Needs the full Blender program: the simulator in the Python package is broken.

    blender -b -P splash.py -- <name> <detail> <frame> [frame...]    names: crown (up around the bottle), side (thrown from the left)
"""
import bpy, sys, os, math, numpy as np, shutil, time
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build'); _a=sys.argv[sys.argv.index('--')+1:]; name,res,frames=_a[0],int(_a[1]),[int(f) for f in _a[2:]]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.frame_start,s.frame_end=1,max(frames); s.render.fps=24; q=np.random.default_rng(7 if name=='crown' else 12); t0=time.time()
def flow(o,v):
    m=o.modifiers.new('f','FLUID'); m.fluid_type='FLOW'; f=m.flow_settings; f.flow_type='LIQUID'; f.flow_behavior='GEOMETRY'; f.use_initial_velocity=True; f.velocity_coord=v; f.surface_distance=.3
def ball(p,r,v,sq=(1,1,1)): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=p); o=bpy.context.object; o.scale=sq; flow(o,v)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,1.25)); d=bpy.context.object; d.scale=(4.4,3.2,2.7); m=d.modifiers.new('f','FLUID'); m.fluid_type='DOMAIN'; g=m.domain_settings
g.domain_type='LIQUID'; g.resolution_max=res; g.use_mesh=True; g.mesh_scale=2; g.mesh_particle_radius=1.6; g.particle_radius=1.2; g.cache_type='ALL'; g.cache_frame_end=max(frames); g.cache_directory=os.path.join(B,'fluid-'+name); g.time_scale=.42; g.use_adaptive_timesteps=True; g.timesteps_max=6; g.mesh_smoothen_pos=1; g.mesh_smoothen_neg=1; g.flip_ratio=.98; g.use_collision_border_left=g.use_collision_border_right=g.use_collision_border_front=g.use_collision_border_back=g.use_collision_border_top=False
bpy.ops.mesh.primitive_cylinder_add(radius=.445,depth=1.42,vertices=64,location=(0,0,.66)); e=bpy.context.object.modifiers.new('f','FLUID'); e.fluid_type='EFFECTOR'; e.effector_settings.surface_distance=.1
if name=='crown':
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.05)); o=bpy.context.object; o.scale=(4.3,3.1,.17); flow(o,(0,0,0))
    for i in range(26):
        a=i/26*6.283+q.uniform(-.12,.12); r=.74+q.uniform(-.05,.07); front=max(0,-math.sin(a))**1.5; u=q.uniform(3.6,6.8)*(1-.72*front); w=q.uniform(.9,2.0)*(1+.5*front);   # low in front, so the label stays clear
        ball((r*math.cos(a),r*math.sin(a),.16),q.uniform(.07,.125),(w*math.cos(a+.25),w*math.sin(a+.25),u),(1,1,1.5))
else:
    for i in range(16): ball((-1.75+q.uniform(-.3,.25),q.uniform(-.5,.35),.35+q.uniform(-.1,.75)),q.uniform(.09,.20),(q.uniform(4.6,7.5),q.uniform(-.6,.4),q.uniform(1.6,4.2)),(1.6,1,1))
bpy.ops.object.select_all(action='DESELECT'); d.select_set(True); bpy.context.view_layer.objects.active=d; bpy.ops.fluid.bake_all(); print('baked',round(time.time()-t0),'s',flush=True)
for f in frames:
    s.frame_set(f); me=d.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V=np.zeros(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); M=np.array(d.matrix_world); V=V@M[:3,:3].T+M[:3,3]; me.calc_loop_triangles(); F=np.zeros(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',F); np.savez_compressed(f'{B}/splash-{name}-{f}.npz',V=V.astype('f4'),F=F.reshape(-1,3)); print(name,f,V.shape,V.min(0).round(2),V.max(0).round(2),flush=True)
shutil.rmtree(g.cache_directory,ignore_errors=True)
