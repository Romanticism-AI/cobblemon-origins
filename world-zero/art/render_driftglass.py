"""Pinned Anvil Driftglass Watch exposed-face mesh, rendered from real signed stances."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import dist,floor,radians
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy
from mathutils import Vector

H='7825d02f4e05dd8466178c13f4b245d2b66dd435d766af5621553c3679d8bc0e'
REGION='region/r.-4.-2.mca'
CENTER=(-1838,116,-842)
BOX=(-1910,-915,-1760,-775)  # 1×1×1 native faces, cropped only spatially
CASES=(
    ('north-entry',(-1835,118,-820),(-1837.5,119.8,-835.8),(-1837.5,117.85,-834.5)),
    ('south-entry',(-1830,116,-867),(-1837.5,119.8,-849.1),(-1837.5,117.85,-848.5)),
)
FACES=(
 ((-1,0,0),((0,0,0),(0,0,1),(0,1,1),(0,1,0))),
 ((1,0,0),((1,0,0),(1,1,0),(1,1,1),(1,0,1))),
 ((0,-1,0),((0,0,0),(1,0,0),(1,0,1),(0,0,1))),
 ((0,1,0),((0,1,0),(0,1,1),(1,1,1),(1,1,0))),
 ((0,0,-1),((0,0,0),(0,1,0),(1,1,0),(1,0,0))),
 ((0,0,1),((0,0,1),(1,0,1),(1,1,1),(0,1,1))),
)
PALETTE={
    'andesite':(.32,.36,.36),'polished_andesite':(.34,.41,.42),'tuff':(.26,.32,.29),
    'stone':(.24,.28,.30),'stone_bricks':(.28,.31,.34),'polished_tuff':(.34,.30,.24),
    'spruce_planks':(.30,.19,.12),'stripped_spruce_log':(.38,.25,.14),
    'spruce_log':(.22,.14,.09),'spruce_leaves':(.10,.21,.15),
    'snow_block':(.78,.85,.86),'calcite':(.64,.65,.58),'copper_block':(.61,.28,.12),
}


def need(ok,why):
    if not ok:
        raise ValueError(why)


def xyz(pos):
    x,y,z=pos
    return (x-CENTER[0], CENTER[2]-z, y-CENTER[1])


def ray(blocks,start,p):
    n=max(1,int(dist(start,p)*64))
    for i in range(1,n+1):
        cell=tuple(floor(a+(b-a)*i/n) for a,b in zip(start,p))
        if cell in blocks:
            return cell
    return None


def create_mesh(blocks, stock_review=None):
    coords={};vertices=[];quads=[];colors=[];faces=[];counts=Counter()
    for (x,y,z),kind in sorted(blocks.items()):
        if not (BOX[0]<=x<BOX[2] and BOX[1]<=z<BOX[3]):
            continue
        need(kind in PALETTE,'Unreviewed native material in camera crop: '+kind)
        # True rectangular voxel faces. Only surface detail is muted color
        # variance; no procedural geometry, displaced surface or UV texture.
        base=PALETTE[kind]
        noise=((x*241+y*131+z*197)^(z*67+x*43))%9-4
        for (dx,dy,dz),corners in FACES:
            if (x+dx,y+dy,z+dz) in blocks:
                continue
            indices=[]
            for a,b,c in corners:
                key=x+a,y+b,z+c
                if key not in coords:
                    coords[key]=len(vertices)
                    vertices.append(xyz(key))
                indices.append(coords[key])
            quads.append(indices)
            faces.append((kind,dy))
            # The transform is a proper rotation, so the input face normals
            # retain their handedness. All merged faces remain flat shaded.
            value=1+.016*noise
            colors.append(tuple(v*value for v in base)+(1,))
            counts[kind]+=1
    mesh=bpy.data.meshes.new('Native exposed one-block faces')
    mesh.from_pydata(vertices,[],quads);mesh.update()
    need(len(mesh.polygons)==len(quads),'Blender face topology changed')
    color=mesh.color_attributes.new(name='Native palette',type='FLOAT_COLOR',domain='FACE')
    for i,col in enumerate(colors):
        color.data[i].color=col
    mat=bpy.data.materials.new('Muted face palette; no Minecraft textures')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    attr=nodes.new('ShaderNodeAttribute');attr.attribute_name='Native palette'
    shader=nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.95
    mat.node_tree.links.new(attr.outputs['Color'],shader.inputs['Base Color'])
    ob=bpy.data.objects.new('Driftglass Watch | cropped native mca faces',mesh)
    if stock_review is None:
        ob.data.materials.append(mat)
    else:
        stock_review.assign(mesh,faces)
    bpy.context.collection.objects.link(ob)
    return counts


def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()


def main(world,source,out):
    sys.path.insert(0,str(world.resolve()/'continental'))
    from rimefold_basin import read
    need(sha256(source.read_bytes()).hexdigest()==H,'Exact Slatewake candidate required')
    with ZipFile(source) as z:
        raw=z.read(REGION);doc=json.loads(z.read('Slatewake-Basin-Proof.json'))
    region_hash=sha256(raw).hexdigest()
    need(region_hash==doc['candidateRegion'],'Wrong Slatewake region')
    packets,blocks=read(raw,True)
    signed={tuple(p) for p in doc['paths'][-1]}
    views={}
    for name,feet,target,door in CASES:
        x,y,z=feet
        eye=(x+.5,y+1.62,z+.5)
        floor_block=blocks.get((x,y-1,z))
        need(feet in signed and floor_block is not None and all((x,y+i,z) not in blocks for i in (0,1,2)),
             'Camera does not stand on actual clear signed high trail')
        hit=ray(blocks,eye,door)
        need(hit is None,'Door corridor is visually occluded from '+name+': '+str(hit))
        views[name]={'feet':feet,'eyes':eye,'cameraAim':target,'floor':floor_block,
                     'doorWitnessTarget':door,'doorTargetLineClear':True}
    out.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    counts=create_mesh(blocks)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=36
    scene.cycles.use_denoising=False
    scene.render.threads_mode='FIXED';scene.render.threads=3
    scene.render.resolution_x=980;scene.render.resolution_y=600
    scene.render.image_settings.file_format='PNG'
    scene.world=bpy.data.worlds.new('Pale neutral cold daylight')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.73,.82,.9,1);bg.inputs['Strength'].default_value=.50
    sun=bpy.data.lights.new('Single directional overcast break','SUN')
    sun.energy=1.7;sun.angle=radians(13);sun.color=(1,.91,.79)
    lamp=bpy.data.objects.new(sun.name,sun)
    lamp.location=xyz((-1876,170,-890));bpy.context.collection.objects.link(lamp);aim(lamp,(0,0,0))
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
    result={'archiveSha256':H,'regionSha256':region_hash,'region':REGION,'cropExclusiveMaxXZ':BOX,
            'nativeRegionChunks':len(packets),'nativeBlocks':len(blocks),'exposedUnitFaces':sum(counts.values()),
            'nativeFaceMaterials':dict(counts),'views':views,'blender':bpy.app.version_string,
            'minecraftClientScreenshot':False,'materialsAreRepresentativeColors':True,
            'sceneContainsOnlyActualNativeGeometry':True,'serverStarted':False}
    (out/'Mesh-Render-Proof.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('world','archive','out'):
        p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    main(a.world,a.archive,a.out)
