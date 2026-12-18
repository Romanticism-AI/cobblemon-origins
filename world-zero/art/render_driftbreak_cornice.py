"""Two native-geometry stock-texture studio views from the signed Driftbreak Cornice treads."""
import argparse
from hashlib import sha256
import json
from math import radians
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_reedglass_scour_shoe import mesh,stock,SluiceTextureReview
from driftbreak_cornice import REGION,SOURCE,TWELVE,read,pinned
mesh.BOX=(-1280,-2590,-990,-2388)
mesh.CENTER=(-1161,173,-2527)
stock.DIRECT|={'snow','packed_ice','calcite'}
stock.TOP['snow_block']=('snow','snow','snow')
mesh.PALETTE['packed_ice']=(.40,.55,.81)

def render(host,variant,client,out):
    pinned(host.read_bytes(),TWELVE)
    with ZipFile(host) as z:
        prior=pinned(z.read(REGION),SOURCE)
        neighbor='region/r.-2.-5.mca'
        _,context=read(z.read(neighbor),(-2,-5))
        # The north neighbor does not exist in this exact composition. Its
        # absence and the local gap below are facts about saved data, not
        # the camera clipping/viewport. The east has real decoded context.
        mesh.need('region/r.-3.-6.mca' not in z.namelist() and
                  'region/r.-2.-6.mca' not in z.namelist(),'North context differs')
    with ZipFile(variant) as z:
        d=json.loads(z.read('Driftbreak-Cornice-Proof.json'))
        raw=pinned(z.read(REGION),d['candidateRegion'])
    p,before=read(prior);q,blocks=read(raw)
    mesh.need(all(blocks.get(k)==v for k,v in before.items()) and len(blocks)-len(before)==d['newBlocks'],
       'Unexpected older geometry drift')
    old_ground={k[::2] for k in before}
    gap={(x,z) for x in range(-1190,-1171) for z in range(-2519,-2510)}
    mesh.need(not (gap&old_ground),'Claimed original gray slot is not empty')
    blocks.update(context)
    out.mkdir()
    r=SluiceTextureReview(client)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    faces=mesh.create_mesh(blocks,r)
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_denoising=False
    s.render.threads_mode='FIXED';s.render.threads=3
    s.render.resolution_x=1100;s.render.resolution_y=690;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.world=bpy.data.worlds.new('Alpine overcast')
    s.world.use_nodes=True
    sky=s.world.node_tree.nodes.get('Background')
    sky.inputs[0].default_value=(.59,.62,.71,1);sky.inputs[1].default_value=.68
    sun=bpy.data.lights.new('Early winter side light','SUN')
    sun.energy=2.1;sun.angle=radians(12);sun.color=(.96,.94,.89)
    light=bpy.data.objects.new(sun.name,sun);light.location=mesh.xyz((-1238,220,-2480))
    bpy.context.collection.objects.link(light);mesh.aim(light,mesh.xyz((-1161,173,-2527)))
    cam=bpy.data.cameras.new('Signed standing eye');cam.lens=19;cam.clip_end=230
    ob=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(ob);s.camera=ob
    s.view_settings.view_transform='AgX';s.view_settings.exposure=.35
    for name,data in d['cameras'].items():
        eye,aim,target=data['eyes'],data['aim'],data['solidFirstHit']
        mesh.need(mesh.ray(blocks,eye,tuple(aim))==tuple(target),'No exact block witness in camera scene')
        ob.location=mesh.xyz(eye);mesh.aim(ob,mesh.xyz(aim))
        f=out/(name+'.png')
        s.render.filepath=str(f.resolve());bpy.ops.render.render(write_still=True)
        data['imageSHA256']=sha256(f.read_bytes()).hexdigest()
    (out/'Stock-Views-Proof.json').write_text(json.dumps({'region':d['candidateRegion'],'sourceRegion':SOURCE,
       'stockTextureSHA256':r.texture_hashes,'officialClientSHA1':stock.CLIENT_SHA1,
       'cropXZ':mesh.BOX,'widerOldContext':{neighbor:len(context),'knownOriginalEmptyInsideGapColumns':len(gap),'absentNorthNeighbors':2},'explicitNativeFaces':sum(faces.values()),'signedCameras':d['cameras'],
       'minecraftClientScreenshot':False,'nativeMovementVerified':False},indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','variant','client','out'):p.add_argument(n,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
