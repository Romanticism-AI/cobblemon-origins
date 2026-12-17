"""Render truthful solid voxel solids from exported source states; no vanilla texture data."""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector
directory=Path(sys.argv[sys.argv.index('--')+1]).resolve()
quick='--quick' in sys.argv
d=json.loads((directory/'voxels.json').read_text())
palette={
 'basalt':('#343344','#726779', (3,3,14),.9), 'smooth_basalt':('#534757','#8A7780',(4,4,12),.91),
 'blackstone':('#25283C','#51495D',(11,11,8),.85), 'obsidian':('#1B1534','#51385F',(8,8,11),.28),
 'calcite':('#9F9892','#DBCBBA',(11,11,12),.91), 'polished_andesite':('#6C6261','#9B8D83',(10,10,9),.92),
 'andesite':('#5A5254','#998785',(11,11,9),.96), 'terracotta':('#6E3F3E','#976153',(11,11,9),.87),
 'tuff':('#57544D','#8C8265',(13,13,8),.96), 'polished_tuff':('#6A6359','#998978',(10,10,8),.94),
 'tuff_bricks':('#716150','#9D8C78',(12,12,9),.95)}
def lin(s):
    return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/3294.6 for c in bytes.fromhex(s[1:]))+(1,)
def material(name, low, high, scale, rough):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links
    bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
    pos=n.new('ShaderNodeTexCoord'); mul=n.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=scale
    rnd=n.new('ShaderNodeVectorMath');rnd.operation='FLOOR'
    nse=n.new('ShaderNodeTexNoise');nse.inputs['Scale'].default_value=.75;nse.inputs['Detail'].default_value=1.25
    tint=n.new('ShaderNodeValToRGB')
    tint.color_ramp.elements[0].position=.1;tint.color_ramp.elements[0].color=lin(low)
    tint.color_ramp.elements[1].position=.86;tint.color_ramp.elements[1].color=lin(high)
    l.new(pos.outputs['Object'],mul.inputs[0]);l.new(mul.outputs['Vector'],rnd.inputs[0])
    l.new(rnd.outputs['Vector'],nse.inputs['Vector']);l.new(nse.outputs['Fac'],tint.inputs[0])
    l.new(tint.outputs['Color'],bs.inputs['Base Color'])
    return m
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
materials={k:material(k,*v) for k,v in palette.items()}
def point(p): return (p[0]-100, -(p[2]-2150),p[1]-158)
def mesh_for(state):
    vox={(x,y,z):m for x,y,z,m in state}; assert not set(vox.values())-set(materials)
    vertices=[]; lookup={}; faces=[]; mids=[]
    sides=[((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),
           ((-1,0,0),[(0,0,1),(0,1,1),(0,1,0),(0,0,0)]),
           ((0,1,0),[(0,1,1),(1,1,1),(1,1,0),(0,1,0)]),
           ((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),
           ((0,0,1),[(1,0,1),(1,1,1),(0,1,1),(0,0,1)]),
           ((0,0,-1),[(0,0,0),(0,1,0),(1,1,0),(1,0,0)])]
    indices={k:i for i,k in enumerate(materials)}
    for (x,y,z),m in vox.items():
        for (u,v,w),corners in sides:
            if (x+u,y+v,z+w) in vox: continue
            f=[]
            for X,Y,Z in corners:
                p=(x+X,y+Y,z+Z)
                if p not in lookup: lookup[p]=len(vertices);vertices.append(point(p))
                f.append(lookup[p])
            faces.append(f);mids.append(indices[m])
    b=bpy.data.meshes.new('Anvil exposed faces')
    b.from_pydata(vertices,[],faces);b.update()
    for m in materials.values():b.materials.append(m)
    for face,mi in zip(b.polygons,mids):face.material_index=mi
    ob=bpy.data.objects.new('Anvil extracted blocks',b)
    scene.collection.objects.link(ob)
    print('VOXEL_FACE_COUNT',len(vox),len(faces),flush=True)
    return ob
def aim(ob,direction): ob.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
world=bpy.data.worlds.new('Controlled violet ambient');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.39,.45,.68,1);bg.inputs[1].default_value=.43
sun=bpy.data.lights.new('Broad directional key','SUN');sun.energy=2.1;sun.color=(1,.89,.76);sun.angle=.13
su=bpy.data.objects.new('Broad directional key',sun);scene.collection.objects.link(su);aim(su,(.62,-.76,-.85))
camera=bpy.data.cameras.new('Matched fixed camera');c=bpy.data.objects.new('Matched camera',camera);scene.collection.objects.link(c);scene.camera=c
scene.render.engine='CYCLES';scene.cycles.samples=8 if quick else 90
scene.cycles.use_denoising=False
scene.cycles.max_bounces=2;scene.cycles.diffuse_bounces=1
scene.render.threads_mode='FIXED';scene.render.threads=4
scene.render.resolution_x=510 if quick else 1080; scene.render.resolution_y=310 if quick else 650
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=1.05
views=[
 ('slope',(84,184,2128),(109,165,2148),27),
 ('approach',(94,173,2167),(110,167,2148),27),
 ('slope_alt',(86,180,2132),(109,159,2150),32),
 ('strata',(130,160,2158),(109,155,2147),34),
]
if not quick: views=views[:2]
for label,v in zip(('before','candidate'),d['frames']):
    ob=mesh_for(v)
    for shot,eye,target,lens in views:
        c.location=point(eye);camera.lens=lens
        aim(c,Vector(point(target))-c.location)
        scene.render.filepath=str(directory/f'{shot}-{label}.png')
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
