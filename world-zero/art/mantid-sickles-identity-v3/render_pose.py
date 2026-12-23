"""Offline studio renders of the exact authored Java model, atlas and actual
official client ItemTransform matrices. Not a native GPU/player screenshot."""
from pathlib import Path
import sys,json,math,bpy
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_rift_scepter import box_face,SIDES,NORMALS,aim,area
def run(model,atlas,poses,out):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 m=json.loads(model.read_text());native=json.loads(poses.read_text())['nativePoseMatricesColumnMajor']
 material=bpy.data.materials.new('Original exact pixel atlas');material.use_nodes=True
 nodes=material.node_tree.nodes
 tex=nodes.new('ShaderNodeTexImage');tex.interpolation='Closest';tex.image=bpy.data.images.load(str(atlas))
 bsdf=nodes.get('Principled BSDF');bsdf.inputs['Roughness'].default_value=.83
 material.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
 vertices=[];quads=[];uv=[]
 for part in m['elements']:
  for side in SIDES:
   points=[];r=part.get('rotation');angle=math.radians(r['angle'])if r else 0;c,s=math.cos(angle),math.sin(angle)
   for x,y,z in box_face(part['from'],part['to'],side):
    if r:
     ox,oy,oz=r['origin'];x,y=ox+(x-ox)*c-(y-oy)*s,oy+(x-ox)*s+(y-oy)*c
    points.append(Vector(((x-8)/16,(y-8)/16,(z-8)/16,1)))
   a,b,C,D=part['faces'][side]['uv'];t=[(u/16,1-v/16)for u,v in ((a,b),(C,b),(C,D),(a,D))]
   # The reflected Blender coordinate order swaps y/z. Check outward normals
   # using actual rotated Minecraft face orientation before winding the mesh.
   normal=Vector(NORMALS[side])
   if r:
    nx,ny,nz=normal;normal=Vector((nx*c-nz*s,ny,nx*s+nz*c))
   v=[Vector((p[0]*4,p[2]*4,p[1]*4))for p in points]
   if (v[1]-v[0]).cross(v[2]-v[0]).dot(normal)<0:points.reverse();t.reverse()
   n=len(vertices);vertices.extend(points);quads.append(tuple(range(n,n+4)));uv.extend(t)
 mesh=bpy.data.meshes.new('Exact authored voxel faces');mesh.from_pydata([(v[0]*4,v[2]*4,v[1]*4)for v in vertices],[],quads);mesh.update()
 uv_layer=mesh.uv_layers.new(name='Java atlas UV')
 for loop,t in zip(uv_layer.data,uv,strict=True):loop.uv=t
 ob=bpy.data.objects.new('Exact Mantid authored cuboids',mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(material)
 scene=bpy.context.scene
 scene.world=bpy.data.worlds.new('Review environment');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.25,.27,.32,1);bg.inputs['Strength'].default_value=.65
 scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=False;scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=2
 scene.render.resolution_x=336;scene.render.resolution_y=336;scene.render.resolution_percentage=100;scene.render.film_transparent=True
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='Standard'
 area((4,-7,6),1150,(1,.95,.87),7);area((-4,6,4),830,(.75,.88,1),7);area((0,0,7),420,(1,.92,.8),6)
 cam=bpy.data.cameras.new('Review camera');cam.type='ORTHO';camo=bpy.data.objects.new('Review camera',cam);bpy.context.collection.objects.link(camo);scene.camera=camo
 out.mkdir(parents=True,exist_ok=True)
 def render(label,position,scale,context=None,look=(0,0,0)):
  if context:
   col=native[context];mat=Matrix(tuple(tuple(col[j*4+i]for j in range(4))for i in range(4)))
  else:mat=Matrix.Identity(4)
  for v,p in zip(ob.data.vertices,vertices,strict=True):
   q=mat@p;v.co=(q[0]*4,q[2]*4,q[1]*4)
  ob.data.update();cam.ortho_scale=scale;camo.location=position;aim(camo,look)
  scene.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
 render('front',(0,-18,0),9.4)
 render('rear',(0,18,0),9.4)
 render('quarter',(7,-18,4),9.4)
 render('gui',(0,-18,0),4.0,'gui')
 for label,pos,scale,context in (('third-right',(6,-15,5),7.4,'thirdperson_righthand'),('third-left',(-6,-15,5),7.4,'thirdperson_lefthand'),('first-right',(8,-15,4),7.8,'firstperson_righthand'),('first-left',(-8,-15,4),7.8,'firstperson_lefthand')):
  if context in native:render(label,pos,scale,context)
 # Inspect broad surface after exact declared stock pose; these are alternate
 # studio cameras, not fabricated screenshots from a player.
 for context,label in [('thirdperson_righthand','third-right-broad'),('firstperson_righthand','first-right-broad')]:
  if context not in native:continue
  col=native[context];mat=Matrix(tuple(tuple(col[j*4+i]for j in range(4))for i in range(4)))
  direction=mat.to_3x3()@Vector((0,0,-1));cam_dir=Vector((direction.x,direction.z,direction.y)).normalized()*18
  render(label,cam_dir+Vector((.9,-.4,1.0)),7.5,context)
 render('grip-detail',(5,-14,4),3.3,None,(0,0,-.40))

if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];run(*map(Path,a))
