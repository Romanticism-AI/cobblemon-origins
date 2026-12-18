"""Blender studio of the exact Java assets. Not a Minecraft client screenshot."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,math,sys
import bpy
from mathutils import Vector,Matrix,Euler

TRACK=Path(__file__).resolve().parent
world,old,new,out=map(Path,sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(world/'art'))
from render_topknot_pendant import geometry,aim,area

KEY='stonefist_gauntlets'
PATH='assets/origins_rpg/models/signature/'+KEY+'.json'
OLD='250be34eec3729f7dabfdc5ac2ba3f02871600c37955bda5d4d70fdff9e8a100'
h=lambda b:sha256(b).hexdigest()
req=lambda p,m:p or (_ for _ in ()).throw(ValueError(m))
req(bpy.app.background,'dedicated Blender background only')
req(h(old.read_bytes())==OLD,'historical art pin mismatch')
out.mkdir()

def unpack(z):
    m=z.read(PATH);spec=json.loads(m)
    at=spec['textures'].get('atlas',spec['textures'].get('0'))
    ns,ref=at.split(':')
    p=f'assets/{ns}/textures/{ref}.png'
    return spec,m,z.read(p)

def material(path):
    m=bpy.data.materials.new('Exact exported pixel atlas')
    m.use_nodes=True
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.interpolation='Closest';tex.image=bpy.data.images.load(str(path))
    sh=m.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Roughness'].default_value=.93
    sh.inputs['Specular IOR Level'].default_value=.22
    m.node_tree.links.new(tex.outputs['Color'],sh.inputs['Base Color'])
    return m

def from_display(ob,d):
    # Show the exact display numbers on a neutral scale card. The math is a
    # studio transform, not Minecraft player arm, camera, or render code.
    axis=Matrix(((1,0,0),(0,0,1),(0,1,0)))
    rot=Euler(tuple(math.radians(a) for a in d['rotation']),'XYZ').to_matrix()
    trans=axis@Vector(d['translation'])/4
    t=Matrix.Translation(trans)
    center=Matrix.Translation((0,0,.125))
    m=(axis@rot@axis).to_4x4()
    ob.matrix_world=t@center@m@Matrix.Diagonal((*d['scale'],1))@center.inverted()

def ref_palm():
    # A dimensioned comparison stand-in: 4×4 pixels in cross section.
    bpy.ops.mesh.primitive_cube_add(size=1,location=(1.92,.20,-.13))
    ob=bpy.context.object
    ob.name='Reference 4-pixel square; not an equipped Minecraft arm'
    ob.scale=(1,1,1)
    m=bpy.data.materials.new('Reference slate');m.diffuse_color=(.16,.21,.25,1)
    m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.16,.21,.25,1)
    ob.data.materials.append(m)

report={'schema':'origins/stonefist-studio/1','archive':h(new.read_bytes()),'historicalArchive':OLD,
        'images':{},'minecraftScreenshot':False,'equippedPlayerVerified':False}
with TemporaryDirectory(prefix='origins-stonefist-render-') as tmp:
    for label,source,cameras in (
       ('prior',old,(('prior-quarter',(-7,-11,7)),)),
       ('new',new,(('quarter',(-7,-11,7)),('reverse',(6,11,6)),('held-scale',(-6,-13,4))))):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with ZipFile(source) as z: model,modelbytes,texture=unpack(z)
        req(not any('rotation' in part for part in model['elements']),'studio renderer only supports unrotated cubes')
        p=Path(tmp)/(label+'.png');p.write_bytes(texture)
        geometry(model,material(p))
        item=next(o for o in bpy.context.collection.objects if o.type=='MESH')
        item.name='Stonefist exact exported cuboids'
        report[label]={'modelSha256':h(modelbytes),'atlasSha256':h(texture),'cuboids':len(model['elements'])}
        s=bpy.context.scene
        s.world=bpy.data.worlds.new('Quiet dark review background');s.world.use_nodes=True
        bg=s.world.node_tree.nodes.get('Background')
        bg.inputs['Color'].default_value=(.08,.085,.10,1);bg.inputs['Strength'].default_value=.42
        s.render.engine='CYCLES';s.cycles.samples=36;s.cycles.use_denoising=False
        s.render.threads_mode='FIXED';s.render.threads=3
        s.render.resolution_x=540;s.render.resolution_y=500;s.render.resolution_percentage=100
        s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
        s.view_settings.view_transform='AgX'
        area((-5,-7,8),1080,(1,.92,.82),5)
        area((5,6,5),1050,(.76,.85,1),4)
        area((4,-5,-1),230,(.87,.83,1),4)
        data=bpy.data.cameras.new('Scale controlled orthographic');data.type='ORTHO';data.ortho_scale=4.45
        ob=bpy.data.objects.new('Review Camera',data);bpy.context.collection.objects.link(ob);s.camera=ob
        for name,pos in cameras:
            ob.location=pos;target=(0,0,0)
            if name=='held-scale':
                report['studioDisplayTransform']=model['display']['firstperson_righthand']
                from_display(item,report['studioDisplayTransform'])
                ref_palm();data.ortho_scale=5.0;target=(.54,0,.0)
            aim(ob,target)
            dest=out/(name+'.png')
            s.render.filepath=str(dest.resolve());bpy.ops.render.render(write_still=True)
            report['images'][name]=h(dest.read_bytes())
(out/'Review-Evidence.json').write_text(json.dumps(report,indent=2)+'\n')
