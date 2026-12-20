"""Matched stock-textured standing-eye art review; no Minecraft client launch."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/'continental')]
import render_driftglass as mesh
import stock_block_review as stock
from thunderhead_split_crown import HOST,NATIVE,REGION,RC,VIEWS as CAMERAS,pinned,read

mesh.BOX=(1896,-942,1946,-898)
mesh.CENTER=(1913,138,-918)
stock.DIRECT|={'sea_lantern','tuff_bricks','stone_bricks','deepslate_bricks','packed_ice','terracotta','white_terracotta','calcite','cyan_terracotta','obsidian','blackstone','yellow_terracotta'}
mesh.PALETTE.update({n:(.5,.5,.5) for n in stock.DIRECT|stock.TOP.keys()})


def render(host,variant,client,out,focus=None,samples=64):
    mesh.need(8<=samples<=256, "Require 8–256 samples")
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:a=pinned(z.read(REGION),NATIVE)
    with ZipFile(variant) as z:
        proof=json.loads(z.read('Thunderhead-Split-Crown-Proof.json'))
        b=pinned(z.read(REGION),proof['candidateRegion'])
    out.mkdir()
    receipt=dict(render='stock texture studio with same storm sky and directional daylight in both variants',nativeClient=False,
                 clientSHA1=stock.CLIENT_SHA1,images={})
    for label,raw in (('before',a),('after',b)):
        _,blocks=read(raw,RC)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        review=stock.StockBlockReview(client)
        facets=mesh.create_mesh(blocks,review)
        scene=bpy.context.scene
        wol=bpy.data.worlds.new('Matched storm sky')
        scene.world=wol
        wol.use_nodes=True
        bg=wol.node_tree.nodes['Background']
        bg.inputs[0].default_value=(.30,.43,.58,1)
        bg.inputs[1].default_value=.45
        sun=bpy.data.lights.new('Matched low angled daylight','SUN')
        sun.energy=2.4
        sun.angle=.29
        light=bpy.data.objects.new(sun.name,sun)
        bpy.context.collection.objects.link(light)
        light.location=mesh.xyz((1941,178,-937))
        mesh.aim(light,mesh.xyz((1907,143,-919)))
        scene.render.engine='CYCLES';scene.cycles.samples=samples;scene.cycles.use_denoising=False
        scene.render.resolution_x=1040;scene.render.resolution_y=640;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='PNG'
        scene.render.threads_mode='FIXED';scene.render.threads=4
        scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.6
        cam=bpy.data.cameras.new('Matched standing eye');cam.lens=19
        ob=bpy.data.objects.new(cam.name,cam)
        bpy.context.collection.objects.link(ob);scene.camera=ob
        for name,(feet,aim) in CAMERAS.items():
            if focus is not None and name!=focus:continue
            x,y,z=feet
            mesh.need((x,y-1,z) in blocks and (x,y,z) not in blocks,'Invalid standing eye')
            eyes=(x+.5,y+1.62,z+.5)
            ob.location=mesh.xyz(eyes);mesh.aim(ob,mesh.xyz(aim))
            dest=out/(name+'-'+label+'.png')
            scene.render.filepath=str(dest.resolve());bpy.ops.render.render(write_still=True)
            receipt['images'][dest.name]=dict(sha256=sha256(dest.read_bytes()).hexdigest(),feet=feet,aim=aim,
                eyes=eyes,nativeFaces=sum(facets.values()),textures=review.texture_hashes)
    (out/'Thunderhead-Split-Crown-Stock-Eyes-Proof.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','variant','client','out'):p.add_argument(n,type=Path)
    p.add_argument('--focus',choices=CAMERAS)
    p.add_argument('--samples',type=int,default=64)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
