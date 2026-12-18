"""Player-height native-geometry studio review for Leegrass Common, not a Minecraft screenshot."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import radians
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_driftglass as mesh

H='1223536f3ff033cbe6f3b4cd509b615680cd8ab7242bc5a68aa87c132e668a38'
WIND_GAUGE='d432ade99b64450c35c5e5af82d1691726368ecb01a11d0f6e0ddcb824935600'
REGION='region/r.1.0.mca'
BOX=(717,348,859,478)
CENTER=(784,71,408)
WITNESS=(790.50,76.50,413.50)
CASES=(
    ('ridge-first-sight',(781,79,379),(788.5,74.6,414.5),WITNESS),
    ('sheltered-approach',(768,72,404),(790.5,75.5,413.5),WITNESS),
)
mesh.BOX=BOX
mesh.CENTER=CENTER
mesh.PALETTE={**mesh.PALETTE,
    'basalt':(.22,.23,.24),'smooth_basalt':(.15,.16,.18),'blackstone':(.12,.13,.16),
    'moss_block':(.23,.37,.12),'clay':(.38,.40,.42),'grass_block':(.31,.43,.21),
    'dirt':(.32,.23,.12),'grass':(.30,.42,.20),'coarse_dirt':(.27,.18,.11),
    'gravel':(.37,.36,.32),'cobbled_deepslate':(.22,.22,.24),'mossy_cobblestone':(.28,.34,.23),
}
need,xyz,aim,ray=mesh.need,mesh.xyz,mesh.aim,mesh.ray


def main(world,source,out,wind_gauge=False,stock_client=None):
    sys.path.insert(0,str(world.resolve()/'continental'))
    [sys.path.insert(0, str(world.resolve()/p)) for p in ("qa", "platform", ".")]
    from leegrass_common import read
    expected=WIND_GAUGE if wind_gauge else H
    need(sha256(source.read_bytes()).hexdigest()==expected,'Exact Leegrass candidate required')
    with ZipFile(source) as z:
        raw=z.read(REGION);doc=json.loads(z.read('Leegrass-Common-Proof.json'))
    region_hash=sha256(raw).hexdigest()
    need(region_hash==doc['candidateRegion'],'Wrong Leegrass region')
    packets,blocks=read(raw)
    signed={tuple(p) for p in [v for leg in doc['trialRoutes'] for v in leg]}
    views={}
    for name,feet,target,door in CASES:
        x,y,z=feet
        eye=(x+.5,y+1.62,z+.5)
        floor_block=blocks.get((x,y-1,z))
        need(feet in signed and floor_block is not None and all((x,y+i,z) not in blocks for i in (0,1,2)),
             'Camera does not stand on actual clear signed meadow trail')
        hit=ray(blocks,eye,door)
        need(hit == (790,76,413) and blocks[hit]=='copper_block','Lee Loom cap not first visible from '+name+': '+str(hit))
        views[name]={'feet':feet,'eyes':eye,'cameraAim':target,'floor':floor_block,
                     'loomCopperWitness':door,'loomCopperFirstHit':hit}
    out.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    review=None
    if stock_client is not None:
        from stock_block_review import StockBlockReview
        review=StockBlockReview(stock_client)
    counts=mesh.create_mesh(blocks,review)
    for obj in bpy.context.collection.objects:
        if obj.type=="MESH": obj.name="Leegrass Common | cropped exact native faces"
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24
    scene.cycles.use_denoising=False
    scene.render.threads_mode='FIXED';scene.render.threads=3
    scene.render.resolution_x=1050;scene.render.resolution_y=640
    scene.render.image_settings.file_format='PNG'
    scene.world=bpy.data.worlds.new('Windbreak afternoon')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.86,.89,.98,1);bg.inputs['Strength'].default_value=.50
    sun=bpy.data.lights.new('Single directional overcast break','SUN')
    sun.energy=1.7;sun.angle=radians(13);sun.color=(1,.91,.79)
    lamp=bpy.data.objects.new(sun.name,sun)
    lamp.location=xyz((743,147,454));bpy.context.collection.objects.link(lamp);aim(lamp,(0,0,0))
    data=bpy.data.cameras.new('Player-height 65° horizontal studio lens')
    data.lens=28.25;data.sensor_width=36;data.clip_end=700
    ob=bpy.data.objects.new(data.name,data)
    bpy.context.collection.objects.link(ob);scene.camera=ob
    scene.view_settings.view_transform='AgX'
    for name,view in views.items():
        ob.location=xyz(view['eyes']);aim(ob,xyz(view['cameraAim']))
        scene.render.filepath=str((out/(name+'.png')).resolve())
        bpy.ops.render.render(write_still=True)
        view['imageSha256']=sha256((out/(name+'.png')).read_bytes()).hexdigest()
    result={'archiveSha256':expected,'regionSha256':region_hash,'region':REGION,'cropExclusiveMaxXZ':BOX,
            'nativeRegionChunks':len(packets),'nativeBlocks':len(blocks),'exposedUnitFaces':sum(counts.values()),
            'nativeFaceMaterials':dict(counts),'views':views,'blender':bpy.app.version_string,
            'minecraftClientScreenshot':False,'materialsAreRepresentativeColors':review is None,
            'sceneContainsOnlyActualNativeGeometry':True,'serverStarted':False}
    if review is not None: result['stockTextureDigests']=review.texture_hashes
    (out/'Mesh-Render-Proof.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('world','archive','out'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--wind-gauge',action='store_true')
    p.add_argument('--stock-client',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    main(a.world,a.archive,a.out,a.wind_gauge,a.stock_client)
