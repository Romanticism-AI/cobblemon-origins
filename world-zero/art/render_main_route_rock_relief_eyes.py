"""Exact actual Anvil before/after stock-texture eye views of three rock relief
landmarks. Blender review only, never a native Minecraft client screenshot."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from hashlib import sha256
from math import radians
import json,sys,bpy
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_macro_hunt_vistas_eyes import AxisStock,mesh,stock,plant_mesh,MACRO_VISTA_LOG_KEYS
from macro_native_landmass_build import records,region,raw_states,payload
from offline_anvil import NBT
OLD='dc362161f4349ecb40dc9cfe74297b3cd998180cdab5464d0f523b04cf4d2a49';NEW='0cc26f1ab3a2119ea352cf1cbcd108430c03b06fccf23ae2079410e32630693f'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
CAMS={'Frostpine Erratic Teeth':((-1246,116,-502),(-1254,120,-490)),'Raincut Weatherstone Rib':((687,73,325),(678,83,347)),'Cinder Bend Fractured Dike':((-898,98,615),(-915,112,598))}
FLORA={'fern','short_grass','brown_mushroom'}
def h(p):return sha256(p.read_bytes()).hexdigest()
def clip(archive,x,z,radius=42,verify_plains=False):
    if not isinstance(radius,int) or not 42<=radius<=112:raise ValueError('invalid native stock-view radius')
    B=(x-radius,z-radius,x+radius+1,z+radius+1);out={};cache={}
    with ZipFile(archive) as a:
      for cx in range(B[0]//16,B[2]//16+1):
       for cz in range(B[1]//16,B[3]//16+1):
        n=region(cx,cz)
        if n not in a.namelist():continue
        if n not in cache:cache[n]=records(a.read(n))
        p=cache[n].get(cx%32+32*(cz%32))
        if p is None:continue
        if verify_plains:
            assert all(v['biomes']=={'palette':['minecraft:plains']} for v in NBT(payload(p)).root()['sections']),'non-plains native section in explicitly plains-tinted view'
        for (i,y,j),s in raw_states(p).items():
            X,Z=cx*16+i,cz*16+j
            if not(B[0]<=X<=B[2] and B[1]<=Z<=B[3]):continue
            m=s['Name'].removeprefix('minecraft:');axis=s.get('Properties',{}).get('axis')
            if '_log' in m and axis in ('x','z'):m+='[axis='+axis+']'
            if m=='water' or m in FLORA or not s.get('Properties') or '_log' in m or '_leaves' in m or m in ('grass_block','podzol'):out[X,y,Z]=m
    return B,out
def draw(archive,client,out,kind,name,feet,aim,radius=42,lens=23,allow_sea_lantern_frame=False,static_water_review=False,plains_foliage_review=False):
    x,y,z=feet;X,Z=(aim[0]+x)//2,(aim[2]+z)//2;BOX,cells=clip(archive,X,Z,radius,plains_foliage_review)
    assert (x,y-1,z) in cells and cells.get((x,y,z)) in (None,*FLORA) and cells.get((x,y+1,z)) in (None,*FLORA),'actual eye no longer dry'
    bpy.ops.wm.read_factory_settings(use_empty=True);mesh.BOX=BOX;mesh.CENTER=(x,y-1,z)
    stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','granite','blackstone','clay','tuff','andesite','polished_tuff','oak_leaves','birch_leaves','acacia_leaves','yellow_terracotta','moss_block','tuff_bricks','copper_block','stone_bricks','dark_oak_planks'}
    with ZipFile(client) as textures:
        names=set(textures.namelist())
        stock.DIRECT|={m for m in set(cells.values()) if m not in FLORA and '[axis=' not in m and m not in stock.TOP and 'assets/minecraft/textures/block/'+m+'.png' in names}
    stock.TOP['snow_block']=('snow','snow','snow')
    stock.TOP['podzol']=('podzol_side','podzol_top','dirt')
    for m in ('oak_log','birch_log','acacia_log'):stock.TOP[m]=(m,m+'_top',m+'_top')
    mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()|{v.removeprefix('minecraft:') for v in MACRO_VISTA_LOG_KEYS}})
    ref=AxisStock(client,allow_sea_lantern_frame);facets=mesh.create_mesh({p:v for p,v in cells.items() if v not in FLORA|{'water'}},ref);plants=plant_mesh(cells,client)
    if plains_foliage_review:
        # All actual clip sections verified above; exact official plains
        # temperature/downfall and 256px foliage colormap pin gives 119,171,47.
        with ZipFile(client) as textures:
            assert sha256(textures.read('data/minecraft/worldgen/biome/plains.json')).hexdigest()=='aac994b2d16d30c0a2fb9145dba9720c07a86fbe36cb0ad337563c1ee94d4351'
            assert sha256(textures.read('assets/minecraft/textures/colormap/foliage.png')).hexdigest()=='e5b7f81b3fbebe6a94bc665dd9df01a14a3ce30430d66a2e84e201d87a2e62d1'
        for leaf_name,color in [('oak_leaves',(119,171,47)),('acacia_leaves',(119,171,47)),('birch_leaves',(128,167,85))]:
            mat=bpy.data.materials.get('Stock block '+leaf_name)
            if not mat:continue
            nodes=mat.node_tree.nodes;links=mat.node_tree.links
            tex=next(v for v in nodes if v.type=='TEX_IMAGE');shader=nodes.get('Principled BSDF')
            mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
            mix.inputs[2].default_value=tuple(stock.linear(v/255) for v in color)+(1,)
            links.new(tex.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],shader.inputs['Base Color']);links.new(tex.outputs['Alpha'],shader.inputs['Alpha'])

    water=None
    if static_water_review:
        wet={p for p,v in cells.items() if v=='water'}
        if wet:
            from render_windfold_stilltarn_eyes import water_mesh
            water={'actualStaticSourceColumns':len({p[::2] for p in wet}),'actualSourceCells':len(wet),
                   'stockWaterTextureSha256':water_mesh(wet,client),'firstStaticFrameOnly':True}
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=14;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.resolution_x=900;scene.render.resolution_y=540;scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Offline daylight');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.56,.68,.79,1);bg.inputs[1].default_value=.9
    sun=bpy.data.lights.new('Side daylight','SUN');sun.energy=2.5;sun.angle=radians(8);light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+24,y+70,z+15));mesh.aim(light,mesh.xyz((x,y,z)))
    c=bpy.data.cameras.new('Actual native eye');c.lens=lens;cam=bpy.data.objects.new(c.name,c);bpy.context.collection.objects.link(cam);scene.camera=cam;cam.location=mesh.xyz((x+.5,y+1.62,z+.5));mesh.aim(cam,mesh.xyz(aim));scene.view_settings.exposure=.55
    file=out/(name.lower().replace(' ','-')+'-'+kind+'.png');scene.render.filepath=str(file.resolve());bpy.ops.render.render(write_still=True)
    result={'sha256':h(file),'archive':h(archive),'actualFeet':feet,'aim':aim,'actualNativeFaces':sum(facets.values()),'textures':ref.texture_hashes|plants}
    if ref.preview_animated_frames:result['previewAnimatedStockTextureFrames']=ref.preview_animated_frames
    if static_water_review:result['staticWaterReview']=water
    if plains_foliage_review:result['nativePlainsFoliagePreview']={'allDecodedClipSectionsPlains':True,'oakAcaciaRGB':[119,171,47],'birchFixedRGB':[128,167,85],'spruceFixedRGB':[97,153,97]}
    return result
def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(OLD,NEW,CLIENT)
    out.mkdir();r={'schema':'origins/main-route-rock-relief-stock-eyes/1','images':{},'nativeClient':False,'visualApproval':False}
    for name,(feet,aim) in CAMS.items():
        r['images'][name]={}
        for kind,p in [('before',before),('after',after)]:r['images'][name][kind]=draw(p,client,out,kind,name,feet,aim)
    (out/'Stock-Eyes.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')];main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
