"""Dry and static-source comparison using actual Anvil and a stock liquid texture."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_windfold_grove_eyes import part,plant_mesh,mesh,stock
from offline_anvil import parse_chunk
from galespine_lee_spall import records,payload
from fulgar_backwater_wet import read_wet,WATER

DRY='cccf5db6bcefa5e34e84c0666e4577affeae45abfba460aefcb11f632371e3a4'
WET='9ac2f778b9c993c74c67e1f53b306c2d2dae29158809997a5954ff4f261c212f'
REGION='region/r.4.-3.mca'
BOX=(2406,-1122,2475,-1042)

def water_mesh(positions,client):
    surface={}
    for x,y,z in positions:surface[x,z]=max(surface.get((x,z),-64),y)
    v=[];f=[]
    for (x,z),y in sorted(surface.items()):
        # Surface is tied to actual level-0 voxel columns, not a guessed
        # quadrilateral. Cell square dimensions follow the native raster.
        i=len(v);f.append((i,i+1,i+2,i+3));d=y+8/9
        v.extend(mesh.xyz(p) for p in ((x,d,z),(x,d,z+1),(x+1,d,z+1),(x+1,d,z)))
    m=bpy.data.meshes.new('Native stillwater source surface');m.from_pydata(v,[],f);m.update()
    obs=bpy.data.objects.new('Inert native-source review surface',m);bpy.context.collection.objects.link(obs)
    with ZipFile(client) as source,TemporaryDirectory(prefix='windfold-stock-water-') as tmp:
        d=source.read('assets/minecraft/textures/block/water_still.png')
        q=Path(tmp)/'water_still.png';q.write_bytes(d)
        im=bpy.data.images.load(str(q));im.pack()
    material=bpy.data.materials.new('Stock water texture, frame 0, fixed cold review tint');material.use_nodes=True
    shader=material.node_tree.nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.34
    shader.inputs['Alpha'].default_value=.89
    tex=material.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Closest'
    blend=material.node_tree.nodes.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY';blend.inputs[0].default_value=1
    blend.inputs[2].default_value=(.023,.28,.58,1)
    material.node_tree.links.new(tex.outputs['Color'],blend.inputs[1]);material.node_tree.links.new(blend.outputs[0],shader.inputs['Base Color'])
    m.materials.append(material)
    uv=m.uv_layers.new(name='First 16-pixel stock animation frame')
    for p in m.polygons:
        for i,k in zip(p.loop_indices,((.001,31/32),(.001,.999),( .999,.999),(.999,31/32)),strict=True):uv.data[i].uv=k
    return sha256(d).hexdigest()

def render(dry,wet,client,out):
    assert sha256(dry.read_bytes()).hexdigest()==DRY and sha256(wet.read_bytes()).hexdigest()==WET
    out.mkdir()
    with ZipFile(dry) as a,ZipFile(wet) as b:
        info=json.loads(a.read('geometry-receipt.json'))['composition']['windfoldStilltarn']
        solid=part(a,BOX);wet_points=set()
        rd=records(a.read(REGION));rw=records(b.read(REGION))
        for i,q in rw.items():
            if q==rd[i]:continue
            cx,cz=128+i%32,-96+i//32
            _,d=read_wet(payload(q),cx,cz)
            wet_points.update((16*cx+x,y,16*cz+z) for (x,y,z),m in d.items() if m==WATER)
        assert wet_points==set(map(tuple,info['waterSourceCoordinates'])) and not (wet_points&solid.keys())
    x,y,z=info['watchFeet']
    points={'east-watch':((x,y,z),(2438.5,73.5,-1090.0)),
            'outlet-view':((2439,75,-1072),(2440,73.0,-1085.0)),
            'west-scree-context':((2426,80,-1094),(2446.0,75.0,-1085.0))}
    mesh.BOX=BOX;mesh.CENTER=(x,y,z)
    report={'offlineReviewOnly':True,'liveWaterOrClient':False,'drySource':DRY,'staticRegionSource':WET,'images':{}}
    for variant,fluid in (('dry',False),('still-water',True)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
        ref=stock.StockBlockReview(client)
        terrain={p:v for p,v in solid.items() if v not in ('fern','short_grass')}
        mesh.create_mesh(terrain,ref);flora=plant_mesh(solid,client);fluid_sha=water_mesh(wet_points,client) if fluid else None
        s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False
        s.render.threads_mode='FIXED';s.render.threads=4
        s.render.resolution_x=880;s.render.resolution_y=550;s.render.resolution_percentage=100
        s.world=bpy.data.worlds.new('Soft upland overcast');s.world.use_nodes=True
        bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.49,.67,.82,1);bg.inputs[1].default_value=.85
        light=bpy.data.lights.new('Open valley key','SUN');light.energy=1.8;light.angle=radians(13)
        lamp=bpy.data.objects.new(light.name,light);bpy.context.collection.objects.link(lamp)
        lamp.location=mesh.xyz((2439,122,-1064));mesh.aim(lamp,mesh.xyz((2441,73,-1091)))
        cam=bpy.data.cameras.new('Exact standing eye');cam.lens=23;cam.clip_end=320
        c=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(c);s.camera=c
        for label,(feet,aim) in points.items():
            X,Y,Z=feet
            assert solid.get((X,Y-1,Z)) not in (None,'fern','short_grass') and all((X,Y+j,Z) not in solid for j in (0,1))
            eye=X+.5,Y+1.62,Z+.5;c.location=mesh.xyz(eye);mesh.aim(c,mesh.xyz(aim))
            name=label+'-'+variant+'.png';p=out/name;s.render.filepath=str(p.resolve())
            bpy.ops.render.render(write_still=True)
            report['images'][name]={'sha256':sha256(p.read_bytes()).hexdigest(),'feet':feet,'eyes':eye,'aim':aim,
                                    'stockTextures':ref.texture_hashes|flora,'stockAnimatedWaterSHA256':fluid_sha}
    (out/'Windfold-Stilltarn-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('dry','wet','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
