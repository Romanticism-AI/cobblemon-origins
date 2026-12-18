"""Matched player-eye Reedglass renders: exact voxel faces, exact stock textures, no client."""
import argparse
from hashlib import file_digest,sha256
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
from reedglass_scour_shoe import TEN,SOURCE,REGION,WEST,WEST_SHA,design,read,pinned
stock.DIRECT|=frozenset({'calcite','dark_oak_planks','sea_lantern','tuff_bricks','deepslate_bricks','stone_bricks','cyan_terracotta'})
mesh.BOX=(1510,638,1595,710)
mesh.CENTER=(1548,68,673)
mesh.PALETTE.update({n:(.5,.5,.5) for n in stock.DIRECT|stock.TOP.keys()})
static_pngs=stock.verified_pngs

def reviewed_pngs(jar,names):
    yield from static_pngs(jar,names-{'sea_lantern'})
    if 'sea_lantern' not in names:return
    with jar.open('rb') as stream:
        mesh.need(file_digest(stream,'sha1').hexdigest()==stock.CLIENT_SHA1,'Exact stock textures required')
    with ZipFile(jar) as z:
        key='assets/minecraft/textures/block/sea_lantern.png'
        mesh.need(z.getinfo(key).file_size<=65536,'Unreviewed sea lantern sheet')
        raw=z.read(key)
    mesh.need(raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[16:24]==b'\x00\x00\x00\x10\x00\x00\x00\x50',
              'Exact 16×80 official sea lantern sheet required')
    yield 'sea_lantern',raw

stock.verified_pngs=reviewed_pngs
class SluiceTextureReview(stock.StockBlockReview):
    def assign(self,mesh_data,material_faces):
        super().assign(mesh_data,material_faces)
        uv=mesh_data.uv_layers.active
        for face in mesh_data.polygons:
            if mesh_data.materials[face.material_index].name.startswith('Stock block sea_lantern'):
                for i in face.loop_indices:
                    uv.data[i].uv.y=.8+.2*uv.data[i].uv.y


def pair(host,variant,client,out):
    pinned(host.read_bytes(),TEN)
    with ZipFile(host) as z:
        oldraw=pinned(z.read(REGION),SOURCE); west=pinned(z.read(WEST),WEST_SHA)
    with ZipFile(variant) as z:
        receipt=json.loads(z.read('Reedglass-Scour-Shoe-Proof.json'))
        newraw=pinned(z.read(REGION),receipt['candidateRegion'])
    _,exterior=read(oldraw,3)
    _,addition=read(newraw,3)
    _,interior=read(west,2)
    before=exterior|interior; after=addition|interior
    extra,eyes,_,_,_=design(before)
    mesh.need(after==before|extra,'Candidate is not exact authored Scour Shoe')
    out.mkdir()
    proof={'sourceRegion':SOURCE,'candidateRegion':receipt['candidateRegion'],'stockClientOfficialSha1':stock.CLIENT_SHA1,
           'dimensions':[1100,690],'nativeCropXZ':mesh.BOX,'seaLanternStockFrame':0,'sameLightsAndLens':True,'minecraftClientScreenshot':False,'nativeGeometryOnly':True,'pairs':{}}
    for name,blocks in (('before',before),('after',after)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        rev=SluiceTextureReview(client)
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
        lamp.location=mesh.xyz((1590,142,695));bpy.context.collection.objects.link(lamp);mesh.aim(lamp,mesh.xyz((1543,69,672)))
        data=bpy.data.cameras.new('One controlled player-eye lens');data.lens=20;data.clip_end=160
        cam=bpy.data.objects.new(data.name,data);bpy.context.collection.objects.link(cam);scene.camera=cam
        scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.25
        for camera,eye in eyes.items():
            cam.location=mesh.xyz(eye['eyes']);mesh.aim(cam,mesh.xyz(eye['aim']))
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
