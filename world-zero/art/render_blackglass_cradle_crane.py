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
from blackglass_cradle_crane import HOST,NATIVE,REGION,RC,VIEWS as CAMERAS,pinned,read

mesh.BOX=(-1211,1980,-1183,2002)
mesh.CENTER=(-1198,92,1994)
stock.DIRECT|={'sea_lantern','tuff_bricks','stone_bricks','deepslate_bricks','packed_ice','terracotta','white_terracotta','calcite','cyan_terracotta','obsidian','blackstone'}
mesh.PALETTE.update({n:(.5,.5,.5) for n in stock.DIRECT|stock.TOP.keys()})


def render(host,variant,client,out,focus=None,samples=64):
    mesh.need(8<=samples<=256, "Require 8–256 samples")
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:a=pinned(z.read(REGION),NATIVE)
    with ZipFile(variant) as z:
        proof=json.loads(z.read('Blackglass-Cradle-Crane-Proof.json'))
        b=pinned(z.read(REGION),proof['candidateRegion'])
    out.mkdir()
    receipt=dict(render='stock texture studio with same pair of area fill lamps in both variants',nativeClient=False,
                 clientSHA1=stock.CLIENT_SHA1,images={})
    for label,raw in (('before',a),('after',b)):
        _,blocks=read(raw,RC)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        review=stock.StockBlockReview(client)
        facets=mesh.create_mesh(blocks,review)
        for pos,target in (((-1205,94,1999),(-1197,96,1995)),((-1192,94,1990),(-1199,96,1995))):
            fill=bpy.data.lights.new('Matched studio fill','AREA')
            fill.energy=550;fill.shape='DISK';fill.size=6
            source=bpy.data.objects.new(fill.name,fill)
            bpy.context.collection.objects.link(source);source.location=mesh.xyz(pos)
            mesh.aim(source,mesh.xyz(target))
        scene=bpy.context.scene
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
    (out/'Blackglass-Cradle-Crane-Stock-Eyes-Proof.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','variant','client','out'):p.add_argument(n,type=Path)
    p.add_argument('--focus',choices=CAMERAS)
    p.add_argument('--samples',type=int,default=64)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
