"""Exact model/atlas studio proof; not Minecraft or wearable verification."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector,Matrix
import math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_rift_scepter import box_face,NORMALS,SIDES,aim,area
def geometry(model,material):
 vertices=[];quads=[];uv=[]
 for part in model["elements"]:
  rot=part.get("rotation");M=Matrix.Rotation(math.radians(rot["angle"]),3,rot["axis"].upper()) if rot else None;origin=Vector(rot["origin"]) if rot else None
  for side in SIDES:
   v=[]
   for xyz in box_face(part["from"],part["to"],side):
    q=Vector(xyz);q=origin+M@(q-origin) if M else q;x,y,z=q;v.append(Vector(((x-8)/4,(z-8)/4,(y-8.5)/4)))
   u0,v0,u1,v1=part["faces"][side]["uv"];uvs=[(u/16,1-w/16) for u,w in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
   nx,nz,ny=NORMALS[side];normal=Vector((nx,ny,nz));normal=M@normal if M else normal;nx,ny,nz=normal;normal=Vector((nx,nz,ny))
   if (v[1]-v[0]).cross(v[2]-v[0]).dot(normal)<0:v.reverse();uvs.reverse()
   i=len(vertices);vertices.extend(v);quads.append(tuple(range(i,i+4)));uv.extend(uvs)
 mesh=bpy.data.meshes.new("Exact authored cubes");mesh.from_pydata(vertices,[],quads);mesh.update();data=mesh.uv_layers.new(name="Java UV")
 for loop,point in zip(data.data,uv,strict=True):loop.uv=point
 ob=bpy.data.objects.new("Exact model",mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(material)
root,out=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3]);out.mkdir(parents=True,exist_ok=True)
for n in ('crownfin','balloon','bell','mantle'):
 bpy.ops.wm.read_factory_settings(use_empty=True);m=root/n
 model=json.loads((m/(n+'.json')).read_text());mat=bpy.data.materials.new('Exact original pixel atlas');mat.use_nodes=True;tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.interpolation='Closest';tex.image=bpy.data.images.load(str(m/(n+'-atlas.png')));bsdf=mat.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Roughness'].default_value=.83;mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color']);geometry(model,mat)
 scene=bpy.context.scene;scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.11,.13,.16,1);scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.55
 scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.resolution_x=240;scene.render.resolution_y=240;scene.render.resolution_percentage=100;scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
 area((-4,-5,6),470,(1,.94,.86),5);area((5,3,4),280,(.85,.93,1),4)
 for view,pos in [('front',(0,-10,1)),('oblique',(7,-8,4)),('underside',(5,-7,-3))]:
  cam=bpy.data.cameras.new('Review');cam.type='ORTHO';cam.ortho_scale=6.4 if n in ('crownfin','balloon') else 5.4;camo=bpy.data.objects.new('Review',cam);bpy.context.collection.objects.link(camo);camo.location=pos;aim(camo,(0,0,.45 if n in ('crownfin','balloon') else .25));scene.camera=camo;scene.render.filepath=str(out/(n+'-'+view+'.png'));bpy.ops.render.render(write_still=True)
