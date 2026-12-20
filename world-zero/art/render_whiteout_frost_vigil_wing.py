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
from whiteout_frost_vigil_wing import HOST,NATIVE,REGION,RC,VIEWS as CAMERAS,pinned,read

mesh.BOX=(-619,-2264,-589,-2243)
mesh.CENTER=(-605,162,-2253)
stock.DIRECT|={'sea_lantern','tuff_bricks','stone_bricks','deepslate_bricks','packed_ice','terracotta','white_terracotta','calcite','cyan_terracotta','blackstone','obsidian','blue_ice'}
mesh.PALETTE.update({n:(.5,.5,.5) for n in stock.DIRECT|stock.TOP.keys()})


_stock_pngs=stock.verified_pngs


def with_sea_lantern(jar,names):
    # Keep normal strict texture verification. The exact Mojang sea
    # lantern uniquely uses a five-frame vertical atlas; no resampling.
    yield from _stock_pngs(jar,set(names)-{'sea_lantern'})
    if 'sea_lantern' in names:
        with ZipFile(jar) as src:
            path='assets/minecraft/textures/block/sea_lantern.png'
            raw=src.read(path)
            mesh.need(raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[16:24]==b'\0\0\0\x10\0\0\0\x50'
                      and json.loads(src.read(path+'.mcmeta'))=={'animation':{'frametime':5}},
                      'Unexpected stock animated lamp atlas')
            yield 'sea_lantern',raw


class LampStockReview(stock.StockBlockReview):
    def assign(self,mesh_data,material_faces):
        stock.verified_pngs=with_sea_lantern
        try:super().assign(mesh_data,material_faces)
        finally:stock.verified_pngs=_stock_pngs
        uv=mesh_data.uv_layers.active.data
        for face in mesh_data.polygons:
            if mesh_data.materials[face.material_index].name=='Stock block sea_lantern':
                # Blender's texture origin is bottom-left. Select the
                # top 16-pixel frame, leaving an epsilon at atlas edges.
                for loop in face.loop_indices:
                    v=uv[loop].uv
                    v.y=.80001+.19998*v.y


def render(host,variant,client,out,focus=None,samples=64):
    mesh.need(8<=samples<=256, "Require 8–256 samples")
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:a=pinned(z.read(REGION),NATIVE)
    with ZipFile(variant) as z:
        proof=json.loads(z.read('Whiteout-Frost-Vigil-Wing-Proof.json'))
        b=pinned(z.read(REGION),proof['candidateRegion'])
    out.mkdir()
    receipt=dict(render='stock texture studio with same pair of large fill lamps in both variants and proxies at actual native lights',nativeClient=False,seaLanternFrame=0,
                 clientSHA1=stock.CLIENT_SHA1,images={})
    for label,raw in (('before',a),('after',b)):
        _,blocks=read(raw,RC)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        review=LampStockReview(client)
        facets=mesh.create_mesh(blocks,review)
        lights=[(x,y,z) for (x,y,z),m in blocks.items()
                if m=='sea_lantern' and mesh.BOX[0]<=x<mesh.BOX[2] and mesh.BOX[1]<=z<mesh.BOX[3]]
        for x,y,z in lights:
            data=bpy.data.lights.new('Stock lamp studio proxy','POINT')
            data.energy=120;data.shadow_soft_size=.33
            ob=bpy.data.objects.new(data.name,data)
            # Face the cavern rather than sit inside the stock solid cube.
            ob.location=mesh.xyz((x+.5,y-.20,z+.5))
            bpy.context.collection.objects.link(ob)
        for pos,target in (((-611,167,-2258),(-596,165,-2252)),((-606,166,-2249),(-597,165,-2255))):
            fill=bpy.data.lights.new('Matched studio fill','AREA')
            fill.energy=350;fill.shape='DISK';fill.size=6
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
                eyes=eyes,sourceLamps=lights,nativeFaces=sum(facets.values()),textures=review.texture_hashes)
    (out/'Whiteout-Frost-Vigil-Wing-Stock-Eyes-Proof.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','variant','client','out'):p.add_argument(n,type=Path)
    p.add_argument('--focus',choices=CAMERAS)
    p.add_argument('--samples',type=int,default=64)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
