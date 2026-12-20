"""Offline studio render of matching review geometry; not native client footage."""
import bpy, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render_cistern_fitting as r
import json
if not bpy.app.background:raise SystemExit('Use a fresh Blender background process')
p,out=map(Path,sys.argv[sys.argv.index('--')+1:])
out.mkdir(parents=True,exist_ok=False)
model=json.loads((p/'cistern_clamp.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
material=bpy.data.materials.new('Clamp hand-keyed atlas');material.use_nodes=True
t=material.node_tree.nodes.new('ShaderNodeTexImage');t.interpolation='Closest';t.image=bpy.data.images.load(str(p/'cistern_clamp.png'))
bsdf=material.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Roughness'].default_value=.88
material.node_tree.links.new(t.outputs['Color'],bsdf.inputs['Base Color'])
r.geometry(model,material)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Quiet dark');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.resolution_x=384;scene.render.resolution_y=384;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
scene.view_settings.view_transform='AgX'
cam=bpy.data.cameras.new('Orthographic');cam.type='ORTHO';cam.ortho_scale=4.5
ob=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(ob);scene.camera=ob
r.area((-5,-7,8),1200,(1.0,.89,.76),6);r.area((5,6,5),1000,(.72,.79,1),5);r.area((4,-5,-1),220,(.84,.80,1),4)
for name,pos in [('front',(0,-12,0)),('oblique-right',(-5,-10,4)),('oblique-left',(6,-10,4)),('reverse',(6,10,3))]:
    ob.location=pos;r.aim(ob,(0,0,0))
    scene.render.filepath=str((out/(name+'.png')).resolve());bpy.ops.render.render(write_still=True)
