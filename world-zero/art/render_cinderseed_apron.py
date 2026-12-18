"""Player-height stock texture previews of exact private terrain; no Minecraft client."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import radians
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/'qa'),
              str(HERE.parent/'platform'),str(HERE.parent/'continental')]
import render_driftglass as mesh
import stock_block_review as stock
from cinderseed_apron import REGIONS,GEO,decode,first_hit

def render(base,variant,client,out):
    mesh.need(sha256(base.read_bytes()).hexdigest()==GEO,'wrong old geometry')
    old={}; blocks={}
    with ZipFile(base) as z, ZipFile(variant) as q:
        receipt=json.loads(q.read('Cinderseed-Apron-Proof.json'))
        for place,old_hash in REGIONS.items():
            member='region/r.%d.%d.mca'%place
            a=z.read(member); b=q.read(member)
            mesh.need(sha256(a).hexdigest()==old_hash and sha256(b).hexdigest()==receipt['regions'][member]['sha256'],
                     'wrong exact native region')
            old.update(decode(a,place)[1]);blocks.update(decode(b,place)[1])
    mesh.need(all(blocks.get(p)==v for p,v in old.items()) and len(blocks)-len(old)==receipt['newBlocks'],'not additive')
    mesh.BOX=(-1048,685,-899,782)
    mesh.CENTER=(-970,94,738)
    kinds={v for (x,y,z),v in blocks.items() if mesh.BOX[0]<=x<mesh.BOX[2] and mesh.BOX[1]<=z<mesh.BOX[3]}
    stock.DIRECT|=kinds-stock.TOP.keys()
    mesh.PALETTE.update({k:(.5,.5,.5) for k in kinds})
    out.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    textures=stock.StockBlockReview(client)
    faces=mesh.create_mesh(blocks,textures)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=False
    scene.render.threads_mode='FIXED';scene.render.threads=3
    scene.render.resolution_x=1050;scene.render.resolution_y=650;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.world=bpy.data.worlds.new('Dry afternoon')
    scene.world.use_nodes=True
    sky=scene.world.node_tree.nodes.get('Background')
    sky.inputs[0].default_value=(.68,.61,.54,1);sky.inputs[1].default_value=.62
    sunlight=bpy.data.lights.new('Low side light','SUN')
    sunlight.energy=2.3;sunlight.angle=radians(10)
    sun=bpy.data.objects.new(sunlight.name,sunlight);sun.location=mesh.xyz((-1000,170,730))
    bpy.context.collection.objects.link(sun);mesh.aim(sun,mesh.xyz((-969,90,750)))
    lens=bpy.data.cameras.new('Signed player-height eye');lens.lens=20;lens.clip_end=175
    camera=bpy.data.objects.new(lens.name,lens);bpy.context.collection.objects.link(camera);scene.camera=camera
    scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.25
    for name,d in receipt['eyes'].items():
        expected=tuple(d['firstSolid'])
        mesh.need(first_hit(blocks,d['eye'],d['aim'])==expected,'different exact sight line')
        camera.location=mesh.xyz(d['eye']);mesh.aim(camera,mesh.xyz(d['aim']))
        p=out/(name+'.png')
        scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
        d['imageSHA256']=sha256(p.read_bytes()).hexdigest()
    (out/'Stock-View-Proof.json').write_text(json.dumps(dict(
       sourceGeometry=GEO,candidateZIP=sha256(variant.read_bytes()).hexdigest(),crop=mesh.BOX,
       nativeFaces=sum(faces.values()),eyes=receipt['eyes'],officialClientSHA1=stock.CLIENT_SHA1,
       stockTextures=textures.texture_hashes,minecraftClientScreenshot=False),indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','variant','client','out'):p.add_argument(n,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
