"""Native standing-eye comparisons for two OFF altar geometries, not in-game renders."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental')]
import render_driftglass as mesh
import stock_block_review as stock
from capstone_altar_proposals import LAYOUTS,WHITEOUT,first,eye,pinned,read

VIEWS={
    'whiteout':((-622,-2262,-602,-2247),(-605,162,-2253),(-613.8,162.9,-2252.7)),
    'thunderhead':((1902,-934,1926,-913),(1913,138,-918),(1916.4,139.2,-927.1)),
}


def render(site,prior,variant,client,out,samples):
    l=LAYOUTS[site]
    region,feet,aim=VIEWS[site]
    mesh.BOX=region;mesh.CENTER=feet
    stock.DIRECT|={'polished_diorite','calcite','blue_ice','packed_ice','deepslate_bricks','tuff_bricks',
                   'blackstone','yellow_terracotta'}
    mesh.PALETTE.update({n:(.5,.5,.5) for n in stock.DIRECT|stock.TOP.keys()})
    pinned(prior.read_bytes(),l.prior)
    with ZipFile(prior) as z:old=pinned(z.read(l.region),l.prior_region)
    with ZipFile(variant) as z:
        proof=json.loads(z.read('Review-Only-Capstone-Altar-Proposal.json'))
        mesh.need(proof['site']==site and not proof['geometryApproved'],'Expected reviewed proposal only')
        new=pinned(z.read(l.region),proof['candidateRegion'])
    out.mkdir()
    receipt=dict(nativePlay=False,proposalOnly=True,lighting='identical studio lighting per before/after pair',feet=feet,aim=aim,frames={})
    for name,blob in (('before',old),('after',new)):
        _,cells=read(blob,l.region_coords)
        x,y,z=feet
        mesh.need((x,y-1,z) in cells and (x,y,z) not in cells,'Invalid reviewed camera stance')
        if name=='after':
            target=tuple(k+.5 for k in l.target)
            mesh.need(first(cells,eye(feet),target)==l.target,'Marked surface cannot be seen from real approach')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        review=stock.StockBlockReview(client)
        faces=mesh.create_mesh(cells,review)
        scene=bpy.context.scene
        if l==WHITEOUT:
            for pos,target in (((-608,166,-2255),(-615,163,-2253)),
                               ((-612,165,-2250),(-615,163,-2254))):
                light=bpy.data.lights.new('Matched large fill','AREA')
                light.energy=360;light.shape='DISK';light.size=5
                ob=bpy.data.objects.new(light.name,light)
                bpy.context.collection.objects.link(ob)
                ob.location=mesh.xyz(pos);mesh.aim(ob,mesh.xyz(target))
        else:
            world=bpy.data.worlds.new('Same exposed sky')
            world.use_nodes=True;scene.world=world
            bg=world.node_tree.nodes['Background']
            bg.inputs[0].default_value=(.33,.45,.59,1);bg.inputs[1].default_value=.43
            sun=bpy.data.lights.new('Matched sun','SUN')
            sun.energy=2.5;sun.angle=.25
            ob=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(ob)
            ob.location=mesh.xyz((1938,170,-914));mesh.aim(ob,mesh.xyz(aim))
        scene.render.engine='CYCLES';scene.cycles.samples=samples;scene.cycles.use_denoising=False
        scene.render.resolution_x=1040;scene.render.resolution_y=640;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='PNG'
        scene.render.threads_mode='FIXED';scene.render.threads=2
        scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.4
        camera=bpy.data.cameras.new('Real standing eye');camera.lens=21
        ob=bpy.data.objects.new(camera.name,camera)
        bpy.context.collection.objects.link(ob);scene.camera=ob
        ob.location=mesh.xyz(eye(feet));mesh.aim(ob,mesh.xyz(aim))
        img=out/(site+'-'+name+'.png')
        scene.render.filepath=str(img.resolve())
        bpy.ops.render.render(write_still=True)
        receipt['frames'][name]=dict(sha256=sha256(img.read_bytes()).hexdigest(),
                                     nativeFaces=sum(faces.values()),textureHashes=review.texture_hashes)
    (out/'Stock-Review-Receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('site',choices=LAYOUTS)
    for n in ('prior','variant','client','out'):p.add_argument(n,type=Path)
    p.add_argument('--samples',type=int,default=16)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
