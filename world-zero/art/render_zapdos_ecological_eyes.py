"""Exact stock-textured, matched-eye geometry renders of the Zapdos ecological pass."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from zipfile import ZipFile
import json
import sys
import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/'continental'),str(HERE.parent/'platform')]
import render_driftglass as mesh
import stock_block_review as stock
from galespine_lee_spall import payload,records
from offline_anvil import parse_chunk

CAMERAS={
    'woodland-fringe':((2496,-1010,2592,-907),(2512,-957),(2566,96,-950)),
    'outcrop-runoff':((2312,-1200,2416,-1102),(2342,-1165),(2391,121,-1149)),
}
CASES={
 '9c92ff138be8f53ef6c458b08ecd61a4ead00ec43067d2c323bfe422029fa5ee',
 'bed78e7a9ccd2d4cafb18865d7a23aebcf5e8800fffd898477a6069b4099da8a',
}
def part(z,box):
    x0,z0,x1,z1=box;b={};cache={}
    for cz in range((z0-1)//16,(z1+1)//16+1):
        for cx in range((x0-1)//16,(x1+1)//16+1):
            region='region/r.%d.%d.mca'%(cx//32,cz//32)
            if region not in z.namelist():continue
            if region not in cache:cache[region]=records(z.read(region))
            v=cache[region].get(cx%32+32*(cz%32))
            if v is None:continue
            for (x,y,k),m in parse_chunk(payload(v),cx,cz,extra_dry={'moss_block'},
                                           persistent_spruce=True,wetland_plants=True).items():
                X,Z=cx*16+x,cz*16+k
                if x0-1<=X<=x1 and z0-1<=Z<=z1:b[X,y,Z]=m.removeprefix('minecraft:')
    return b

def render(parent,review,client,out):
    h=sha256(parent.read_bytes()).hexdigest();assert h in CASES
    out.mkdir();report={'nativeClient':False,'matchedEyes':True,'sourceSha256':h,
      'candidateSha256':sha256(review.read_bytes()).hexdigest(),'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        assert json.loads(new.read('geometry-receipt.json'))['composition']['zapdosEcologicalStudy']['parent']==h
        for label,(box,(x,z),aim) in CAMERAS.items():
            before,after=part(old,box),part(new,box)
            assert before.keys()==after.keys()
            top=max(y for X,y,Z in before if (X,Z)==(x,z))
            assert (x,top+1,z) not in before and (x,top+2,z) not in before
            feet=(x,top+1,z);eyes=(x+.5,top+2.62,z+.5)
            mesh.BOX=box;mesh.CENTER=(x,top,z)
            for variant,blocks in (('before',before),('after',after)):
                bpy.ops.wm.read_factory_settings(use_empty=True)
                mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
                reference=stock.StockBlockReview(client)
                facets=mesh.create_mesh(blocks,reference)
                scene=bpy.context.scene
                scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False
                scene.render.threads_mode='FIXED';scene.render.threads=4
                scene.render.resolution_x=780;scene.render.resolution_y=480;scene.render.resolution_percentage=100
                scene.world=bpy.data.worlds.new('Cold hill overcast');scene.world.use_nodes=True
                bg=scene.world.node_tree.nodes.get('Background')
                bg.inputs[0].default_value=(.52,.66,.83,1);bg.inputs[1].default_value=.78
                sun=bpy.data.lights.new('Ridge side light','SUN');sun.energy=2.;sun.angle=radians(11)
                light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light)
                light.location=mesh.xyz((x-10,top+70,z+35));mesh.aim(light,mesh.xyz((x,top,z)))
                cam=bpy.data.cameras.new('Official standing eye offset');cam.lens=25;cam.clip_end=350
                c=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(c);scene.camera=c
                c.location=mesh.xyz(eyes);mesh.aim(c,mesh.xyz(aim))
                name=label+'-'+variant+'.png';p=out/name;scene.render.filepath=str(p.resolve())
                bpy.ops.render.render(write_still=True)
                report['images'][name]={'sha256':sha256(p.read_bytes()).hexdigest(),'feet':feet,'eyes':eyes,
                    'lookAt':aim,'crop':box,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes}
    (out/'Zapdos-Ecological-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
