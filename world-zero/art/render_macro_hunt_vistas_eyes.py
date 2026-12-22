"""Actual native asymmetric tree/fallen trunk vista stock-eye inspection."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from hashlib import sha256
from math import radians
import json,sys,bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_windfold_grove_eyes import mesh,stock,plant_mesh
from galespine_lee_spall import payload,records
from offline_anvil import parse_chunk,MACRO_VISTA_LOG_KEYS
FULL='dc362161f4349ecb40dc9cfe74297b3cd998180cdab5464d0f523b04cf4d2a49'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
FLORA={'fern','short_grass','brown_mushroom'}
def h(raw):return sha256(raw).hexdigest()
class AxisStock(stock.StockBlockReview):
    def assign(self,m,faces):
        adapted=[]
        for poly,(kind,dy) in zip(m.polygons,faces,strict=True):
            if '[axis=' in kind:
                name,axis=kind.split('[axis=');axis=axis[0];grain=abs(poly.normal.x if axis=='x' else poly.normal.y)>.5
                adapted.append((name,1 if grain else 0))
            else:adapted.append((kind,dy))
        super().assign(m,adapted)
        # Horizontal bark orientation rotated for native horizontal log
        # side faces; end grain based on actual geometric native axis.
        uv=m.uv_layers[-1].data
        for poly,(kind,dy) in zip(m.polygons,faces,strict=True):
            if '[axis=' in kind:
                axis=kind.split('[axis=')[1][0];grain=abs(poly.normal.x if axis=='x' else poly.normal.y)>.5
                if not grain:
                    for i in poly.loop_indices:
                        x,y=uv[i].uv;uv[i].uv=(y,1-x)
def render(candidate,client,out):
 assert(h(candidate.read_bytes()),h(client.read_bytes()))==(FULL,CLIENT);out.mkdir();report={'archive':FULL,'stockClient':CLIENT,'nativeClient':False,'visualApproval':False,'images':{},'thinMushroomOmittedInStockPreview':True}
 stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','granite','blackstone','clay','tuff','andesite','polished_tuff','oak_leaves','birch_leaves','acacia_leaves','yellow_terracotta'}
 stock.TOP['snow_block']=('snow','snow','snow')
 for m in ('oak_log','birch_log','acacia_log'):stock.TOP[m]=(m,m+'_top',m+'_top')
 with ZipFile(candidate) as z:
  r=json.loads(z.read('geometry-receipt.json'))['composition']['macroHuntVistas']['vistas']
  for name,s in r.items():
   cx,cz=s['centerXZ'];BOX=(cx-30,cz-30,cx+31,cz+31);cells={}
   for x0 in range(BOX[0]//16,BOX[2]//16+1):
    for z0 in range(BOX[1]//16,BOX[3]//16+1):
     n=f'region/r.{x0//32}.{z0//32}.mca'
     if n not in z.namelist():continue
     p=records(z.read(n)).get(x0%32+32*(z0%32))
     if p is None:continue
     for (x,y,q),m in parse_chunk(payload(p),x0,z0,extra_dry={'moss_block'},macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,wetland_plants=True,cook_plants=True).items():
      X,Z=x0*16+x,z0*16+q
      if BOX[0]<=X<=BOX[2] and BOX[1]<=Z<=BOX[3]:cells[X,y,Z]=m.removeprefix('minecraft:')
   ground={}
   for (x,y,z0),m in cells.items():
    if not('_log' in m or '_leaves' in m or m in FLORA|{'water'}):ground[x,z0]=max(ground.get((x,z0),-999),y)
   lx,ly,lz,_=s['newActualFallenLogs'][2];options=[]
   points=[(v['originalRoot'][0]+.5,v['originalRoot'][1]+5.5,v['originalRoot'][2]+.5) for v in s['customTrees']]
   target=(sum(p[0] for p in points)/len(points),sum(p[1] for p in points)/len(points),sum(p[2] for p in points)/len(points))
   def visible(start,end):
    from math import floor,dist
    n=max(1,int(dist(start,end)*8));return all(tuple(floor(a+(b-a)*i/n) for a,b in zip(start,end)) not in cells or cells[tuple(floor(a+(b-a)*i/n) for a,b in zip(start,end))] in FLORA for i in range(1,max(1,n-5)))
   for (x,z0),y in ground.items():
    d=(x-lx)**2+(z0-lz)**2
    if 10**2<=d<=19**2 and cells.get((x,y+1,z0)) in (None,*FLORA) and cells.get((x,y+2,z0)) in (None,*FLORA):
     eye=(x+.5,y+2.62,z0+.5);logVisible=visible(eye,(lx+.5,ly+.5,lz+.5));centerVisible=visible(eye,(target[0],ly+2,target[2]));score=sum(visible(eye,p) for p in points)
     options.append((-10*logVisible-6*centerVisible-3*score+abs(d-200)*.015+abs(y-ly)*.5,x,y+1,z0))
   _,x,y,z0=min(options);aim=(target[0],ly+3,target[2])
   if name=='Willowreed Split-Crown Grove':x,y,z0=912,74,482;aim=(921,77,475);assert (x,y-1,z0) in cells and cells.get((x,y,z0)) in (None,*FLORA) and cells.get((x,y+1,z0)) in (None,*FLORA)
   feet=(x,y,z0);eye=(x+.5,y+1.62,z0+.5)
   bpy.ops.wm.read_factory_settings(use_empty=True);mesh.BOX=BOX;mesh.CENTER=(x,y-1,z0);mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()|{v.removeprefix('minecraft:') for v in MACRO_VISTA_LOG_KEYS}});reference=AxisStock(client);facets=mesh.create_mesh({p:v for p,v in cells.items() if v not in FLORA|{'water'}},reference);plants=plant_mesh(cells,client)
   for kind,tint in [('oak_leaves',(.32,.58,.12,1)),('birch_leaves',(.52,.72,.24,1)),('acacia_leaves',(.46,.53,.19,1))]:
    mat=bpy.data.materials.get('Stock block '+kind)
    if mat is None:continue
    nodes=mat.node_tree.nodes;links=mat.node_tree.links;tex=next(v for v in nodes if v.type=='TEX_IMAGE');shader=nodes.get('Principled BSDF');mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=tint;links.new(tex.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],shader.inputs['Base Color']);links.new(tex.outputs['Alpha'],shader.inputs['Alpha'])
   scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.resolution_x=800;scene.render.resolution_y=500;scene.render.resolution_percentage=100
   scene.world=bpy.data.worlds.new('Offline daylight');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.56,.68,.79,1);bg.inputs[1].default_value=.78
   sun=bpy.data.lights.new('Side daylight','SUN');sun.energy=2;sun.angle=radians(11);light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+24,y+70,z0+15));mesh.aim(light,mesh.xyz((x,y,z0)))
   cam=bpy.data.cameras.new('Standing native eye');cam.lens=21;obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj;obj.location=mesh.xyz(eye);mesh.aim(obj,mesh.xyz(aim));scene.view_settings.exposure=.55
   p=out/(name.lower().replace(' ','-')+'.png');scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);report['images'][name]={'sha256':h(p.read_bytes()),'actualFeet':feet,'aim':aim,'actualNativeFaces':sum(facets.values()),'textures':reference.texture_hashes|plants}
 (out/'Macro-Hunt-Vistas-Stock-Eyes.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('candidate','client','out'):p.add_argument(k,type=Path)
 render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
