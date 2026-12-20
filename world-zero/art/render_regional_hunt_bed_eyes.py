"""Four actual native standing-eye hunt survey previews; no Pokémon fabricated."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from zipfile import ZipFile
import json,sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_windfold_grove_eyes import part,plant_mesh,mesh,stock
PINS={'6b8bf520bcbcfc4f00de21cf991384bf358f2f73eb9f3398bc35fb046edc7661','f2d84f4dce5baeb78a98acaaec41625627dca80c177b56e910c5932e2d510635','16dd9bdbaa58f43ae5da5558f3942b3206d494843eb75b7b7e02d55c776505b0'}
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
def render(a):
    from hashlib import sha1
    pin=sha256(a.world.read_bytes()).hexdigest();assert pin in PINS and sha1(a.client.read_bytes()).hexdigest()==CLIENT
    s=json.loads(a.survey.read_bytes());assert s['geometry']==pin and not s['nativeSpawnEnabled'];a.out.mkdir()
    report={}
    with ZipFile(a.world) as z:
        stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow','granite','clay'}
        stock.TOP['snow_block']=('snow','snow','snow');stock.TOP['deepslate']=('deepslate','deepslate_top','deepslate_top')
        for site in s['sitedCandidates']:
            x,y,zz=site['firstVisibleApproach'];bx,by,bz=site['bed']
            bbox=(min(x,bx)-28,min(zz,bz)-28,max(x,bx)+28,max(zz,bz)+28)
            blocks=part(z,bbox);assert (x,y-1,zz) in blocks and (x,y,zz) not in blocks and (x,y+1,zz) not in blocks
            mesh.BOX=bbox;mesh.CENTER=(x,y-1,zz)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
            ref=stock.StockBlockReview(a.client)
            facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass'}},ref)
            plants=plant_mesh(blocks,a.client)
            scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False
            scene.render.threads_mode='FIXED';scene.render.threads=2
            scene.render.resolution_x=480;scene.render.resolution_y=300;scene.render.resolution_percentage=100
            scene.world=bpy.data.worlds.new('Dry sky review');scene.world.use_nodes=True
            bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.71,.70,.65,1);bg.inputs[1].default_value=.8
            sun=bpy.data.lights.new('Study sun','SUN');sun.energy=2;sun.angle=radians(11)
            light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light)
            light.location=mesh.xyz((x-40,y+65,zz-25));mesh.aim(light,mesh.xyz((x,y,zz)))
            camera=bpy.data.cameras.new('Native standing eye');camera.lens=24;camera.clip_end=200
            c=bpy.data.objects.new(camera.name,camera);bpy.context.collection.objects.link(c);scene.camera=c
            c.location=mesh.xyz((x+.5,y+1.62,zz+.5));mesh.aim(c,mesh.xyz((bx+.5,by+.8,bz+.5)))
            out=a.out/(site['species']+'.png');scene.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True)
            report[site['species']]={'sha256':sha256(out.read_bytes()).hexdigest(),'feet':[x,y,zz],'bed':[bx,by,bz],
               'nativeFaces':sum(facets.values()),'stockTextures':ref.texture_hashes|plants,'noCreatureRendered':True}
            del blocks
    (a.out/'Proof.json').write_text(json.dumps({'nativeClient':False,'geometry':pin,'images':report},indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('world','survey','client','out'):p.add_argument(n,type=Path)
    render(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
