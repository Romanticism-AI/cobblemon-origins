"""External Blender CPU preview from native JSON/atlas, never a Minecraft capture."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

root=Path(sys.argv[sys.argv.index('--')+1])
out=Path(sys.argv[sys.argv.index('--')+2]);out.mkdir()
content=json.loads((root/'assets/origins_frillish/models/item/wraithsilk_mantle.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def colored(name,color,rough=.8):
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1);mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    return mat
m=colored('Exact 64px original atlas',(1,1,1))
tex=m.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(root/'assets/origins_frillish/textures/item/wraithsilk_mantle.png'))
tex.interpolation='Closest'
m.node_tree.links.new(tex.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
faces={'north':(0,1,5,4),'east':(1,3,7,5),'south':(3,2,6,7),
       'west':(2,0,4,6),'up':(4,5,7,6),'down':(2,3,1,0)}
for i,part in enumerate(content['elements']):
    (a,b,c),(d,e,f)=part['from'],part['to']
    loc=[((x-8)/7,(z-8)/7,(y-.64)/6) for y in (b,e) for z in (c,f) for x in (a,d)]
    mesh=bpy.data.meshes.new('Native cuboid %02d'%i);mesh.from_pydata(loc,[],list(faces.values()));mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(obj);obj.data.materials.append(m)
    uv=mesh.uv_layers.new(name='Native face UV')
    for face,key in zip(mesh.polygons,faces):
        u,v,x,y=part['faces'][key]['uv']
        for loop,pair in zip(face.loop_indices,[(u,16-y),(x,16-y),(x,16-v),(u,16-v)]):
            uv.data[loop].uv=(pair[0]/16,pair[1]/16)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.04))
bpy.context.object.data.materials.append(colored('Dust charcoal',(0.033,.043,.06)))
def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,loc,w,color,size):
    data=bpy.data.lights.new(name,'AREA');data.energy=w;data.color=color;data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj);obj.location=loc;aim(obj,(0,0,1.3))
lamp('Warm quarry light',(2,-4,7),660,(1,.94,.85),4)
lamp('Cool rim',(-3,3,5),540,(.64,.78,1),3)
lamp('Soft fill',(-3,-3,3),135,(.80,.88,1),4)
scene=bpy.context.scene
scene.world.color=(.13,.13,.14);scene.render.engine='CYCLES';scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.render.resolution_x=520;scene.render.resolution_y=580;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
cam=bpy.data.objects.new('Art review camera',bpy.data.cameras.new('Art review camera'))
bpy.context.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=3.65
for name,where in (('facing',(4,-8,4.5)),('reverse',(-4,7,4.4))):
    cam.location=where;aim(cam,(0,.45,1.24));scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
