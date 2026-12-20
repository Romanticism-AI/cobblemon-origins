"""Offline Blender review of the actual Minecraft model and atlas, not client footage."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import math
import sys
from zipfile import ZipFile

import bpy
from mathutils import Vector

PREFIX='assets/origins_lullaby'
SIDES=('north','east','south','west','up','down')
NORMALS={'north':(0,-1,0),'south':(0,1,0),'west':(-1,0,0),'east':(1,0,0),
         'up':(0,0,1),'down':(0,0,-1)}


def box_face(a,b,side):
    x,y,z=a;X,Y,Z=b
    return {
        'north':((X,Y,z),(x,Y,z),(x,y,z),(X,y,z)),
        'south':((x,Y,Z),(X,Y,Z),(X,y,Z),(x,y,Z)),
        'east':((X,Y,Z),(X,Y,z),(X,y,z),(X,y,Z)),
        'west':((x,Y,z),(x,Y,Z),(x,y,Z),(x,y,z)),
        'up':((x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)),
        'down':((x,y,Z),(X,y,Z),(X,y,z),(x,y,z)),
    }[side]


def geometry(model,material):
    vertices=[];quads=[];uv=[]
    for part in model['elements']:
        for side in SIDES:
            v=[Vector(((x-8)/4,(z-8)/4,(y-8.5)/4))
               for x,y,z in box_face(part['from'],part['to'],side)]
            u0,v0,u1,v1=part['faces'][side]['uv']
            uvs=[(u/16,1-w/16) for u,w in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
            if (v[1]-v[0]).cross(v[2]-v[0]).dot(Vector(NORMALS[side]))<0:
                v.reverse();uvs.reverse()
            n=len(vertices)
            vertices.extend(v);quads.append(tuple(range(n,n+4)));uv.extend(uvs)
    mesh=bpy.data.meshes.new('Lullaby Microphone: exact authored faces')
    mesh.from_pydata(vertices,[],quads)
    mesh.update()
    data=mesh.uv_layers.new(name='Minecraft per-face atlas UV')
    for loop,point in zip(data.data,uv,strict=True):
        loop.uv=point
    ob=bpy.data.objects.new('Lullaby Microphone',mesh)
    bpy.context.collection.objects.link(ob)
    mesh.materials.append(material)


def aim(obj,look):
    obj.rotation_euler=(Vector(look)-obj.location).to_track_quat('-Z','Y').to_euler()


def area(point,energy,color,size):
    lamp=bpy.data.lights.new('Review area light','AREA')
    lamp.energy=energy;lamp.color=color;lamp.size=size
    obj=bpy.data.objects.new(lamp.name,lamp)
    obj.location=point;bpy.context.collection.objects.link(obj)
    aim(obj,(0,0,0))


def run(package,out,review_v2=False):
    if not bpy.app.background:
        raise SystemExit('Use a separate --background process; never reset an open Blender scene.')
    prefix='assets/origins_lullaby_review' if review_v2 else PREFIX
    model_path=prefix+'/models/item/lullaby_microphone.json'
    texture_path=prefix+'/textures/item/lullaby_microphone.png'
    limits={'Art-Candidate-Proof.json':4096,model_path:100_000,texture_path:16_000}
    inputs={}
    with ZipFile(package) as archive:
        for name,limit in limits.items():
            records=[r for r in archive.infolist() if r.filename==name]
            if len(records)!=1 or not 1<=records[0].file_size<=limit:
                raise ValueError('Missing, duplicated or oversized candidate member: '+name)
            inputs[name]=archive.read(records[0])
    identity=json.loads(inputs['Art-Candidate-Proof.json'])
    old=identity.get('schema')=='origins/lullaby-microphone-art/1' and identity.get('preview_only_cmd')==923202
    new=identity.get('schema')=='origins/lullaby-microphone-art-review/2' and identity.get('selectorChanged') is False
    if (not (new if review_v2 else old) or identity.get('item')!='Lullaby Microphone'
            or identity.get('production_mount') is not False):
        raise ValueError('Require the exact read-only Lullaby Microphone candidate format')
    model=json.loads(inputs[model_path])
    out.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with TemporaryDirectory() as tmp:
        texture=Path(tmp)/'lullaby_microphone.png'
        texture.write_bytes(inputs[texture_path])
        material=bpy.data.materials.new('Original pixel atlas · matte preview')
        material.use_nodes=True
        texture_node=material.node_tree.nodes.new('ShaderNodeTexImage')
        texture_node.interpolation='Closest'
        texture_node.image=bpy.data.images.load(str(texture))
        bsdf=material.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Roughness'].default_value=.88
        bsdf.inputs['Specular IOR Level'].default_value=.26
        material.node_tree.links.new(texture_node.outputs['Color'],bsdf.inputs['Base Color'])
        geometry(model,material)
        scene=bpy.context.scene
        scene.world=bpy.data.worlds.new('Quiet dark review background')
        scene.world.use_nodes=True
        bg=scene.world.node_tree.nodes.get('Background')
        bg.inputs['Color'].default_value=(.045,.055,.08,1)
        bg.inputs['Strength'].default_value=.38
        scene.render.engine='CYCLES'
        scene.cycles.samples=32
        scene.cycles.use_denoising=False
        scene.cycles.device='CPU'
        scene.render.threads_mode='FIXED';scene.render.threads=2
        scene.render.resolution_x=448;scene.render.resolution_y=512
        scene.render.image_settings.file_format='PNG'
        scene.render.image_settings.color_mode='RGBA'
        scene.render.film_transparent=True
        scene.view_settings.view_transform='AgX'
        cam=bpy.data.cameras.new('Model review orthographic')
        cam.type='ORTHO';cam.ortho_scale=5.4
        ob=bpy.data.objects.new(cam.name,cam)
        bpy.context.collection.objects.link(ob);scene.camera=ob
        area((-5,-7,8),1200,(1.0,.89,.76),6)
        area((5,6,5),1000,(.72,.79,1),5)
        area((4,-5,-1),220,(.84,.80,1),4)
        for name,corner in (('front',(-6,-11,5)),('reverse',(7,11,4))):
            ob.location=corner
            aim(ob,(0,0,.18))
            ob.rotation_euler.rotate_axis('Z',math.radians(-10 if name=='front' else 10))
            scene.render.filepath=str((out/(name+'.png')).resolve())
            bpy.ops.render.render(write_still=True)
        (out/'README.txt').write_text(
            'Rendered from the exact Java item cubes and pixel atlas. Studio lights and camera; not a Minecraft screenshot or held-pose review.\n')
        report={'schema':'origins/lullaby-microphone-blender-review/1',
                'candidate_sha256':sha256(package.read_bytes()).hexdigest(),
                'model_sha256':sha256(inputs[model_path]).hexdigest(),
                'texture_sha256':sha256(inputs[texture_path]).hexdigest(),
                'images':{name:sha256((out/name).read_bytes()).hexdigest() for name in ('front.png','reverse.png')},
                'blender_version':bpy.app.version_string,'minecraft_render':False,'held_pose_verified':False}
        (out/'Review-Evidence.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args) not in (2,3) or (len(args)==3 and args[2]!='--review-v2'):
        raise SystemExit('Usage: blender --background --python render_lullaby_microphone.py -- ART.zip NEW_DIRECTORY [--review-v2]')
    run(*map(Path,args[:2]),review_v2=len(args)==3)
