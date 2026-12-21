import bpy,sys,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_rift_scepter import box_face,NORMALS,SIDES,aim,area
import math
def geometry(model,material):
 vertices=[];quads=[];uv=[]
 for part in model['elements']:
  for side in SIDES:
   rotation=part.get('rotation');v=[]
   for x,y,z in box_face(part['from'],part['to'],side):
    if rotation:
     ox,oy,oz=rotation['origin'];a=math.radians(rotation['angle']);c,s=math.cos(a),math.sin(a);x,y=ox+(x-ox)*c-(y-oy)*s,oy+(x-ox)*s+(y-oy)*c
    v.append(Vector(((x-8)/4,(z-8)/4,(y-8.5)/4)))
   u0,v0,u1,v1=part['faces'][side]['uv'];uvs=[(u/16,1-w/16) for u,w in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
   normal=Vector(NORMALS[side])
   if rotation:
    nx,ny,nz=normal;normal=Vector((nx*c-nz*s,ny,nx*s+nz*c))
   if (v[1]-v[0]).cross(v[2]-v[0]).dot(normal)<0:v.reverse();uvs.reverse()
   n=len(vertices);vertices.extend(v);quads.append(tuple(range(n,n+4)));uv.extend(uvs)
 mesh=bpy.data.meshes.new('Exact authored cuboids');mesh.from_pydata(vertices,[],quads);mesh.update()
 data=mesh.uv_layers.new(name='Java UV')
 for loop,point in zip(data.data,uv,strict=True):loop.uv=point
 ob=bpy.data.objects.new('Exact authored model',mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(material)
ROOT=Path(sys.argv[sys.argv.index('--')+1])
for slug in sys.argv[sys.argv.index('--')+2:]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 model=json.loads((ROOT/slug/'model.json').read_text())
 material=bpy.data.materials.new('Exact atlas')
 material.use_nodes=True
 node=material.node_tree.nodes.new('ShaderNodeTexImage');node.interpolation='Closest';node.image=bpy.data.images.load(str(ROOT/slug/'atlas.png'))
 bsdf=material.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Roughness'].default_value=.86
 material.node_tree.links.new(node.outputs['Color'],bsdf.inputs['Base Color'])
 geometry(model,material)
 scene=bpy.context.scene
 scene.world=bpy.data.worlds.new('Review background');scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.1,.12,.15,1);scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.45
 scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=2
 scene.render.resolution_x=256;scene.render.resolution_y=256;scene.render.resolution_percentage=100
 scene.view_settings.view_transform='Standard'
 area((3,-5,5),430,(1,.92,.82),5);area((-4,3,4),280,(.82,.9,1),5)
 scene.render.image_settings.file_format='PNG'
 for view,pos in [('front',(3,-8,2)),('rear',(-3,8,2))]:
  cam=bpy.data.cameras.new('Cam');cam.type='ORTHO';cam.ortho_scale=4.6
  camo=bpy.data.objects.new('Cam',cam);bpy.context.collection.objects.link(camo);camo.location=pos;aim(camo,(0,0,0));scene.camera=camo
  scene.render.filepath=str(ROOT/(slug+'-'+view+'.png'));bpy.ops.render.render(write_still=True)

 # Orthographic GUI model projection using declared scale/translation and Z→Y→X Euler order.
 ob=bpy.data.objects.get("Exact authored model")
 base=[v.co.copy() for v in ob.data.vertices]
 d=model["display"]["gui"]
 from mathutils import Matrix
 R=Matrix.Rotation(math.radians(d["rotation"][0]),3,"X") @ Matrix.Rotation(math.radians(d["rotation"][1]),3,"Y") @ Matrix.Rotation(math.radians(d["rotation"][2]),3,"Z")
 for v in ob.data.vertices:
  # exact Java xyz, centered at (8,8,8)
  xx,yy,zz=v.co; q=Vector((xx*4,zz*4+.5,yy*4));q=R@Vector(tuple(a*b for a,b in zip(q,d["scale"])))+Vector(d["translation"])
  v.co=Vector((q[0]/4,q[2]/4,q[1]/4))
 ob.data.update()
 cam=bpy.data.cameras.new("GUI Cam");cam.type="ORTHO";cam.ortho_scale=4
 camo=bpy.data.objects.new("GUI Cam",cam);bpy.context.collection.objects.link(camo);camo.location=(0,8,0);aim(camo,(0,0,0));scene.camera=camo
 scene.render.filepath=str(ROOT/(slug+"-gui.png"));bpy.ops.render.render(write_still=True)

 # Declared third-person pose, isolated model with no player hand/body. Pair has no held pose.
 if "thirdperson_righthand" in model["display"]:
  d=model["display"]["thirdperson_righthand"]
  R=Matrix.Rotation(math.radians(d["rotation"][0]),3,"X") @ Matrix.Rotation(math.radians(d["rotation"][1]),3,"Y") @ Matrix.Rotation(math.radians(d["rotation"][2]),3,"Z")
  for v,old in zip(ob.data.vertices,base,strict=True):
   xx,yy,zz=old;q=Vector((xx*4,zz*4+.5,yy*4));q=R@Vector(tuple(a*b for a,b in zip(q,d["scale"])))+Vector(d["translation"])
   v.co=Vector((q[0]/4,q[2]/4,q[1]/4))
  ob.data.update()
  cam.ortho_scale=6.5;camo.location=(8,-3,3.0);aim(camo,(0,0,.65))
  scene.render.filepath=str(ROOT/(slug+"-declared-held-wide.png"));bpy.ops.render.render(write_still=True)
