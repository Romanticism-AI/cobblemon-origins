"""Matched player-eye Stillwing renders: exact voxel faces, exact stock textures, no client."""
import argparse
from hashlib import sha256
import json
from math import radians
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
import render_driftglass as mesh
import stock_block_review as stock
from stillwing_thaw_ledger import TEN,SOURCE,REGION,CAMERAS,sculpt,read,pinned
stock.DIRECT|=frozenset({'calcite','snow','packed_ice','blue_ice'})
mesh.BOX=(-1240,-532,-1080,-438)
mesh.CENTER=(-1180,116,-499)
mesh.PALETTE.update({n:(.5,.5,.5) for n in stock.DIRECT|stock.TOP.keys()|{'snow_block'}})
stock.TOP['snow_block']=('snow','snow','snow')


def pair(host,variant,client,out):
    pinned(host.read_bytes(),TEN)
    with ZipFile(host) as z:oldraw=pinned(z.read(REGION),SOURCE)
    with ZipFile(variant) as z:
        receipt=json.loads(z.read('Stillwing-Thaw-Ledger-Proof.json'))
        newraw=pinned(z.read(REGION),receipt['candidateRegion'])
    _,before=read(oldraw)
    _,after=read(newraw)
    extra,eyes,_,_=sculpt(before)
    mesh.need(after==before|extra,'Candidate is not exact authored ice-depth bank')
    out.mkdir()
    proof={'sourceRegion':SOURCE,'candidateRegion':receipt['candidateRegion'],'stockClientOfficialSha1':stock.CLIENT_SHA1,
           'dimensions':[1100,690],'nativeCropXZ':mesh.BOX,'sameLightsAndLens':True,'minecraftClientScreenshot':False,'nativeGeometryOnly':True,'pairs':{}}
    for name,blocks in (('before',before),('after',after)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        rev=stock.StockBlockReview(client)
        count=mesh.create_mesh(blocks,rev)
        scene=bpy.context.scene
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=False
        scene.render.threads_mode='FIXED';scene.render.threads=3
        scene.render.resolution_x=1100;scene.render.resolution_y=690;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='PNG'
        scene.world=bpy.data.worlds.new('Rain clearing')
        scene.world.use_nodes=True
        bg=scene.world.node_tree.nodes.get('Background')
        bg.inputs[0].default_value=(.54,.64,.77,1);bg.inputs[1].default_value=.75
        sun=bpy.data.lights.new('Soft south daylight','SUN');sun.energy=1.9;sun.angle=radians(16)
        lamp=bpy.data.objects.new(sun.name,sun)
        lamp.location=mesh.xyz((-1197,153,-471));bpy.context.collection.objects.link(lamp);mesh.aim(lamp,mesh.xyz((-1177,116,-497)))
        data=bpy.data.cameras.new('One controlled player-eye lens');data.lens=17;data.clip_end=160
        cam=bpy.data.objects.new(data.name,data);bpy.context.collection.objects.link(cam);scene.camera=cam
        scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.25
        for camera,eye in eyes.items():
            cam.location=mesh.xyz(eye['eye']);mesh.aim(cam,mesh.xyz(eye['aim']))
            path=out/(camera+'-'+name+'.png');scene.render.filepath=str(path.resolve())
            bpy.ops.render.render(write_still=True)
            field=proof['pairs'].setdefault(camera,eye.copy())
            field[name]=sha256(path.read_bytes()).hexdigest()
        proof[name+'NativeFaceCount']=sum(count.values())
        proof[name+'StockTextureSHA256']=rev.texture_hashes
    (out/'Matched-Views-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('host','variant','client','out'):p.add_argument(arg,type=Path)
    pair(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
