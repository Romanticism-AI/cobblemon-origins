"""Exact stock-textured, matched-eye geometry renders of the Windfold Grove."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from tempfile import TemporaryDirectory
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
    '01-entry-screen':((2548,-1005,2652,-888),12,(2573,99,-945)),
    '02-glade-curtain':((2460,-1016,2612,-896),133,(2565,98,-949)),
    '03-upper-shoulder':((2413,-984,2534,-874),252,(2474,115,-937)),
}
PARENT='b798b3f9646525b9fdcb5d6c89b68c482f742c0d4fb5a80b1b22faf9d6067997'
SHA='ffd32e79538ffe8f89fe2290d273163c55f7d4b7e583a5bf2fa9a7a834e1f467'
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

def plant_mesh(cells,jar):
    plants={'fern','short_grass'}
    verts=[];faces=[];types=[]
    crop=mesh.BOX
    for (x,y,z),kind in sorted(cells.items()):
        if kind not in plants or not(crop[0]<=x<crop[2] and crop[1]<=z<crop[3]):continue
        for xa,za,xb,zb in ((.15,.15,.85,.85),(.85,.15,.15,.85)):
            i=len(verts);faces.append((i,i+1,i+2,i+3));types.append(kind)
            verts.extend(mesh.xyz(c) for c in ((x+xa,y,z+za),(x+xb,y,z+zb),
                (x+xb,y+.92,z+zb),(x+xa,y+.92,z+za)))
    if not faces:return {}
    g=bpy.data.meshes.new('Preview cross planes for native ferns and grass')
    g.from_pydata(verts,[],faces);g.update()
    uv=g.uv_layers.new(name='Stock alpha faces');order={};hashes={}
    with ZipFile(jar) as packed,TemporaryDirectory(prefix='windfold-stock-flora-') as temp:
        for m in sorted(set(types)):
            data=packed.read('assets/minecraft/textures/block/'+m+'.png')
            path=Path(temp)/(m+'.png');path.write_bytes(data);hashes[m]=sha256(data).hexdigest()
            im=bpy.data.images.load(str(path));im.pack()
            mat=bpy.data.materials.new('Stock alpha plane '+m);mat.use_nodes=True
            nodes=mat.node_tree.nodes;links=mat.node_tree.links
            shader=nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.96
            tex=nodes.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Closest'
            mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
            mix.inputs[2].default_value=(.18,.38,.058,1)
            links.new(tex.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],shader.inputs['Base Color'])
            links.new(tex.outputs['Alpha'],shader.inputs['Alpha'])
            order[m]=len(g.materials);g.materials.append(mat)
    for f,k in zip(g.polygons,types,strict=True):
        f.material_index=order[k]
        for index,value in zip(f.loop_indices,((0,0),(1,0),(1,1),(0,1)),strict=True):uv.data[index].uv=value
    obs=bpy.data.objects.new('Windfold native herb cover review',g);bpy.context.collection.objects.link(obs)
    return hashes

def render(parent,review,client,out):
    h=sha256(parent.read_bytes()).hexdigest();assert h==PARENT and sha256(review.read_bytes()).hexdigest()==SHA
    out.mkdir();report={'nativeClient':False,'matchedEyes':True,'thinPlantsInPreview':'paired stock-cutout review cross planes, plain green reference tint','sourceSha256':h,
      'candidateSha256':sha256(review.read_bytes()).hexdigest(),'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        row=json.loads(new.read('geometry-receipt.json'))['composition']['windfoldGrove'];assert row['parent']==h
        for label,(box,index,aim) in CAMERAS.items():
            x,fy,z=row['centerLineFeet'][index]
            before,after=part(old,box),part(new,box)
            assert before.keys()<=after.keys()
            top=max(y for X,y,Z in before if (X,Z)==(x,z))
            assert fy==top+1 and (x,fy,z) not in after and (x,fy+1,z) not in after
            feet=(x,top+1,z);eyes=(x+.5,top+2.62,z+.5)
            mesh.BOX=box;mesh.CENTER=(x,top,z)
            for variant,blocks in (('before',before),('after',after)):
                bpy.ops.wm.read_factory_settings(use_empty=True)
                mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
                reference=stock.StockBlockReview(client)
                facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass'}},reference)
                plant_textures=plant_mesh(blocks,client)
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
                    'lookAt':aim,'crop':box,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|plant_textures}
    (out/'Windfold-Grove-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
