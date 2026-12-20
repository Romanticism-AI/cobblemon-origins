"""Matched Rhyolite Saddle standing-eye studio review from exact unmodified block textures."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import radians
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/'continental'),str(HERE.parent/'platform')]
import render_driftglass as mesh
import stock_block_review as stock
from rhyolite_saddle import UNION,NATIVE,REGION,pinned,surface_window,records

mesh.BOX=(-680,2241,-654,2276)
mesh.CENTER=(-667,142,2257)
stock.DIRECT|={'snow','packed_ice','blue_ice','calcite','clay','cobblestone','smooth_basalt','terracotta'}
stock.TOP['snow_block']=('snow','snow','snow')
mesh.PALETTE.update({n:(.5,.5,.5) for n in stock.DIRECT|stock.TOP.keys()})


def render(host,variant,client,out):
    pinned(host.read_bytes(),UNION)
    with ZipFile(host) as z:prior=pinned(z.read(REGION),NATIVE)
    with ZipFile(variant) as z:
        proof=json.loads(z.read('Rhyolite-Saddle-Proof.json'))
        current=pinned(z.read(REGION),proof['candidateRegion'])
    before=surface_window(records(prior)); after=surface_window(records(current))
    proof["cameras"]={"old-bank-north": {"feet":proof["centerOld"],"eyes":(-666.5,142.62,2262.5),"aim":(-666.5,144.3,2255.5)}, "upper-bank-south":{"feet":proof["centerNew"],"eyes":(-666.5,146.62,2253.5),"aim":(-666.5,140,2262.5)}}
    mesh.need(all(after.get(k)==v for k,v in before.items()) and
              len(after)-len(before)==proof['newBlocks'],'Unexpected older geometry change')
    out.mkdir()
    result=dict(nativeClient=False,sameMatchedCamera=True,cropXZ=mesh.BOX,oldRegion=NATIVE,
                newRegion=proof['candidateRegion'],officialClientSHA1=stock.CLIENT_SHA1,images={})
    for label,blocks,cameras in (('before',before,list(proof['cameras'])),
            ('after',after,list(proof['cameras']))):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        review=stock.StockBlockReview(client)
        facets=mesh.create_mesh(blocks,review)
        s=bpy.context.scene
        s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=22
        s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4
        s.render.resolution_x=920;s.render.resolution_y=598;s.render.resolution_percentage=100
        s.render.image_settings.file_format='PNG'
        s.world=bpy.data.worlds.new('Pale alpine overcast');s.world.use_nodes=True
        bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.52,.63,.77,1)
        bg.inputs[1].default_value=.80
        sun=bpy.data.lights.new('Fracture side light','SUN')
        sun.energy=2.0;sun.angle=radians(12);sun.color=(1,.95,.85)
        ob=bpy.data.objects.new(sun.name,sun);ob.location=mesh.xyz((-650,192,2248))
        bpy.context.collection.objects.link(ob);mesh.aim(ob,mesh.xyz((-670,140,2262)))
        cam=bpy.data.cameras.new('Witness at Minecraft standing eye');cam.lens=22;cam.clip_end=600
        c=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(c);s.camera=c
        s.view_settings.view_transform='AgX';s.view_settings.exposure=.31
        for key in cameras:
            d=proof['cameras'][key];c.location=mesh.xyz(d['eyes']);mesh.aim(c,mesh.xyz(d['aim']))
            filename=out/(key+'-'+label+'.png')
            s.render.filepath=str(filename.resolve());bpy.ops.render.render(write_still=True)
            result['images'][filename.name]=dict(sha256=sha256(filename.read_bytes()).hexdigest(),
                         feet=d['feet'],eyes=d['eyes'],aim=d['aim'],nativeFaces=sum(facets.values()),
                         textures=review.texture_hashes)
    (out/'Rhyolite-Stock-Eyes-Proof.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('host','variant','client','out'):p.add_argument(key,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
